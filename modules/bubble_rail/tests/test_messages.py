"""Messages from a template."""
import pytest

TWO = "{% if is_state('light.bed_light','on') %}mdi:bed Bett ist an{% endif %}\nmdi:washing-machine Wäsche ist fertig\n\n   Müll   rausstellen  "
WANT = [["mdi:washing-machine", "Wäsche ist fertig"], ["mdi:information-outline", "Müll rausstellen"]]


def test_rail_block_bell_and_badge(rail):
    r = rail("desktop", {"messages": TWO, "float_on": ["licht"]}); r.service("light.turn_off", "light.bed_light")
    s = r.see(); assert s["messages"] == WANT and s["block"] and not s["bell"] and not s["badge"]
    assert s["block"][3] <= s["weather"][1], "above the weather"
    r.toggle.click(); s = r.see(); assert not s["block"] and s["bellCount"] == "2"
    r.bell.click(); assert r.see()["block"], "the bell opens the rail"
    r.item("Licht").click(); s = r.see(1200); assert s["badge"] == "2" and not s["panel"]
    r.toggle.click(); s = r.see(); assert s["block"] and not s["badge"]


def test_live(rail):
    r = rail("desktop", {"messages": TWO})
    r.service("light.turn_on", "light.bed_light"); assert r.see()["messages"][0] == ["mdi:bed", "Bett ist an"]
    r.service("light.turn_off", "light.bed_light"); assert r.see()["messages"] == WANT


def test_nothing_to_say_shows_nothing(rail):
    s = rail("desktop", {"messages": "{% if false %}x{% endif %}"}).see(); assert not s["messages"] and not s["block"] and 0 <= s["panel"][3] - s["weather"][3] <= 16


def test_markup_is_text_only(rail):
    r = rail("desktop", {"messages": "<li onclick='window.bad=1'><ha-icon icon='mdi:door'></ha-icon> <b>Tür</b> offen</li><li>Zwei<img src=x onerror='window.bad=1'><script>window.bad=1</script></li>"})
    s = r.see(); assert s["messages"][0] == ["mdi:door", "Tür offen"] and s["messages"][1][1].startswith("Zwei")
    r.page.locator("#bubble-rail .messages li").first.click(); assert r.page.evaluate("window.bad") is None


@pytest.mark.parametrize("line", ["<img src=x onerror='window.bad=1'>", "\"><script>window.bad=1</script>"])
def test_markup_without_list(rail, line):
    r = rail("desktop", {"messages": line}); r.see(); assert r.page.evaluate("window.bad") is None


@pytest.mark.parametrize("template,part", [("{{ states('sun.sun' }}", "TemplateSyntaxError"), ("{{ 1/0 }}", "ZeroDivisionError")])
def test_broken_template_says_so(rail, template, part):
    icon, text = rail("desktop", {"messages": template}).see()["messages"][0]; assert icon == "mdi:alert-outline" and part in text


def test_many_messages_leave_room_for_the_weather(rail):
    s = rail("desktop", {"messages": "\n".join(f"Nr {i}" for i in range(30))}).see()
    assert len(s["messages"]) == 30 and s["block"][3] <= s["weather"][1] and s["weather"][3] <= s["panel"][3]


def test_bell_above_the_floating_bar(rail):
    r = rail("phone", {"messages": TWO}); r.service("light.turn_off", "light.bed_light")
    s = r.see(); assert s["bellCount"] == "2" and not s["block"] and s["bell"][3] <= s["bar"][1] and s["view"] == [0, 390]
    r.bell.tap(); s = r.see(); assert s["block"] and s["block"][3] <= s["bell"][1]
    r.page.touchscreen.tap(200, 250); assert not r.see()["block"]
    r.bell.tap(); r.see(); r.bell.tap(); assert not r.see()["block"]
    r.bell.tap(); r.see(); r.go("licht"); s = r.see(); assert s["bell"] and not s["block"]


def test_phone_without_messages_has_no_bell(rail):
    r = rail("phone", {"messages": "{% if is_state('light.bed_light','on') %}an{% endif %}"}); r.service("light.turn_off", "light.bed_light"); assert not r.see()["bell"]
    r.service("light.turn_on", "light.bed_light"); assert r.see()["bellCount"] == "1"
    r.service("light.turn_off", "light.bed_light"); assert not r.see()["bell"]
    assert rail("phone").see()["hidden"]


def test_messages_move_with_the_device(rail):
    r = rail((600, 900, False), {"messages": "Eins"}); assert r.see()["bell"]
    r.page.set_viewport_size({"width": 1300, "height": 900}); s = r.see(1500); assert s["block"] and not s["bell"] and s["block"][3] <= s["weather"][1]
    r.page.set_viewport_size({"width": 600, "height": 900}); s = r.see(900); assert s["bell"] and not s["block"]


@pytest.mark.parametrize("line,icon,text", [("co2:1200 ppm im Bad", None, "co2:1200 ppm im Bad"), ("Achtung:bitte lüften", None, "Achtung:bitte lüften"), ("achtung:bitte lüften", None, "achtung:bitte lüften"), ("mdi:bell Da", "mdi:bell", "Da"), ("mdi:numeric-1-box Eins", "mdi:numeric-1-box", "Eins"), ("mdi:bell", None, None), ("12:30 Uhr Müll", None, "12:30 Uhr Müll"), ("5", None, "5")])
def test_line(rail, line, icon, text):
    assert rail("desktop", {"messages": line}).see()["messages"] == ([] if text is None else [[icon or "mdi:information-outline", text]])


def test_template_recovers_after_an_error(rail):
    r = rail("desktop", {"messages": "{% if is_state('light.bed_light','on') %}{{ 1/0 }}{% else %}gut{% endif %}"}); r.service("light.turn_on", "light.bed_light"); assert r.see()["messages"][0][0] == "mdi:alert-outline"
    r.service("light.turn_off", "light.bed_light"); assert r.see()["messages"] == [["mdi:information-outline", "gut"]]


def test_bell_speaks(rail):
    r = rail("phone", {"messages": "Eins\nZwei"}); r.see(); b = r.bell
    assert b.get_attribute("aria-label") == "2: Eins, Zwei" and b.get_attribute("aria-expanded") == "false"
    b.tap(); assert b.get_attribute("aria-expanded") == "true"
    r.page.touchscreen.tap(200, 250); r.see(); assert b.get_attribute("aria-expanded") == "false"
    assert r.page.locator("#bubble-rail [role=status]").text_content() == "Eins\nZwei"
