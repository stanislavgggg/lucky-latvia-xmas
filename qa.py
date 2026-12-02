import sys, json
from playwright.sync_api import sync_playwright
BASE = "http://localhost:4180/"
OUT = "/workspace/xmas-lv-landing/docs/shots/"
errs = []
def run(p, vp=(390, 844), name="m", shots=True, reduced="no-preference", age="yes", i="casino", w="bonus"):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=2, locale="lv-LV", reduced_motion=reduced, has_touch=False)
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append((name, m.type, m.text)) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append((name, "pageerror", str(e))))
    pg.goto(BASE + "?utm_source=fb", wait_until="networkidle"); pg.wait_for_timeout(1200)
    S = lambda s: pg.screenshot(path=OUT + f"{name}-{s}.png") if shots else None
    ov = lambda tag: print(name, tag, "overflow:", pg.evaluate("document.documentElement.scrollWidth"), ">", pg.evaluate("innerWidth"))
    S("01-intro"); ov("intro")
    pg.click("#startBtn", force=True)
    pg.wait_for_selector('.chip[data-v="yes"]', timeout=20000); pg.wait_for_timeout(500); S("02-chat-age"); ov("age")
    pg.click(f'.chip[data-v="{age}"]', force=True)
    if age == "no":
        pg.wait_for_function("document.body.dataset.end==='underage'", timeout=10000); pg.wait_for_timeout(600); S("02b-underage")
        print(name, "sticky:", pg.evaluate("document.body.classList.contains('has-sticky')")); b.close(); return
    pg.wait_for_selector(f'.chip[data-v="{i}"]', timeout=20000); pg.wait_for_timeout(500); S("03-chat-q1"); ov("q1")
    pg.click(f'.chip[data-v="{i}"]', force=True)
    pg.wait_for_selector(f'.chip[data-v="{w}"]', timeout=20000); pg.wait_for_timeout(700); S("04-chat-q2-sticky"); ov("q2")
    pg.click(f'.chip[data-v="{w}"]', force=True)
    pg.wait_for_selector(".gift", state="visible", timeout=20000); pg.wait_for_timeout(900); S("05-gift-choice"); ov("gift")
    pg.click('.gift[data-i="1"]', force=True); pg.wait_for_timeout(500); S("06-gift-shake")
    pg.wait_for_timeout(950); S("07-gift-burst")
    pg.wait_for_selector("#reveal.on", timeout=10000); pg.wait_for_timeout(1700); S("08-gift-opened-cta"); ov("reveal")
    if shots:
        pg.evaluate("window.scrollTo(0,520)"); pg.wait_for_timeout(500); S("08b-reveal-scrolled")
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
        pg.screenshot(path=OUT + f"{name}-09-reveal-full.png", full_page=True)
    info = pg.evaluate("({href:document.getElementById('mainCta').href, perks:[...document.querySelectorAll('#perks li span:last-child')].map(e=>e.textContent), sticky:document.getElementById('sticky').className, dl:window.dataLayer.map(x=>x.event)})")
    print(name, json.dumps(info, ensure_ascii=False))
    b.close()
with sync_playwright() as p:
    run(p, name="m390")
    run(p, name="m390-sport-tips", i="sport", w="tips", shots=False)
    run(p, vp=(390, 844), name="m390-no", age="no")
    run(p, vp=(360, 640), name="s360", shots=False, i="both", w="spins")
    run(p, vp=(1440, 900), name="desk", shots=False)
    run(p, name="reduced", reduced="reduce", shots=False)
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
