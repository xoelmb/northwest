"""Browser interaction smoke test, deliberately no external image network."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
url=(ROOT/"docs"/"index.html").as_uri()
out=ROOT/"staging"/"browser-smoke"
out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(channel="chrome",headless=True)
    for width,height,label in [(1440,1000,"desktop"),(390,844,"mobile")]:
        context=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
        page=context.new_page()
        page.route("https://commons.wikimedia.org/**",lambda r:r.abort())
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url,wait_until="load")
        count=page.locator("#count")
        total=page.evaluate("window.NORTHWEST.work.length")
        expect(page.locator(".work")).to_have_count(total)
        expect(count).to_contain_text(f"{total} de {total}")
        expect(page.locator(".image-error").first).to_be_visible()
        page.locator("#search").fill("Avendano")
        expect(page.locator(".work").first).to_be_visible()
        assert 0<page.locator(".work").count()<total
        expect(page.get_by_role("button",name="Paisaje con gallega",exact=True)).to_be_visible()
        page.get_by_role("button",name="Paisaje con gallega",exact=True).click()
        expect(page.locator("#detail")).to_be_visible()
        expect(page.locator("#detail-title")).to_have_text("Paisaje con gallega")
        expect(page.locator("#detail-body").get_by_role("link",name="Fonte da imaxe")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("#detail")).not_to_be_visible()
        page.locator("#reset").click()
        expect(page.locator(".work")).to_have_count(total)
        page.locator("#visual").check()
        expect(page.locator(".work")).to_have_count(page.evaluate("new Set(window.NORTHWEST.image.map(i=>i.work_id)).size"))
        page.locator("#list").click()
        expect(page.locator("#works")).to_have_class("list-view")
        expect(page.locator("#list")).to_have_attribute("aria-pressed","true")
        page.locator("#grid").click()
        page.locator("#reset").click()
        page.locator("#gallery").click()
        expect(page.locator("#works")).to_have_class("gallery-view")
        expect(page.locator(".work")).to_have_count(page.evaluate("new Set(window.NORTHWEST.image.map(i=>i.work_id)).size"))
        page.locator("#artist").select_option("person:ovidio-murguia")
        expect(page.locator(".work")).to_have_count(5)
        page.locator("#reset").click()
        page.locator("#grid").click()
        expect(page.locator(".work")).to_have_count(total)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"),"Horizontal overflow"
        assert not errors,errors
        page.evaluate("window.scrollTo(0,0)")
        page.screenshot(path=str(out/(label+".png")),full_page=False)
        page.goto((ROOT/"docs"/"map.html").as_uri(),wait_until="load")
        expect(page.locator(".era")).to_have_count(page.evaluate("window.NORTHWEST_MAP.nodes.filter(n=>n.parent===\"northwest\").length"))
        page.locator("#map-search").fill("pintura barroca")
        expect(page.locator("#baroque-paint")).to_be_visible()
        expect(page.locator("#baroque-paint").locator(".leaf").filter(has_text="Santiago sedente")).to_be_visible()
        page.locator("#map-reset").click()
        page.locator("#map-filter").select_option("empty")
        assert page.locator(".topic").count()>0
        page.locator("#expand-all").click()
        expect(page.locator("#palaeo")).to_be_visible()
        page.locator("#collapse-all").click()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"),"Map horizontal overflow"
        assert not errors,errors
        context.close()
    browser.close()
print("Browser smoke: desktop and mobile interactions passed (network blocked).")
