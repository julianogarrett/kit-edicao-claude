#!/usr/bin/env python3
"""Batida, compasso, golpes fortes e drop de uma musica, para cortar no tempo.

Uso:
  batidas.py MUSICA.wav --saida batidas.json [--bpm 80] [--clique conferir.wav]
             [--inicio 0] [--fim 45] [--compasso 4]
  batidas.py MUSICA.wav --saida b.json --cortes "0-14.4:2, 14.4-30:1, 30-fim:4"
             [--rajada 22.0] [--fps 30] [--quadros-foto 5]

O que sai (texto na tela e JSON):
  bpm, periodo_s       andamento detectado (e as alternativas x2 e /2)
  batidas              tempo de cada batida (grade ajustada ao golpe real mais perto)
  tempos_1             o primeiro tempo de cada compasso (o "1")
  golpes               golpes fortes reais de bumbo (grave) e caixa (medio/agudo)
  secoes               energia por compasso: intro, respiro, subida, drop
  confianca            % das batidas da grade com golpe real a menos de 50 ms
  cortes               (com --cortes) onde trocar de plano, preso a batida
  rajada               (com --rajada) cortes de N quadros num compasso inteiro

Licoes que viraram regra (montagem real):
  * golpe != batida. O intervalo entre dois golpes do padrao (ex. 0,56 s) nao e o
    BPM. Por isso o script mede o andamento por autocorrelacao E confere a grade
    contra os golpes; com confianca < 60% ele avisa. Ouca o --clique antes de montar.
  * Corte no golpe real, nao na grade teorica: cada batida e puxada para o golpe
    mais proximo (ate 45 ms).
  * Antes do drop planos de 2 batidas, no drop 1 batida, no respiro um plano mais
    longo; a rajada de fotos ocupa um compasso inteiro (do 1 ao proximo 1).
Sem numpy: Python puro + ffmpeg.
"""
import argparse, array, json, math, os, shutil, struct, subprocess, sys, wave

SR = 11025
HOP = 128  # ~11,6 ms


def tool(n):
    p = os.path.expanduser(f"~/.local/bin/{n}")
    return p if os.path.exists(p) else (shutil.which(n) or n)


FF = tool("ffmpeg")


def decode(path, filtro=None, ini=0.0, fim=None):
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-ss", str(ini)]
    if fim:
        cmd += ["-t", str(fim - ini)]
    cmd += ["-i", path, "-vn", "-ac", "1", "-ar", str(SR)]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    a = array.array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    return a


def envelope(sig):
    """energia (dB) por quadro de HOP amostras."""
    n = len(sig) // HOP
    out = []
    for i in range(n):
        s = 0
        base = i * HOP
        for j in range(base, base + HOP):
            v = sig[j]
            s += v * v
        out.append(10 * math.log10(s / HOP + 1.0))
    return out


def onset(env):
    """fluxo positivo suavizado, normalizado 0..1."""
    d = [0.0] + [max(0.0, env[i] - env[i - 1]) for i in range(1, len(env))]
    sm = []
    for i in range(len(d)):
        a, b = max(0, i - 1), min(len(d), i + 2)
        sm.append(sum(d[a:b]) / (b - a))
    m = max(sm) or 1.0
    return [x / m for x in sm]


def picos(on, limiar, dist):
    media = sum(on) / len(on)
    dp = math.sqrt(sum((x - media) ** 2 for x in on) / len(on))
    lim = media + limiar * dp
    res, ult = [], -10 ** 9
    for i in range(1, len(on) - 1):
        if on[i] >= lim and on[i] >= on[i - 1] and on[i] >= on[i + 1]:
            if i - ult >= dist:
                res.append(i)
                ult = i
            elif on[i] > on[ult]:
                res[-1] = i
                ult = i
    return res


