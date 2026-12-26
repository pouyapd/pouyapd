"""
Record the raw material of the DocStress showcase from the live browser demo.

    python tools/record_docstress_showcase.py --work <folder> [--url https://pouyapd.github.io/DocStress/]

Drives the released demo in Chromium (dark theme) the way a visitor would and saves what it shows:

1. the test suite: the fictional Northwind Logistics employee handbook;
2. a new run on the built-in naive baseline and the reference control, edit families switched on
   one by one;
3. the run itself, executed by the real engine in the page and captured while it progresses;
4. the matrix of facts by edits;
5. one failure: an outdated edition of the handbook left next to the changed one;
6. replay and shrink of that failure.

Everything is a screenshot of the page; nothing is typed into the pictures. The numbers that the
showcase mentions are read from the page and checked here. If the demo does not show them, the
script stops and tools/render_docstress_showcase.py has nothing to work with.

Writes <folder>/*.png, <folder>/facts.json, the minimal case that the demo offers as a download,
and the demo's own logo and font. Needs ``playwright`` with Chromium.
"""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

URL = "https://pouyapd.github.io/DocStress/"
SUITE = "Northwind Logistics employee handbook"
FAMILIES = ("Value change", "Unit restatement", "Boundary shift", "Prose ↔ table", "Stale edition", "Question paraphrase")
FACT, EDIT = "Deadline for expense claims", "Old edition kept"
QUESTION = "Within what time must expense claims be submitted?"
DPR = 2.5  # the closest camera position of the 1080p video shows about 2.5 pixels per CSS pixel


def need(condition: object, message: str) -> None:
    if not condition:
        raise SystemExit(f"stopped: {message}")


class Recorder:
    def __init__(self, page, work: Path) -> None:
        self.page, self.work = page, work
        self.captures: dict[str, dict] = {}
        self.boxes: dict[str, list[float]] = {}

    def shot(self, name: str, clip: tuple[float, float, float, float] | None = None) -> None:
        """Save the viewport (or a part of it) and remember which page area the picture covers."""
        size = self.page.viewport_size
        area = clip or (0, 0, size["width"], size["height"])
        options = {"clip": dict(zip(("x", "y", "width", "height"), area))} if clip else {}
        self.page.screenshot(path=str(self.work / f"{name}.png"), **options)
        self.captures[name] = {"area": list(area), "dpr": DPR}

    def box(self, name: str, locator) -> list[float]:
        found = locator.bounding_box()
        need(found, f"{name} is not on the page")
        self.boxes[name] = [round(found[k], 2) for k in ("x", "y", "width", "height")]
        return self.boxes[name]

    def view(self, width: int, height: int) -> None:
        self.page.set_viewport_size({"width": width, "height": height})
        self.page.evaluate("window.scrollTo(0, 0)")
        self.page.mouse.move(4, height - 4)
        self.page.wait_for_timeout(450)

    def dismiss_toasts(self) -> None:
        close = self.page.locator(".ds-toasts").get_by_role("button", name="Dismiss")
        while close.count():
            close.first.click()
            self.page.wait_for_timeout(120)


