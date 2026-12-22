"""Compares screenshots of the main states with the reviewed ones in baseline/.

The baseline comes from Chrome. Firefox and WebKit draw text and shadows a
little differently, they get more tolerance: enough to notice something
missing, shifted or in the wrong color. After an intended change run
RAIL_BASELINE=1 python3 -m pytest tests/test_visual.py, look at the pictures
and commit them. Current pictures and differences are in .shots/.
"""
import io, os, pathlib

import pytest
from conftest import ENGINE, notes

HERE = pathlib.Path(__file__).parent
SHOTS, BASE = HERE / ".shots" / ENGINE, HERE / "baseline"
ALLOWED = 0.0005 if ENGINE == "chromium" else 0.03
TEXT = "mdi:washing-machine Wäsche ist fertig, bitte bald ausräumen\nMüll rausstellen"
FULL = {"hide_ha_sidebar": True, "float_on": ["licht"], "messages": TEXT}

STATES = {  # name: (device, settings, view, what to do)
    "desktop-open": ("desktop", FULL, "home", None),
    "desktop-small": ("desktop", {**FULL, "desktop": "small"}, "home", None),
    "desktop-float": ("desktop", FULL, "licht", None),
    "desktop-float-up": ("desktop", FULL, "licht", lambda r: r.toggle.click()),
    "desktop-popup": ("desktop", FULL, "home", lambda r: r.item("Wohnzimmer").click()),
    "desktop-no-header": ("desktop", {**FULL, "hide_header": ["desktop"], "messages": ""}, "home", None),
    "desktop-with-ha-sidebar": ("desktop", {}, "masonry", None),
    "tablet": ("tablet", FULL, "home", None),
    "phone-bell": ("phone", FULL, "home", None),
    "phone-messages": ("phone", FULL, "home", lambda r: r.bell.tap()),
}


def differs(new, old):
    """Share of clearly different pixels, small shifts of antialiasing do not count."""
    from PIL import Image, ImageChops, ImageFilter
    a, b = (Image.open(io.BytesIO(x)).convert("RGB") for x in (new, old))
    if a.size != b.size: return 1.0, None
    gap = ImageChops.difference(a.filter(ImageFilter.BoxBlur(1)), b.filter(ImageFilter.BoxBlur(1))).convert("L").point(lambda v: 255 if v > 24 else 0)
    return gap.histogram()[255] / (a.size[0] * a.size[1]), gap


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("name", STATES)
def test_looks_the_same(rail, name, scheme):
    device, settings, view, act = STATES[name]
    r = rail(device, settings, path=view, scheme=scheme)
    # On the first visit Bubble Card 3.4.3 stacks the buttons of its bar on top of each other
    # until any state changes (also without this module), so make sure that one does
    for service, light in (("on", "light.ceiling_lights"), ("on", "light.bed_light"), ("off", "light.bed_light")): r.service(f"light.turn_{service}", light)
    r.page.evaluate("() => document.querySelector('home-assistant').shadowRoot.querySelector('notification-manager')?.remove()")
    if act: act(r)
    r.page.mouse.move(700, 5); r.page.wait_for_timeout(1500)
    new = r.page.screenshot(animations="disabled", mask=[r.page.locator("hui-clock-card")], mask_color="#888888")
    SHOTS.mkdir(parents=True, exist_ok=True); (SHOTS / f"{name}-{scheme}.png").write_bytes(new)
    old = BASE / f"{name}-{scheme}.png"
    if os.environ.get("RAIL_BASELINE"):
        from PIL import Image
        BASE.mkdir(exist_ok=True); Image.open(io.BytesIO(new)).convert("RGB").quantize(256, dither=0).save(old, optimize=True); return
    share, gap = differs(new, old.read_bytes())
    notes.append(f"{share:7.3%} different  {name}-{scheme}")
    if share > ALLOWED and gap: gap.save(SHOTS / f"{name}-{scheme}-DIFF.png")
    assert share <= ALLOWED, f"{share:.2%} of the picture changed, see .shots"
