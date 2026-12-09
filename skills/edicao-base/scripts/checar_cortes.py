"""Checagem de cortes de fala, para qualquer cliente (só Python do Mac + ffmpeg + `fala`, a transcrição da Apple).

Confere três coisas e imprime um relatório:
  1. Palavra cortada: o corte cai DENTRO de uma palavra (tempos de palavra da transcrição da Apple da fonte) e tem
     voz no corte e logo do lado de fora dele. Corte bem no ataque da primeira palavra (o padrão da casa) não dispara. Corte entre duas palavras de fala corrida não dispara, nem respiro (baixo demais).
  2. Pausa morta: silêncio maior que --pausa (padrão 0,45 s) no áudio montado.
  3. Frase faltando ou repetida: monta o áudio cortado, transcreve de novo e marca palavra dobrada e
     trecho de 3 palavras que se repete em menos de 15 s (retake que escapou).

Duas entradas:
  python3 checar_cortes.py --dump dump.tsv --midia "<pasta dos brutos>" PASTA [--faixa A1]
      dump.tsv = dumpSeq() da premiere-base (o nome do clipe é procurado dentro de --midia)
  python3 checar_cortes.py --cortes cortes.json --bruto BRUTO.mp4 PASTA
      cortes.json = [[frame_in, frame_out], ...] da fonte a 30 fps (skill decupagem)
Opções: --palavras palavras.json (transcrição da fonte já feita pela decupagem; senão transcreve cada fonte, ~10 s),
        --sem-transcrever, --pausa 0.45, --fps 30
Saídas em PASTA: montado.wav, montado_palavras.json, relatorio.txt
"""
import argparse, array, json, math, os, subprocess, sys, unicodedata

FFMPEG = os.path.expanduser('~/.local/bin/ffmpeg')
FALA = os.environ.get('FALA') or os.path.expanduser('~/.local/bin/fala')
SR = 16000

