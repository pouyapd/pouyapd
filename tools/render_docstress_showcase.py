"""
Render the DocStress showcase from the captures of tools/record_docstress_showcase.py.

    python tools/render_docstress_showcase.py --work <folder> [--only gif|mp4|png] [--stills 0,2.5,...]

Writes assets/v2/showcase/docstress-showcase.gif, .mp4 and .png.

The pictures of the application are the recorded screenshots, only cropped, scaled and dimmed.
What is added around them: the window frame, the headline, the step names, the pointer and the
closing card. Every number in the headlines is read from the running application, or checked
against it, by the recorder. The test run is shown faster than it was, and the headline says so;
the short waits for replay and shrink are cut.

The three files share one timeline: the MP4 is 1920x1080 at 60 frames per second, the GIF is
1280x720 at about 17 (still parts are single long frames), and the PNG is the diagnosis scene,
for visitors who prefer reduced motion. GIF and PNG have rounded, transparent corners like the
other images of the profile. Needs Pillow, NumPy, ffmpeg and ``playwright`` with
Chromium (which sets the text with the application's own font).
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v2" / "showcase"

# layout in canvas units; every edge stays on a whole pixel at 960, 1280 and 1920 pixels
CANVAS = (1280, 720)
TOP, BAR, APP = 76, 32, (40, 108, 1200, 552)
STEPS_Y = 660
CORNER = 20

# colours of the application's dark theme (frontend/src/docstress/docstress.css)
BG, SURFACE, SURFACE_3, BORDER, BORDER_STRONG = "#0a0b0e", "#15171c", "#262a32", "#252930", "#353a45"
TEXT, TEXT_2, TEXT_3 = "#e9ebf0", "#a6adba", "#868d9b"
ACCENT, ACCENT_FILL, GOOD, BAD = "#8b92ff", "#5b63e6", "#46c08b", "#ff8b86"
LINE = "#ffc24b"    # the line through the page in the DocStress logo; it sweeps in every new screen

GIF_SCALE, GIF_STEP = 1.0, 6    # 1280 pixels wide; hundredths of a second between moving frames
SWEEP = 0.36        # seconds of the sweep over the whole picture that brings in the closing card
STEPS = ("Suite", "Edits", "Run", "Failures", "Diagnosis", "Replay")


# ── timeline ────────────────────────────────────────────────────────────────

@dataclass
class Scene:
    """One stretch of the recording: where the camera is and which capture it looks at."""
    start: float
    camera: list[tuple[float, tuple[float, float, float]]]      # time, (x, y, width) on the page
    captures: list[tuple[float, str]]                           # from this time on, this capture
    focus: list[tuple[float, list[tuple[float, float, float, float]]]] = field(default_factory=list)
    pointer: list[tuple[float, float, float]] = field(default_factory=list)   # time, page x, page y
    clicks: list[float] = field(default_factory=list)
    wipe: float = 0.3                                           # seconds of the sweep that reveals the scene


@dataclass
class Headline:
    start: float
    html: str
    step: int


def timeline(facts: dict) -> tuple[list[Scene], list[Headline], float, float]:
    """Scenes, headlines, the start of the closing card and the length, all in seconds."""
    box = facts["boxes"]

    def on(name: str, right: float = 0.5, down: float = 0.72) -> tuple[float, float]:
        """Where the tip of the pointer rests on an element: low, so that it hides no text."""
        x, y, w, h = box[name]
        return x + w * right, y + h * down

    # the first edit family is on when the scene opens; the pointer switches the others on
    chips = [on(f"chip.{name}") for name in ("Unit restatement", "Boundary shift", "Prose ↔ table", "Stale edition",
                                             "Question paraphrase")]
    toggled = [1.9 + 0.15 * i for i in range(len(chips))]
    run_button = on("run.button", right=0.86)

    # the pictures taken during the run, from the last one before the first finished variant
    states = facts["run_states"]
    states = states[max(0, next(i for i, s in enumerate(states) if not s["meta"].startswith("0 of")) - 1):]
    run_from, run_to = 3.66, 4.68
    progress = [(run_from + (run_to - run_from) * i / len(states), s["name"]) for i, s in enumerate(states)]

    suite = Scene(
        start=0.0,
        camera=[(0.42, (0, 0, 1280)), (0.9, (468, 148, 800))],
        captures=[(0.0, "suite")],
        focus=[(0.6, [box["suite.card"]])],
    )
    run = Scene(
        start=1.5,
        camera=[(3.24, (136, 672, 904)), (3.66, (232, 1094, 808))],
        captures=[(0.0, "edits-1"), *((t, f"edits-{i}") for i, t in enumerate(toggled, 2)),
                  (3.0, "edits-run"), (3.18, "run-start"), *progress, (run_to, "run-done")],
        pointer=[(1.56, chips[0][0] - 90, chips[0][1] + 80), (1.86, *chips[0]),
                 *((t + 0.02, *c) for t, c in zip(toggled, chips)),
                 (2.64, *chips[-1]), (3.0, *run_button), (3.4, *run_button)],
        clicks=[*toggled, 3.12],
    )
    matrix = Scene(
        start=5.25,
        camera=[(5.64, (0, 0, 1160)), (6.12, (228, 493, 816))],
        captures=[(0.0, "matrix"), (6.6, "matrix-hover")],
        pointer=[(6.06, 1000, 640), (6.6, *on("matrix.cell")), (9.0, *on("matrix.cell"))],
        clicks=[7.2],
    )
    failure = Scene(
        start=7.32,
        camera=[(8.4, (232, 612, 880)), (8.82, (232, 262, 880))],
        captures=[(0.0, "failure")],
        focus=[(0.0, [box["failure.Source passage"]]), (8.46, [box["failure.Expected and actual"]]),
               (9.9, [box["failure.Where it failed"]])],
    )
    case = Scene(
        start=11.34,
        camera=[(11.34, (232, 262, 880)), (11.7, (232, 78, 880))],
        captures=[(0.0, "failure"), (11.7, "case"), (12.0, "case-replay"), (12.18, "case-replayed"),
                  (12.66, "case-shrunk")],
        focus=[(0.0, [box["failure.Where it failed"]]), (11.34, [])],
        pointer=[(11.6, 560, 330), (12.0, *on("failure.replay")), (12.2, *on("failure.replay")),
                 (12.44, *on("failure.shrink")), (14.4, *on("failure.shrink"))],
        clicks=[12.06, 12.52],
        wipe=0.0,
    )
    passed, originals = facts["matrix"]["original"]
    failed, edited = facts["matrix"]["edited_failed"]
    headlines = [
        Headline(0.0, "Documents change. Do the answers follow?", 0),
        Headline(1.5, "Edit the documents in controlled ways", 1),
        Headline(3.24, "Ask the Q&amp;A system again after every edit <small>real run, sped up</small>", 2),
        Headline(5.25, f"Originals: <i class=good>{passed} of {originals} pass</i>. "
                       f"Edits: <i class=bad>{failed} of {edited} fail</i>.", 3),
        Headline(7.32, "The rule changed to <i class=good>60 days</i>. The answer still says <i class=bad>30</i>.", 4),
        Headline(9.9, "The failure starts at the <i class=bad>answer stage</i>", 4),
        Headline(11.34, "Replay it. Shrink it to a minimal example.", 5),
    ]
    return [suite, run, matrix, failure, case], headlines, 13.68, 15.6


# ── text and frame, set by Chromium with the application's font ─────────────

def overlay_html(headlines: list[Headline]) -> str:
    def steps(active: int) -> str:
        items = []
        for i, name in enumerate(STEPS):
            state = "done" if i < active else "now" if i == active else "next"
            mark = '<svg viewBox="0 0 12 12"><path d="M2.6 6.3 5 8.6 9.4 3.7"/></svg>' if i < active else str(i + 1)
            items.append(f'<li class="{state}"><b>{mark}</b>{name}</li>')
        return f'<div class="strip steps" id="steps-{active}"><div class="brand"><img src="logo.svg">DocStress</div><ol>{"".join(items)}</ol></div>'

    x, y, w, h = APP
    return f"""<!doctype html><meta charset="utf-8"><style>
      @font-face {{ font-family: Inter; src: url(inter.woff2); font-weight: 100 900 }}
      * {{ margin: 0; box-sizing: border-box }}
      body {{ width: 1280px; background: transparent; color: {TEXT}; font-family: Inter; font-feature-settings: "cv11","ss01"; line-height: 1 }}
      i {{ font-style: normal }} .good {{ color: {GOOD} }} .bad {{ color: {BAD} }}
      .strip {{ width: 1280px; display: flex; align-items: center; padding: 0 {x + 2}px }}
      .headline {{ height: {TOP}px; padding-top: 6px; font-size: 36px; font-weight: 650; letter-spacing: -.022em; white-space: nowrap }}
      .headline small {{ font-size: 21px; font-weight: 500; letter-spacing: 0; color: {TEXT_3}; margin-left: 16px; padding: 7px 13px 8px; border: 1px solid {BORDER_STRONG}; border-radius: 99px; position: relative; top: -4px }}
      .steps {{ height: {CANVAS[1] - STEPS_Y}px; justify-content: space-between }}
      .brand {{ display: flex; align-items: center; gap: 10px; font-size: 22px; font-weight: 650; letter-spacing: -.015em }}
      .brand img {{ width: 28px; height: 28px }}
      ol {{ display: flex; gap: 30px; list-style: none; padding: 0 }}
      li {{ display: flex; align-items: center; gap: 9px; font-size: 20px; font-weight: 500; color: {TEXT_3} }}
      li b {{ width: 26px; height: 26px; border-radius: 50%; display: grid; place-items: center; font-size: 14px; font-weight: 600; border: 1.5px solid {BORDER_STRONG} }}
      li.now {{ color: {TEXT}; font-weight: 600 }} li.now b {{ background: {ACCENT_FILL}; border-color: {ACCENT_FILL}; color: #fff }}
      li.done {{ color: {TEXT_2} }} li.done b {{ border-color: {ACCENT} }}
      li svg {{ width: 14px; fill: none; stroke: {ACCENT}; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round }}
      .full {{ width: 1280px; height: 720px; position: relative; overflow: hidden }}
      .hole {{ position: absolute; left: {x}px; top: {TOP}px; width: {w}px; height: {h + BAR}px; border-radius: 12px; box-shadow: 0 0 0 1px {BORDER_STRONG}, 0 0 0 2000px {BG} }}
      .bar {{ position: absolute; left: {x}px; top: {TOP}px; width: {w}px; height: {BAR}px; border-radius: 12px 12px 0 0; background: {SURFACE}; border-bottom: 1px solid {BORDER}; display: grid; place-items: center; font-size: 14.5px; font-weight: 500; color: {TEXT_2} }}
      .dots {{ position: absolute; left: 16px; top: 11px; display: flex; gap: 7px }} .dots u {{ width: 10px; height: 10px; border-radius: 50%; background: {BORDER_STRONG} }}
      .end {{ background: transparent }} .end > * {{ position: absolute; left: 0; width: 100%; text-align: center }}
      .mark {{ top: 150px; display: flex; justify-content: center; align-items: center; gap: 28px; font-size: 92px; font-weight: 700; letter-spacing: -.035em }}
      .mark img {{ width: 100px; height: 100px }}
      .line {{ top: 292px; font-size: 34px; font-weight: 500; letter-spacing: -.015em; color: {TEXT_2} }}
      .go {{ top: 388px }} .go span {{ display: inline-block; font-size: 30px; font-weight: 600; letter-spacing: -.01em; color: #fff; background: {ACCENT_FILL}; border-radius: 12px; padding: 20px 34px 21px }}
      .url {{ top: 494px; font-size: 26px; font-weight: 500; color: {ACCENT} }}
      .note {{ top: 552px; font-size: 20px; font-weight: 500; color: {TEXT_3} }}
    </style>
    <div class="full" id="frame"><div class="hole"></div><div class="bar"><div class="dots"><u></u><u></u><u></u></div>pouyapd.github.io/DocStress</div></div>
    {"".join(f'<div class="strip headline" id="headline-{i}"><span>{h.html}</span></div>' for i, h in enumerate(headlines))}
    {"".join(steps(i) for i in range(len(STEPS)))}
    <div class="full end" id="end"><div class="mark"><img src="logo.svg">DocStress</div>
      <div class="line">Stress-testing document question-answering systems</div>
      <div class="go"><span>Open the live demo &nbsp;→</span></div><div class="url">pouyapd.github.io/DocStress</div>
      <div class="note">Runs in your browser. No sign-up, nothing is uploaded.</div></div>
    <div id="pointer" style="width:40px;height:40px"><svg width="40" height="40" viewBox="0 0 32 32"><path d="M8 5v18.2l4.6-4.3 2.9 6.6 3.3-1.4-2.9-6.5 6.2-.3z" fill="#fff" stroke="#0a0b0e" stroke-width="1.6" stroke-linejoin="round"/></svg></div>
    """


def set_overlays(work: Path, headlines: list[Headline], scale: float) -> Path:
    """Text, frame and pointer as transparent pictures in the exact output size."""
    from playwright.sync_api import sync_playwright

    folder = work / f"overlay-{round(CANVAS[0] * scale)}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    page_file = work / "overlay.html"
    page_file.write_text(overlay_html(headlines), encoding="utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=scale)
        page.goto(page_file.as_uri())
        page.evaluate("document.fonts.ready")
        for element in page.locator("[id]").all():
            element.screenshot(path=str(folder / f"{element.get_attribute('id')}.png"), omit_background=True)
        browser.close()
    return folder


# ── composition ─────────────────────────────────────────────────────────────

def ease(u: float) -> float:
    """Slow start, slow end."""
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def arrive(u: float) -> float:
    """Quick start, slow end."""
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def at(steps: list[tuple], t: float):
    """The last entry that has started at time t."""
    return next((s for s in reversed(steps) if s[0] <= t), steps[0])


def camera(keys: list[tuple[float, tuple[float, float, float]]], t: float) -> tuple[float, float, float]:
    """Position between the end of one hold and the end of the next move; zooms keep one point fixed."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            u = ease((t - t0) / (t1 - t0))
            w = a[2] * (b[2] / a[2]) ** u
            v = (w - a[2]) / (b[2] - a[2]) if abs(b[2] - a[2]) > 1 else u
            return a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v, w
    return keys[-1][1]


def rounded(shape: tuple[int, int], box: tuple[float, float, float, float], radius: float) -> np.ndarray:
    """Coverage (0 to 1) of a rounded rectangle, with smooth edges at any position."""
    x, y, w, h = box
    dx = np.abs(np.arange(shape[0], dtype=np.float32) + 0.5 - (x + w / 2)) - (w / 2 - radius)
    dy = np.abs(np.arange(shape[1], dtype=np.float32) + 0.5 - (y + h / 2)) - (h / 2 - radius)
    dx, dy = dx[None, :], dy[:, None]
    outside = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))
    return np.clip(0.5 - (outside + np.minimum(np.maximum(dx, dy), 0) - radius), 0, 1)


class Renderer:
    def __init__(self, work: Path, scale: float) -> None:
        self.work, self.scale = work, scale
        self.facts = json.loads((work / "facts.json").read_text(encoding="utf-8"))
        self.scenes, self.headlines, self.closing, self.length = timeline(self.facts)
        self.overlays = work / f"overlay-{round(CANVAS[0] * scale)}"
        self.size = tuple(round(v * scale) for v in CANVAS)
        self.app = tuple(round(v * scale) for v in APP)

    @lru_cache(maxsize=8)
    def capture(self, name: str) -> Image.Image:
        return Image.open(self.work / f"{name}.png").convert("RGB")

    @lru_cache(maxsize=64)
    def overlay(self, name: str) -> Image.Image:
        return Image.open(self.overlays / f"{name}.png").convert("RGBA")

    def paste(self, canvas: Image.Image, layer: Image.Image, x: float, y: float, alpha: float = 1.0) -> None:
        if alpha <= 0.004:
            return
        mask = layer.getchannel("A")
        if alpha < 0.996:
            mask = mask.point(lambda v: round(v * alpha))
        canvas.paste(layer.convert("RGB"), (round(x), round(y)), mask)

    def page(self, name: str, cam: tuple[float, float, float]) -> Image.Image:
        """The part of a capture that the camera sees, in output pixels."""
        source, info = self.capture(name), self.facts["captures"][name]
        d, (ax, ay, _, _) = info["dpr"], info["area"]
        x, y, w = cam
        h = w * APP[3] / APP[2]
        view = ((x - ax) * d, (y - ay) * d, (x - ax + w) * d, (y - ay + h) * d)
        if view[0] < -1 or view[1] < -1 or view[2] > source.width + 1 or view[3] > source.height + 1:
            raise ValueError(f"the camera {cam} leaves the capture {name}")
        view = (max(0, view[0]), max(0, view[1]), min(source.width, view[2]), min(source.height, view[3]))
        return source.resize(self.app[2:], Image.Resampling.LANCZOS, box=view)

    def scene(self, scene: Scene, t: float) -> Image.Image:
        cam = camera(scene.camera, t)
        picture = self.page(at(scene.captures, t)[1], cam)
        if scene.focus and t >= scene.focus[0][0]:
            z = APP[2] / cam[2] * self.scale

            def light(boxes) -> np.ndarray:
                if not boxes:
                    return np.ones((self.app[3], self.app[2]), np.float32)
                out = np.zeros((self.app[3], self.app[2]), np.float32)
                for bx, by, bw, bh in boxes:
                    out = np.maximum(out, rounded(self.app[2:], ((bx - cam[0]) * z, (by - cam[1]) * z, bw * z, bh * z), 10 * z))
                return out

            i = max(k for k, f in enumerate(scene.focus) if f[0] <= t)
            u = ease((t - scene.focus[i][0]) / 0.26)
            before = scene.focus[i - 1][1] if i else []
            lit = light(scene.focus[i][1])
            if u < 1:
                lit = light(before) * (1 - u) + lit * u
            pixels = np.asarray(picture, np.float32)
            dark = np.array([10, 11, 14], np.float32)
            keep = (0.45 + 0.55 * lit)[..., None]
            picture = Image.fromarray((dark + (pixels - dark) * keep + 0.5).astype(np.uint8))
        return picture

    def pointer(self, canvas: Image.Image, scene: Scene, t: float) -> None:
        keys = scene.pointer
        if not keys or not keys[0][0] <= t <= keys[-1][0]:
            return
        for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):
            if t <= t1:
                u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
                break
        cam = camera(scene.camera, t)
        z = APP[2] / cam[2]
        px, py = (APP[0] + (x - cam[0]) * z) * self.scale, (APP[1] + (y - cam[1]) * z) * self.scale
        alpha = min(1.0, (t - keys[0][0]) / 0.15, (keys[-1][0] - t) / 0.15 + 0.01)
        for click in scene.clicks:
            u = (t - click) / 0.32
            if 0 <= u < 1:
                radius, k = (8 + 20 * arrive(u)) * self.scale, 4
                side = math.ceil(radius + 4) * 2
                ring = Image.new("L", (side * k, side * k))
                c, width = side * k / 2, 2.6 * self.scale * k
                ImageDraw.Draw(ring).ellipse((c - radius * k, c - radius * k, c + radius * k, c + radius * k),
                                             outline=round(230 * (1 - u)), width=round(width))
                ring = ring.resize((side, side), Image.Resampling.LANCZOS)
                canvas.paste(ACCENT, (round(px - side / 2), round(py - side / 2)), ring)
        arrow = self.overlay("pointer")
        self.paste(canvas, arrow, px - 9 * self.scale, py - 5 * self.scale, alpha)

    def sweep(self, before: Image.Image, after: Image.Image, u: float) -> Image.Image:
        """The new picture replaces the old one from the top, behind a thin line."""
        width, height = before.size
        thick = max(2, round(2.6 * self.scale))
        edge = round(ease(u) * (height + thick))
        out = before.copy()
        out.paste(after.crop((0, 0, width, min(edge, height))), (0, 0))
        out.paste(LINE, (0, edge - thick, width, edge))
        return out

    def frame(self, t: float) -> Image.Image:
        if t >= self.length:                                # the GIF starts again with the same sweep
            return self.sweep(self.closing_card(), self.frame(0.0), (t - self.length) / SWEEP)
        if t >= self.closing + SWEEP:
            return self.closing_card()
        index = max(i for i, s in enumerate(self.scenes) if s.start <= t)
        scene = self.scenes[index]
        picture = self.scene(scene, t)
        if index and t < scene.start + scene.wipe:
            picture = self.sweep(self.scene(self.scenes[index - 1], t), picture, (t - scene.start) / scene.wipe)
        canvas = Image.new("RGB", self.size, BG)
        canvas.paste(picture, self.app[:2])
        self.paste(canvas, self.overlay("frame"), 0, 0)
        self.pointer(canvas, scene, t)

        # headline: the old one leaves, the new one rises into place
        current = max(i for i, h in enumerate(self.headlines) if h.start <= t)
        since = t - self.headlines[current].start
        u = 1.0 if current == 0 else arrive(since / 0.28)
        self.paste(canvas, self.overlay(f"headline-{current}"), 0, (1 - u) * 12 * self.scale, u)
        self.paste(canvas, self.overlay(f"steps-{self.headlines[current].step}"), 0, STEPS_Y * self.scale)
        if t >= self.closing:
            canvas = self.sweep(canvas, self.closing_card(), (t - self.closing) / SWEEP)
        return canvas

    @lru_cache(maxsize=1)
    def closing_card(self) -> Image.Image:
        canvas = Image.new("RGB", self.size, BG)
        self.paste(canvas, self.overlay("end"), 0, 0)
        return canvas


# ── output ──────────────────────────────────────────────────────────────────

_renderer: Renderer | None = None


def _start(work: str, scale: float) -> None:
    global _renderer
    _renderer = Renderer(Path(work), scale)


def _part(job: tuple[list[float], int, str]) -> str:
    """Render some consecutive moments into one lossless file."""
    times, fps, path = job
    encoder = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "{}x{}".format(*_renderer.size),
         "-r", str(fps), "-i", "-", "-c:v", "libx264rgb", "-preset", "ultrafast", "-qp", "0", path], stdin=subprocess.PIPE)
    for t in times:
        encoder.stdin.write(_renderer.frame(t).tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError("ffmpeg failed")
    return path


def render(work: Path, scale: float, times: list[float], fps: int, folder: Path) -> Path:
    """All frames of one size, lossless; the work is shared between processes."""
    edges = [round(len(times) * i / 18) for i in range(19)]
    jobs = [(times[a:b], fps, str(folder / f"part-{i:02d}.mkv")) for i, (a, b) in enumerate(zip(edges, edges[1:]))]
    with Pool(6, _start, (str(work), scale)) as pool:
        files = pool.map(_part, jobs, chunksize=1)
    listing = folder / "parts.txt"
    listing.write_text("".join(f"file '{Path(f).name}'\n" for f in files), encoding="utf-8")
    return listing


def make_mp4(work: Path, length: float) -> Path:
    target = OUT / "docstress-showcase.mp4"
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        parts = render(work, 1.5, [n / 60 for n in range(round(length * 60))], 60, Path(tmp))
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-i", str(parts), "-an",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
             "-crf", "17", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-movflags", "+faststart", "-map_metadata", "-1", str(target)], check=True)
    return target


# ── GIF: one palette made for this interface, only changed pixels, long still frames ──

def oklab(rgb: np.ndarray) -> np.ndarray:
    """Colour space in which equal distances look about equally large."""
    c = np.asarray(rgb, np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(c @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376],
                                [0.0514459929, 0.1073969566, 0.6299787005]]))
    return lms @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662],
                           [-0.0040720468, 0.4505937099, -0.8086757660]])


