# Graphs & History Reference
# ha-bubble-dashboard skill
# Covers: choosing a graph card, Statistics Graph Chart Card (SGCC) for
#         dashboard use, the Advanced History panel, theming and database load.
# Sources: SGCC v2026.12.3 source (statistics-graph-chart-card.js) plus its
#          README, and Advanced History v2.2.5 source and README. See #sgcc-status.

---

## #graph-decision

### Which graph card — decide before generating

Graphs are Bucket 3 content (deep engagement). Before picking a card, apply
`dashboard-system.md#native-first`: a graph on the Overview view is almost
always the wrong answer, and the calmest dashboard has few or none.

| Need | Use |
|------|-----|
| A history graph, no styling requirement | Native `history-graph` — zero dependencies |
| Long-term statistics, no styling requirement | Native `statistics-graph` |
| A small, compact trend line inside a dashboard | `custom:mini-graph-card`, or SGCC in `sparkline: true` mode |
| Multiple entities, dual axes, comparisons, non-timeline chart types | `custom:statistics-graph-chart-card` (SGCC) |
| Ad-hoc exploration across areas/devices, no dashboard needed | **Advanced History panel** — `#advanced-history`. Often the right answer instead of building more cards. |

**Every one of the custom options is a Marketplace (or HACS) install the user must make.** Name
the dependency and the native fallback in the same breath — a missing custom
element renders as a red error box, and nothing in the YAML tells the user an
install step was implied.

### mini-graph-card or SGCC sparkline — they overlap

Both cover "a small trend line on a dashboard", so this is a dependency
decision, not a feature decision:

| | mini-graph-card | SGCC (`sparkline: true`) |
|---|---|---|
| Source | Open, auditable, forkable | Apache-2.0 since v2026.12.3 (readable but proprietary in 2026.12.1–.2, minified before) — `#sgcc-status` |
| Size | Small, does one thing | ~1.3 MB card + ~2.2 MB translations, does many things |
| Maintenance | Mature and slow — the maintainer has had an open call for help since 2021 and issue creation is restricted, though releases still land (HA 2026.6 card-suggestion support shipped) | Actively developed, frequent releases |
| Scope creep risk | None | The card can do far more than a sparkline needs |

**The rules that follow from this:**

1. **If the user already has one installed, use that one.** Neither is worth a
   second dependency for the same job.
2. **If SGCC is already going in** — for a richer graph elsewhere, or because
   they want the Advanced History panel — do **not** also add mini-graph-card.
   `sparkline: true` covers the compact case, and one dependency beats two.
3. **If a sparkline is the only graph need**, mini-graph-card is the
   proportionate choice: small and single-purpose. Pulling in ~3.5 MB of
   card and translations for one trend line is not.
4. **Never make the whole graph capability rest on one large single-maintainer
   component by default.** That is the strongest argument for keeping
   mini-graph-card in the picture even though SGCC can technically replace it.
   (The argument used to be auditability and licence; SGCC is Apache-2.0 since
   v2026.12.3, so weight and bus factor are what remains.)

**Do not reach for SGCC by default.** It is a large, feature-rich card; on a
dashboard that needs one trend line, `mini-graph-card` or a native card is the
proportionate choice. SGCC earns its place when the user needs what it uniquely
does: several entities on two axes, period comparison, or a non-timeline chart
type.

---

## #sgcc-status

### Statistics Graph Chart Card — what to know before recommending

- **Install:** the README says to search the store directly, but the
  repository still carries a *HACS: Custom* badge. Tell the user to search
  first, and if it does not appear to add
  `https://github.com/cataseven/Statistics-Graph-Chart-Card` by link
  (Marketplace → **Add from link**; HACS → Custom repositories, Frontend).
  Hard-refresh after.
- **Card type:** `custom:statistics-graph-chart-card`
- **Minimum HA:** 2024.1.0.

