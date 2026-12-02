import sys, json
from playwright.sync_api import sync_playwright
BASE = "http://localhost:4180/"
OUT = "/workspace/xmas-lv-landing/docs/shots/"
errs = []

def vis_tg(pg):
    return pg.evaluate("""() => {
      const stickyOn = document.body.classList.contains('has-sticky');
      return {
        hasSticky: stickyOn,
        stickyCls: (document.getElementById('sticky')||{}).className || '',
        visible: [...document.querySelectorAll('a[href*="t.me"]')].filter(a => {
          const st=getComputedStyle(a), r=a.getBoundingClientRect();
          const wrap=a.closest('.sticky');
          if (wrap && (!stickyOn || wrap.classList.contains('hide'))) return false;
          return st.display!=='none' && st.visibility!=='hidden' && parseFloat(st.opacity)!==0 && r.width>0 && r.height>0 && r.bottom>0 && r.top<innerHeight;
        }).map(a=>a.id||a.href)
      };
    }""")
def run(p, vp=(390, 844), name="m", shots=True, reduced="no-preference", age="yes", i="casino", w="bonus"):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=2, locale="lv-LV", reduced_motion=reduced, has_touch=False)
    pg = ctx.new_page()
    pg.on("console", lambda m: errs.append((name, m.type, m.text)) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append((name, "pageerror", str(e))))
    fb_net = []
    pg.on("request", lambda r: fb_net.append(r.url) if ("facebook" in r.url or "fbevents" in r.url or "fbcdn" in r.url) else None)
    pg.goto(BASE + "?utm_source=fb", wait_until="networkidle"); pg.wait_for_timeout(1500)
    S = lambda s: pg.screenshot(path=OUT + f"{name}-{s}.png") if shots else None
    ov = lambda tag: print(name, tag, "overflow:", pg.evaluate("document.documentElement.scrollWidth"), ">", pg.evaluate("innerWidth"))
    if name in ("m390", "s360", "desk"):
        pix = pg.evaluate("""() => {
          const scripts=[...document.scripts].map(s=>s.src).filter(s=>/fbevents|connect\.facebook\.net/.test(s));
          const fbqOn=typeof window.fbq==='function';
          return {fbqOn, loaded:!!(window.fbq&&fbq.loaded), version:window.fbq&&fbq.version, scripts, pixelId: (window.CONFIG&&CONFIG.PIXEL_ID)||null};
        }""")
        print(name, "PIXEL", json.dumps({"eval": pix, "net": [u for u in fb_net if "fbevents" in u or "/tr" in u or "facebook.com" in u][:12]}, ensure_ascii=False))
        S("01-intro")
    else:
        S("01-intro")
    ov("intro")
    pg.click("#startBtn", force=True)
    pg.wait_for_selector('.chip[data-v="yes"]', timeout=20000); pg.wait_for_timeout(500); S("02-chat-age"); ov("age"); print(name, "TG-age", vis_tg(pg))
    pg.click(f'.chip[data-v="{age}"]', force=True)
    if age == "no":
        pg.wait_for_function("document.body.dataset.end==='underage'", timeout=10000); pg.wait_for_timeout(600); S("02b-underage")
        print(name, "sticky:", pg.evaluate("document.body.classList.contains('has-sticky')")); b.close(); return
    pg.wait_for_selector(f'.chip[data-v="{i}"]', timeout=20000); pg.wait_for_timeout(500); S("03-chat-q1"); ov("q1")
    pg.click(f'.chip[data-v="{i}"]', force=True)
    pg.wait_for_selector(f'.chip[data-v="{w}"]', timeout=20000); pg.wait_for_timeout(700); S("04-chat-q2"); ov("q2"); print(name, "TG-q2", vis_tg(pg))
    pg.click(f'.chip[data-v="{w}"]', force=True)
    pg.wait_for_selector(".gift", state="visible", timeout=20000); pg.wait_for_timeout(900); S("05-gift-choice"); ov("gift"); print(name, "TG-gift", vis_tg(pg))
    pg.click('.gift[data-i="1"]', force=True); pg.wait_for_timeout(500); S("06-gift-shake")
    pg.wait_for_timeout(950); S("07-gift-burst")
    pg.wait_for_selector("#reveal.on", timeout=10000); pg.wait_for_timeout(1700); S("08-gift-opened-cta"); ov("reveal"); print(name, "TG-reveal", vis_tg(pg))
    if shots:
        pg.evaluate("window.scrollTo(0,520)"); pg.wait_for_timeout(500); S("08b-reveal-scrolled")
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
        pg.screenshot(path=OUT + f"{name}-09-reveal-full.png", full_page=True)
    info = pg.evaluate("({href:document.getElementById('mainCta').href, perks:[...document.querySelectorAll('#perks li span:last-child')].map(e=>e.textContent), sticky:document.getElementById('sticky').className, dl:window.dataLayer.map(x=>x.event)})")
    if name == "m390":
        lead = pg.evaluate("""() => {
          const o = window.fbq, calls = [];
          if (typeof o !== 'function') return {error:'no fbq'};
          window.fbq = function(){ calls.push(Array.from(arguments)); return o.apply(this, arguments); };
          try { Object.assign(window.fbq, o); } catch(e) {}
          document.getElementById('mainCta').dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true}));
          return {calls, netHint: true};
        }""")
        print(name, "LEAD", json.dumps(lead, ensure_ascii=False))
        print(name, "PIXEL_NET_AFTER_CTA", json.dumps([u for u in fb_net if "facebook" in u or "fbevents" in u][-8:], ensure_ascii=False))
    print(name, json.dumps(info, ensure_ascii=False))
    b.close()
with sync_playwright() as p:
    run(p, name="m390")
    run(p, name="m390-sport-tips", i="sport", w="tips", shots=False)
    run(p, vp=(390, 844), name="m390-no", age="no")
    run(p, vp=(360, 640), name="s360", i="both", w="spins")
    run(p, vp=(1440, 900), name="desk")
    run(p, name="reduced", reduced="reduce", shots=False)
print("ERRORS:", json.dumps(errs, ensure_ascii=False))