def make_palette(frames: np.ndarray, colours: int, exact: int = 28, reserved: np.ndarray | None = None) -> np.ndarray:
    """The most frequent and the reserved colours unchanged (flat surfaces must not flicker), the rest by clustering."""
    packed = np.zeros(1 << 24, np.int64)
    for f in frames:
        v = f.reshape(-1, 3).astype(np.int32)
        packed += np.bincount(v[:, 0] << 16 | v[:, 1] << 8 | v[:, 2], minlength=1 << 24)
    seen = np.flatnonzero(packed)
    rgb = np.stack([seen >> 16, seen >> 8 & 255, seen & 255], 1)
    count = packed[seen]
    order = np.argsort(-count)
    fixed = rgb[order[:exact]]
    if reserved is not None:
        fixed = np.unique(np.vstack([fixed, reserved]), axis=0)
        exact = len(fixed)
    lab, weight = oklab(rgb), count.astype(np.float64) ** 0.4
    centres = oklab(fixed)
    near = ((lab[:, None] - centres[None]) ** 2).sum(-1).min(1)
    while len(centres) < colours:                       # start where the error is largest
        k = int(np.argmax(near * weight))
        centres = np.vstack([centres, lab[k]])
        near = np.minimum(near, ((lab - lab[k]) ** 2).sum(-1))
    colour = np.vstack([fixed, np.zeros((colours - exact, 3))])
    for _ in range(12):
        owner = ((lab[:, None] - centres[None]) ** 2).sum(-1).argmin(1)
        for k in range(exact, colours):
            mine = owner == k
            if mine.any():
                centres[k] = np.average(lab[mine], axis=0, weights=weight[mine])
                colour[k] = np.average(rgb[mine], axis=0, weights=weight[mine])
    return np.clip(np.rint(colour), 0, 255).astype(np.uint8)