> **Readable since v2026.12.1, open source since v2026.12.3.** Up to v4.09 SGCC
> shipped as a minified bundle. v2026.12.1 and .2 ship readable JavaScript under
> a **proprietary** licence — reading allowed, modifying, forking and
> redistributing not. v2026.12.3 relicensed the repository as **Apache-2.0**,
> so from there it can be audited and — if ever needed — forked like the other
> components. `#sgcc-dashboard-use` and `#graph-performance` were checked
> against the v2026.12.3 source; performance figures quoted from the README
> remain upstream's measurements. **The README's version labels run ahead of
> the releases:** options it marks *(v2027.01.1)* — `period_bars`,
> `graph_span`, span `under` — already ship in 2026.12.3. Go by the code.

**Checking the installed version.** Since v2026.12.1 the first line of the
file is the version: `grep -m1 'VERSION = ' statistics-graph-chart-card.js`
(e.g. `VERSION = "2026.12.3"`). Older bundles keep it in the string table:
`grep -o "'4\.[0-9][0-9]'" statistics-graph-chart-card.js`. The version
scheme changed with that release — `v4.09` was followed by `v2026.12.1`, so
the `(v4.0x)` markers in this file are older than any calendar version. The
pin in `SKILL.md` metadata is a real version.

**Manual installs need two files.** `statistics-graph-chart-card.js` and
`translations.js` (the card's 16 interface languages) — the Marketplace/HACS installs and
updates both together.

Practical consequences to raise when it matters:
- **Weight.** The card file is about 1.3 MB and `translations.js` about
  2.2 MB — heavy for one sparkline, and noticeable on low-end wall panels.
- **One maintainer, one large file.** Development is active, but issues are
  the channel the repository sets up (issue templates, no contribution
  guide). If the maintainer stopped, a fork is possible from v2026.12.3 (Apache-2.0); the practical
  fallback for most dashboards is still native cards.
- Pin expectations accordingly for wall panels and other unattended displays,
  where a broken card is not noticed quickly.

---

## #sgcc-dashboard-use

### SGCC options that matter for dashboard generation

SGCC has a very large option surface (14 chart modes, hundreds of keys, a full
visual editor). Generating a maximal config is the wrong instinct — start
minimal and let the user refine in the editor, which is genuinely good.

**Minimal card:**

```yaml
type: custom:statistics-graph-chart-card
card_header: Living room
entities:
  - entity: sensor.temperature_living
    name: Temperature
```

**The handful of options worth setting deliberately:**

| Option | Why it matters here |
|--------|--------------------|
| `sparkline: true` | Strips all chrome — no header, axes, grid or toolbar. Timeline mode only. This is the calm-tech-compatible form: a trend shape without a data-analysis surface. Prefer it for anything outside the Activity view. |
| `height: auto` + `grid_options.rows` | `auto` fills the grid cell **only when the cell has a numeric `rows`** (set in YAML or by resizing in the Layout tab), or in a Panel view (timeline mode). Without a numeric `rows` it is a fixed **200 px**; with no `height` at all, 150 px. So in sections views generate both — `height: auto` and `grid_options: {rows: N}` — or the graph will not line up with its neighbours. A sparkline with `auto` is as tall as its rows. |
| `hours_to_show` | Default 24. Keep the window as short as the question needs. |
| `group_by` | `interval` (default), `hour`, `Nh`, `date`, `week`, `month`, `year`, `raw`. `raw` draws every recorded sample at its exact timestamp — the right pick for step charts of binary or state sensors. |
| `data_source` | `auto` / `statistics` / `history`, card-wide **or per entity**. See `#graph-performance` — this is the option that protects the database. |
| `chart_mode` | `timeline` (default) plus `state_timeline`, scatter, pie, ranking, radialbar, polararea, radar, heatmap, calendar, gauge, box, waterfall, histogram. `state_timeline` draws one row of colour bands per entity (presence, doors, HVAC action) and sizes its height to the rows — the graph-card counterpart of HA's own history timeline. Anything else beyond `timeline` is a deliberate analysis choice; do not pick one for decoration. |
| `card_shadow` / `card_border` | Set both `false` when the card sits inside a decorated background or a Bubble pop-up, so it does not double up on the theme's card chrome. |
| `axis_style: native` | **v4.03/4.04.** Draws axes, grid and the per-entity legend exactly as HA's own charts do — labels in `--primary-text-color` at 12 px, grid in `--divider-color`. The default `subtle` is the card's own quieter look. **Reach for `native` whenever an SGCC card sits next to native HA cards**, which is the usual case in a sections view: it is the single option that stops a custom graph card reading as foreign. There is no legend-only switch — `subtle` is the way back. |
| `include_area_names: true` | **v4.07.** Appends each entity's HA area to its label (`Temperature · Lounge`) across the state row, legend, tooltip and exports. `use_only_area_name: true` shows the area alone — the right choice for a room-by-room climate card, where every series has the same sensor name. |
| `graph_group` (per entity) | **v4.08.** Splits one card into **chart pages** — entities sharing a group name are drawn together on a page of their own, a dot strip under the graph switches between them. One fetch, one height, one date picker and zoom for all pages. See below. |
| `enabled` (per entity) | `false` makes the card behave as if the entity were never configured — nothing fetched, no palette slot, the entity id not even validated. **Built for Streamline templates** where some instances lack a sensor: pass a per-instance variable instead of maintaining a second template. Since v4.05 it also takes an entity id for a live switch (`input_boolean.x`, or `"!input_boolean.x"` quoted to invert). |
| `fullscreen_button: true` | **v2026.12.1.** A corner button opens the card over the whole browser window (Esc or the button closes it); hidden in sparkline mode. **Pairs well with Bubble pop-ups:** keep a compact graph in the pop-up and offer fullscreen for detail. While fullscreen, the card stops touch events from leaving it, so a pop-up's slide-to-close never sees the drag — no `slide_to_close: header` needed for that view. |
| `lower_bound: "!0"` | **v2026.12.1.** Third bound form besides hard (`0`) and soft (`"~0"`): the axis follows the data but never crosses the limit. The sensible default for power, energy and other never-negative series. Same for `upper_bound` and the `_secondary` variants. |
| `language` / `time_zone` | Default `auto` follows each viewer's HA profile. Pin both on a **wall panel** (`language: de`, `time_zone: server`) so every viewer sees the same date labels and window boundaries. |
| `period_bars` | **v2026.12.3, default `true`.** Bars grouped by `hour`, `Nh`, `date` or `week` fill the whole period they stand for, as on HA's Energy dashboard — the 12:00 bar stands between the 12:00 and 13:00 labels. **Existing bar charts change on update** (bars move half a period); `period_bars: false` restores the old placement. Keep the default next to native energy cards. |
| `graph_span` | **v2026.12.3.** How long a `graph_start`-anchored window runs: `48h`, `2d`, `1w`, `1mo`, `1y`. `graph_start: day` + `graph_span: 2d` shows today and tomorrow 00:00–24:00 — the spot-price/forecast chart. Without `graph_start` it does nothing (console warning); a rolling window stays `hours_to_show`. |
| annotation `span` + `under` | **v2026.12.3.** `under: <entity on this card>` shades only the area under that entity's line instead of the full chart height — the way HA's own history shades a heating thermostat. |

**Chart pages (`graph_group`) are the real space lever.** A graphs view is
usually a stack of near-identical cards — the same window, the same picker, the
same height, repeated per room. `graph_group` collapses that into one card the
user pages through, which costs one fetch instead of N and one grid cell
instead of N. It works in every chart mode, and the legend and state row follow
the page on screen.

```yaml
# One card, three pages — climate, power, water
type: custom:statistics-graph-chart-card
card_header: House
axis_style: native
height: auto
grid_options:
  rows: 4        # auto fills only a numeric rows value
data_source: statistics
entities:
  - entity: sensor.temperature_living
    graph_group: Climate
  - entity: sensor.humidity_living
    graph_group: Climate
  - entity: sensor.power_total
    graph_group: Power
  - entity: sensor.water_daily
    graph_group: Water
```

Entities **without** a `graph_group` share one page of their own; pages appear
in the order their name (or the ungrouped page) first occurs in `entities:` —
so if the first entity has a group, the ungrouped page is not page one. Not the same as `stack_group`
— entities on different pages are never drawn together, so they cannot stack.
Not templatable.

**One picker for several cards.** `interval_picker_group`,
`pph_picker_group`, `group_by_picker_group` and `date_picker_group` let one
visible picker drive every card sharing the group; receivers need no picker at
all. `sync_group` sets all four at once, and
`custom:statistics-graph-chart-controller` is a chart-less one-row card holding
only the date-picker bar. On a graphs view this removes N−1 copies of the same
chrome — the calm-technology answer to a page of charts.

**Iron Law applies unchanged, and v4.05 widened the surface it applies to.**
Entity `color:` and `card_icon_color:` accept any CSS value — so use
`var(--accent-color)` and the theme's colour variables, never a hex literal.
SGCC reads `--primary-font-family` for canvas-rendered charts, so typography
follows the theme automatically. The period-highlight band can be themed
globally with `--sgc-period-highlight-color`.

Three newer places invite a hex literal and must not get one:

- **`card_background_color`, `card_border_*`, `card_padding`, `card_shadow`,
  `card_header_color`** — dedicated styling options, applied **inline**. Use
  `var(--ha-card-background)`, `var(--divider-color)`,
  `var(--primary-text-color)`.
- **`styles`** (v4.05) — a plain-CSS block inside the card, targeting the same
  class names card-mod users do (`.sgc-card`, `.sgc-header`, `.sgc-title`,
  `.sgc-plot`, `.sgc-state-value`…)
  with no card-mod installed. It is **static CSS only**, no templates, and it
  is kept across visual-editor saves. The Iron Law reads the same here as in
  any `styles:` block: variables, not literals.
- Because the `card_*` options are applied inline, a `styles` rule for the
  same property needs `!important` — exactly as with card-mod. **Don't set
  both for one property.** Pick the option when one exists; reach for `styles`
  only for what the options don't cover.

The on/off switches (`show_legend`, `show_tooltip`, `stacked`,
`fullscreen_button`, per-entity `show_graph`, `show_state`…) accept `{{ }}`
templates; value options such as `graph_group` do not.

---

## #graph-performance

### Keep graphs off the database's back

A dashboard full of graphs is the most common cause of a sluggish Home
Assistant. Two mechanisms matter:

- **`data_source`** — `auto` (default) reads raw history for short windows and
  long-term statistics for long ones (it also detects high-frequency feeds
  since v4.02). `statistics` routes through long-term statistics — 5-minute
  buckets up to a 7-day window, hourly and then daily rows beyond; upstream
  reports 287 rows / 33 ms versus
  21,995 rows / 1.7 s for the same 24-hour window of a high-frequency feed.
  `history` forces raw recorder history. For any high-frequency sensor
  (power, price feeds, network counters), set `statistics` explicitly rather
  than relying on auto-detection — **on that entity**
  (`entities: - entity: sensor.power … data_source: statistics`) when the
  card mixes it with slow sensors that read better from raw history.
- **`group_by: date | week | month | year`** fetches native HA statistics
  periods, which also bypasses the recorder retention limit — a full year of
  data displays even with a 10-day purge. Statistics values come from
  5-minute buckets, so they are close but not tick-identical to raw history.

Also relevant: entities need `state_class` for long-term statistics to exist at
all. If a user asks why a long range is empty, that is the first thing to check
— and the fix is an ha-yaml handoff, not a card option.

`update_interval` sets auto-refresh in seconds (minimum 5). Leave it unset
unless there is a reason; `0` disables background polling entirely, which is a
reasonable choice on a wall panel.

---

## #advanced-history

### Advanced History — the exploration panel

**Advanced History** (integration, default store catalogue, v2.2.5 at time of
writing) adds a Home Assistant sidebar *panel* that keeps the familiar History
workflow but renders with SGCC. It can also optionally replace the native
history graph inside entity More Info dialogs.

**Dependency chain — install in this order:**
1. Statistics Graph Chart Card **v3.32+** from the Marketplace (v4.02+ for multiple
   panels, which need independent Energy Date Sync collections; v4.03+ for
   embedded state-history strips).
2. Advanced History from the Marketplace (2026.11+ opens its setup flow
   directly; on HACS, restart HA first).
3. Settings → Devices & services → Add integration → *Advanced History*.

If the card is missing, the panel shows an *Install using HACS* link rather
than failing silently.

**Why this belongs in a dashboard skill.** It is not a card, so it never
competes for space on a view — and that is exactly the point. The
engagement-type model says deep-engagement content should not sit on a
glanceable surface. Advanced History gives that content somewhere to live:

> When a user asks for "a view with graphs of everything so I can dig into it
> later", the honest answer is often that they want an exploration tool, not a
> dashboard view. Offer Advanced History alongside the Activity view rather
> than building twelve graph cards nobody looks at.

Capabilities worth knowing when making that offer: native target picker across
areas/devices/entities, multiple independent panels, dual Y axes, Energy-style
date navigation and period comparison, state timelines, per-target attribute
selection, saved bookmarks synced per user, undo/redo, and visual editing of
the current chart through the SGCC editor. Climate, humidifier and water-heater
entities show current and target values automatically, and entity dialogs'
*Show more* links can optionally open in a reusable *More-Info* tab (2.2.x).

**Explore first, then pin (2.1.0+).** A graph's ⋮ menu offers *Add current
panel to dashboard*. It opens HA's native add-to-dashboard flow (dashboard and
view picker, preview, normal edit permissions) and exports every graph in the
active panel as an independent `custom:statistics-graph-chart-card` snapshot —
entities, attributes, colours, axes, comparisons and grouping included. Cards
exported together share a new date-picker group, so their card-native pickers
stay in sync. The snapshot does not link back to the panel and later panel
changes do not touch it; panel-only values (`energy_date_sync`, timeline
heights, temporary grid sizing) are stripped. Deselected targets export as
`enabled: false`, or with *Hide entities on load* as `enabled: true` +
`auto_hide: true`. If the native flow cannot open, the panel shows copyable
YAML (a vertical stack when there are two graphs).

