#!/usr/bin/env python3
"""Plano de montagem de cobertura: monta, confere, mostra e gera o config do Premiere.

O plano (plano.json) e a fonte da verdade da montagem. Tudo nasce nele, e so
depois de conferido (folha + similares) vai para o Premiere.

  plano.py montar --takes takes.csv [--batidas batidas.json | --duracoes "2.0,1.6,..."]
                  [--fotos fotos.csv] --saida plano.json [--fps 30] [--sequencia Nome_v01]
      takes.csv (ordem = ordem no video): arquivo,in[,escala][,bloco][,nota]
        - arquivo com caminho completo (nomes se repetem entre pastas/dias)
        - in = segundo do bruto onde o plano comeca (achado na tira do inventario)
      Com --batidas: cada intervalo de "cortes" do batidas.json recebe o proximo take.
        Se o batidas.json tiver "rajada", ela e preenchida com as linhas de --fotos.
      Com --duracoes: duracoes fixas em segundos (montagem sem musica / VO depois).

  plano.py conferir plano.json
      - o trecho cabe no arquivo? (in + duracao <= duracao do bruto)
      - vao ou sobreposicao entre planos, plano < 2 quadros
      - planos por bloco, duracao media, o mesmo arquivo repetido
  plano.py folha plano.json --saida plano.jpg [--colunas 8]
      Um quadro do meio de cada plano, numerado, com tempo e bloco. E o que se
      mostra ao editor ANTES de ir pro Premiere.
  plano.py jsx plano.json --saida plano_config.jsx
      Gera o config lido por colocar_plano.jsx (ExtendScript nao tem JSON.parse).

Campos de um plano: arquivo, in, inicio, fim, escala, posicao [x,y] (0..1),
bloco, nota, tipo (video|foto). Campos gerais: sequencia, faixa_video (1 = V1),
escala_padrao, bin, sem_audio (true = tira o audio dos takes), travar_audio
([1,2] = A1/A2 trancadas durante a colocacao), marcadores [{t, nome, cor, dur}].
"""
import argparse, csv, json, os, shutil, subprocess, sys, tempfile


def tool(n):
    p = os.path.expanduser(f"~/.local/bin/{n}")
    return p if os.path.exists(p) else (shutil.which(n) or n)


FF, FP = tool("ffmpeg"), tool("ffprobe")
IMGX = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp"}
FONTE = "/System/Library/Fonts/Supplemental/Arial.ttf"


def duracao(p):
    if os.path.splitext(p)[1].lower() in IMGX:
        return float("inf")
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return None


def ler_csv(path):
    rows = []
    with open(path, newline="") as fh:
        for r in csv.reader(fh):
            if not r or r[0].strip().startswith("#") or r[0].strip().lower() == "arquivo":
                continue
            d = {"arquivo": os.path.expanduser(r[0].strip()), "in": float(r[1]) if len(r) > 1 and r[1].strip() else 0.0}
            if len(r) > 2 and r[2].strip():
                d["escala"] = float(r[2])
            if len(r) > 3 and r[3].strip():
                d["bloco"] = r[3].strip()
            if len(r) > 4 and r[4].strip():
                d["nota"] = r[4].strip()
            d["tipo"] = "foto" if os.path.splitext(d["arquivo"])[1].lower() in IMGX else "video"
            rows.append(d)
    return rows


def q(t, fps):
    return round(round(t * fps) / fps, 4)


