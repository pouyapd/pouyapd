#!/usr/bin/env python3
"""
Render the TrustRAG showcase from the public result files of the TrustRAG repository.

    python tools/render_trustrag_showcase.py --trustrag <TrustRAG checkout> --font <inter.woff2> --work <folder>
                                             [--only gif|mp4|png] [--stills 0,2.5,...] [--nq <nq-validation-0.parquet>]

Writes assets/v2/showcase/trustrag-showcase.gif, .mp4 and .png.

The animation is a diagram, not a recording of an application: TrustRAG is a research evaluation
framework. It follows one real question of Natural Questions through the evaluation. Every
passage number, ranking and score is read from two files of the public repository and checked
here before anything is drawn:

    studies/reference_sensitivity_2026-11/results/raw/nq_full.json.gz       rankings, marked passages
    studies/reference_sensitivity_2026-11/results/nq_full/analysis.json     scores, share of penalised misses
    studies/reference_sensitivity_2026-11/results/audit/cluster_inference.json   significance

The question was chosen because it shows the effect clearly; the scores after it are for all
1,278 questions. The repository stores no dataset text, so the question and the two short quotes
are written below; --nq checks them against the dataset (needs pyarrow). They come from Natural Questions
and Wikipedia (CC BY-SA 3.0).

The three files share one timeline (tools/trustrag_showcase.html): the MP4 is 1920x1080 at 60
frames per second, the GIF 1280x720 at about 17 (still parts are single long frames), and the
PNG a still for visitors who prefer reduced motion. Needs Pillow, NumPy, ffmpeg and ``playwright``
with Chromium.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import math
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_docstress_showcase import BG, CORNER, GIF_STEP, make_palette, rounded, to_index, write_gif  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v2" / "showcase"
PAGE = Path(__file__).with_name("trustrag_showcase.html")
STUDY = Path("studies/reference_sensitivity_2026-11/results")
SIZE = (1280, 720)
LENGTH, POSTER = 25.0, 15.9

QUESTION_ID = "nq:-8462578313793667601"
QUESTION = "who plays the evil doctor in wonder woman"
DOCUMENT = "Doctor Poison"
QUOTES = (("made her cinematic debut in the 2017 film Wonder Woman", "portrayed by Spanish actress", "Elena Anaya"),
          ("Doctor Poison appears in the DC Extended Universe film Wonder Woman (2017)", "portrayed by", "Elena Anaya"))
MODELS = {"bm25": ("BM25", "lexical"), "minilm": ("MiniLM-L6", "bi-encoder"), "granite30m": ("Granite-30M", "bi-encoder"),
          "ce_msmarco_minilm": ("ms-marco MiniLM", "cross-encoder"), "jina_turbo": ("Jina turbo", "cross-encoder")}


def need(condition: bool, what: str) -> None:
    if not condition:
        raise SystemExit(f"the public results do not support the picture: {what}")


def facts(trustrag: Path) -> dict:
    """Everything the page shows, from the public files."""
    with gzip.open(trustrag / STUDY / "raw" / "nq_full.json.gz", "rt", encoding="utf-8") as f:
        raw = json.load(f)
    analysis = json.loads((trustrag / STUDY / "nq_full" / "analysis.json").read_text(encoding="utf-8"))
    tests = json.loads((trustrag / STUDY / "audit" / "cluster_inference.json").read_text(encoding="utf-8"))
    qasper = json.loads((trustrag / STUDY / "qasper_full" / "analysis.json").read_text(encoding="utf-8"))

    q = next(q for q in raw["questions"] if q["question_id"] == QUESTION_ID)
    marks = [[p + 1 for p in q["gold_by_annotator"][k]] for k in sorted(q["gold_by_annotator"], key=int)]
    first = marks[0]
    other = sorted({p for m in marks for p in m} - set(first))
    need(first == [p + 1 for p in q["study_gold"]], "the first annotator's passages")
    need(len({tuple(m) for m in marks}) == 2 and not set(first) & set(other), "two groups of annotators")
    need(all(sorted(q["orders"][m]) == list(range(q["D"])) for m in MODELS), "complete rankings")

    schemes = analysis["schemes"]
    models = []
    for key, (name, kind) in MODELS.items():
        order = [p + 1 for p in q["orders"][key]]
        need(order[0] not in first, f"{name} misses under the first annotator")
        models.append({"name": name, "kind": kind, "order": order, "hit_union": order[0] in other,
                       "first": round(100 * schemes["first"]["metrics"][key]["hit@1"], 1),
                       "union": round(100 * schemes["union"]["metrics"][key]["hit@1"], 1),
                       "gain": round(100 * (schemes["union"]["metrics"][key]["hit@1"] - schemes["first"]["metrics"][key]["hit@1"]), 1)})
    need(all(m["union"] > m["first"] for m in models), "every score rises")
    need([m["hit_union"] for m in models] == [False, True, True, True, True], "BM25 misses under both references, the others do not")

    gaps = {}
    for scheme in ("first", "union"):
        pair = next(p for p in tests["nq"]["schemes"][scheme]["pairs"] if (p["a"], p["b"]) == ("bm25", "minilm"))
        gaps[scheme] = (round(-100 * pair["delta"], 1), pair["sig_perm"], pair["sig_mcnemar"], pair["sig_perm_doc_cluster"])
    need(not any(gaps["first"][1:]) and all(gaps["union"][1:]), "the change in significance, in all three tests")

    significant = {s: {(p["a"], p["b"]) for p in tests["nq"]["schemes"][s]["pairs"] if p["sig_perm"]} for s in ("first", "union")}
    pairs = len(tests["nq"]["schemes"]["first"]["pairs"])
    need(significant["first"] ^ significant["union"] == {("bm25", "minilm")} and pairs == 10, "one of ten pairs changes")

    shares = [round(100 * v["share_of_misses_marked_by_another_annotator"]) for v in analysis["penalised_valid_evidence"].values()]
    n = schemes["first"]["n"]
    n_all = analysis["n_questions_loaded_answerable"] + qasper["n_questions_loaded_answerable"]
    gains = [m["gain"] for m in models]
    quotes = [{"who": f"Passages {g[0]}–{g[-1]} · marked by annotators {who}", "html": f"“… {a}, {b} <b>{c}</b>{end}”"}
              for g, who, (a, b, c), end in ((first, ", ".join(str(i + 1) for i, m in enumerate(marks) if m == first), QUOTES[0], "."),
                                             (other, ", ".join(str(i + 1) for i, m in enumerate(marks) if m != first), QUOTES[1], "."))]
    quotes[1]["html"] = quotes[1]["html"].replace("“… ", "“", 1)
    return {
        "question": QUESTION, "document": DOCUMENT, "passages": q["D"], "annotators": len(marks), "marks": marks,
        "first": first, "other": other, "quotes": quotes, "models": models,
        "references": ["First annotator", "Union", "Plurality", "Official rule"],
        "hits_first": 0, "hits_union": sum(m["hit_union"] for m in models),
        "penalised": f"{min(shares)}–{max(shares)}%", "n": f"{n:,}", "n_all": f"{n_all:,}",
        "gains": f"+{min(gains)} to +{max(gains)} points",
        "verdicts": [{"who": "MiniLM-L6 against BM25, first annotator", "html": f"+{gaps['first'][0]} points: not significant"},
                     {"who": "MiniLM-L6 against BM25, union", "html": f"+{gaps['union'][0]} points: significant"}],
    }


def check_text(parquet: Path) -> None:
    """The question and both quotes, compared with the dataset."""
    import pyarrow.parquet as pq
    file, plain = pq.ParquetFile(parquet), lambda s: "".join(s.split()).lower()
    for group in range(file.num_row_groups):
        ids = file.read_row_group(group, columns=["id"]).to_pydict()["id"]
        if QUESTION_ID[3:] not in map(str, ids):
            continue
        for row in file.read_row_group(group, columns=["id", "question", "document"]).to_pylist():
            if str(row["id"]) == QUESTION_ID[3:]:
                tokens = row["document"]["tokens"]
                words = ([w for w, h in zip(tokens["token"], tokens["is_html"]) if not h] if isinstance(tokens, dict)
                         else [t["token"] for t in tokens if not t["is_html"]])
                text = plain(" ".join(words))
                need(row["question"]["text"] == QUESTION and row["document"]["title"] == DOCUMENT, "question and document")
                need(all(plain(", ".join(q[:2]) + q[2]) in text for q in QUOTES), "the quotes")
                print("question and quotes match the dataset")
                return
    raise SystemExit("question not found in the dataset file")


def shoot(job: tuple[str, float, list[tuple[float, str]], bool]) -> None:
    """Take the pictures of some moments."""
    from playwright.sync_api import sync_playwright
    page_url, scale, moments, poster = job
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]}, device_scale_factor=scale)
        page.goto(page_url)
        page.evaluate("document.fonts.load('600 20px Inter').then(() => document.fonts.ready)")
        need(page.evaluate("document.fonts.check('600 20px Inter')"), "the font")
        for t, path in moments:
            page.evaluate("([t, p]) => render(t, p)", [t, poster])
            page.screenshot(path=path)
        browser.close()


def pictures(url: str, scale: float, times: list[float], folder: Path) -> list[Path]:
    files = [folder / f"{n:05d}.png" for n in range(len(times))]
    moments = [(t, str(f)) for t, f in zip(times, files)]
    size = math.ceil(len(moments) / 24)
    with Pool(6) as pool:
        pool.map(shoot, [(url, scale, moments[i:i + size], False) for i in range(0, len(moments), size)], chunksize=1)
    return files


def make_mp4(url: str, work: Path) -> Path:
    target = OUT / "trustrag-showcase.mp4"
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        pictures(url, 1.5, [n / 60 for n in range(round(LENGTH * 60))], Path(tmp))
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-r", "60", "-i", str(Path(tmp) / "%05d.png"), "-an",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
             "-crf", "18", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-movflags", "+faststart", "-map_metadata", "-1", str(target)], check=True)
    return target


def make_gif(url: str, work: Path) -> Path:
    target = OUT / "trustrag-showcase.gif"
    times = [n * GIF_STEP / 100 for n in range(round(LENGTH * 100 / GIF_STEP))]
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        shots = np.stack([np.asarray(Image.open(f).convert("RGB")) for f in pictures(url, 1.0, times, Path(tmp))])
    keep = [0] + [n for n in range(1, len(shots)) if not np.array_equal(shots[n], shots[n - 1])]
    palette = make_palette(shots[keep], 127)
    outside = rounded(SIZE, (0, 0, *SIZE), CORNER) < 0.5
    frames, delays = [], []
    for n, following in zip(keep, keep[1:] + [len(shots)]):
        index, delay = to_index(shots[n], palette), (following - n) * GIF_STEP
        index[outside] = len(palette)       # the transparent entry
        if frames and np.array_equal(index, frames[-1]):
            delays[-1] += delay
        else:
            frames.append(index)
            delays.append(delay)
    write_gif(frames, delays, palette, target)
    return target


def make_png(url: str, work: Path) -> Path:
    """One still that tells the story alone: the rankings, scored with every annotator's evidence."""
    target, shot = OUT / "trustrag-showcase.png", work / "poster.png"
    shoot((url, 1.5, [(POSTER, str(shot))], True))
    picture = np.asarray(Image.open(io.BytesIO(shot.read_bytes())).convert("RGB"))
    palette = make_palette(picture[None], 240, exact=64)
    size = (picture.shape[1], picture.shape[0])
    cover = rounded(size, (0, 0, *size), CORNER * 1.5)
    index = np.where(cover < 1, 240 + np.rint((1 - cover) * 15).astype(np.uint8), to_index(picture, palette)).astype(np.uint8)
    image = Image.fromarray(index, "P")
    image.putpalette(palette.tobytes() + bytes(int(BG[i:i + 2], 16) for i in (1, 3, 5)) * 16)
    image.save(target, optimize=True, transparency=bytes([255] * 240 + [255 - 17 * k for k in range(16)]))
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--trustrag", type=Path, required=True, help="checkout of github.com/pouyapd/TrustRAG")
    parser.add_argument("--font", type=Path, required=True, help="Inter variable font, Latin subset (woff2)")
    parser.add_argument("--work", type=Path, required=True, help="folder for temporary files")
    parser.add_argument("--nq", type=Path, help="nq-validation-0.parquet: also check the question and the quotes")
    parser.add_argument("--only", choices=("gif", "mp4", "png"))
    parser.add_argument("--stills", help="comma-separated times: write only these frames to <work>/stills")
    args = parser.parse_args()

    data = facts(args.trustrag)
    if args.nq:
        check_text(args.nq)
    args.work.mkdir(parents=True, exist_ok=True)
    page = args.work.resolve() / "page.html"
    page.write_text(PAGE.read_text(encoding="utf-8").replace("DATA_JSON", json.dumps(data, ensure_ascii=False))
                    .replace("FONT_URL", args.font.resolve().as_uri()), encoding="utf-8")
    if args.stills:
        folder = args.work / "stills"
        folder.mkdir(exist_ok=True)
        shoot((page.as_uri(), 1.0, [(float(t), str(folder / f"{float(t):05.2f}.png")) for t in args.stills.split(",")], False))
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for kind, make in (("png", make_png), ("gif", make_gif), ("mp4", make_mp4)):
        if args.only in (None, kind):
            path = make(page.as_uri(), args.work)
            print(f"{path.relative_to(ROOT).as_posix()}: {path.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
