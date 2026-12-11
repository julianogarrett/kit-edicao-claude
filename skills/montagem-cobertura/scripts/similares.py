#!/usr/bin/env python3
"""Acha planos parecidos demais numa montagem, ANTES de mostrar.

"Tem muitos takes parecidos" foi a nota mais repetida em montagem de cobertura.
Este script olha o quadro do meio de cada plano e aponta:
  PARECIDO   dois planos a ate --janela posicoes um do outro com imagem muito
             parecida (mesma cor dominante e mesmo desenho de luz/sombra)
  MESMO_TAKE o mesmo arquivo usado duas vezes com trechos a menos de --gap s
  REPETIDO   o mesmo arquivo usado 3+ vezes no video inteiro (pode, mas confira)

Uso:
  similares.py plano.json [--janela 4] [--limiar 0.80] [--folha pares.jpg]
  similares.py dump.tsv --midia PASTA_DOS_BRUTOS [--faixa V2]

plano.json: {"planos": [{"arquivo": "/caminho/C6339.MP4", "in": 7.97, "inicio": 0, "fim": 2.5}, ...]}
dump.tsv:   saida do dump_prproj.py da premiere-base (faixa, inicio, fim, in, midia)
            Com nomes repetidos entre pastas (C6231 do dia 1 e do dia 2), use
            plano.json com caminho completo: o script avisa quando o nome e ambiguo.
Sem numpy: Python puro + ffmpeg.
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile


def tool(n):
    p = os.path.expanduser(f"~/.local/bin/{n}")
    return p if os.path.exists(p) else (shutil.which(n) or n)


FF = tool("ffmpeg")
IMGX = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp"}


def quadro(path, t, w=32, h=32):
    ext = os.path.splitext(path)[1].lower()
    cmd = [FF, "-hide_banner", "-loglevel", "error"]
    if ext not in IMGX:
        cmd += ["-ss", f"{max(0, t):.3f}"]
    cmd += ["-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    b = subprocess.run(cmd, capture_output=True).stdout
    return b if len(b) == w * h * 3 else None


def assinatura(b):
    n = len(b) // 3
    # histograma de cor 4x4x4
    hist = [0] * 64
    lum = []
    for i in range(n):
        r, g, bb = b[3 * i], b[3 * i + 1], b[3 * i + 2]
        hist[(r >> 6) * 16 + (g >> 6) * 4 + (bb >> 6)] += 1
        lum.append(0.299 * r + 0.587 * g + 0.114 * bb)
    hist = [x / n for x in hist]
    # desenho: luminancia 8x8 normalizada
    lado = int(math.sqrt(n))
    bloco = lado // 8
    des = []
    for by in range(8):
        for bx in range(8):
            s = 0
            for y in range(by * bloco, (by + 1) * bloco):
                for x in range(bx * bloco, (bx + 1) * bloco):
                    s += lum[y * lado + x]
            des.append(s / (bloco * bloco))
    m = sum(des) / len(des)
    dp = math.sqrt(sum((x - m) ** 2 for x in des) / len(des)) or 1
    des = [(x - m) / dp for x in des]
    return hist, des, m


def semelhanca(a, b):
    ha, da, ma = a
    hb, db, mb = b
    cor = 1 - 0.5 * sum(abs(x - y) for x, y in zip(ha, hb))          # 0..1
    desenho = sum(x * y for x, y in zip(da, db)) / len(da)           # -1..1
    desenho = (desenho + 1) / 2
    brilho = 1 - min(1, abs(ma - mb) / 80)
    return 0.45 * cor + 0.40 * desenho + 0.15 * brilho


def ler_planos(a):
    if a.entrada.endswith(".json"):
        d = json.load(open(a.entrada))
        return [p for p in d["planos"] if p.get("arquivo")]
    idx = {}
    if a.midia:
        for raiz, _, fs in os.walk(a.midia):
            for f in fs:
                idx.setdefault(f, []).append(os.path.join(raiz, f))
    planos = []
    for linha in open(a.entrada):
        c = linha.rstrip("\n").split("\t")
        if len(c) < 5 or not c[0].startswith("V"):
            continue
        if a.faixa and c[0] != a.faixa:
            continue
        nome = c[4]
        caminhos = idx.get(nome, [])
        if len(caminhos) > 1:
            print(f"AVISO: {nome} existe em {len(caminhos)} pastas; usei {caminhos[0]} (use plano.json com caminho completo)")
        planos.append({"arquivo": caminhos[0] if caminhos else nome, "in": float(c[3] or 0),
                       "inicio": float(c[1]), "fim": float(c[2]), "faixa": c[0]})
    return sorted(planos, key=lambda p: p["inicio"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("--midia")
    ap.add_argument("--faixa")
    ap.add_argument("--janela", type=int, default=4)
    ap.add_argument("--limiar", type=float, default=0.80)
    ap.add_argument("--gap", type=float, default=3.0)
    ap.add_argument("--folha")
    a = ap.parse_args()
    planos = ler_planos(a)
    sig = []
    for p in planos:
        dur = p["fim"] - p["inicio"]
        b = quadro(p["arquivo"], p.get("in", 0) + dur / 2) if os.path.exists(p["arquivo"]) else None
        sig.append(assinatura(b) if b else None)
        if not b:
            print(f"sem quadro: {p['arquivo']}")
    achados = []
    for i in range(len(planos)):
        for j in range(i + 1, min(len(planos), i + 1 + a.janela)):
            if sig[i] and sig[j]:
                s = semelhanca(sig[i], sig[j])
                if s >= a.limiar:
                    achados.append(("PARECIDO", i, j, round(s, 3)))
    usos = {}
    for i, p in enumerate(planos):
        usos.setdefault(p["arquivo"], []).append(i)
    for arq, ids in usos.items():
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                pi, pj = planos[ids[x]], planos[ids[y]]
                ai, bi = pi.get("in", 0), pi.get("in", 0) + pi["fim"] - pi["inicio"]
                aj, bj = pj.get("in", 0), pj.get("in", 0) + pj["fim"] - pj["inicio"]
                dist = max(0, max(ai, aj) - min(bi, bj))
                if dist < a.gap:
                    achados.append(("MESMO_TAKE", ids[x], ids[y], round(dist, 2)))
        if len(ids) >= 3:
            achados.append(("REPETIDO", ids[0], ids[-1], len(ids)))
    if not achados:
        print(f"{len(planos)} planos: nada parecido demais (janela {a.janela}, limiar {a.limiar}).")
    for tipo, i, j, v in achados:
        pi, pj = planos[i], planos[j]
        print(f"{tipo:10} #{i+1} {os.path.basename(pi['arquivo'])} @{pi['inicio']:.2f}s  x  #{j+1} {os.path.basename(pj['arquivo'])} @{pj['inicio']:.2f}s  ({v})")
    if a.folha and achados:
        tmp = tempfile.mkdtemp(prefix="sim_")
        linhas = []
        for k, (tipo, i, j, v) in enumerate([x for x in achados if x[0] != "REPETIDO"][:20]):
            ps = []
            for q, idx in enumerate((i, j)):
                p = planos[idx]
                out = f"{tmp}/p{k}_{q}.png"
                ext = os.path.splitext(p["arquivo"])[1].lower()
                cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"]
                if ext not in IMGX:
                    cmd += ["-ss", f"{p.get('in', 0) + (p['fim'] - p['inicio']) / 2:.2f}"]
                cmd += ["-i", p["arquivo"], "-frames:v", "1", "-vf",
                        f"scale=-2:240,drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='#{idx+1} {p['inicio']:.1f}s':x=4:y=4:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.6", out]
                subprocess.run(cmd)
                ps.append(out)
            lin = f"{tmp}/l{k}.png"
            subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", ps[0], "-i", ps[1], "-filter_complex",
                            "[0:v][1:v]hstack=inputs=2,pad=iw+20:ih+10:10:5:color=0x161616", lin])
            if os.path.exists(lin):
                linhas.append(lin)
        if linhas:
            ins = sum([["-i", l] for l in linhas], [])
            fc = "".join(f"[{i}:v]scale=600:-2[s{i}];" for i in range(len(linhas)))
            fc += "".join(f"[s{i}]" for i in range(len(linhas))) + (f"vstack=inputs={len(linhas)}" if len(linhas) > 1 else "null")
            subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error"] + ins + ["-filter_complex", fc, a.folha])
            print("folha dos pares:", a.folha)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