def montar(a):
    takes = ler_csv(a.takes)
    fotos = ler_csv(a.fotos) if a.fotos else []
    planos = []
    musica_in = 0.0
    if a.batidas:
        b = json.load(open(a.batidas))
        cortes = b.get("cortes")
        if not cortes:
            sys.exit("o batidas.json nao tem 'cortes': rode batidas.py com --cortes")
        raj = b.get("rajada")
        desloc = cortes[0] if a.zerar else 0.0
        if desloc:
            cortes = [round(c - desloc, 4) for c in cortes]
            if raj:
                raj = dict(raj, inicio=raj["inicio"] - desloc, fim=raj["fim"] - desloc, cortes=[c - desloc for c in raj["cortes"]])
            musica_in = b.get("inicio_na_musica", 0) + desloc
            print(f"video comeca na 1a batida: coloque a musica com in-point {musica_in:.3f}s (no tempo 0 da sequencia)")
        if raj:
            cortes = [c for c in cortes if c <= raj["inicio"] + 1e-3 or c >= raj["fim"] - 1e-3]
        k = 0
        for i in range(len(cortes) - 1):
            ini, fim = cortes[i], cortes[i + 1]
            if raj and abs(ini - raj["inicio"]) < 1e-3:
                rc = raj["cortes"]
                usadas = 0
                for j in range(len(rc) - 1):
                    if j >= len(fotos):
                        print(f"faltam fotos para a rajada: tem {len(fotos)}, precisa {len(rc) - 1}")
                        break
                    f = dict(fotos[j])
                    f.update({"inicio": rc[j], "fim": rc[j + 1], "bloco": f.get("bloco", "rajada")})
                    planos.append(f)
                    usadas += 1
                fim_fotos = rc[usadas]
                if usadas == len(rc) - 1 and fim_fotos < fim - 1e-3:
                    planos[-1]["fim"] = fim  # sobra de quadros vai para a ultima foto
                elif fim_fotos < fim - 1e-3:
                    planos.append({"arquivo": "", "inicio": fim_fotos, "fim": fim, "nota": "rajada sem foto suficiente"})
                continue
            if k >= len(takes):
                print(f"acabaram os takes em {ini:.2f}s; faltam {len(cortes) - 1 - i} planos")
                break
            t = dict(takes[k])
            t.update({"inicio": q(ini, a.fps), "fim": q(fim, a.fps)})
            planos.append(t)
            k += 1
        if k < len(takes):
            print(f"sobraram {len(takes) - k} takes sem lugar")
    else:
        dur = [float(x) for x in a.duracoes.split(",")]
        t0 = 0.0
        for i, t in enumerate(takes):
            d = dur[i] if i < len(dur) else dur[-1]
            p = dict(t)
            p.update({"inicio": q(t0, a.fps), "fim": q(t0 + d, a.fps)})
            planos.append(p)
            t0 += d
    plano = {"musica_in": round(musica_in, 4) if a.batidas else None, "sequencia": a.sequencia, "faixa_video": a.faixa, "escala_padrao": a.escala, "bin": a.bin,
             "sem_audio": True, "travar_audio": [], "fps": a.fps, "planos": planos, "marcadores": []}
    blocos = []
    for p in planos:
        bl = p.get("bloco")
        if bl and (not blocos or blocos[-1]["nome"] != bl):
            blocos.append({"t": p["inicio"], "nome": bl})
    plano["marcadores"] = blocos
    json.dump(plano, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(f"{len(planos)} planos, {planos[-1]['fim'] if planos else 0:.2f}s -> {a.saida}")


def conferir(a):
    d = json.load(open(a.plano))
    fps = d.get("fps", 30)
    ps = d["planos"]
    prob = 0
    durs = {}
    for i, p in enumerate(ps):
        n = i + 1
        dur = p["fim"] - p["inicio"]
        if not p.get("arquivo"):
            print(f"#{n} VAZIO {p['inicio']:.2f}-{p['fim']:.2f} {p.get('nota','')}")
            prob += 1
            continue
        if not os.path.exists(p["arquivo"]):
            print(f"#{n} ARQUIVO NAO EXISTE: {p['arquivo']}")
            prob += 1
            continue
        if p["arquivo"] not in durs:
            durs[p["arquivo"]] = duracao(p["arquivo"])
        dd = durs[p["arquivo"]]
        if dd is not None and p.get("in", 0) + dur > dd + 1e-3:
            print(f"#{n} NAO CABE: {os.path.basename(p['arquivo'])} tem {dd:.2f}s, plano pede {p.get('in',0):.2f}+{dur:.2f}")
            prob += 1
        if dur < 2 / fps:
            print(f"#{n} LASCA: {dur*fps:.1f} quadros")
            prob += 1
        if i and abs(p["inicio"] - ps[i - 1]["fim"]) > 0.5 / fps:
            tipo = "VAO" if p["inicio"] > ps[i - 1]["fim"] else "SOBREPOE"
            print(f"#{n} {tipo} de {abs(p['inicio'] - ps[i-1]['fim']):.3f}s antes deste plano")
            prob += 1
    v = [p["fim"] - p["inicio"] for p in ps if p.get("arquivo")]
    if v:
        print(f"{len(ps)} planos | total {ps[-1]['fim']:.2f}s | media {sum(v)/len(v):.2f}s | menor {min(v):.2f} | maior {max(v):.2f}")
    blocos = {}
    for p in ps:
        blocos.setdefault(p.get("bloco", "-"), []).append(p["fim"] - p["inicio"])
    for b, l in blocos.items():
        print(f"  bloco {b}: {len(l)} planos, {sum(l):.1f}s")
    uso = {}
    for p in ps:
        if p.get("arquivo"):
            uso[p["arquivo"]] = uso.get(p["arquivo"], 0) + 1
    rep = {os.path.basename(k): v for k, v in uso.items() if v > 1}
    if rep:
        print("arquivos usados mais de uma vez:", rep)
    print("OK" if not prob else f"{prob} problema(s)")


def folha(a):
    d = json.load(open(a.plano))
    tmp = tempfile.mkdtemp(prefix="plano_")
    n = 0
    for i, p in enumerate(d["planos"]):
        out = f"{tmp}/q{n:03d}.png"
        rot = f"{i+1}  {p['inicio']:.2f}s ({p['fim']-p['inicio']:.2f})  {p.get('bloco','')}".replace(":", "\\:").replace("'", "")
        if p.get("arquivo") and os.path.exists(p["arquivo"]):
            cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"]
            if p.get("tipo") != "foto" and os.path.splitext(p["arquivo"])[1].lower() not in IMGX:
                cmd += ["-ss", f"{p.get('in', 0) + (p['fim'] - p['inicio']) / 2:.3f}"]
            cmd += ["-i", p["arquivo"], "-frames:v", "1", "-vf",
                    f"scale=180:320:force_original_aspect_ratio=increase,crop=180:320,"
                    f"drawtext=fontfile={FONTE}:text='{rot}':x=3:y=3:fontsize=11:fontcolor=white:box=1:boxcolor=black@0.7", out]
        else:
            cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x441111:s=180x320", "-frames:v", "1",
                   "-vf", f"drawtext=fontfile={FONTE}:text='{rot}':x=3:y=3:fontsize=11:fontcolor=white,drawtext=fontfile={FONTE}:text='VAZIO':x=60:y=150:fontsize=18:fontcolor=white", out]
        subprocess.run(cmd)
        if os.path.exists(out):
            n += 1
    rows = -(-n // a.colunas)
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "1", "-i", f"{tmp}/q%03d.png",
                    "-vf", f"tile={a.colunas}x{rows}:padding=3:color=0x161616", "-frames:v", "1", a.saida])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{n} planos -> {a.saida}")


