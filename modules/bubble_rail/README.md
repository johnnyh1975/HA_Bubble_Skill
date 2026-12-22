# Bubble Rail (prototype, 0.12)

One Bubble Card module for phone, tablet and desktop. Each device shows either
the floating button bar (`horizontal-buttons-stack`) or a collapsible sidebar
on the left.

| Device | Default | Recognized by |
|---|---|---|
| Phone | floating button bar | touch screen with a short side under 600 px, or a window up to 767 px (touch: 599 px) |
| Tablet | sidebar, collapsed | any other touch screen, wall panels included |
| Desktop | sidebar, open | everything else |

`phone_max` and `tablet_max` (px) replace the recognition with fixed widths.

## Setup

1. Import `bubble_rail.yaml` in the card editor: Modules → Import from YAML
   (needs Bubble Card Tools). Keep it active on all cards.
2. Keep the floating button bar in every view, as before.
3. Add one pop-up with the hash `#sidebar` and put the cards for the sidebar
   into it. The module settings are in the form of this pop-up.

The buttons of the floating bar appear in the sidebar by themselves, so the
navigation is maintained once.

```yaml
type: custom:bubble-card
card_type: pop-up
hash: "#sidebar"
name: Sidebar
bubble_rail:
  phone: bar        # bar, small, none
  tablet: small     # bar, open, small, none
  desktop: open
  menu: first       # first, top, bottom, none
  width: 280
  background: primary   # theme color name or CSS color, empty = as cards
  hide_header: [tablet, desktop]
  float_on: [camera]   # views (path) that only show a floating button
  hide_ha_sidebar: false
  messages: |       # one per line, icon in front if wanted
    {% if is_state('binary_sensor.washer', 'off') %}mdi:washing-machine Laundry is done{% endif %}
    {% if is_state('binary_sensor.window', 'on') %}mdi:window-open Window is open{% endif %}
cards:
  - type: clock
    clock_style: digital
    clock_size: large
  - type: custom:bubble-card
    card_type: button
    button_type: switch
    entity: light.ceiling
```

## Good to know

- `hide_header` removes the Home Assistant header on the listed devices. Edit mode
  always shows it: add `?edit=1` to the address to get there. If you hide the
  Home Assistant sidebar as well, keep a button to `/config` in the sidebar. Up to
  870 px width the header also holds the only button that opens the Home Assistant
  sidebar, so better keep it on phones.
- Weather cards stay at the lower edge of the sidebar, centered. The Home Assistant
  card shows as many forecast days as fit, unless `forecast_slots` is set.
- Collapsed, Bubble buttons shrink to their icon. Cards from Home Assistant
  (clock, weather) have no such form and are hidden until the sidebar opens.
- On the views in `float_on` the page keeps its full width. Only a round button floats
  at the lower left, it raises the sidebar over the page. A tap beside it, Escape
  or opening another page lowers it again.
- Messages sit above the weather. Collapsed they are a bell with their number, on the
  floating button only the number shows. With the floating bar a bell appears above it. Without a message nothing is there. `<li>`
  messages of Sidebar Card work too, their formatting is dropped.
- Each browser remembers open or collapsed, separately per device class, until the
  form asks for something else on that device.
- Only the pop-up format with `cards:` is read, not the old vertical stack.
- A view without any Bubble Card does not start the module when opened directly.

## Known limits

- After switching the module off, reload the page once.
- The menu works with the keyboard (Tab, Enter). Other Bubble buttons only know
  pointers, that is Bubble Card itself.
- A notch at the side of a phone held sideways is not taken into account.

## Build

Sources are in `src/`. `python3 src/build.py` writes `bubble_rail.yaml`.
Tests are in `tests/`, they run in a real Home Assistant 2026.12.3 with Bubble Card
3.4.3, see `tests/README.md`.