def to_index(frame: np.ndarray, palette: np.ndarray) -> np.ndarray:
    v = frame.reshape(-1, 3).astype(np.int32)
    values, where = np.unique(v[:, 0] << 16 | v[:, 1] << 8 | v[:, 2], return_inverse=True)
    lab = oklab(np.stack([values >> 16, values >> 8 & 255, values & 255], 1))
    nearest = ((lab[:, None] - oklab(palette)[None]) ** 2).sum(-1).argmin(1).astype(np.uint8)
    return nearest[where].reshape(frame.shape[:2])


def lzw(pixels: list[int], bits: int) -> bytes:
    """The compression of the GIF format."""
    clear = 1 << bits
    out, store, stored = bytearray(), clear, bits + 1
    size, free, known = bits + 1, clear + 2, {}
    code = pixels[0]
    for p in pixels[1:]:
        key = code << 8 | p
        found = known.get(key)
        if found is not None:
            code = found
            continue
        store |= code << stored
        stored += size
        while stored >= 8:
            out.append(store & 255)
            store >>= 8
            stored -= 8
        known[key] = free
        free += 1
        if free > 1 << size and size < 12:
            size += 1
        elif free == 4096:
            store |= clear << stored
            stored += size
            size, free, known = bits + 1, clear + 2, {}
        code = p
    store |= code << stored | (clear + 1) << (stored + size)
    stored += 2 * size
    while stored > 0:
        out.append(store & 255)
        store >>= 8
        stored -= 8
    return bytes(out)


