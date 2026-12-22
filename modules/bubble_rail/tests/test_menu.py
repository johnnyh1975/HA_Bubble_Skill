"""Menu from the floating bar, and the cards of the pop-up."""
import pytest
from conftest import BAR, DASH, button

MENU = ["Home", "Licht", "Wohnzimmer", "Panel"]


@pytest.mark.parametrize("where,start", [(None, 1), ("first", 1), ("top", 0), ("bottom", 4), ("none", None)])
def test_position(rail, where, start):
    order = rail("desktop", {"menu": where} if where else None).see()["order"]
    if start is None: assert not set(MENU) & set(order)
    else: assert order[start:start + 4] == MENU


def test_without_a_floating_bar(rail):
    s = rail("desktop", bar=None).see()
    assert s["cards"] == 5 and s["panel"]


def test_without_cards(rail): assert rail("desktop", cards=[]).see()["order"] == MENU


def test_bar_buttons_without_name_or_icon(rail):
    r = rail("desktop", bar={"1_link": f"/{DASH}/home", "2_name": "Nur Name", "2_link": f"/{DASH}/licht", "3_icon": "mdi:sofa", "3_link": "#wohnzimmer"})
    assert len([o for o in r.see()["order"] if o in (" ", "Nur Name")]) == 3


@pytest.mark.parametrize("device", ["desktop", "tablet"])
def test_navigation_marks_the_open_page(rail, device):
    r = rail(device); assert r.see()["active"] == ["Home"]
    r.item("Licht").click(); s = r.see(1200)
    assert s["url"] == f"/{DASH}/licht" and s["active"] == ["Licht"]
    r.page.go_back(); assert r.see(1200)["active"] == ["Home"]


def test_collapsed_tap_does_what_the_button_does(rail):
    r = rail("tablet"); before = r.state("light.ceiling_lights")
    r.item("Deckenlicht").tap(); r.page.wait_for_timeout(1200)
    assert r.state("light.ceiling_lights") != before
    r.item("Deckenlicht").tap(); r.page.wait_for_timeout(1200)
    assert r.state("light.ceiling_lights") == before


def test_collapsed_slider_never_changes_the_value(rail):
    r = rail("tablet"); before = r.state("light.bed_light"); r.item("Bettlicht").tap(); r.page.wait_for_timeout(1200)
    assert r.state("light.bed_light") == before
    assert r.page.locator("ha-more-info-dialog").count(), "it opens the details instead"


def test_cards_follow_the_state(rail):
    r = rail("desktop"); on = lambda: r.item("Deckenlicht").locator(".is-on").count() > 0
    r.service("light.turn_on", "light.ceiling_lights"); assert on()
    r.service("light.turn_off", "light.ceiling_lights"); assert not on()
    r.service("light.turn_on", "light.ceiling_lights")


def test_visibility_condition_of_a_card(rail):
    card = button("light.bed_light", name="Nur wenn an", visibility=[{"condition": "state", "entity": "light.bed_light", "state": "on"}])
    r = rail("desktop", cards=[card]); r.service("light.turn_off", "light.bed_light")
    assert not r.item("Nur wenn an").count() or not r.item("Nur wenn an").is_visible()
    r.service("light.turn_on", "light.bed_light"); assert r.item("Nur wenn an").is_visible()
    r.service("light.turn_off", "light.bed_light")


def test_keyboard(rail):
    r = rail("desktop"); r.item("Licht").focus(); r.page.keyboard.press("Enter")
    assert r.see(1200)["url"] == f"/{DASH}/licht"
    assert r.item("Licht").get_attribute("role") == "link"


def test_template_as_name_is_no_tooltip(rail):
    r = rail("desktop", bar={"1_name": "{{ 'Zu' ~ 'hause' }}", "1_icon": "mdi:home", "1_link": f"/{DASH}/home"})
    assert not r.page.locator('#bubble-rail bubble-card[title*="{"]').count()
