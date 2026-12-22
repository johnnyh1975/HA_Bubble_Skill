"""Which device shows what."""
import pytest
from conftest import dashboard

AUTO = [  # name, width, height, touch, expected
    ("phone", 390, 844, True, "bar"), ("phone sideways", 844, 390, True, "bar"), ("large phone sideways", 932, 430, True, "bar"),
    ("iPad mini", 744, 1133, True, "small"), ("iPad mini sideways", 1133, 744, True, "small"), ("8 inch Android", 601, 962, True, "small"),
    ("iPad Pro sideways", 1366, 1024, True, "small"), ("wall panel", 1920, 1080, True, "small"),
    ("PC", 1440, 900, False, "open"), ("narrow PC window", 1000, 900, False, "open"), ("very narrow PC window", 700, 900, False, "bar")]


def shows(s):
    if s.get("bar"): return "bar"
    return ("small" if s["small"] else "open") if s["panel"] else "none"


@pytest.mark.parametrize("name,w,h,touch,want", AUTO, ids=[a[0] for a in AUTO])
def test_recognized_by_itself(rail, name, w, h, touch, want):
    assert shows(rail((w, h, touch)).see()) == want


@pytest.mark.parametrize("w,h,touch,want", [(844, 390, True, "small"), (1366, 1024, True, "open"), (1000, 900, False, "small"), (490, 900, False, "bar")])
def test_own_limits_replace_recognition(rail, w, h, touch, want):
    assert shows(rail((w, h, touch), {"phone_max": 500, "tablet_max": 1100}).see()) == want


@pytest.mark.parametrize("device", ["phone", "tablet", "desktop"])
@pytest.mark.parametrize("mode", ["bar", "open", "small", "none"])
def test_every_mode_on_every_device(rail, device, mode):
    s = rail(device, {device: mode}).see()
    assert shows(s) == mode
    if mode in ("bar", "none"): assert s["view"][0] in (0, 256) and s["cards"] == 0, "no space taken, no cards built"


def test_window_resize_switches(rail):
    r = rail("desktop")
    r.page.set_viewport_size({"width": 600, "height": 900}); narrow = r.see(900)
    r.page.set_viewport_size({"width": 1440, "height": 900}); wide = r.see(900)
    assert shows(narrow) == "bar" and narrow["view"] == [0, 600]
    assert shows(wide) == "open" and wide["view"][0] == wide["panel"][2]


def test_toggle_is_remembered_per_device(rail):
    r = rail("desktop", {"tablet_max": 1200})
    r.toggle.click(); assert shows(r.see()) == "small"
    r.open(); assert shows(r.see()) == "small"
    r.page.set_viewport_size({"width": 1000, "height": 900}); assert shows(r.see()) == "small"  # tablet default
    r.toggle.click(); assert shows(r.see()) == "open"
    r.page.set_viewport_size({"width": 1440, "height": 900}); assert shows(r.see()) == "small", "desktop keeps its own choice"


def test_works_without_browser_storage(rail):
    r = rail("desktop")
    r.page.evaluate("() => { Storage.prototype.setItem = () => { throw new Error('full'); }; Storage.prototype.getItem = () => { throw new Error('denied'); }; }")
    r.toggle.click(); assert shows(r.see()) == "small"
    r.toggle.click(); assert shows(r.see()) == "open"


def test_form_change_beats_an_older_tap(rail):
    r = rail("desktop"); r.toggle.click(); assert shows(r.see()) == "small"
    r.save(dashboard({"desktop": "small"})); assert shows(r.see(1500)) == "small"
    r.save(dashboard({"desktop": "small", "width": 300})); r.toggle.click(); assert shows(r.see()) == "open"
    r.save(dashboard({"desktop": "open"})); assert shows(r.see(1500)) == "open"