def record(url: str, work: Path) -> dict:
    from playwright.sync_api import sync_playwright

    facts: dict = {"url": url, "suite": SUITE, "question": QUESTION}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1280, "height": 640}, device_scale_factor=DPR, color_scheme="dark",
            locale="en-GB", timezone_id="UTC", accept_downloads=True,
        )
        page = context.new_page()
        errors: list[str] = []
        fonts: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("response", lambda a: fonts.append(a.url) if "inter-latin-wght" in a.url else None)
        r = Recorder(page, work)

        # 1: the suite
        page.goto(f"{url}#/suites")
        card = page.get_by_role("heading", name=SUITE).locator(
            "xpath=ancestor::*[.//button[normalize-space()='Run this suite']][1]")
        card.wait_for(timeout=60_000)
        need(fonts, "the demo did not load its Inter font")
        (work / "inter.woff2").write_bytes(context.request.get(fonts[0]).body())
        (work / "logo.svg").write_bytes(
            context.request.get(page.evaluate("document.querySelector('link[rel~=icon]').href")).body())
        r.view(1280, 589)
        page.evaluate("y => window.scrollTo(0, y)", card.bounding_box()["y"] - 160)
        page.wait_for_timeout(400)
        r.box("suite.card", card)
        numbers = re.findall(r"(Documents|Facts|Edited\s+variants|Test cases\s+per target)\s+(\d+)", card.inner_text())
        facts["suite_numbers"] = {re.sub(r"\s+", " ", k): int(v) for k, v in numbers}
        need(facts["suite_numbers"] == {"Documents": 2, "Facts": 9, "Edited variants": 95, "Test cases per target": 104},
             f"unexpected suite numbers {facts['suite_numbers']}")
        r.shot("suite")
        card.get_by_role("button", name="Run this suite").click()

        # 2: the system under test and the edits
        page.wait_for_url(re.compile(r"#/runs"))
        r.view(1040, 1900)
        for label in page.locator("label.ds-choice").all():
            wanted = label.inner_text().startswith(("Naive baseline", "Reference control"))
            box = label.locator("input")
            if box.is_checked() != wanted:
                label.click()
        summary = page.locator(".ds-run-summary")
        chip = {name: page.locator("label.ds-chip, button.ds-chip", has_text=name).first for name in FAMILIES}
        for name in FAMILIES:
            chip[name].click()  # all families are on by default: switch them off
        page.mouse.move(4, 1890)
        page.wait_for_timeout(300)
        r.box("run.card", page.get_by_role("heading", name="New run").locator("xpath=ancestor::section[1]"))
        r.box("run.summary", summary)
        r.box("run.button", page.get_by_role("button", name="Run tests"))
        for name in FAMILIES:
            r.box(f"chip.{name}", chip[name])
        for label in page.locator("label.ds-choice").all():
            r.box(f"target.{label.locator('strong, .ds-choice-title, span').first.inner_text().strip().splitlines()[0]}", label)
        counts = [int(summary.locator(".ds-big").inner_text())]
        r.shot("edits-0")
        for i, name in enumerate(FAMILIES, 1):
            chip[name].click()
            page.wait_for_timeout(260)
            counts.append(int(summary.locator(".ds-big").inner_text()))
            r.shot(f"edits-{i}")
        facts["test_counts"] = counts
        need(counts[-1] == 208 and counts == sorted(counts), f"unexpected test counts {counts}")
        page.get_by_role("button", name="Run tests").hover()
        page.wait_for_timeout(260)
        r.shot("edits-run")

        # 3: the run, captured while the engine works
        page.get_by_role("button", name="Run tests").click()
        started = time.perf_counter()
        stop = page.get_by_role("button", name="Stop")
        stop.wait_for(timeout=30_000)
        execution = page.get_by_role("heading", name="Execution").locator("xpath=ancestor::section[1]")
        x, y, width, _ = r.box("execution.card", execution)
        area = (232, y - 60, 808, 620)
        meta = page.locator(".ds-progress-meta")
        states = []
        while stop.count() and stop.is_visible():
            text = meta.inner_text().replace("\n", " ") if meta.count() else ""
            if re.match(r"\s*\d+ of 96", text):
                if not states:
                    r.shot("run-start")  # the whole page once, for the camera move to this card
                name = f"run-{len(states):03d}"
                r.shot(name, area)
                states.append({"name": name, "at": round(time.perf_counter() - started, 3), "meta": text})
            else:
                page.wait_for_timeout(60)
        page.wait_for_timeout(400)
        r.dismiss_toasts()
        page.mouse.move(4, 1890)
        page.wait_for_timeout(250)
        r.shot("run-done")
        facts["run_states"] = states
        need(len(states) >= 12, f"only {len(states)} pictures of the run")
        rows = {}
        for tr in execution.locator("table tbody tr").all():
            cells = [c.strip() for c in tr.inner_text().split("\t")]
            rows[cells[0].strip()] = [int(re.sub(r"\D", "", c)) for c in cells[1:]]
        facts["run_table"] = rows
        facts["run_seconds"] = int(re.search(r"(\d+) s elapsed", meta.inner_text()).group(1))
        need(rows.get("Naive baseline") == [104, 23, 78], f"unexpected baseline row {rows}")
        need(rows.get("Reference control") == [104, 0, 100], f"the control failed: {rows}")
        r.box("run.failures-link", page.get_by_role("link", name="Open failures").first)

        # 4: facts by edits
        page.get_by_role("link", name="Open failures").first.click()
        page.wait_for_selector("main table tbody tr")
        page.get_by_role("button", name="Fact × edit matrix").click()
        r.view(1160, 1100)
        r.dismiss_toasts()
        labels = [c.get_attribute("aria-label") for c in page.locator("table.ds-matrix button.ds-matrix-cell").all()]
        original = [t for t in labels if ", Original: " in t]
        edited = [t for t in labels if ", Original: " not in t]
        failed = [t for t in edited if "failed at" in t]
        facts["matrix"] = {
            "original": [sum(t.endswith("passed") for t in original), len(original)],
            "edited_failed": [len(failed), len(edited)],
            "flips": sum("a flip" in t for t in failed),
            "stages": {s: sum(f"failed at {s} " in t for t in failed) for s in ("extraction", "retrieval", "answer", "citation")},
        }
        need(facts["matrix"] == {"original": [9, 9], "edited_failed": [23, 95], "flips": 23,
                                 "stages": {"extraction": 0, "retrieval": 0, "answer": 14, "citation": 9}},
             f"unexpected matrix {facts['matrix']}")
        r.box("matrix.table", page.locator("table.ds-matrix"))
        r.box("matrix.legend", page.locator("ul.ds-legend"))
        r.box("matrix.heading", page.get_by_role("heading", name="23 failures"))
        cell = page.locator(f"button.ds-matrix-cell[aria-label^='{FACT}, {EDIT}: failed at answer (stale)']")
        r.box("matrix.cell", cell)
        r.shot("matrix")
        cell.hover()
        page.wait_for_timeout(300)
        r.shot("matrix-hover")
        facts["cell"] = cell.get_attribute("aria-label")

        # 5: the failure
        cell.click()
        page.wait_for_url(re.compile(r"#/failures/"))
        r.view(1112, 1500)
        title = page.locator("main h1").inner_text()
        need(QUESTION in title, f"unexpected failure {title!r}")
        main = page.inner_text("main")
        for text in ("60 days", "must not state", "30 days", "failure starts here", "states the outdated value 30 days"):
            need(text in main, f"the failure page does not say {text!r}")
        stages = [re.sub(r"\s+", " ", li.inner_text()) for li in page.locator("ol.ds-pipeline > li").all()]
        facts["failure"] = {"title": title, "stages": stages}
        need([s.split(" · ")[1].split()[0] for s in stages] == ["Passed", "Passed", "Failed", "Not"],
             f"unexpected stages {stages}")
        for heading in ("Expected and actual", "Where it failed", "Source passage"):
            r.box(f"failure.{heading}", page.get_by_role("heading", name=heading).locator("xpath=ancestor::section[1]"))
        for i, li in enumerate(page.locator("ol.ds-pipeline > li").all()):
            r.box(f"failure.stage-{i}", li)
        r.box("failure.title", page.locator("main h1"))
        r.shot("failure")

        # 6: replay and shrink, with the window as high as the camera shows it (toasts sit at its bottom)
        r.view(1112, 493)
        r.box("failure.replay", page.get_by_role("button", name="Replay"))
        r.box("failure.shrink", page.get_by_role("button", name="Shrink"))
        r.shot("case")
        page.get_by_role("button", name="Replay").hover()
        page.wait_for_timeout(260)
        r.shot("case-replay")
        page.get_by_role("button", name="Replay").click()
        page.locator(".ds-toast", has_text="Reproduced").wait_for(timeout=120_000)
        page.wait_for_timeout(350)
        r.shot("case-replayed")
        r.box("toast.replay", page.locator(".ds-toast", has_text="Reproduced"))
        page.get_by_role("button", name="Shrink").hover()
        page.wait_for_timeout(200)
        with page.expect_download(timeout=120_000) as download:
            page.get_by_role("button", name="Shrink").click()
        download.value.save_as(work / "minimal-case.json")
        page.locator(".ds-toast", has_text="Minimal case").wait_for(timeout=30_000)
        page.wait_for_timeout(350)
        r.shot("case-shrunk")
        r.box("toast.shrink", page.locator(".ds-toast", has_text="Minimal case"))
        facts["toasts"] = [re.sub(r"\s+", " ", t.inner_text()) for t in page.locator(".ds-toast").all()]
        result = page.inner_text("main")
        facts["replay"] = re.search(r"Reproduced: [^.]*\.", result).group(0)
        facts["shrink"] = re.search(r"Shrunk to [^.]*\.", result).group(0)
        need("byte-identical" in facts["replay"], f"unexpected replay result {facts['replay']!r}")
        need(facts["shrink"] == "Shrunk to 1 document and 11 blocks (from 2 and 32).", f"unexpected {facts['shrink']!r}")
        need(len(facts["toasts"]) == 2, f"unexpected toasts {facts['toasts']}")
        need(not errors, f"page errors {errors}")
        browser.close()
    facts["captures"], facts["boxes"] = r.captures, r.boxes
    return facts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--work", type=Path, required=True, help="folder for the captures (outside the repository)")
    parser.add_argument("--url", default=URL)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    (args.work / "facts.json").unlink(missing_ok=True)
    facts = record(args.url, args.work)
    (args.work / "facts.json").write_text(json.dumps(facts, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(facts['captures'])} captures, {len(facts['run_states'])} of them during the {facts['run_seconds']} s run")
    print("checked:", facts["run_table"], facts["matrix"], facts["replay"], facts["shrink"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
