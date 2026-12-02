import argparse
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


SLIDES = ("intro", "problem", "solution", "demo", "tokens", "mcp", "principal", "conclusion")
NOTES = ("0:00–0:20", "0:20–1:05", "1:05–2:00", "2:00–4:30",
         "4:30–5:15", "5:15–5:55", "5:55–6:30", "6:30–7:10")


def check_diagram(diagram, expected_cards):
    result = diagram.evaluate("""async (embed) => {
        const doc = embed.contentDocument;
        const cards = [...doc.querySelectorAll(".diagram-card")];
        const needs = [...doc.querySelectorAll("text, tspan")].map((el) => {
            const style = doc.defaultView.getComputedStyle(el);
            return [style.fontFamily.split(",")[0], style.fontWeight];
        });
        const fonts = await Promise.all(needs.map(async ([family, weight]) =>
            ["Bricolage", "Hanken", "Spline"].includes(family)
            && (await doc.fonts.load(weight + " 32px " + family)).length > 0
        ));
        const overflow = cards.flatMap((card) => {
            const box = card.querySelector("rect").getBBox();
            return [...card.querySelectorAll("text")].filter((el) => {
                const text = el.getBBox();
                return text.x < box.x + 20 || text.x + text.width > box.x + box.width - 20
                    || text.y < box.y + 12 || text.y + text.height > box.y + box.height - 12;
            }).map((el) => el.textContent);
        });
        return { cards: cards.length, overflow, loaded: fonts.length > 0 && fonts.every(Boolean) };
    }""")
    assert result == {"cards": expected_cards, "overflow": [], "loaded": True}, result


def check_deck(browser, url, shots):
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error.message))
    assert page.goto(url).ok
    page.evaluate("document.fonts.ready")
    expect(page.locator("#prev")).to_be_disabled()
    for index, (slide_id, time) in enumerate(zip(SLIDES, NOTES), start=1):
        active = page.locator(".slide.active")
        expect(active).to_have_count(1)
        expect(active).to_have_attribute("id", slide_id)
        assert active.evaluate("(el) => getComputedStyle(el).opacity") == "1"
        assert page.locator(".slide:not(.active)").evaluate_all(
            "(slides) => slides.every((slide) => getComputedStyle(slide).visibility === 'hidden')"
        )
        expect(page.locator("#counter")).to_have_text(f"{index:02} / 08")
        for element in active.locator("h1, h2, h3, pre, img, object, .button").all():
            box = element.bounding_box()
            assert box and box["x"] >= 0 and box["x"] + box["width"] <= 1920
            assert box["y"] >= 0 and box["y"] + box["height"] <= 990
        if slide_id == "intro":
            portrait = active.get_by_role("img", name="Michael Liendo speaking onstage")
            assert portrait.evaluate("async (img) => { await img.decode(); return img.naturalWidth === 396; }")
        if slide_id == "solution":
            expect(active.locator("article").filter(has_text="Signed Client")).to_contain_text(
                "Agent metadata + public keys + signed requests"
            )
        if slide_id in ("mcp", "principal"):
            check_diagram(active.locator("object"), 3 if slide_id == "mcp" else 2)
        if shots:
            page.screenshot(path=shots / f"{index:02}-{slide_id}.png")
        page.keyboard.press("n")
        expect(page.get_by_role("dialog")).to_be_visible()
        expect(page.locator("#notes-time")).to_have_text(time)
        page.keyboard.press("Escape")
        expect(page.get_by_role("dialog")).to_be_hidden()
        page.keyboard.press("ArrowRight")
    expect(page.locator("#next")).to_be_disabled()
    page.go_back()
    expect(page.locator(".slide.active")).to_have_attribute("id", "principal")
    page.locator("#prev").click()
    expect(page.locator(".slide.active")).to_have_attribute("id", "mcp")
    page.goto(f"{url}#tokens")
    expect(page.locator("#before-claims")).to_contain_text("/userinfo")
    expect(page.locator("#after-claims")).to_contain_text('"scope": "cart:write"')
    expect(page.locator("#after-claims")).to_contain_text("/agent.json")
    expect(page.locator(".token-grid")).not_to_contain_text('"act"')
    expect(page.locator("#proof-claims")).to_contain_text("ES256")
    for width, height in [(1280, 720), (390, 844)]:
        page.set_viewport_size({"width": width, "height": height})
        page.wait_for_function("""() => {
            const stage = document.querySelector(".deck-stage").getBoundingClientRect();
            return stage.width <= innerWidth + 1 && stage.height <= innerHeight + 1;
        }""")
        stage = page.locator(".deck-stage").bounding_box()
        assert abs(stage["width"] / stage["height"] - 16 / 9) < 0.01
        assert stage["width"] <= width + 1 and stage["height"] <= height + 1
    if shots:
        page.screenshot(path=shots / "qa-phone.png")
    page.set_viewport_size({"width": 1920, "height": 1080})
    assert page.goto(f"{url}broll/").ok
    expect(page.get_by_role("heading", name="B-roll.")).to_be_visible()
    page.evaluate("document.fonts.ready")
    if shots:
        page.screenshot(path=shots / "broll-index.png")
    for diagram, label, cards in [("mcp", "06 / Poppy + MCP", 3),
                                   ("agent-principal", "07 / Agents as Principals", 2)]:
        page.get_by_role("link", name=label, exact=True).click()
        expect(page).to_have_url(f"{url}broll/{diagram}.html")
        page.wait_for_load_state()
        check_diagram(page.locator("main object"), cards)
        assert page.locator("main").bounding_box()["height"] == 1080
        page.evaluate("document.fonts.ready")
        if shots:
            page.screenshot(path=shots / f"broll-{diagram}.png")
        page.go_back()
    assert page.request.get(f"{url}assets/og.png").ok
    assert not errors, errors
    print("PASS: 8 slides, 3 b-roll pages, diagram fonts and text fit, slide navigation, timed notes, redacted claims, and 16:9 scaling")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("google-chrome"))
        check_deck(browser, args.url.rstrip("/") + "/", args.screenshots)
