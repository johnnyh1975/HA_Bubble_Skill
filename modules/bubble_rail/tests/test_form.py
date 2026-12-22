"""The settings form in the card editor."""
import re

import pytest
from conftest import DASH, dashboard

SAVED = """async (u) => { const c = await document.querySelector('home-assistant').hass.callWS({ type: 'lovelace/config', url_path: u, force: true }); let r;
  const f = (o) => { if (o && typeof o === 'object') { if (o.hash === '#sidebar') r = o; Object.values(o).forEach(f); } }; f(c); return r.bubble_rail; }"""

def edit(r):
    r.open("home?edit=1"); r.page.wait_for_timeout(1500)
    card = r.page.locator('hui-sections-view bubble-card:has-text("Seitenleiste")').first
    card.scroll_into_view_if_needed(); b = card.bounding_box(); r.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + 30)
    r.page.get_by_text(re.compile(r"^\s*(Modules?|Módulos|Moduli|Moduły|Modulen)\s*$")).first.click(timeout=15000)
    r.page.get_by_text("Bubble Rail", exact=True).first.click(); r.page.wait_for_timeout(1500)


def test_change_and_save(rail):
    r = rail((1440, 1900, False), {"width": 300}); edit(r); p = r.page
    p.get_by_text("Kopfzeile ausblenden auf").first.wait_for()
    p.locator("ha-selector-select ha-checkbox").nth(2).click()
    p.get_by_text("Hinzufügen", exact=True).locator("visible=true").first.click(); p.wait_for_timeout(500)
    p.get_by_text("Masonry", exact=True).last.click(); p.wait_for_timeout(500); p.keyboard.press("Escape")
    p.get_by_text("Meldungen", exact=True).first.click(); p.locator("ha-selector-template .cm-content").first.click(); p.keyboard.type("mdi:bell Hallo")
    p.wait_for_timeout(1200); p.get_by_text("Speichern", exact=True).last.click(); p.wait_for_timeout(2000)
    assert p.evaluate(SAVED, DASH) == {"width": 300, "hide_header": ["desktop"], "float_on": ["masonry"], "messages": "mdi:bell Hallo"}


@pytest.mark.parametrize("language,word", [("de", "Was jedes Gerät zeigt"), ("fr", "Affichage par appareil"), ("es", "Qué muestra cada dispositivo"), ("it", "Cosa mostra ogni dispositivo"), ("nl", "Wat elk apparaat toont"), ("pl", "What each device shows")])
def test_language(rail, language, word):
    r = rail((1440, 1500, False), language=language); edit(r); assert r.page.get_by_text(word, exact=True).count()
