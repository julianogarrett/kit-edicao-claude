#!/usr/bin/env python3
"""Inventario de uma pasta de takes de cobertura (video e foto).

Comandos:
  inventario.py varrer PASTA [PASTA2 ...] --saida DIR [--quadros 4] [--sem-folha]
      Le todos os videos e fotos (recursivo) e grava em DIR:
        inventario.csv   uma linha por arquivo: duracao, resolucao, orientacao,
                         fps, codec, cor (HLG?), data de gravacao, audio (dB),
                         brilho, % estourado, nitidez e AVISOS
        folha_NN.jpg     folhas de contato: 1 linha por arquivo, N quadros
                         (inicio, meio, fim), com nome e duracao
  inventario.py tira ARQUIVO --de 10 --ate 30 [--passo 0.5] --saida tira.jpg
      Um quadro a cada PASSO segundos do trecho, com o tempo escrito.
      Serve para achar o ponto exato de entrada (in) do plano.

Avisos que ele levanta (o que ja deu problema em montagem real):
  VP9/AV1        o Premiere nao le (entra so o audio): converter para H.264
  HLG/PQ         video HDR (iPhone): nao criar a sequencia a partir dele
  ROT90          4K gravado em pe com marcacao de rotacao: confira a escala
  720p/baixa     resolucao baixa para o quadro final
  MUDO           faixa de audio sem sinal (mic plugado sem som)
  SEM_AUDIO      arquivo sem audio
  ESTOURADO      mais de 12% do quadro acima de 250 (cor precisa de ajuste)
  ESCURO         brilho medio abaixo de 60
  DESFOCADO      nitidez baixa nos quadros amostrados (confira no olho)
  WEBP_COMO_JPG  arquivo .jpg que na verdade e WebP (trava importacao)
  FOTO_GRANDE    foto acima de 5000 px (entra gigante; escala ~32%)
  0_BYTES        arquivo vazio (download que falhou)
Precisa de ffmpeg/ffprobe (procura em ~/.local/bin e no PATH). Sem numpy.
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, tempfile

VID = {".mp4", ".mov", ".m4v", ".mxf", ".mts", ".avi", ".mkv", ".webm"}
IMG = {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp", ".dng", ".arw", ".cr2", ".cr3", ".nef"}


def tool(n):
    p = os.path.expanduser(f"~/.local/bin/{n}")
    return p if os.path.exists(p) else (shutil.which(n) or n)


FF, FP = tool("ffmpeg"), tool("ffprobe")
FONTE = "/System/Library/Fonts/Supplemental/Arial.ttf"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = run([FP, "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    try:
        return json.loads(r.stdout)
    except Exception:
        return {}


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def gray_stats(path, ss, w=160):
    """brilho medio e % de pixels >= 250 num quadro reduzido (Python puro)."""
    r = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-ss", f"{ss:.2f}", "-i", path,
                        "-frames:v", "1", "-vf", f"scale={w}:-2", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True)
    b = r.stdout
    if not b:
        return None, None
    return sum(b) / len(b), 100.0 * sum(1 for x in b if x >= 250) / len(b)


def nitidez(path, tempos):
    """media do blurdetect do ffmpeg (maior = mais borrado) nos tempos dados."""
    vals = []
    for t in tempos:
        r = run([FF, "-hide_banner", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                 "-vf", "scale=540:-2,blurdetect", "-f", "null", "-"])
        m = re.findall(r"blur mean:\s*([0-9.]+)", r.stderr)
        if m:
            vals.append(float(m[-1]))
    return round(sum(vals) / len(vals), 2) if vals else None


def audio_db(path, dur):
    ss = max(0.0, min(dur / 2 - 5, dur - 10)) if dur > 12 else 0
    r = run([FF, "-hide_banner", "-ss", f"{ss:.1f}", "-t", "10", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", r.stderr)
    return float(m.group(1)) if m else None


def info(path):
    ext = os.path.splitext(path)[1].lower()
    row = {"arquivo": os.path.basename(path), "pasta": os.path.dirname(path), "tipo": "foto" if ext in IMG else "video"}
    av = []
    if os.path.getsize(path) == 0:
        row["avisos"] = "0_BYTES"
        return row, None
    d = probe(path)
    vs = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    au = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not vs:
        row["avisos"] = "SEM_VIDEO"
        return row, None
    w, h = vs.get("width", 0), vs.get("height", 0)
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if "rotate" in (vs.get("tags") or {}):
        rot = int(vs["tags"]["rotate"])
    ew, eh = (h, w) if abs(rot) % 180 == 90 else (w, h)
    row.update({"largura": ew, "altura": eh, "orientacao": "vertical" if eh > ew else ("horizontal" if ew > eh else "quadrado"),
                "codec": vs.get("codec_name"), "rotacao": rot})
    if ext in IMG or row["codec"] in ("mjpeg", "png", "webp", "hevc") and ext in IMG:
        if row["codec"] == "webp" and ext in (".jpg", ".jpeg"):
            av.append("WEBP_COMO_JPG")
        if max(ew, eh) > 5000:
            av.append("FOTO_GRANDE")
        br, est = gray_stats(path, 0)
        row.update({"duracao": "", "brilho": round(br or 0), "estourado_pct": round(est or 0, 1)})
        if est and est > 12:
            av.append("ESTOURADO")
        if br is not None and br < 60:
            av.append("ESCURO")
        row["avisos"] = " ".join(av)
        return row, 0.0
    dur = float(d.get("format", {}).get("duration") or vs.get("duration") or 0)
    fr = vs.get("r_frame_rate", "0/1")
    try:
        a, b = fr.split("/")
        fps = round(float(a) / float(b), 3)
    except Exception:
        fps = 0
    trc = vs.get("color_transfer") or ""
    criado = (vs.get("tags") or {}).get("creation_time") or (d.get("format", {}).get("tags") or {}).get("creation_time") or ""
    row.update({"duracao": round(dur, 2), "fps": fps, "cor": trc, "gravado_em": criado})
    if row["codec"] in ("vp9", "av1", "vp8"):
        av.append(row["codec"].upper())
    if trc in ("arib-std-b67", "smpte2084"):
        av.append("HLG" if trc == "arib-std-b67" else "PQ")
    if abs(rot) % 180 == 90:
        av.append("ROT90")
    if min(ew, eh) <= 720:
        av.append("720p" if min(ew, eh) == 720 else "baixa")
    if au is None:
        av.append("SEM_AUDIO")
    else:
        dbv = audio_db(path, dur)
        row["audio_db"] = dbv
        if dbv is not None and dbv < -60:
            av.append("MUDO")
    tempos = [dur * f for f in (0.2, 0.5, 0.8)] if dur > 1 else [0]
    st = [gray_stats(path, t) for t in tempos]
    st = [s for s in st if s[0] is not None]
    if st:
        br = sum(s[0] for s in st) / len(st)
        est = sum(s[1] for s in st) / len(st)
        row.update({"brilho": round(br), "estourado_pct": round(est, 1)})
        if est > 12:
            av.append("ESTOURADO")
        if br < 60:
            av.append("ESCURO")
    nz = nitidez(path, tempos)
    row["blur"] = nz
    if nz is not None and nz > 9:
        av.append("DESFOCADO")
    row["avisos"] = " ".join(av)
    return row, dur


def faixa(path, dur, n, tmp, idx, vertical=False):
    """uma linha da folha: rotulo + n quadros (vertical: o dobro de quadros, mais altos)."""
    altura = 230 if vertical else 150
    if vertical and dur:
        n = n * 2
    tempos = [0.0] if not dur else [min(dur - 0.05, max(0.05, dur * (i + 0.5) / n)) for i in range(n)]
    partes = []
    for k, t in enumerate(tempos):
        out = f"{tmp}/f{idx:04d}_{k}.png"
        r = run([FF, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                 "-vf", f"scale=-2:{altura},pad=ceil(iw/2)*2:{altura}:(ow-iw)/2:0,"
                        f"drawtext=fontfile={FONTE}:text='{t:.1f}s':x=4:y=h-18:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.6",
                 out])
        if os.path.exists(out):
            partes.append(out)
    if not partes:
        return None
    rot = esc(f"{os.path.basename(path)}  ({dur:.1f}s)" if dur else os.path.basename(path))
    linha = f"{tmp}/linha{idx:04d}.png"
    ins = sum([["-i", p] for p in partes], [])
    filtro = "".join(f"[{i}:v]scale=-2:{altura}[q{i}];" for i in range(len(partes)))
    filtro += "".join(f"[q{i}]" for i in range(len(partes))) + f"hstack=inputs={len(partes)}[h];" if len(partes) > 1 else "[q0]null[h];"
    filtro += f"[h]pad=max(iw\\,700):{altura + 22}:0:22:color=0x161616,drawtext=fontfile={FONTE}:text='{rot}':x=6:y=3:fontsize=16:fontcolor=white[o]"
    run([FF, "-y", "-hide_banner", "-loglevel", "error"] + ins + ["-filter_complex", filtro, "-map", "[o]", linha])
    return linha if os.path.exists(linha) else None


def varrer(a):
    arqs = []
    for p in a.pastas:
        for raiz, _, fs in os.walk(p):
            for f in sorted(fs):
                if f.startswith("."):
                    continue
                e = os.path.splitext(f)[1].lower()
                if e in VID or e in IMG:
                    arqs.append(os.path.join(raiz, f))
    os.makedirs(a.saida, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="inv_")
    linhas, rows = [], []
    for i, f in enumerate(arqs):
        row, dur = info(f)
        rows.append(row)
        print(f"[{i+1}/{len(arqs)}] {row['arquivo']}  {row.get('duracao','')}s  {row.get('avisos','')}", flush=True)
        if not a.sem_folha and dur is not None:
            l = faixa(f, dur, a.quadros if row["tipo"] == "video" else 1, tmp, i, row.get("orientacao") == "vertical")
            if l:
                linhas.append(l)
    campos = ["arquivo", "tipo", "duracao", "largura", "altura", "orientacao", "rotacao", "fps", "codec", "cor",
              "gravado_em", "audio_db", "brilho", "estourado_pct", "blur", "avisos", "pasta"]
    with open(os.path.join(a.saida, "inventario.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r.get("gravado_em") or "", r["arquivo"])):
            w.writerow(r)
    por = 10
    for k in range(0, len(linhas), por):
        grupo = linhas[k:k + por]
        ins = sum([["-i", p] for p in grupo], [])
        larg = 1100
        filtro = "".join(f"[{i}:v]scale='min(iw,{larg})':-2,pad={larg}:ih:0:0:color=0x161616[l{i}];" for i in range(len(grupo)))
        filtro += "".join(f"[l{i}]" for i in range(len(grupo))) + (f"vstack=inputs={len(grupo)}[o]" if len(grupo) > 1 else "null[o]")
        out = os.path.join(a.saida, f"folha_{k // por + 1:02d}.jpg")
        run([FF, "-y", "-hide_banner", "-loglevel", "error"] + ins + ["-filter_complex", filtro, "-map", "[o]", "-q:v", "3", out])
    shutil.rmtree(tmp, ignore_errors=True)
    total = sum(float(r.get("duracao") or 0) for r in rows)
    print(f"\n{len(rows)} arquivos, {total/60:.1f} min de video. CSV e folhas em {a.saida}")
    avisos = {}
    for r in rows:
        for x in (r.get("avisos") or "").split():
            avisos[x] = avisos.get(x, 0) + 1
    if avisos:
        print("avisos:", ", ".join(f"{k} x{v}" for k, v in sorted(avisos.items())))


def tira(a):
    tmp = tempfile.mkdtemp(prefix="tira_")
    t, i, ps = a.de, 0, []
    while t <= a.ate + 1e-6:
        out = f"{tmp}/t{i:04d}.png"
        run([FF, "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", a.arquivo, "-frames:v", "1",
             "-vf", f"scale=-2:{a.altura},drawtext=fontfile={FONTE}:text='{t:.2f}s':x=4:y=4:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.65",
             out])
        if os.path.exists(out):
            ps.append(out)
        t += a.passo
        i += 1
    cols = a.colunas
    rows = -(-len(ps) // cols)
    run([FF, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "1", "-i", f"{tmp}/t%04d.png",
         "-vf", f"tile={cols}x{rows}:padding=2:color=0x161616", "-frames:v", "1", a.saida])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{len(ps)} quadros -> {a.saida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    v = sp.add_parser("varrer")
    v.add_argument("pastas", nargs="+")
    v.add_argument("--saida", required=True)
    v.add_argument("--quadros", type=int, default=4)
    v.add_argument("--sem-folha", action="store_true")
    t = sp.add_parser("tira")
    t.add_argument("arquivo")
    t.add_argument("--de", type=float, default=0)
    t.add_argument("--ate", type=float, required=True)
    t.add_argument("--passo", type=float, default=0.5)
    t.add_argument("--colunas", type=int, default=8)
    t.add_argument("--altura", type=int, default=240)
    t.add_argument("--saida", required=True)
    a = ap.parse_args()
    varrer(a) if a.cmd == "varrer" else tira(a)


if __name__ == "__main__":
    main()
