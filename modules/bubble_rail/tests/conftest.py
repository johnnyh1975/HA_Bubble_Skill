"""Runs Bubble Rail in a real Home Assistant with the real Bubble Card.

A throw-away instance is created per run: onboarded through the API, with demo
devices, Bubble Card, Bubble Card Tools and the module file from this folder.
See README.md for the environment variables.
"""
import contextlib, json, os, pathlib, shutil, socket, subprocess, sys, time, urllib.parse, urllib.request

import pytest
import yaml
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
MODULE = HERE.parent / "bubble_rail.yaml"
CACHE = pathlib.Path(os.environ.get("RAIL_TEST_CACHE", HERE / ".cache"))
HASS = os.environ.get("RAIL_HASS", str(CACHE / "venv/bin/hass"))
CARD = pathlib.Path(os.environ.get("RAIL_BUBBLE_CARD", CACHE / "bubble-card/dist"))
TOOLS = pathlib.Path(os.environ.get("RAIL_BUBBLE_TOOLS", CACHE / "bubble-card-tools"))
CHROME = os.environ.get("RAIL_CHROME")
ENGINE = os.environ.get("RAIL_BROWSER", "chromium")  # or firefox, webkit
LIGHTS = ["light.bed_light", "light.ceiling_lights", "light.kitchen_lights", "light.office_rgbw_lights"]
DASH = "rail-test"