def _gif_frame(job: tuple[bytes, int, int, int, int, int, int, int]) -> bytes:
    pixels, x, y, w, h, bits, empty, delay = job
    data = lzw(list(pixels), bits)
    blocks = b"".join(bytes([len(data[i:i + 255])]) + data[i:i + 255] for i in range(0, len(data), 255))
    control = b"\x21\xf9\x04\x05" + delay.to_bytes(2, "little") + bytes([empty, 0])
    return control + b"\x2c" + b"".join(v.to_bytes(2, "little") for v in (x, y, w, h)) + b"\0" + bytes([bits]) + blocks + b"\0"


def write_gif(frames: list[np.ndarray], delays: list[int], palette: np.ndarray, target: Path) -> None:
    """Every frame holds only the rectangle that changed, with unchanged pixels left transparent."""
    height, width = frames[0].shape
    bits = max(2, math.ceil(math.log2(len(palette) + 1)))
    empty = len(palette)
    jobs, shown = [], None
    for index, delay in zip(frames, delays):
        if shown is None:
            x, y, part = 0, 0, index
        else:
            changed = index != shown
            rows, columns = np.flatnonzero(changed.any(1)), np.flatnonzero(changed.any(0))
            y, x = rows[0], columns[0]
            area = np.s_[y:rows[-1] + 1, x:columns[-1] + 1]
            part = np.where(changed[area], index[area], np.uint8(empty))
        jobs.append((part.tobytes(), int(x), int(y), part.shape[1], part.shape[0], bits, empty, delay))
        shown = index
    with Pool(6) as pool:
        blocks = pool.map(_gif_frame, jobs, chunksize=2)
    table = palette.tobytes() + bytes(3 * ((1 << bits) - len(palette)))
    header = (b"GIF89a" + width.to_bytes(2, "little") + height.to_bytes(2, "little") + bytes([0xF0 | bits - 1, 0, 0]) + table
              + b"\x21\xff\x0bNETSCAPE2.0\x03\x01\0\0\0")
    target.write_bytes(header + b"".join(blocks) + b"\x3b")


