"""Floating button on chosen views, header, Home Assistant's sidebar."""
import pytest
from conftest import DASH, dashboard


@pytest.mark.parametrize("device", ["desktop", "tablet"])
def test_floating_button_raises_and_lowers(rail, device):
    r = rail(device, {"float_on": ["licht"], "hide_ha_sidebar": True}, path="licht"); w = r.page.viewport_size["width"]
    s = r.see(); assert s["panel"] is None and s["view"] == [0, w] and s["title"] == "Ausklappen"
    assert s["toggle"][2] - s["toggle"][0] >= 48
    r.toggle.click(); s = r.see(); assert s["panel"] and s["view"] == [0, w] and not s["small"] and s["expanded"] == "true"
    r.toggle.click(); assert r.see()["panel"] is None
    r.toggle.click(); r.see(); r.page.mouse.click(w - 150, 500); assert r.see()["panel"] is None, "tap beside it"
    r.toggle.click(); r.see(); r.page.keyboard.press("Escape"); assert r.see()["panel"] is None
    r.toggle.click(); r.see(); r.item("Home").click(); s = r.see(1200)
    assert s["cls"] == "" and s["view"][0] > 0, "fixed again on other views"
    r.item("Licht").click(); assert r.see(1200)["panel"] is None


def test_page_beneath_the_floating_button_stays_usable(rail):
    r = rail("desktop", {"float_on": ["licht"], "hide_ha_sidebar": True}, path="licht")
    assert r.page.evaluate("() => { let e = document.elementFromPoint(140, 300), n; while ((n = e?.shadowRoot?.elementFromPoint(140, 300)) && n !== e) e = n; return e.id; }") != "bubble-rail"


@pytest.mark.parametrize("value", [["1"], [1], f"/{DASH}/licht", "licht"])
def test_float_accepts_number_path_and_text(rail, value):
    assert rail("desktop", {"float_on": value}, path="licht").see()["cls"] == "float"


def test_hidden_rail_cannot_be_reached_by_keyboard(rail):
    r = rail("desktop", {"float_on": ["licht"]}, path="licht")
    assert r.page.evaluate("() => getComputedStyle(window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').shadowRoot.querySelector('.panel')).visibility") == "hidden"


@pytest.mark.parametrize("device", ["desktop", "tablet", "phone"])
def test_header_only_goes_where_chosen(rail, device):
    s = rail(device, {"hide_header": [device]}).see(); assert s["header"] == 0 and s["viewTop"] == "0px"
    if device != "phone": assert s["panel"][1] == 8
    s = rail(device, {"hide_header": [d for d in ("desktop", "tablet", "phone") if d != device]}).see(); assert s["header"] > 0


def test_header_returns_for_editing_and_elsewhere(rail):
    r = rail("desktop", {"hide_header": ["desktop"]}); r.save(dashboard(), "rail-other")
    r.open("home?edit=1"); assert r.see(1500)["header"] > 0
    r.open("home"); assert r.see()["header"] == 0
    r.go("/rail-other/home"); s = r.see(2500); assert s["header"] > 0


def test_ha_sidebar_goes_and_returns(rail):
    r = rail("desktop", {"hide_ha_sidebar": True}); s = r.see(); assert not s["haSidebar"] and s["panel"][0] == 8
    r.go("/config"); s = r.see(1500); assert s["haSidebar"] and s["rails"] == 0
    r.go("home"); s = r.see(2500); assert not s["haSidebar"] and s["rails"] == 1
    r.save(dashboard({})); assert r.see(1500)["haSidebar"]


def test_ha_sidebar_stays_with_the_floating_bar(rail):
    assert rail("desktop", {"hide_ha_sidebar": True, "desktop": "bar"}).see()["haSidebar"]


def test_edit_mode_header_is_complete(rail):
    height = "() => { const h = window.bubbleRail.root.shadowRoot; return [h.querySelector('.toolbar').offsetHeight, Math.round(h.querySelector('.header').getBoundingClientRect().top)]; }"
    r = rail("desktop"); r.open("home?edit=1"); r.page.wait_for_timeout(1500); want = r.page.evaluate(height)
    r.save(dashboard({"hide_header": ["desktop"]})); r.open("home?edit=1"); r.page.wait_for_timeout(1500)
    assert r.page.evaluate(height) == want and want[0] > 40
    r.page.get_by_text("Fertig", exact=True).first.click(); assert r.see(1500)["header"] == 0


def test_ha_sidebar_stays_away_after_the_panel_was_parked(rail):
    """Home Assistant detaches a panel after five minutes in the background."""
    r = rail("desktop", {"hide_ha_sidebar": True})
    r.page.evaluate("() => { const p = document.querySelector('home-assistant').shadowRoot.querySelector('home-assistant-main').shadowRoot.querySelector('partial-panel-resolver'); window.parked = [p, p.firstElementChild]; p.removeChild(p.firstElementChild); }")
    r.service("light.turn_on", "light.bed_light"); assert r.see()["haSidebar"], "back while the dashboard is gone"
    r.page.evaluate("() => window.parked[0].append(window.parked[1])")
    r.service("light.turn_off", "light.bed_light"); s = r.see(); assert not s["haSidebar"] and s["panel"][0] == 8


@pytest.mark.parametrize("path,chosen,floats", [("küche", "küche", True), ("küche", "home", False), ("2024", "2024", True), ("2024", "home", False), ("home", "küche", False)])
def test_view_lookup(rail, path, chosen, floats):
    config = dashboard({"float_on": [chosen]}); config["views"][1]["path"] = path if path != "home" else "küche"
    r = rail("desktop", config=config, path=path); assert (r.see()["cls"] == "float") is floats


def test_umlaut_page_is_marked_as_open(rail):
    config = dashboard(bar={"1_name": "Home", "1_link": f"/{DASH}/home", "2_name": "Küche", "2_link": f"/{DASH}/küche"}); config["views"][1]["path"] = "küche"
    r = rail("desktop", config=config); r.item("Küche").click(); assert r.see(1200)["active"] == ["Küche"]


def test_escape_returns_to_the_button(rail):
    r = rail("desktop", {"float_on": ["licht"]}, path="licht"); focus = "() => window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').shadowRoot.activeElement?.className"
    r.toggle.focus(); r.page.keyboard.press("Enter"); assert r.see()["panel"]
    r.item("Home").focus(); r.page.keyboard.press("Escape"); assert r.see()["panel"] is None
    assert r.page.evaluate(focus) == "toggle"
