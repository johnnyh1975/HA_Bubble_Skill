"""Starting, changing, leaving. Nothing may stay behind."""
from conftest import CLOCK, DASH, bubble, button, dashboard

VARS = "() => ['bar', 'width', 'space'].map((v) => window.leftRoot.style.getPropertyValue('--bubble-rail-' + v)).concat(window.leftRoot.style.getPropertyValue('--bubble-content-inline-start')).join('')"
COUNT = """() => { const c = document.querySelector('home-assistant').hass.connection, was = c.subscribeMessage; window.subs = 0;
  c.subscribeMessage = function (cb, msg, ...r) { const p = was.call(this, cb, msg, ...r); if (msg.type !== 'render_template') return p; window.subs++; return p.then((f) => () => { window.subs--; return f(); }); }; }"""


def test_settings_change_live(rail):
    r = rail("desktop", {"hide_ha_sidebar": True}); r.save(dashboard({"hide_ha_sidebar": True, "width": 400})); s = r.see(1500)
    assert s["rails"] == 1 and s["panel"][2] == 400


def test_unrelated_change_keeps_the_rail(rail):
    r = rail("desktop"); r.page.evaluate("() => { window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').same = true; }")
    config = dashboard(); config["views"][1]["title"] = "Anders"; r.save(config); r.see(1500)
    assert r.page.evaluate("() => window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').same")


def test_removing_the_popup_cleans_up(rail):
    r = rail("desktop", {"hide_header": ["desktop"], "messages": "Eins"}); r.page.evaluate("() => { window.leftRoot = window.bubbleRail.root; }")
    r.save(dashboard(pop=False)); s = r.see(1800)
    assert s["rails"] == 0 and s["header"] > 0 and s["view"][0] == 256 and s["bar"], "back to the plain dashboard"
    assert r.page.evaluate(VARS) == ""


def test_switched_off_for_the_popup(rail):
    s = rail("desktop", modules=["!bubble_rail"]).see(); assert s["rails"] == 0 and s["bar"]


def test_other_dashboards_are_left_alone(rail):
    r = rail("desktop"); r.save(dashboard(pop=False), "rail-other"); r.go("/rail-other/home"); s = r.see(2500)
    assert s["rails"] == 0 and s["bar"] and s["view"][0] == 256
    r.go("home"); assert r.see(2500)["rails"] == 1


def test_two_dashboards_each_with_a_rail(rail):
    r = rail("desktop"); r.save(dashboard({"width": 400}, bar=None), "rail-other"); r.go("/rail-other/home"); s = r.see(2500)
    assert s["rails"] == 1 and s["panel"][2] - s["panel"][0] == 392 and s["cards"] == 5


def test_view_without_bubble_card(rail):
    r = rail("desktop"); r.go("leer"); assert r.see()["panel"], "stays when reached from another view"
    r.open("leer", wait=False); assert r.see(2500)["rails"] == 0, "documented: needs a Bubble Card to start"


def test_first_of_two_popups_counts(rail):
    config = dashboard({"width": 300}); config["views"][1]["sections"][0]["cards"].append(bubble(card_type="pop-up", hash="#sidebar", cards=[], bubble_rail={"width": 500}))
    s = rail("desktop", config=config).see(); assert s["rails"] == 1 and s["panel"][2] - s["panel"][0] == 292


def test_edit_mode(rail):
    r = rail("desktop"); r.open("home?edit=1"); s = r.see(2000)
    assert s["rails"] == 1 and s["panel"] and s["bar"], "the floating bar can be edited"
    r = rail("phone", {"messages": "Eins"}); r.open("home?edit=1"); assert not r.see(2000)["bell"]


def test_template_subscription_ends(rail):
    r = rail("desktop", {}); r.page.evaluate(COUNT)
    for i in range(3): r.save(dashboard({"messages": f"Nr {i}"})); r.see(1200)
    assert r.page.evaluate("window.subs") == 1, "one, not one per change"
    r.go("/config"); r.see(2500); assert r.page.evaluate("window.subs") == 0, "gone with the dashboard"


def test_listeners_do_not_pile_up(rail):
    r = rail("desktop"); r.page.evaluate("""() => { window.n = 0; const a = window.addEventListener, d = window.removeEventListener, mine = ['resize', 'keydown', 'pointerdown', 'hashchange'];
      window.addEventListener = function (t, ...x) { if (mine.includes(t) && /bubble-rail|sink|apply|paint/.test(String(x[0]))) window.n++; return a.call(this, t, ...x); };
      window.removeEventListener = function (t, ...x) { if (mine.includes(t) && /bubble-rail|sink|apply|paint/.test(String(x[0]))) window.n--; return d.call(this, t, ...x); }; }""")
    r.save(dashboard({"width": 301})); r.see(1000); first = r.page.evaluate("window.n")
    for w in (302, 303, 304): r.save(dashboard({"width": w})); r.see(900)
    assert r.page.evaluate("window.n") == first


def test_survives_a_lost_connection(rail):
    r = rail("desktop", {"messages": "{{ states('light.bed_light') }}"}); r.page.evaluate("() => document.querySelector('home-assistant').hass.connection.reconnect(true)")
    r.page.wait_for_function("() => document.querySelector('home-assistant').hass.connected"); r.page.wait_for_timeout(2500)
    r.service("light.turn_on", "light.bed_light"); assert r.see()["messages"][0][1] == "on"
    r.service("light.turn_off", "light.bed_light"); assert r.see()["messages"][0][1] == "off"
    assert r.see()["rails"] == 1


def test_plain_dashboard_keeps_its_own_bar_css(rail):
    config = dashboard(pop=False); hide = ".horizontal-buttons-stack-card { display: none !important; }"
    for v in config["views"]:
        for c in v["cards"] if "cards" in v else [c for s in v["sections"] for c in s["cards"]]:
            if c.get("card_type") == "horizontal-buttons-stack": c["styles"] = hide
    assert not rail("desktop", config=config).see().get("bar")


def test_excluded_popup_does_not_block_the_next(rail):
    config = dashboard({"width": 300}); config["views"].insert(0, {"title": "Vorne", "path": "vorne", "cards": [bubble(card_type="pop-up", hash="#sidebar", modules=["!bubble_rail"], cards=[])]})
    s = rail("desktop", config=config).see(); assert s["rails"] == 1 and s["panel"][2] - s["panel"][0] == 292


def test_leaving_right_after_a_change(rail):
    """A timer of the replaced rail must not hide Home Assistant's sidebar again."""
    r = rail("desktop", {"hide_ha_sidebar": True})
    r.page.evaluate("""() => { const old = window.bubbleRail; window.dispatchEvent(new CustomEvent('location-changed')); old.destroy(); window.bubbleRail = null; }"""); r.page.wait_for_timeout(300)
    r.go("/config"); assert r.see(1500)["haSidebar"]


def test_new_module_version_replaces_the_running_rail(rail):
    r = rail("desktop"); r.page.evaluate("() => { window.bubbleRail.version = 'old'; window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').old = true; }")
    r.service("light.turn_on", "light.bed_light"); s = r.see(1200); r.service("light.turn_off", "light.bed_light")
    assert s["rails"] == 1 and not r.page.evaluate("() => window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').old")
