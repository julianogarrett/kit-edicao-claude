#!/usr/bin/env python3
"""Mede o ritmo de corte de um video pronto (referencia ou export).

Uso:
  python3 medir_ritmo.py VIDEO.mp4 [--limiar 0.28] [--folha saida.jpg] [--json saida.json]

Saida: lista de cortes (s), duracao media/mediana dos planos, menor/maior,
planos por blocos de 10 s, loudness integrado (LUFS) e, se pedir, uma folha
de contato com um quadro do meio de cada plano.
Precisa de ffmpeg/ffprobe (procura em ~/.local/bin e no PATH).
"""
import json, os, re, shutil, statistics, subprocess, sys, argparse

def tool(n):
    p = os.path.expanduser(f"~/.local/bin/{n}")
    return p if os.path.exists(p) else (shutil.which(n) or n)

FF, FP = tool("ffmpeg"), tool("ffprobe")

def duracao(v):
    out = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                         capture_output=True, text=True).stdout.strip()
    return float(out)

def cortes(v, limiar):
    # deteccao de mudanca de cena em video reduzido (rapido)
    cmd = [FF, "-hide_banner", "-i", v, "-an", "-vf",
           f"scale=270:-2,select='gt(scene,{limiar})',showinfo", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    ts = [float(m.group(1)) for m in re.finditer(r"pts_time:([0-9.]+)", err)]
    limpos = []
    for t in ts:  # junta deteccoes a menos de 0,25 s (flash, transicao)
        if not limpos or t - limpos[-1] > 0.25:
            limpos.append(round(t, 3))
    return limpos

def loudness(v):
    err = subprocess.run([FF, "-hide_banner", "-i", v, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[0-9.]+) LUFS", err)
    tp = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", err)
    return (float(i[-1]) if i else None, float(tp[-1]) if tp else None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--limiar", type=float, default=0.28)
    ap.add_argument("--folha")
    ap.add_argument("--json")
    a = ap.parse_args()
    d = duracao(a.video)
    c = cortes(a.video, a.limiar)
    bordas = [0.0] + c + [d]
    planos = [round(bordas[i+1] - bordas[i], 3) for i in range(len(bordas)-1)]
    planos = [p for p in planos if p > 0.08]
    lufs, tp = loudness(a.video)
    blocos = {}
    for t in c:
        b = int(t // 10) * 10
        blocos[f"{b}-{b+10}s"] = blocos.get(f"{b}-{b+10}s", 0) + 1
    r = {
        "video": os.path.basename(a.video), "duracao_s": round(d, 2), "n_planos": len(planos),
        "media_s": round(statistics.mean(planos), 2), "mediana_s": round(statistics.median(planos), 2),
        "menor_s": min(planos), "maior_s": max(planos),
        "planos_abaixo_1s": sum(p < 1 for p in planos), "planos_acima_3s": sum(p > 3 for p in planos),
        "cortes_por_bloco_10s": blocos, "lufs_integrado": lufs, "true_peak_dbfs": tp,
        "cortes_s": c, "planos_s": planos,
    }
    print(json.dumps({k: v for k, v in r.items() if k not in ("cortes_s", "planos_s")}, ensure_ascii=False, indent=1))
    print("planos:", " ".join(f"{p:.1f}" for p in planos))
    if a.json:
        json.dump(r, open(a.json, "w"), ensure_ascii=False, indent=1)
    if a.folha:
        folha(a.video, bordas, a.folha)

def folha(video, bordas, saida, cols=8, maximo=80):
    """Um quadro do meio de cada plano, com o tempo de entrada do plano."""
    import tempfile, glob
    tmp = tempfile.mkdtemp(prefix="ritmo_")
    n = min(len(bordas) - 1, maximo)
    for i in range(n):
        m = (bordas[i] + bordas[i+1]) / 2
        rot = f"{i+1:02d}  {bordas[i]:.1f}s  ({bordas[i+1]-bordas[i]:.1f})"
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{m:.3f}", "-i", video,
                        "-frames:v", "1", "-vf", "scale=180:-2", f"{tmp}/q{i:03d}.png"])
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", f"{tmp}/q{i:03d}.png", "-vf",
                        f"drawtext=fontfile=/System/Library/Fonts/Supplemental/Arial.ttf:text='{rot}':x=4:y=4:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.65",
                        f"{tmp}/r{i:03d}.png"])
        if not os.path.exists(f"{tmp}/r{i:03d}.png"):
            shutil.copy(f"{tmp}/q{i:03d}.png", f"{tmp}/r{i:03d}.png")
    rows = -(-n // cols)
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "1", "-i", f"{tmp}/r%03d.png",
                    "-vf", f"tile={cols}x{rows}", "-frames:v", "1", saida])
    print("folha:", saida)

if __name__ == "__main__":
    main()