def autocorr_bpm(on, bpm_min=60, bpm_max=180):
    fps = SR / HOP
    res = []
    n = len(on)
    media = sum(on) / n
    x = [v - media for v in on]
    for lag in range(int(fps * 60 / bpm_max), int(fps * 60 / bpm_min) + 1):
        s = 0.0
        for i in range(n - lag):
            s += x[i] * x[i + lag]
        res.append((s / (n - lag), lag))
    res.sort(reverse=True)
    cands = []
    for s, lag in res:
        bpm = 60 * fps / lag
        if all(abs(bpm - c[0]) > 3 for c in cands):
            cands.append((bpm, s))
        if len(cands) >= 4:
            break
    return cands


def refinar_periodo(on, bpm, faixa=2.0):
    """busca fina (0,1 BPM) do periodo e da fase que mais somam onset."""
    fps = SR / HOP
    melhor = None
    b = bpm - faixa
    while b <= bpm + faixa:
        per = 60 * fps / b
        for f10 in range(0, int(per * 10)):
            fase = f10 / 10
            s, k, t = 0.0, 0, fase
            while t < len(on) - 1:
                i = int(round(t))
                s += max(on[max(0, i - 1): i + 2])
                k += 1
                t += per
            sc = s / max(k, 1)
            if melhor is None or sc > melhor[0]:
                melhor = (sc, b, fase)
        b += 0.1
    return melhor[1], melhor[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("musica")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--bpm", type=float, help="forca o andamento (ex. o da ficha do Artlist)")
    ap.add_argument("--inicio", type=float, default=0.0, help="segundo da musica que vira 0 (ex. o in-point na timeline)")
    ap.add_argument("--fim", type=float)
    ap.add_argument("--compasso", type=int, default=4)
    ap.add_argument("--clique", help="grava WAV com a musica + clique nas batidas (agudo no 1) para conferir no ouvido")
    ap.add_argument("--cortes", help='padrao "ini-fim:batidas, ..." ex "0-14.4:2, 14.4-30:1, 30-fim:4"')
    ap.add_argument("--rajada", type=float, help="segundo aproximado onde comeca a rajada de fotos (vai pro 1 mais perto)")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--quadros-foto", type=int, default=5)
    a = ap.parse_args()

    full = decode(a.musica, None, a.inicio, a.fim)
    grave = decode(a.musica, "lowpass=f=150,lowpass=f=150", a.inicio, a.fim)
    medio = decode(a.musica, "highpass=f=1500,lowpass=f=6000", a.inicio, a.fim)
    if not full:
        sys.exit("nao consegui ler o audio")
    dur = len(full) / SR
    fps_env = SR / HOP
    e_full, e_gr, e_md = envelope(full), envelope(grave), envelope(medio)
    o_full, o_gr, o_md = onset(e_full), onset(e_gr), onset(e_md)
    comb = [0.5 * o_gr[i] + 0.3 * o_md[i] + 0.2 * o_full[i] for i in range(min(len(o_gr), len(o_md), len(o_full)))]

    cands = autocorr_bpm(comb)
    # golpes fortes reais (bumbo no grave, caixa no medio)
    dist = int(0.12 * fps_env)
    g_gr = [i / fps_env for i in picos(o_gr, 1.8, dist)]
    g_md = [i / fps_env for i in picos(o_md, 2.0, dist)]
    golpes = sorted(set(round(t, 3) for t in g_gr + g_md))

    def grade(bpm, fase):
        per = 60 * fps_env / bpm
        bs, t = [], fase
        while t / fps_env < dur:
            tb = t / fps_env
            perto = min(golpes, key=lambda g: abs(g - tb)) if golpes else None
            bs.append(round(perto if perto is not None and abs(perto - tb) <= 0.045 else tb, 3))
            t += per
        ac = sum(1 for b in bs if golpes and min(abs(g - b) for g in golpes) <= 0.05)
        return bs, round(100 * ac / max(1, len(bs)))

    # candidatos: picos da autocorrelacao e seus dobros/metades; vence quem
    # mais cai em golpe real (com bonus para 70-130 BPM)
    if a.bpm:
        testar = [a.bpm]
    else:
        testar = []
        for b, _ in cands:
            for m in (1, 2, 0.5, 1.5, 2 / 3):
                x = b * m
                if 60 <= x <= 180 and all(abs(x - y) > 2 for y in testar):
                    testar.append(x)
    avaliados = []
    for b0 in testar:
        bpm_r, fase_r = refinar_periodo(comb, b0)
        bs, cf = grade(bpm_r, fase_r)
        nota = cf + (8 if 70 <= bpm_r <= 130 else 0)
        avaliados.append((nota, cf, bpm_r, fase_r, bs))
    avaliados.sort(key=lambda x: -x[0])
    _, conf, bpm, fase, batidas = avaliados[0]
    per = 60 * fps_env / bpm
    testados = [(round(x[2], 1), x[1]) for x in avaliados[:5]]

    # qual batida e o "1": a fase do compasso com mais grave
    def grave_em(tb):
        i = int(tb * fps_env)
        return max(o_gr[max(0, i - 2): i + 3] or [0])
    somas = [sum(grave_em(batidas[k]) for k in range(f, len(batidas), a.compasso)) for f in range(a.compasso)]
    f1 = max(range(a.compasso), key=lambda f: somas[f])
    tempos1 = batidas[f1::a.compasso]

    # energia por compasso -> secoes
    secoes = []
    for k in range(len(tempos1)):
        ini = tempos1[k]
        fim = tempos1[k + 1] if k + 1 < len(tempos1) else dur
        i0, i1 = int(ini * fps_env), max(int(ini * fps_env) + 1, int(fim * fps_env))
        en = sum(e_full[i0:i1]) / (i1 - i0)
        eg = sum(e_gr[i0:i1]) / (i1 - i0)
        secoes.append({"compasso": k + 1, "inicio": round(ini, 3), "fim": round(fim, 3), "energia_db": round(en, 1), "grave_db": round(eg, 1)})
    if secoes:
        ens = sorted(s["energia_db"] for s in secoes)
        mediana = ens[len(ens) // 2]
        viu_drop = False
        for k, s in enumerate(secoes):
            prev = secoes[max(0, k - 2):k]
            en_ant = max((x["energia_db"] for x in prev), default=s["energia_db"])
            gr_ant = max((x["grave_db"] for x in prev), default=s["grave_db"])
            if k and (s["energia_db"] - en_ant >= 5.0 or s["grave_db"] - gr_ant >= 9.0):
                s["tipo"] = "DROP"
                viu_drop = True
            elif k and s["energia_db"] - en_ant >= 2.5:
                s["tipo"] = "subida"
            elif s["energia_db"] < mediana - 4:
                s["tipo"] = "respiro" if viu_drop else "intro"
            else:
                s["tipo"] = ""
    drops = [s["inicio"] for s in secoes if s.get("tipo") == "DROP"]

    out = {"musica": os.path.basename(a.musica), "inicio_na_musica": a.inicio, "duracao_s": round(dur, 3),
           "bpm": round(bpm, 2), "periodo_s": round(60 / bpm, 4), "alternativas_bpm": [round(c[0], 1) for c in cands], "testados_bpm_confianca": testados,
           "confianca_pct": conf, "primeira_batida": batidas[0] if batidas else None, "fase_do_1": f1,
           "batidas": batidas, "tempos_1": tempos1, "golpes": golpes, "secoes": secoes, "drops": drops}

    # cortes por padrao
    if a.cortes:
        cortes = []
        for parte in a.cortes.split(","):
            faixa, nb = parte.strip().split(":")
            ini_s, fim_s = faixa.split("-")
            ini_v = float(ini_s)
            fim_v = dur if fim_s.strip() == "fim" else float(fim_s)
            nb = float(nb)
            bs = [b for b in batidas if ini_v - 0.03 <= b < fim_v - 0.03]
            passo = max(1, int(round(nb))) if nb >= 1 else 1
            if nb >= 1:
                cortes += bs[::passo]
            else:  # meia batida: insere o meio
                for i, b in enumerate(bs):
                    cortes.append(b)
                    nxt = bs[i + 1] if i + 1 < len(bs) else b + 60 / bpm
                    cortes.append(round((b + nxt) / 2, 3))
        cortes = sorted(set(round(c, 3) for c in cortes))
        q = 1 / a.fps
        out["cortes"] = [round(round(c / q) * q, 4) for c in cortes]
        dur_planos = [round(out["cortes"][i + 1] - out["cortes"][i], 3) for i in range(len(out["cortes"]) - 1)]
        out["planos_s"] = dur_planos

    if a.rajada is not None and tempos1:
        t1 = min(tempos1, key=lambda x: abs(x - a.rajada))
        idx = tempos1.index(t1)
        t2 = tempos1[idx + 1] if idx + 1 < len(tempos1) else t1 + a.compasso * 60 / bpm
        q = 1 / a.fps
        f_ini, f_fim = round(t1 / q), round(t2 / q)
        n = (f_fim - f_ini) // a.quadros_foto
        out["rajada"] = {"inicio": round(f_ini * q, 4), "fim": round(f_fim * q, 4), "quadros_por_foto": a.quadros_foto,
                         "n_fotos": n, "cortes": [round((f_ini + k * a.quadros_foto) * q, 4) for k in range(n + 1)],
                         "sobra_quadros": (f_fim - f_ini) - n * a.quadros_foto}

    json.dump(out, open(a.saida, "w"), ensure_ascii=False, indent=1)

    print(f"{out['musica']}: {dur:.1f} s | {bpm:.1f} BPM (batida {60/bpm:.3f} s, compasso {a.compasso*60/bpm:.2f} s)"
          f" | confianca {conf}% | testados (BPM, %): {testados}")
    if conf < 60:
        print("ATENCAO: a grade bate pouco com os golpes reais. Confira o BPM (ficha da musica, --bpm) e ouca o --clique.")
    print(f"primeira batida {out['primeira_batida']} s | primeiros '1': {', '.join(f'{x:.2f}' for x in tempos1[:6])} ...")
    print("compassos (energia):")
    for s in secoes:
        print(f"  {s['compasso']:>3}  {s['inicio']:7.2f}-{s['fim']:7.2f}  {s['energia_db']:5.1f} dB  grave {s['grave_db']:5.1f}  {s['tipo']}")
    if "cortes" in out:
        print(f"cortes ({len(out['cortes'])}): {' '.join(f'{c:.2f}' for c in out['cortes'])}")
    if "rajada" in out:
        r = out["rajada"]
        print(f"rajada: {r['inicio']:.2f}-{r['fim']:.2f} s, {r['n_fotos']} fotos de {r['quadros_por_foto']} quadros (sobra {r['sobra_quadros']} quadros)")

    if a.clique:
        sr = 44100
        tmp = a.clique + ".clk.wav"
        n = int((dur + 1) * sr)
        buf = array.array("h", [0]) * n
        set1 = set(tempos1)
        for b in batidas:
            f = 1760.0 if b in set1 else 880.0
            i0 = int(b * sr)
            for j in range(int(0.03 * sr)):
                if i0 + j < n:
                    buf[i0 + j] = int(9000 * math.sin(2 * math.pi * f * j / sr) * (1 - j / (0.03 * sr)))
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(buf.tobytes())
        cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-ss", str(a.inicio)]
        if a.fim:
            cmd += ["-t", str(a.fim - a.inicio)]
        cmd += ["-i", a.musica, "-i", tmp, "-filter_complex", "[0:a]volume=0.6[m];[m][1:a]amix=inputs=2:duration=first:normalize=0", a.clique]
        subprocess.run(cmd)
        os.remove(tmp)
        print(f"clique: {a.clique} (agudo = o 1 do compasso). Ouca antes de montar.")


if __name__ == "__main__":
    main()