# ---------- Home Assistant ----------
def http(url, data=None, token=None, form=False):
    body = None if data is None else (urllib.parse.urlencode(data) if form else json.dumps(data)).encode()
    head = {"Content-Type": "application/x-www-form-urlencoded" if form else "application/json"}
    if token: head["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, body, head), timeout=30) as r:
        return json.loads(r.read() or b"null")


@pytest.fixture(scope="session")
def hass(tmp_path_factory):
    if not pathlib.Path(HASS).exists(): pytest.skip("No Home Assistant, run tests/setup.sh first")
    conf = tmp_path_factory.mktemp("hass")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    base = f"http://localhost:{port}"
    shutil.copytree(CARD, conf / "www")
    shutil.copytree(TOOLS / "custom_components", conf / "custom_components")
    (conf / "bubble_card/modules").mkdir(parents=True)
    shutil.copy(MODULE, conf / "bubble_card/modules")
    (conf / "configuration.yaml").write_text(f"""
homeassistant: {{name: Rail, latitude: 49.45, longitude: 11.08, elevation: 300, unit_system: metric, time_zone: Europe/Berlin, country: DE}}
http: {{server_port: {port}}}
frontend:
demo:
lovelace:
  resource_mode: yaml
  resources: [{{url: /local/bubble-card.js, type: module}}]
logger: {{default: warning}}
""")
    log = open(conf / "run.log", "w")
    proc = None

    def start():
        nonlocal proc
        proc = subprocess.Popen([HASS, "-c", str(conf)], stdout=log, stderr=log)
        for _ in range(300):
            with contextlib.suppress(OSError):
                http(base + "/manifest.json"); return
            if proc.poll() is not None: break
            time.sleep(1)
        raise RuntimeError((conf / "run.log").read_text()[-3000:])

    def stop():
        proc.terminate()
        with contextlib.suppress(subprocess.TimeoutExpired): proc.wait(30)
        proc.kill()

    def devices(token):
        for _ in range(45):
            with contextlib.suppress(OSError):
                if http(f"{base}/api/states/{LIGHTS[1]}", token=token): return True
            time.sleep(1)

    try:
        start()
        client = base + "/"
        code = http(base + "/api/onboarding/users", {"client_id": client, "name": "Test", "username": "test", "password": "test-only", "language": "de"})["auth_code"]
        tok = http(base + "/auth/token", {"client_id": client, "grant_type": "authorization_code", "code": code}, form=True)
        for step, data in (("core_config", {}), ("analytics", {}), ("integration", {"client_id": client, "redirect_uri": client})):
            http(f"{base}/api/onboarding/{step}", data, tok["access_token"])
        flow = http(base + "/api/config/config_entries/flow", {"handler": "bubble_card_tools"}, tok["access_token"])
        if flow["type"] == "form": http(f"{base}/api/config/config_entries/flow/{flow['flow_id']}", {}, tok["access_token"])
        # The very first start fetches packages while it runs, the demo devices then need another one
        for _ in range(3):
            if devices(tok["access_token"]): break
            stop(); start()
        else: raise RuntimeError("no demo devices\n" + (conf / "run.log").read_text()[-3000:])
        for _ in range(180):  # modules are only there once everything has started
            if http(base + "/api/config", token=tok["access_token"])["state"] == "RUNNING": break
            time.sleep(1)
        tokens = {**tok, "hassUrl": base, "clientId": client, "expires": int((time.time() + tok["expires_in"]) * 1000)}
        yield {"base": base, "tokens": tokens}
    finally:
        if proc: stop()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--font-render-hinting=none", "--disable-lcd-text"]) if ENGINE == "chromium" else getattr(p, ENGINE).launch()
        yield b
        b.close()


# ---------- Dashboards ----------
def bubble(**k): return {"type": "custom:bubble-card", **k}
def button(entity="light.ceiling_lights", kind="switch", **k): return bubble(card_type="button", button_type=kind, entity=entity, **k)


CLOCK = {"type": "clock", "clock_style": "digital", "clock_size": "large"}
WEATHER = {"type": "weather-forecast", "entity": "weather.demo_weather_south", "forecast_type": "daily", "show_forecast": False}
BAR = {"1_name": "Home", "1_icon": "mdi:home", "1_link": f"/{DASH}/home", "2_name": "Licht", "2_icon": "mdi:lightbulb", "2_link": f"/{DASH}/licht",
       "3_name": "Wohnzimmer", "3_icon": "mdi:sofa", "3_link": "#wohnzimmer", "4_name": "Panel", "4_icon": "mdi:flash", "4_link": f"/{DASH}/panel"}


def dashboard(rail=None, cards=None, bar=BAR, pop=True, **pop_extra):
    """Views: home (sections), licht (sections), masonry, panel, leer (no Bubble Card)."""
    nav = [bubble(card_type="horizontal-buttons-stack", **bar)] if bar else []
    side = bubble(card_type="pop-up", hash="#sidebar", name="Seitenleiste", icon="mdi:dock-left",
                  cards=cards if cards is not None else [CLOCK, bubble(card_type="separator", name="Schnellzugriff", icon="mdi:star"), button(name="Deckenlicht"), button("light.bed_light", "slider", name="Bettlicht"), WEATHER], **pop_extra)
    if rail is not None: side["bubble_rail"] = rail
    room = bubble(card_type="pop-up", hash="#wohnzimmer", name="Wohnzimmer", icon="mdi:sofa", cards=[button()])
    area = lambda i: {"type": "grid", "cards": [{"type": "heading", "heading": f"Bereich {i}"}] + [button(e, "slider") for e in LIGHTS]}
    plain = lambda n: [{"type": "entities", "entities": LIGHTS} for _ in range(n)]
    return {"title": "Rail", "views": [
        {"title": "Home", "path": "home", "type": "sections", "max_columns": 3, "sections": [area(i) for i in range(6)] + [{"type": "grid", "cards": [room] + ([side] if pop else []) + nav}]},
        {"title": "Licht", "path": "licht", "type": "sections", "sections": [area(0), {"type": "grid", "cards": nav}]},
        {"title": "Masonry", "path": "masonry", "cards": plain(12) + nav},
        {"title": "Panel", "path": "panel", "type": "panel", "cards": [{"type": "vertical-stack", "cards": plain(6) + nav}]},
        {"title": "Leer", "path": "leer", "cards": plain(1)}]}


# ---------- Page ----------
SEE = """() => {
  const o = { rails: 0, active: [], cards: 0 }, todo = [document];
  const box = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return r.width && r.height && getComputedStyle(e).visibility !== 'hidden' ? [r.left, r.top, r.right, r.bottom].map((n) => Math.round(n)) : null; };
  const root = window.bubbleRail?.root;
  while (todo.length) {
    const at = todo.pop();
    for (const e of at.querySelectorAll('*')) {
      if (e.shadowRoot) todo.push(e.shadowRoot);
      if (e.id === 'bubble-rail') {
        const s = e.shadowRoot, q = (x) => s.querySelector(x);
        Object.assign(o, { rails: o.rails + 1, hidden: e.hidden, cls: [...e.classList].sort().join(' '), panel: box(q('.panel')), toggle: box(q('.toggle')), title: q('.toggle').title,
          expanded: q('.toggle').getAttribute('aria-expanded'), small: !!q('.panel.small'), cards: s.querySelectorAll('hui-card').length,
          weather: box(q('.foot hui-card')), messages: [...s.querySelectorAll('.messages li')].map((l) => [l.querySelector('ha-icon').getAttribute('icon'), l.textContent.trim()]),
          block: box(q('.messages')), bell: box(q('.bell')), bellCount: box(q('.bell .count')) && q('.bell .count').textContent, badge: box(q('.toggle .count')) && q('.toggle .count').textContent,
          order: [...s.querySelectorAll('.cards > hui-card')].map((c) => c.config.name ?? c.config.type) });
      }
      if (e.id === 'view') { const r = e.getBoundingClientRect(); o.view = [Math.round(r.left), Math.round(r.right)]; o.viewTop = getComputedStyle(e).paddingTop; }
      if (e.tagName === 'BUBBLE-CARD' && e.getAttribute('aria-current') === 'page') o.active.push(e.title);
      if (e.classList.contains('horizontal-buttons-stack-card')) o.bar = box(e);
      if (e.classList.contains('is-popup-opened')) o.popup = box(e);
      if (e.tagName === 'HA-SIDEBAR') o.haSidebar = !!e.offsetWidth;
      if (e.tagName === 'HUI-ROOT') o.header = e.shadowRoot.querySelector('.header')?.offsetHeight;
    }
  }
  o.url = location.pathname + location.hash;
  return o;
}"""


class Rail:
    """One browser page on the test dashboard."""
    def __init__(self, page, hass, cover):
        self.page, self.base, self.cover, self.errors = page, hass["base"], cover, []
        page.on("pageerror", lambda e: self.errors.append(str(e)))

    def confirm_http(self):
        """Home Assistant asks once whether the new port works, and would undo it otherwise."""
        self.page.evaluate("async () => { try { await document.querySelector('home-assistant').hass.callWS({ type: 'http/config/promote' }); } catch (e) {} }")

    def open(self, path="home", wait=True):
        self.cover.take()
        self.page.goto(path if path.startswith("http") else f"{self.base}/{DASH}/{path}" if not path.startswith("/") else self.base + path)
        self.page.wait_for_function("() => document.querySelector('home-assistant')?.hass?.connected")
        if wait: self.page.wait_for_function("() => window.bubbleRail?.root?.isConnected", timeout=60000)
        self.page.wait_for_timeout(900)
        return self

    def save(self, config, dash=DASH):
        self.page.evaluate("""async ([u, c]) => { const h = document.querySelector('home-assistant').hass;
          try { await h.callWS({ type: 'lovelace/dashboards/create', url_path: u, title: u, mode: 'storage', show_in_sidebar: false, require_admin: false }); } catch (e) {}
          await h.callWS({ type: 'lovelace/config/save', url_path: u, config: c }); }""", [dash, config])
        self.page.wait_for_timeout(700)

    def see(self, settle=450):
        self.page.wait_for_timeout(settle)
        return self.page.evaluate(SEE)

    def go(self, path):
        """Navigate inside Home Assistant, without a page load."""
        self.page.evaluate("(u) => { history.pushState(null, '', u); window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } })); }", path if path.startswith("/") else f"/{DASH}/{path}")
        self.page.wait_for_timeout(1200)

    def service(self, name, entity):
        domain, service = name.split(".")
        self.page.evaluate("([d, s, e]) => document.querySelector('home-assistant').hass.callService(d, s, { entity_id: e })", [domain, service, entity])
        self.page.wait_for_timeout(700)

    def state(self, entity): return self.page.evaluate("(e) => document.querySelector('home-assistant').hass.states[e].state", entity)
    def item(self, name): return self.page.locator(f'#bubble-rail bubble-card[title="{name}"]')
    @property
    def toggle(self): return self.page.locator("#bubble-rail .toggle")
    @property
    def bell(self): return self.page.locator("#bubble-rail .bell")


DEVICES = {"desktop": (1440, 900, False), "tablet": (1194, 834, True), "phone": (390, 844, True)}


@pytest.fixture
def rail(hass, browser, request):
    """rail(device or (w, h, touch), settings or None, **dashboard) opens a page on a fresh dashboard."""
    contexts, pages = [], []

    def make(device="desktop", settings=None, path="home", wait=True, config=None, scheme="light", language=None, **kw):
        w, h, touch = DEVICES[device] if isinstance(device, str) else device
        if touch and ENGINE == "firefox": pytest.skip("Playwright cannot emulate a touch device in Firefox")
        ctx = browser.new_context(viewport={"width": w, "height": h}, screen={"width": w, "height": h}, has_touch=touch, locale="de-DE", color_scheme=scheme,
                                  service_workers="block",  # it reloads the page once it is installed
                                  **({"is_mobile": True} if touch else {}))
        ctx.add_init_script(f"if (location.origin === {json.dumps(hass['base'])}) {{ localStorage.hassTokens = {json.dumps(json.dumps(hass['tokens']))}; {f'localStorage.selectedLanguage = JSON.stringify({json.dumps(language)});' if language else ''} }}")
        contexts.append(ctx)
        page = ctx.new_page()
        r = Rail(page, hass, coverage.attach(ctx, page))
        pages.append(r)
        r.open("/config/info", wait=False)
        if not hass.get("warm"):
            r.confirm_http(); r.save(dashboard()); r.open("home", wait=False); page.wait_for_timeout(5000); hass["warm"] = True
        r.save(config or dashboard(settings, **kw))
        return r.open(path, wait)

    yield make
    for r in pages: r.cover.take()
    for ctx in contexts: ctx.close()
    errors = [e for r in pages for e in r.errors if "Rail" in e or "bubble" in e.lower()]
    assert not errors, errors


# ---------- Coverage of main.js and i18n.js as Chrome executed them ----------
class Coverage:
    def __init__(self):
        self.code = yaml.safe_load(MODULE.read_text())["bubble_rail"]["code"].strip()
        self.hit = bytearray(len(self.code))

    def attach(self, ctx, page):
        if ENGINE != "chromium": return type("Page", (), {"take": lambda self: None})()
        cdp, sources = ctx.new_cdp_session(page), {}
        cdp.on("Debugger.scriptParsed", lambda e: sources.__setitem__(e["scriptId"], None) if not e.get("url") and e["length"] > len(self.code) else None)
        cdp.send("Debugger.enable"); cdp.send("Debugger.setSkipAllPauses", {"skip": True})
        cdp.send("Profiler.enable"); cdp.send("Profiler.startPreciseCoverage", {"callCount": True, "detailed": True})
        outer = self

        class Page:
            def take(self):
                with contextlib.suppress(Exception):
                    for script in cdp.send("Profiler.takePreciseCoverage")["result"]:
                        sid = script["scriptId"]
                        if sid not in sources: continue
                        if sources[sid] is None: sources[sid] = cdp.send("Debugger.getScriptSource", {"scriptId": sid})["scriptSource"].find(outer.code)
                        if sources[sid] >= 0: outer.add(script["functions"], sources[sid])
        return Page()

    def add(self, functions, start):
        seen = bytearray(len(self.code))
        ranges = sorted((r for f in functions for r in f["ranges"]), key=lambda r: (r["startOffset"], -r["endOffset"]))
        for r in ranges:
            a, b = max(0, r["startOffset"] - start), min(len(seen), r["endOffset"] - start)
            if b > a: seen[a:b] = bytes([1 if r["count"] else 0]) * (b - a)
        for i, v in enumerate(seen):
            if v: self.hit[i] = 1

    def report(self):
        missed, total, pos = [], 0, 0
        for n, line in enumerate(self.code.split("\n"), 1):
            text = line.strip()
            counts = text and not text.startswith(("//", "/*", "}", "]", ")")) and any(c.isalnum() for c in text)
            if counts:
                total += 1
                at = pos + len(line) - len(line.lstrip())
                if not all(self.hit[at:pos + len(line.rstrip())]): missed.append((n, text[:110]))
            pos += len(line) + 1
        return total, missed


coverage = Coverage()


notes = []


def pytest_terminal_summary(terminalreporter):
    for line in notes: terminalreporter.write_line(line)
    if not any(coverage.hit): return
    total, missed = coverage.report()
    terminalreporter.write_sep("-", f"Bubble Rail in Chrome: {100 * (total - len(missed)) / total:.1f} % of {total} code lines fully executed")
    for n, text in missed: terminalreporter.write_line(f"  {n:4}  {text}")