def make_gif(work: Path, length: float, scale: float = GIF_SCALE, colours: int = 127, target: Path | None = None) -> Path:
    target = target or OUT / "docstress-showcase.gif"
    times = [n * GIF_STEP / 100 for n in range(math.ceil((length + SWEEP) * 100 / GIF_STEP))]
    width, height = (round(v * scale) for v in CANVAS)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        parts = render(work, scale, times, 25, Path(tmp))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-i", str(parts), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             check=True, capture_output=True).stdout
    pictures = np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3)
    if len(pictures) != len(times):
        raise RuntimeError(f"{len(pictures)} frames instead of {len(times)}")
    keep = [0] + [n for n in range(1, len(pictures)) if not np.array_equal(pictures[n], pictures[n - 1])]
    ends = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (ACCENT_FILL, ACCENT)]
    progress = np.rint(np.linspace(*ends, 9)).astype(np.int32)    # smooth steps for the gradient of the progress bar
    palette = make_palette(pictures[keep], colours, reserved=progress)
    outside = rounded((width, height), (0, 0, width, height), CORNER * scale) < 0.5
    frames, delays = [], []
    for n, following in zip(keep, keep[1:] + [len(pictures)]):
        index, delay = to_index(pictures[n], palette), (following - n) * GIF_STEP
        index[outside] = len(palette)       # the transparent entry
        if frames and np.array_equal(index, frames[-1]):
            delays[-1] += delay
        else:
            frames.append(index)
            delays.append(delay)
    write_gif(frames, delays, palette, target)
    return target


