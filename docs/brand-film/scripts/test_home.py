"""Smoke-test a running Astro preview. Example: python test_home.py http://localhost:4321/Blog/"""

import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".preview"
sys.path.insert(0, str(ROOT / ".deps"))
from playwright.sync_api import expect, sync_playwright


def check_cards(page):
    stage = page.locator("[data-photo-stage]")
    top = stage.locator(".is-top")
    top.press("Enter")
    expect(page.locator("[data-photo-dialog]")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("[data-photo-dialog]")).to_be_hidden()
    stage.hover()
    expect(stage).to_have_attribute("data-mode", "fan")
    first = top.get_attribute("data-number")
    top.hover()
    box = top.bounding_box()
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] / 2 - 88, box["y"] + box["height"] / 2, steps=10)
    page.mouse.up()
    expect(top).not_to_have_attribute("data-number", first)
    page.mouse.move(2, 2)
    expect(stage).to_have_attribute("data-mode", "stack")


def preview_playing(page):
    page.wait_for_function("""() => {
        const v = document.querySelector('.film__preview');
        return !v.paused && v.currentTime > 0.1 && getComputedStyle(v).opacity === '1';
    }""")
    assert page.locator(".film__preview").evaluate("""v => v.muted && v.autoplay && v.loop &&
        v.playsInline && Math.abs(v.duration - 15) < .1"""), "Unexpected teaser properties"


def check_page(page, url, case, result):
    mobile = case == "mobile"
    requests = result["requests"]
    page.on("request", lambda req: requests.append(req.url) if "/brand-film/" in req.url else None)
    page.on("pageerror", lambda error: result["errors"].append(str(error)))
    if case == "failure":
        page.route("**/brand-film/teaser.*", lambda route: route.abort())
        page.route("**/brand-film/film.mp4", lambda route: route.abort())
    elif mobile:
        # Force Chrome to exercise the MP4 fallback as well as its default WebM path.
        page.route("**/brand-film/teaser.webm", lambda route: route.abort())

    assert page.goto(url).ok, "Homepage request failed"
    film = page.locator(".film")
    preview = film.locator("video")
    trigger = film.locator(".film__play")
    toggle = film.locator(".film__toggle")
    dialog = page.locator("#film-player")
    player = dialog.locator("video")
    film.scroll_into_view_if_needed()
    page.wait_for_function("document.querySelector('.film__still').naturalWidth > 0")
    assert film.evaluate("""el => el.getBoundingClientRect().left >= 0 &&
        el.getBoundingClientRect().right <= innerWidth + 1 && el.scrollWidth <= el.clientWidth + 1"""), "Film overflow"
    base = urljoin(url, "brand-film/")
    assert base + "poster.webp" in requests, requests
    assert trigger.evaluate("el => el.href") == base + "film.mp4"
    sources = preview.locator("source").evaluate_all(
        "els => els.map(el => new URL(el.dataset.src, document.baseURI).href)"
    )
    assert sources == [base + "teaser.webm", base + "teaser.mp4"], sources
    if case == "reduced":
        expect(preview).to_be_hidden()
        expect(toggle).to_be_hidden()
        assert set(requests) == {base + "poster.webp"}, requests
        page.emulate_media(reduced_motion="no-preference")
        preview_playing(page)
        page.emulate_media(reduced_motion="reduce")
        expect(preview).to_have_js_property("paused", True)
        expect(preview).to_be_hidden()
    elif case == "failure":
        page.wait_for_function("""() => {
            const v = document.querySelector('.film__preview');
            return v.querySelector('source[src]') && v.networkState === v.NETWORK_NO_SOURCE;
        }""")
        assert base + "teaser.mp4" in requests, requests
        expect(preview).to_have_css("opacity", "0")
        expect(toggle).to_be_hidden()
        expect(film.locator(".film__still")).to_be_visible()
    else:
        preview_playing(page)
        source = preview.evaluate("v => v.currentSrc")
        assert source == base + ("teaser.mp4" if mobile else "teaser.webm") and source in requests, requests
        page.screenshot(path=OUT / f"home-{case}.png", animations="disabled")
        toggle.click()
        expect(preview).to_have_js_property("paused", True)
        toggle.click()
        preview_playing(page)
    result["before_play"] = requests.copy()
    assert all(path.startswith(base) for path in requests), requests
    assert not any(path.endswith(("film.mp4", ".vtt")) for path in requests), requests
    assert player.get_attribute("src") is None
    if mobile:
        icon = trigger.locator("svg")
        assert icon.evaluate("""el => {
            const r = el.getBoundingClientRect();
            return el.closest('a').contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
        }"""), "Another control covers the play icon"
        trigger.tap(position={"x": 22, "y": 22})
    else:
        trigger.press("Enter")
    expect(dialog).to_be_visible()
    expect(preview).to_have_js_property("paused", True)
    if case == "failure":
        expect(dialog.locator("[role=alert]")).to_be_visible()
        expect(player).to_be_hidden()
        expect(dialog.locator(".film-error img")).to_be_visible()
        assert dialog.locator(".film-error img").evaluate("img => img.naturalWidth > 0")
    else:
        page.wait_for_function("""() => {
            const v = document.querySelector('#film-player video');
            const t = v.textTracks[0];
            return !v.paused && v.currentTime > 0 && t.mode === 'showing' && t.activeCues?.length > 0;
        }""")
        assert player.evaluate("""v => v.videoWidth === 1920 && v.videoHeight === 1080 &&
            Math.abs(v.duration - 60) < .1 && v.controls && v.playsInline && !v.muted""")
        assert base + "zh-CN.vtt" in requests, requests
        assert dialog.evaluate("""el => {
            const r = el.getBoundingClientRect();
            return r.left >= 0 && r.right <= innerWidth + 1 && r.top >= 0 && r.bottom <= innerHeight + 1;
        }"""), "Player overflow"
        if case in ("desktop", "mobile"):
            page.screenshot(path=OUT / f"player-{case}.png")
    assert base + "film.mp4" in requests and all(path.startswith(base) for path in requests), requests
    if mobile:
        dialog.locator("button").tap()
    else:
        page.keyboard.press("Escape")
        expect(trigger).to_be_focused()
    expect(dialog).to_be_hidden()
    page.wait_for_function("!document.querySelector('#film-player video').hasAttribute('src')")
    expect(player).to_have_js_property("paused", True)
    if case == "desktop":
        preview_playing(page)
        check_cards(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseURL")
    parser.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = parser.parse_args()
    url = args.baseURL.rstrip("/") + "/"
    OUT.mkdir(exist_ok=True)
    report = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome, headless=True)
        for case in ("desktop", "mobile", "reduced", "failure"):
            mobile = case == "mobile"
            context = browser.new_context(
                viewport={"width": 390, "height": 844} if mobile else {"width": 1440, "height": 960},
                is_mobile=mobile, has_touch=mobile,
                reduced_motion="reduce" if case == "reduced" else "no-preference",
            )
            page = context.new_page()
            page.set_default_timeout(15000)
            result = report[case] = {"requests": [], "errors": []}
            try:
                check_page(page, url, case, result)
            except Exception as error:
                result["errors"].append(repr(error))
                page.screenshot(path=OUT / f"failed-{case}.png")
            finally:
                context.close()
            print(case, result["errors"] or "PASS", flush=True)
        browser.close()
    (OUT / "home-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return int(any(result["errors"] for result in report.values()))


if __name__ == "__main__":
    raise SystemExit(main())