def ler(path, t0, dur):
    """áudio mono 16 kHz do arquivo, de t0 por dur segundos (t0 pode ser negativo: completa com silêncio)"""
    pad = 0
    if t0 < 0: pad = int(-t0 * SR); dur += t0; t0 = 0
    r = subprocess.run([FFMPEG, '-v', 'error', '-ss', f'{t0:.4f}', '-t', f'{max(dur, 0.01):.4f}', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True)
    if r.returncode: sys.exit(f'ffmpeg falhou em {path}: {r.stderr.decode()[:300]}')
    a = array.array('h', r.stdout)
    return array.array('h', bytes(pad * 2)) + a

def db(x):
    if not len(x): return -120.0
    s = 0
    for v in x: s += v * v
    return 10 * math.log10(s / len(x) / 1073741824 + 1e-12)

def env(a, hop=160):
    return [db(a[i:i + hop]) for i in range(0, max(0, len(a) - hop), hop)]

def nivel_voz(E):
    s = sorted(E); return s[int(len(s) * 0.95)] if s else -20

def clipes_do_dump(dump, faixa, midias):
    idx = {}
    for m in midias:
        for d, _, fs in os.walk(m):
            for f in fs: idx.setdefault(f, os.path.join(d, f)); idx.setdefault(os.path.splitext(f)[0], os.path.join(d, f))
    out = []
    for ln in open(dump, encoding='utf-8').read().replace('\r', '\n').split('\n'):
        c = ln.split('\t')
        if len(c) < 6 or c[0] != faixa or c[4] == 'OFF': continue
        st, en, inn, nome = float(c[1]), float(c[2]), float(c[3]), c[5]
        arq = idx.get(nome) or idx.get(os.path.splitext(nome)[0])
        if not arq: print(f'aviso: não achei a mídia "{nome}" em --midia; clipe pulado'); continue
        out.append({'arq': arq, 'nome': nome, 'tl': st, 'src': inn, 'dur': en - st})
    return sorted(out, key=lambda c: c['tl'])

def clipes_dos_cortes(cortes, bruto, fps):
    out, t = [], 0.0
    for a, b in json.load(open(cortes)):
        d = (b - a) / fps; out.append({'arq': bruto, 'nome': os.path.basename(bruto), 'tl': t, 'src': a / fps, 'dur': d}); t += d
    return out

def tc(t): return f'{int(t // 60)}:{t % 60:05.2f}'

def norm(p): return ''.join(ch for ch in unicodedata.normalize('NFD', p.lower()) if ch.isalnum())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('pasta')
    ap.add_argument('--dump'); ap.add_argument('--midia', action='append', default=[]); ap.add_argument('--faixa', default='A1')
    ap.add_argument('--cortes'); ap.add_argument('--bruto'); ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--palavras'); ap.add_argument('--pausa', type=float, default=0.45); ap.add_argument('--sem-transcrever', action='store_true')
    a = ap.parse_args(); os.makedirs(a.pasta, exist_ok=True)
    if a.dump: C = clipes_do_dump(a.dump, a.faixa, a.midia)
    elif a.cortes and a.bruto: C = clipes_dos_cortes(a.cortes, a.bruto, a.fps)
    else: sys.exit('use --dump + --midia, ou --cortes + --bruto')
    if not C: sys.exit('nenhum clipe de fala encontrado')

    # tempos de palavra de cada fonte
    fontes = {}
    for arq in sorted({c['arq'] for c in C}):
        if a.palavras and len({c['arq'] for c in C}) == 1: pj = a.palavras
        else:
            pj = os.path.join(a.pasta, 'fonte_' + os.path.splitext(os.path.basename(arq))[0] + '.json')
            if not os.path.exists(pj):
                tmp = os.path.join(a.pasta, '_fonte.wav')
                subprocess.run([FFMPEG, '-v', 'error', '-y', '-i', arq, '-vn', '-ac', '1', '-ar', str(SR), tmp], check=True)
                subprocess.run([FALA, tmp, pj, 'pt-BR'], check=True, capture_output=True); os.remove(tmp)
        fontes[arq] = [(w['t0'], w['t1'], w['p']) for w in json.load(open(pj))['palavras']]

    O, M = 0.15, 0.035   # folga lida em volta de cada clipe; margem dentro da palavra para contar como "no meio"
    total = max(c['tl'] + c['dur'] for c in C); mont = array.array('h', bytes(int((total + 0.5) * SR) * 2))
    bordas = []
    for i, c in enumerate(C):
        x = ler(c['arq'], c['src'] - O, c['dur'] + 2 * O); n0 = int(O * SR); n1 = n0 + int(c['dur'] * SR); w = int(0.02 * SR)
        corpo = x[n0:n1]
        g = int(0.01 * SR); f = int(0.03 * SR)   # no corte (20 ms) e logo fora dele (30 ms, a 10 ms do corte)
        bordas.append((db(x[n0 - w // 2:n0 + w // 2]), db(x[n1 - w // 2:n1 + w // 2]), db(x[max(0, n0 - g - f):n0 - g]), db(x[n1 + g:n1 + g + f])))
        k = int(c['tl'] * SR); mont[k:k + len(corpo)] = corpo[:len(mont) - k]
    E = env(mont); voz = nivel_voz(E); lim = voz - 24

    lin, alertas = [], 0
    def dentro(P, t):
        for t0, t1, p in P:
            if t0 + M < t < t1 - M: return p
        return None
    for i, c in enumerate(C):
        P = fontes[c['arq']]; a_in, a_out = c['src'], c['src'] + c['dur']; e_in, e_out, fora_in, fora_out = bordas[i]; p = []
        wi, wo = dentro(P, a_in), dentro(P, a_out)
        # só é palavra comida se o corte cai dentro da palavra E já tinha voz do lado de fora (corte bem no ataque não conta)
        if wi and e_in > lim and fora_in > lim: p.append(f'COMEÇO corta "{wi}" ({fora_in:.0f} dB antes / {e_in:.0f} dB no corte)')
        if wo and e_out > lim and fora_out > lim: p.append(f'FIM corta "{wo}" ({e_out:.0f} dB no corte / {fora_out:.0f} dB depois)')
        if p: alertas += 1; lin.append(f'{tc(c["tl"])}  clipe {i + 1:3d}  fonte {tc(c["src"])}  ' + '; '.join(p))

    wav = os.path.join(a.pasta, 'montado.wav')
    subprocess.run([FFMPEG, '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', wav], input=mont.tobytes(), check=True)

    # pausas mortas no áudio montado
    pk = voz; S = pk - 30; pausas = []; j = None
    for k, e in enumerate(E + [0]):
        if e < S and j is None: j = k
        elif e >= S and j is not None:
            if (k - j) * 0.01 > a.pausa and j > 0 and k < len(E): pausas.append((j * 0.01, (k - j) * 0.01))
            j = None

    R = [f'{len(C)} clipes de fala, {tc(total)} montados. Voz ~{pk:.0f} dB.', '', f'== Palavra cortada ({alertas} suspeitas)']
    R += lin or ['nenhuma']
    R += ['', f'== Pausas maiores que {a.pausa:.2f} s ({len(pausas)})'] + [f'{tc(t)}  {d:.2f} s' for t, d in pausas] if pausas else ['', f'== Pausas maiores que {a.pausa:.2f} s: nenhuma']

    if not a.sem_transcrever and os.path.exists(FALA):
        pj = os.path.join(a.pasta, 'montado_palavras.json')
        subprocess.run([FALA, wav, pj, 'pt-BR'], check=True, capture_output=True)
        P = [(w['t0'], w['t1'], w['p']) for w in json.load(open(pj))['palavras']]
        N = [norm(p) for _, _, p in P]; rep = []
        for i in range(1, len(P)):   # palavra dobrada ("o que que" é português normal)
            if N[i] and N[i] == N[i - 1] and len(N[i]) > 2 and N[i] != 'que': rep.append(f'{tc(P[i][0])}  palavra dobrada: "{P[i - 1][2]} {P[i][2]}"')
        G = 4; visto = {}; i = 0   # trecho de 4 palavras repetido em menos de 15 s = retake que escapou (um aviso por trecho)
        while i < len(P) - G + 1:
            g = tuple(N[i:i + G])
            if all(g) and g in visto and 0.5 < P[i][0] - visto[g][0] < 15:
                k = 0
                while i + G + k < len(P) and visto[g][1] + G + k < i and N[i + G + k] == N[visto[g][1] + G + k]: k += 1
                rep.append(f'{tc(P[i][0])}  "{" ".join(p for _, _, p in P[i:i + G + k])}" já foi dito em {tc(visto[g][0])}: retake que escapou?')
                for q in range(i, i + G + k): visto[tuple(N[q:q + G])] = (P[q][0], q)
                i += G + k; continue
            visto[g] = (P[i][0], i); i += 1
        R += ['', f'== Repetições ({len(rep)})'] + (rep or ['nenhuma']) + ['', '== Texto montado (leia inteiro: toda frase completa?)']
        frase, t0 = [], None
        for k, (a0, a1, p) in enumerate(P):
            if t0 is None: t0 = a0
            frase.append(p)
            if p.endswith(('.', '?', '!')) or (k + 1 < len(P) and P[k + 1][0] - a1 > 1.0) or k == len(P) - 1:
                R.append(f'{tc(t0)}  {" ".join(frase)}'); frase, t0 = [], None
    elif not a.sem_transcrever:
        R += ['', '(sem transcrição: `fala` não encontrado em ~/.local/bin)']

    txt = '\n'.join(R); open(os.path.join(a.pasta, 'relatorio.txt'), 'w').write(txt + '\n'); print(txt)

main()