def js(s):
    return json.dumps(s, ensure_ascii=True)


def gerar_jsx(a):
    d = json.load(open(a.plano))
    L = ["// gerado por plano.py; lido por colocar_plano.jsx"]
    L.append(f"var CFG = {{sequencia:{js(d.get('sequencia') or '')}, faixa:{int(d.get('faixa_video', 1))}, "
             f"escala:{d.get('escala_padrao') if d.get('escala_padrao') is not None else 'null'}, bin:{js(d.get('bin') or 'Cobertura')}, "
             f"semAudio:{'true' if d.get('sem_audio', True) else 'false'}, travar:{js(d.get('travar_audio') or [])}, "
             f"projeto:{js(d.get('projeto') or '')}, label:{d.get('label') if d.get('label') is not None else 'null'}}};")
    L.append("var PLANOS = [")
    for p in d["planos"]:
        if not p.get("arquivo"):
            continue
        pos = p.get("posicao")
        L.append("  {arq:%s, inp:%.4f, ini:%.4f, fim:%.4f, esc:%s, pos:%s, foto:%s}," % (
            js(p["arquivo"]), float(p.get("in", 0)), p["inicio"], p["fim"],
            p.get("escala") if p.get("escala") is not None else "null",
            js(pos) if pos else "null", "true" if p.get("tipo") == "foto" else "false"))
    L.append("];")
    L.append("var MARCAS = [")
    for m in d.get("marcadores", []):
        L.append("  {t:%.4f, nome:%s, cor:%d, dur:%.4f}," % (m["t"], js(m.get("nome", "")), int(m.get("cor", 0)), float(m.get("dur", 0))))
    L.append("];")
    open(a.saida, "w").write("\n".join(L) + "\n")
    print(f"config -> {a.saida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    m = sp.add_parser("montar")
    m.add_argument("--takes", required=True)
    m.add_argument("--batidas")
    m.add_argument("--duracoes")
    m.add_argument("--fotos")
    m.add_argument("--saida", required=True)
    m.add_argument("--fps", type=float, default=30)
    m.add_argument("--sequencia", default="")
    m.add_argument("--faixa", type=int, default=1)
    m.add_argument("--escala", type=float)
    m.add_argument("--bin", default="Cobertura")
    m.add_argument("--nao-zerar", dest="zerar", action="store_false", help="nao desloca o plano para comecar na 1a batida")
    c = sp.add_parser("conferir")
    c.add_argument("plano")
    f = sp.add_parser("folha")
    f.add_argument("plano")
    f.add_argument("--saida", required=True)
    f.add_argument("--colunas", type=int, default=8)
    j = sp.add_parser("jsx")
    j.add_argument("plano")
    j.add_argument("--saida", required=True)
    a = ap.parse_args()
    if a.cmd == "montar":
        if not a.batidas and not a.duracoes:
            sys.exit("use --batidas ou --duracoes")
        montar(a)
    elif a.cmd == "conferir":
        conferir(a)
    elif a.cmd == "folha":
        folha(a)
    else:
        gerar_jsx(a)


if __name__ == "__main__":
    main()