def make_png(work: Path) -> Path:
    """The diagnosis scene with nothing dimmed: question, expected value, answer and failing stage."""
    target = OUT / "docstress-showcase.png"
    renderer = Renderer(work, 1.5)
    renderer.scenes[3].focus.clear()
    picture = np.asarray(renderer.frame(9.6))
    palette = make_palette(picture[None], 240, exact=64)
    index = to_index(picture, palette)
    # 16 more entries: the background colour from solid to transparent, for smooth corners
    width, height = renderer.size
    cover = rounded((width, height), (0, 0, width, height), CORNER * renderer.scale)
    index = np.where(cover < 1, 240 + np.rint((1 - cover) * 15).astype(np.uint8), index).astype(np.uint8)
    image = Image.fromarray(index, "P")
    image.putpalette(palette.tobytes() + bytes(int(BG[i:i + 2], 16) for i in (1, 3, 5)) * 16)
    image.save(target, optimize=True, transparency=bytes([255] * 240 + [255 - 17 * k for k in range(16)]))
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--work", type=Path, required=True, help="folder written by record_docstress_showcase.py")
    parser.add_argument("--only", choices=("gif", "mp4", "png"))
    parser.add_argument("--stills", help="comma-separated times: write only these frames to <work>/stills")
    args = parser.parse_args()
    facts = json.loads((args.work / "facts.json").read_text(encoding="utf-8"))
    headlines = timeline(facts)[1]
    if args.stills:
        set_overlays(args.work, headlines, 1.0)
        renderer = Renderer(args.work, 1.0)
        (args.work / "stills").mkdir(exist_ok=True)
        for t in map(float, args.stills.split(",")):
            renderer.frame(t).save(args.work / "stills" / f"{t:05.2f}.png")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    length = timeline(facts)[3]
    for kind, scale in (("png", 1.5), ("mp4", 1.5), ("gif", GIF_SCALE)):
        if args.only in (None, kind):
            set_overlays(args.work, headlines, scale)
            path = {"png": lambda: make_png(args.work), "mp4": lambda: make_mp4(args.work, length),
                    "gif": lambda: make_gif(args.work, length)}[kind]()
            print(f"{path.relative_to(ROOT).as_posix()}: {path.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
