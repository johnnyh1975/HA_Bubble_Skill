# Tests

`test_build.py` needs nothing but Python. All other tests run in a real Home
Assistant with the real Bubble Card: a throw-away instance is created,
onboarded and removed per run. Devices are Home Assistant's demo devices,
phones and tablets are emulated by the browser.

```sh
tests/setup.sh                     # once, about 1 GB into tests/.cache
python3 -m pytest tests            # Chrome, ends with the code coverage
RAIL_BROWSER=webkit tests/setup.sh && RAIL_BROWSER=webkit python3 -m pytest tests
```

| Variable | Meaning |
|---|---|
| `RAIL_BROWSER` | `chromium` (default), `firefox`, `webkit` |
| `RAIL_CHROME` | path of an installed Chrome |
| `RAIL_HASS`, `RAIL_BUBBLE_CARD`, `RAIL_BUBBLE_TOOLS` | existing installs instead of the cache |
| `HA_VERSION`, `BUBBLE_CARD_VERSION`, `BUBBLE_TOOLS_VERSION` | other versions for `setup.sh` |

`test_visual.py` compares screenshots of the main states, light and dark, with
the reviewed ones in `baseline/`. That only counts on GitHub, because fonts
differ between machines. After an intended change take the pictures from the
artifacts `shots-<browser>` of the run, look at them and copy them over.

Not covered: real phones and tablets, Safari itself (WebKit is only its
engine), the companion apps, notches.
