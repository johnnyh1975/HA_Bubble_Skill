"""Position and look of the sidebar."""
import pytest
from conftest import CLOCK, WEATHER, bubble, button, dashboard

BENEATH = """() => {
  const rail = document.querySelector('home-assistant') && window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').shadowRoot, todo = [window.bubbleRail.root.shadowRoot.querySelector('#view')], bad = [];
  let seen = 0;
  const box = (e) => e.getBoundingClientRect(), hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0.5 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.5;
  const parts = ['.panel', '.toggle'].map((q) => [q, box(rail.querySelector(q))]);
  while (todo.length) {
    for (const e of todo.pop().querySelectorAll('*')) {
      if (e.shadowRoot) todo.push(e.shadowRoot);
      if (e.tagName !== 'HA-CARD' || e.closest('.bubble-pop-up') || !box(e).width || !box(e).height) continue;
      seen++;
      for (const [q, b] of parts) if (hit(box(e), b)) bad.push(q);
    }
  }
  return [seen, bad];
}"""


@pytest.mark.parametrize("device", ["desktop", "tablet"])
@pytest.mark.parametrize("view", ["home", "masonry", "panel"])
def test_nothing_lies_beneath(rail, device, view):
    r = rail(device, path=view)
    for _ in range(2):
        for y in (0, 400):
            r.page.evaluate(f"scrollTo(0, {y})"); r.page.wait_for_timeout(200)
            seen, bad = r.page.evaluate(BENEATH)
            assert seen > 3 and not bad
        r.page.evaluate("scrollTo(0, 0)"); r.toggle.click(); r.page.wait_for_timeout(500)


def test_page_keeps_its_place_when_views_change(rail):
    r = rail("desktop"); at_home = r.see()["view"]
    r.go("masonry"); assert r.see()["view"][0] == at_home[0] + 16, "the arrow gets its own room"
    r.go("home"); assert r.see()["view"] == at_home


def test_views_without_path_use_their_number(rail):
    config = dashboard()
    for v in config["views"]: v.pop("path")
    r = rail("desktop", config=config, path="0"); sections = r.see()["view"][0]
    r.go("2"); assert r.see()["view"][0] == sections + 16


@pytest.mark.parametrize("width,want", [(None, 280), (400, 400), (-5, 280), ("x", 280)])
def test_width(rail, width, want):
    s = rail("desktop", {"width": width, "hide_ha_sidebar": True} if width is not None else {"hide_ha_sidebar": True}).see()
    assert s["panel"][2] == want


def test_weather_is_centered_at_the_bottom_however_long_the_rail(rail):
    for count in (1, 25):
        s = rail("desktop", cards=[WEATHER] + [button(name=f"L{i}") for i in range(count)]).see(1500)
        assert 0 <= s["panel"][3] - s["weather"][3] <= 16
        assert abs((s["weather"][0] + s["weather"][2]) - (s["panel"][0] + s["panel"][2])) <= 2


def test_forecast_shows_the_days_that_fit(rail):
    days = "() => { const c = window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').shadowRoot.querySelector('.foot hui-card'); return c.config.forecast_slots; }"
    card = {**WEATHER, "show_forecast": True}
    assert rail("desktop", cards=[card]).page.evaluate(days) == 3
    assert rail("desktop", {"width": 420}, cards=[card]).page.evaluate(days) == 5
    assert rail("desktop", cards=[{**card, "forecast_slots": 2}]).page.evaluate(days) == 2


def test_collapsed_hides_wide_cards_and_names(rail):
    r = rail("tablet"); s = r.see()
    assert s["panel"][2] - s["panel"][0] == 72 and s["title"] == "Ausklappen" and s["expanded"] == "false"
    assert not r.page.locator("#bubble-rail hui-clock-card").is_visible()
    assert not r.item("Deckenlicht").locator(".bubble-name-container").is_visible()
    assert r.item("Deckenlicht").locator(".bubble-main-icon").is_visible()
    r.toggle.tap(); s = r.see()
    assert s["title"] == "Einklappen" and s["expanded"] == "true"
    assert r.page.locator("#bubble-rail hui-clock-card").is_visible()


def test_popup_opens_beside_the_rail(rail):
    r = rail("desktop"); r.item("Wohnzimmer").click(); s = r.see(1500)
    assert s["popup"][0] >= s["panel"][2] and s["active"] == ["Wohnzimmer"]
    middle = (s["popup"][0] + s["popup"][2]) / 2
    assert abs(middle - (s["view"][0] + s["view"][1]) / 2) <= 6, "centered on what is left of the page"


@pytest.mark.parametrize("value", ["primary", "#123456", "red; } * { display: none"])
def test_background(rail, value):
    r = rail("desktop", {"background": value})
    color = r.page.evaluate("() => getComputedStyle(window.bubbleRail.root.shadowRoot.querySelector('#bubble-rail').shadowRoot.querySelector('.panel')).backgroundColor")
    if value == "#123456": assert color == "rgb(18, 52, 86)"
    if value == "primary": assert color == r.page.evaluate("() => { const e = document.createElement('i'); e.style.color = 'var(--primary-color)'; document.querySelector('home-assistant').shadowRoot.append(e); const c = getComputedStyle(e).color; e.remove(); return c; }")
    assert r.see()["panel"], "a broken value cannot break the page"


def test_right_to_left(rail):
    r = rail("desktop", language="he"); s = r.see()
    assert s["panel"][0] >= s["view"][1] - 1, "rail on the right, page on the left"
    r.toggle.click(); s = r.see(); assert s["small"] and s["toggle"][0] >= s["view"][1] - 16


def test_dark(rail): assert rail("desktop", scheme="dark").see()["panel"]


@pytest.mark.parametrize("width", [600, 768, 1024, 1280])
def test_nothing_beneath_on_any_tablet_width(rail, width):
    r = rail((width, 1000, True)); assert r.see()["panel"]
    for _ in range(2):
        seen, bad = r.page.evaluate(BENEATH); assert seen > 3 and not bad
        r.toggle.tap(); r.page.wait_for_timeout(500)


@pytest.mark.parametrize("device", [(1440, 900, False), (600, 1000, True)])
@pytest.mark.parametrize("view", [0, 2])
def test_footer_of_sub_buttons_starts_beside_the_arrow(rail, device, view):
    footer = bubble(card_type="sub-buttons", footer_mode=True, footer_full_width=True, sub_button={"main": [], "bottom": [{"name": "Eins", "icon": "mdi:home", "show_name": True}]})
    config = dashboard({"hide_ha_sidebar": True}); v = config["views"][view]; (v["sections"][-1]["cards"] if "sections" in v else v["cards"]).append(footer)
    r = rail(device, config=config, path=v["path"]); s = r.see(1200)
    left, right = r.page.evaluate("() => { const t = [document]; while (t.length) for (const e of t.pop().querySelectorAll('*')) { if (e.shadowRoot) t.push(e.shadowRoot); if (e.matches('ha-card.footer-mode')) { const b = e.getBoundingClientRect(); return [b.left, b.right]; } } }")
    assert left >= s["toggle"][2] and right <= device[0]


def test_view_type_change_moves_the_page(rail):
    r = rail("desktop", path="masonry"); before = r.see()["view"][0]
    config = dashboard(); config["views"][2] = {**config["views"][1], "path": "masonry"}; r.save(config)
    assert r.see(1500)["view"][0] == before - 16