**Deleted entities (2.2.5).** The target picker also lists *Retained
statistics* — long-term statistics of entities that no longer exist. Pinned,
such a series exports as a `statistic_id:` row **without** `entity:` (and
`group_by: raw` becomes `hour`). That is correct: SGCC reads it from the
statistics database. Do not "repair" it into an `entity:` row.

This is the recommended path when a user wants a graph on the Activity view
but cannot say exactly which: explore in the panel, then pin the one that
proved useful — instead of Claude hand-writing SGCC YAML for a guess. Place the
exported cards per `dashboard-system.md#view-activity`; card options and
theming are in `#sgcc-dashboard-use`.

**Scope boundary.** Configuring the panel, its card defaults, and its bookmarks
happens in its own UI and YAML — this skill points users to it and explains
when it is the better answer, but does not generate its configuration.

**One interop detail is worth carrying.** Advanced History gives several
entities the same friendly name — it picks targets by area and device, so a
multi-room selection arrives as four series all called "Temperature". SGCC
v4.07's `include_area_names: true` (or `use_only_area_name: true`) is upstream's
own answer to that, and it is named in the SGCC README for this exact case. If
a user reports an unreadable legend after selecting a whole floor, that option
is the fix — not renaming entities, which carries the risk documented in
`dashboard-system.md#entity-rename-risk`.

---
