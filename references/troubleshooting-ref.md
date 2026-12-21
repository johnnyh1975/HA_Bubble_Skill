# Troubleshooting Reference
# ha-bubble-dashboard skill
# Covers: symptom → cause → fix for all common failure modes.
# Start here when something is broken before generating new YAML.

---

## #first-steps

### Always run these three steps first

Whatever the symptom, these three steps resolve 60% of Lovelace issues:

1. **Hard refresh browser** — Ctrl+Shift+R (Win/Linux) or Cmd+Shift+R (Mac).
   Clears cached JS bundles. Required after any config change.
2. **Check browser console** — F12 → Console tab. Any red errors point directly
   to the broken card, resource, or YAML key.
3. **Check HA logs** — Settings → System → Logs. Filter for `lovelace` or `bubble`.
   HA-level errors (bad YAML, missing integration) appear here, not in the browser.

Run these before using any specific symptom section below.

---


## #cache-issues

### Symptom: changes not appearing after editing dashboard or templates

The single most common issue. HA and browsers aggressively cache Lovelace
resources.

| Symptom | Cause | Fix |
|---------|-------|-----|
| Card changes not visible | Browser cache | Hard refresh: Ctrl+Shift+R (Win/Linux) or Cmd+Shift+R (Mac) |
| Streamline template "not found" after adding | Old JS bundle cached | Hard refresh + HA restart |
| New theme not in profile dropdown | Theme not loaded | **Tools** → Actions → `frontend.reload_themes` |
| Custom card missing after a Marketplace/HACS install | Resource not registered or cached — on 2026.11+ the Marketplace registers it itself **unless resources are managed in YAML**; then its install dialog shows the line to add | Add the resource if YAML-managed, then clear cache. After the HACS → Marketplace migration, a repair offers the new `/local/community/…` path for YAML resources (`/hacsfiles/…` still works) |
| Module changes not taking effect | Bubble Card Tools cache | Hard refresh; if persistent, HA restart |

**Run `#first-steps` first.** Then:
1. **Tools** → Actions → `frontend.reload_themes` (theme-related)
2. Restart Home Assistant (if custom card or Streamline template issue)
3. Clear browser storage: DevTools → Application → Storage → Clear site data

---

## #theme-not-applying

### Symptom: theme selected in profile but colours unchanged

| Symptom | Cause | Fix |
|---------|-------|-----|
| All HA colours unchanged | Theme YAML key doesn't match file/theme name | The YAML key (e.g. `Casa5HeyneV2:`) must exactly match what appears in Profile → Theme. No spaces difference. |
| Theme shows in dropdown but doesn't apply | File not in `/config/themes/` directory | Confirm path: `/config/themes/YourTheme.yaml` |
| Theme loads but Bubble Cards use wrong colours | `--bubble-*` variables not pointing to `var(--primary-color)` | Check `bubble-accent-color` in global section — must be `"var(--primary-color)"` not a hex value |
| Light/dark colours swapped | `modes.light`/`modes.dark` content accidentally transposed | Compare background-color values: light should be `#F8F8F8`, dark should be `#202631` |
| Theme applies to HA but not Bubble Cards | Bubble Card version mismatch with CSS variable names | Check `bubble-card-ref.md#version-compat` — some variables changed between v3.0 and v3.2 |
| `frontend.reload_themes` action not found | HA version < 2023.x | Use Developer Tools → Services (pre-2026.8 UI) → `frontend.reload_themes` |
| Alexandria font not loading | `extra_module_url` missing or font JS file absent | Add to `configuration.yaml`: `frontend: extra_module_url: - /local/alexandria-font.js` — verify file exists at `/config/www/alexandria-font.js` |

**Diagnostic steps:**
1. Open HA DevTools → Template — run `{{ states('sensor.anything') }}` to confirm HA is responsive
2. Open browser DevTools → Elements — inspect a `ha-card` element and check computed CSS variables
3. Look for `--bubble-accent-color` in computed styles — if it shows a hex value, the theme global block is wrong

---

## #popup-not-opening

### Symptom: clicking a button does nothing or navigates away from dashboard

| Symptom | Cause | Fix |
|---------|-------|-----|
| Button does nothing | `navigation_path` hash doesn't match pop-up `hash` | Hash must be identical including `#` prefix: `'#living-room'` on both the button and the pop-up |
| Pop-up hash mismatch | Case difference | Hashes are case-sensitive. Use lowercase-hyphenated: `'#living-room'` not `'#Living-Room'` |
| Button does nothing / navigates instead of opening the pop-up, in a sections view | Pop-up sits in view-level `cards:` — HA renders those only in edit mode, so the pop-up never registers its hash | Move the pop-up into a section — by convention the last one (`recipes-extended.md#recipe-0-scaffold`). It takes no grid space there |
| Pop-up flickers and closes immediately | `close_by_clicking_outside: true` combined with tap_action on the triggering button | Set `close_by_clicking_outside: false` on the pop-up, or restructure the trigger |
| Pop-up opens but is empty | `cards:` block missing or indented wrong | v3.2+ pop-ups require a `cards:` key — verify YAML indentation |
| Pop-up content cut off at bottom | `with_bottom_offset` not set | Add `with_bottom_offset: true` when HBS footer is present |
| Pop-up too wide on mobile | `width_desktop` set too large | `width_desktop` only applies to desktop — pop-ups are full-width on mobile by design |
| Trigger entity not opening pop-up | `trigger_entity` + `trigger_state` mismatch | Verify the entity's state string exactly — use Template DevTools to check |
| A dropdown sub-button opens **empty** and selecting nothing happens | `select_attribute` names something that is not one of the fourteen supported lists, or names an attribute holding a single value rather than a list — `percentage` on a fan, `mode` on a humidifier | Use a name from `bubble-card-ref.md#select-attribute`. **There is no error message for this** — the card renders options only when the attribute is an array, and silently renders none otherwise. |
| A dropdown sub-button **shows options**, but picking one changes nothing | `select_attribute` names a list attribute that is not one of the fourteen — the options come straight from the attribute, but no service is mapped for it | Same fix: a name from `bubble-card-ref.md#select-attribute`, or a `select` / `input_select` entity |
| A dropdown's alarm modes appear but choosing one opens the more-info dialog instead of a keypad | Either `code_format: text` (a keypad cannot take letters) or HA frontend below 2026.3 (the menu has no room for a keypad) | Expected behaviour, not a defect. The in-menu keypad needs HA 2026.3+ **and** a numeric code. A default code stored on the entity skips the prompt entirely. |
| A bottom-sheet pop-up header is stuck at the bottom of the screen and nothing dismisses it | A third-party card rebuilt the view during the pop-up's close (#2589, e.g. uix-forge), orphaning the shell for the rest of the session | **Update to Bubble Card v3.4.2+**, which reconciles shell state against the URL. A reload clears it meanwhile. |
| The whole dashboard jumps sideways by a scrollbar's width when a pop-up opens | v3.4.0/3.4.1 reserved a scrollbar gutter even on a page too short to scroll (#2629), and a more-info opened over a pop-up cleared it again | **Update to v3.4.2+.** Only affects classic (non-overlay) scrollbars. |
| Raw CSS text visible on the dashboard, inside a card holding a legacy pop-up | A square-cell `grid` card displays every child of its root, the style element included | **Update to v3.4.2+** (the element is now `hidden`), and take the opportunity to migrate the legacy pop-up — v3.4.2 can migrate one out of a `grid` card, carrying over its placement and `visibility:`. |
| A `condition: user` in `visibility:` gains a duplicate copy of the same user every time the editor is opened | HA 2026.10's conditions editor re-adds an already-ticked user (#2657) | **Update to Bubble Card v3.4.2+**, which drops the repeats. A duplicated user changes nothing functionally, so existing YAML is safe to clean by hand. |
| On HA 2026.11+, the pop-up opens but nothing in it reacts — it sits under its own darkened backdrop | HA 2026.11 changed the stacking context the pop-up and backdrop live in; Bubble Card ≤ 3.4.2 mounts the pop-up behind its backdrop (#2689) | **Update to Bubble Card v3.4.3+.** Not a YAML problem — do not touch `z_index` or `shadow_opacity` for this. |
| On HA 2026.11+, adding or editing a card in the pop-up editor does nothing; or after cancelling a card editor the pop-up's *Save* stays greyed out (#2676) | Editor incompatibility with HA 2026.11 in Bubble Card ≤ 3.4.2 | **Update to v3.4.3+.** Meanwhile edit the pop-up's `cards:` in the YAML editor. |
| Closing a pop-up that was opened from another page or view returns to that page instead of staying on the pop-up's view (#2673) | Bubble Card ≤ 3.4.2 went *back* in history, and HA's `navigate()` had pushed the previous page underneath | **Update to v3.4.3+.** |
| The pop-up header's sub-button icon is sometimes missing after a page load (#2675) | The icon was drawn before HA's icon data and entity registry had arrived, and not redrawn | **Update to v3.4.3+.** Setting an explicit `icon:` on that sub-button also avoids it. |

**Quick diagnostic:**
- Open browser console (F12) and navigate to the pop-up hash manually: type `#living-room` in the URL bar after `/lovelace/home`. If the pop-up opens, the issue is with the button's `navigation_path`, not the pop-up itself.

---

## #streamline-not-found

### Symptom: "template not found" or card shows error

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Template 'X' not found` error on card | Template name typo, or file not loaded | Check exact spelling — template names are case-sensitive. Then hard refresh + HA restart. |
| Template works then stopped | Browser cache after HA update | Hard refresh browser. Note: Streamline revalidates templates in the background after the first load — most template edits propagate without a hard refresh. HA restart only required if the card resource itself is missing (HACS reinstall). |
| Template file changes not reflected | File saved but browser shows old content | HA restart required after editing `streamline_templates.yaml` |
| `!include_dir_named` parse error | User is on UI-mode Lovelace, not YAML-mode | Only valid in YAML-mode. UI-mode users must use the auto-load file at `/config/www/community/streamline-card/streamline_templates.yaml` |
| Template loads but `[[variable]]` not substituted | Variable name mismatch between template and usage | Check exact variable name spelling in both the template `default:` block and the `variables:` list at the call site |
| `styles_javascript` not evaluating `[[entity]]` | `[[variable]]` is substituted as a string before JS runs | The substituted value in JS will be a plain string — use it directly: `states['[[entity]]'].state` (works because `[[entity]]` is replaced with the actual entity ID before JS evaluation) |
| "Visual editor not supported" warning | Expected — not an error | Streamline Card has no visual editor. Always edit in raw YAML mode. |

---

## #sidebar-not-showing

### Symptom: Sidebar Card invisible, mispositioned, or showing errors

| Symptom | Cause | Fix |
|---------|-------|-----|
| Sidebar not visible at all | `sidebar:` config not at root of dashboard YAML | `sidebar:` must be at the same indent level as `views:`, not inside a view |
| Sidebar missing on desktop only | `width.desktop` set to 0 | Set `width: { desktop: 20 }` |
| Sidebar missing on mobile | Expected — use `width: { mobile: 0 }` pattern | Mobile nav is handled by HBS footer. This is correct behaviour. |
| JS resource error in console | Resource not registered | Settings → Dashboards → ⋮ → Resources → verify `/local/community/sidebar-card/sidebar-card.js` (or the older `/hacsfiles/…` path) is listed as JavaScript Module |
| `bottomCard` fails on refresh (`setConfig is not a function`) | Known v0.1.9.9 bug | Refresh page again. For critical content, use a Bubble Card sub-buttons footer instead. |
| `showTopMenuOnMobile` not working | HA 2026.1 mobile overhaul changed behaviour | Test on the installed HA version. Do not fall back to CSS that hides `app-header` or `ha-sidebar` — see `sidebar-ref.md` status table. |
| Empty strip with a divider line left of the dashboard, `hideHassSidebar: true` set | HA 2026.6 rebuilt `ha-drawer`; Sidebar Card hides HA's sidebar but no longer removes the space HA reserves for it | In each panel's browser: Profile → Sidebar → **Always hide**. HA then reserves no column. Not fixable from the theme |
| Sidebar overlaps content | Width too large | Reduce `width.desktop` from default — try `18` or `20` percent |
| Template messages not updating | Jinja2 template syntax error | Test template in **Tools** → Template first |
| Clock not showing | `clock: true` or `digitalClock: true` not set | Both are `false` by default — explicitly set one to `true` |

---

## #bubble-styling-ignored

### Symptom: `styles:` block has no visible effect

| Symptom | Cause | Fix |
|---------|-------|-----|
| CSS in `styles:` not applying | CSS specificity too low | Add `!important` to the specific property |
| `styles:` with JS template (`${...}`) has no effect | DOM manipulation placed before CSS assignments | JS DOM statements (`setAttribute`, `.innerText =`) must come AFTER all CSS property assignments in the `styles:` block |
| Background colour not changing | Wrong CSS selector | Use `ha-card` for the card container, `.bubble-button-background` for the coloured fill layer |
| Icon not changing with JS template | Wrong element reference | Use `icon.setAttribute("icon", "mdi:...")` — `icon` is the pre-bound element reference |
| Sub-button CSS selector not matching | Sub-button class name not matching | Classes are generated from the sub-button name. Spaces become dashes, lowercase. `My Button` → `.my-button`. Alternatively use positional: `.bubble-sub-button-1` |
| `var(--theme-variable)` not resolving in `styles:` | Variable not defined in theme | Check that the variable exists in `css-theme-ref.md#light-mode` or `#dark-mode` |
| Module not applying | Module not listed in `modules:` on card, or Bubble Card Tools integration not installed | Verify Bubble Card Tools integration is added in Settings → Integrations |

---

## #version-migration

### Symptom: YAML that worked before is now broken after Bubble Card update

| Version jump | What broke | Migration fix |
|-------------|-----------|---------------|
| Pre-v3.0 → v3.0+ | Module system changed | Old per-card CSS modules need converting to new YAML file format in `/config/bubble_card/modules/` |
| Pre-v3.1 → v3.1+ | `subButtonIcon[N]` index order | Bottom sub-buttons now indexed first. Recount all JS template sub-button references. |
| Pre-v3.2 → v3.2+ | Pop-up format completely changed | Pop-ups must be standalone cards whose `cards:` is a **list** (Bubble Card's own test). The UI shows a migration prompt — use it, then review generated YAML. |
| Pre-v3.2 → v3.2+ | `bubble-pop-up-fix.js` removed | Remove any reference to this script from resources. |
| Pre-v3.2 → v3.2+ | Pop-up modes added | Existing pop-ups get `popup_mode: default` automatically. Optionally migrate to `fit-content` or `centered` where appropriate. |
| The pop-up migration prompt appeared once and is now gone, with pop-ups still unmigrated | The notice is one-shot: Bubble Card records the dismissal in `localStorage` and never shows it again. Migration is still available by editing the legacy pop-up card in the dashboard editor. Clearing site data for the HA origin brings the notice back. |
| The legacy-pop-up migration notice appears although every pop-up is already in the v3.2+ format — on dashboards whose pop-ups are built by `custom:streamline-card` | Bubble Card ≤ 3.4.2 checked the pop-up before Streamline had rendered its template, saw no `cards:` yet, and took it for a legacy pop-up (#2677) | False alarm — **do not run the migration** on a Streamline template. Update to v3.4.3+, which re-checks the card once its content exists. |
| Legacy pop-up content cards came out with different widths after migrating | Expected. The migration converts the old stack's content cards to a 12-column grid layout, dropping per-card column settings that no longer apply and keeping auto-height only where it still makes sense. Review the result and adjust `grid_options` per card if needed. |
| Pre-v3.4.0 → v3.4.0+ | `state_content` did not exist; Jinja2 templates in `name` / `icon` / `state_content` were not evaluated | Legacy state keys keep working, so nothing breaks on update. A Jinja template in `name:` on an older version shows the raw `{{ … }}` text on the card — version-gate before generating. |
| Pre-v3.3.0 → v3.3.0+ | Platform conditions (`condition: sun.is_up` etc.) did not exist in sub-button `visibility` / pop-up `trigger`; `grid_options` unsupported | On older versions an unknown condition type silently falls back to a state check. A card's own `visibility:` never supports them (HA evaluates it) — use `state` there. |
| Pre-v3.2.5 → v3.2.5+ | Cover tilt options (`tilt_buttons`, `open_tilt_service`, `close_tilt_service`, `cover_slider_type: tilt_position`) did not exist | Silently ignored on older versions — the card renders without tilt controls. Update to v3.2.5+. No YAML change needed beyond adding the options. |
| Pre-v3.2.4 → v3.2.4+ | Pop-ups nested in `vertical-stack`/`vertical-stack-in-card` were unreliable (create/edit/remove/duplicate/move could break) | Update to v3.2.4+ if this pattern is in use. No YAML change required — it's a rendering/editor fix. |

**Migration checklist for v3.2+ upgrade:**
- [ ] Run the in-UI migration (Dashboard → edit → HA prompts to migrate pop-ups)
- [ ] Remove `bubble-pop-up-fix.js` from resources if present
- [ ] Verify every pop-up is standalone (`cards:` is a list) and sits inside a section
- [ ] Check `subButtonIcon[N]` references if using JS templates with sub-buttons
- [ ] Clear browser cache after migration

---

## #nested-popup-warning

### Symptom: editor shows "Nested pop-ups are not supported" warning card, or a pop-up placed inside another pop-up doesn't render

| Cause | Fix |
|-------|-----|
| A `card_type: pop-up` was added directly inside another pop-up's `cards:` block | Always unsupported, at every version. Move the inner pop-up out to be its own card in a section, and `navigate` to it (e.g. `tap_action: navigate, navigation_path: "#inner-hash"`) instead of nesting it. |
| A card renders as a red box saying "Custom element doesn't exist: mini-graph-card" / "…: statistics-graph-chart-card" | The graph card is a separate Marketplace/HACS install. Install it and hard-refresh, or replace it with the native `history-graph` / `statistics-graph` card — same data, less styling. See `graphs-ref.md#graph-decision`. |
| Advanced History panel shows "Install using HACS" instead of a graph | The panel renders through Statistics Graph Chart Card and needs it at **v3.32+** (v4.02+ for multiple panels). Install or update the card, then hit Retry. |
| A long time range in a graph comes back empty | The entities have no long-term statistics, which requires `state_class` on the sensor. No card option fixes this — it is a sensor definition change, so hand off to ha-yaml. Short ranges still work because they read raw recorder history. |
| After an SGCC update, bar charts look shifted by half an hour / half a day | SGCC 2026.12.3 `period_bars` (default `true`) draws each bar across its whole period, like the Energy dashboard. Intended; `period_bars: false` restores the old placement. See `graphs-ref.md#sgcc-dashboard-use`. |
| Dashboard becomes sluggish after adding graphs | High-frequency sensors (power, prices, network counters) pulled through raw history. Set `data_source: statistics` on those entities, or use `group_by: date|week|month|year`, which fetches native statistics periods. See `graphs-ref.md#graph-performance`. |
| A vacuum card's battery sub-button shows nothing after updating to HA 2026.8 | The deprecated `battery_level` attribute was removed from vacuum entities in HA 2026.8. Point the sub-button at the vacuum's separate battery **sensor** entity with `show_state: true` instead of `attribute: battery_level`. Affects LG ThinQ, Neato, Romy, Shark IQ, SwitchBot Cloud, Template, TP-Link and Xiaomi Miio vacuums. |
| A device appears twice on a dashboard after updating to HA 2026.8 | HA now keeps one device entry per integration instead of merging devices set up through two integrations. Entities were moved to the right device automatically. Card YAML using `entity:` is unaffected; only configs referencing a device by ID need a second look. |
| A card shows "Entity not available" and nothing in the YAML changed | Someone likely renamed the entity ID — a two-click operation in the UI since HA 2026.8. HA's repair flow covers automations and scripts, not Lovelace. See `dashboard-system.md#entity-rename-risk`. |
| `show_state` / `show_attribute` / `attribute` vanished from a card's YAML after editing it in the UI (v3.4.0+) | Expected, not a bug. Opening a card in the visual editor migrates the five legacy state keys to a single `state_content` list on save. The rewrite is lossless — the line shows exactly what it showed before. See `bubble-card-ref.md#state-content`. |
| A card shows the literal text `{{ … }}` instead of a value | The Bubble Card version is below 3.4.0, where Jinja2 templates in `name` / `icon` / `state_content` are not evaluated. Update, or replace the template with a static value. |
| Both `state_content` and `show_state` are set and the state line ignores `show_state` | `state_content` wins outright when present. Remove the legacy keys — leaving them in place is dead config that misleads the next reader. |
| Editor is suddenly in English after a manual update to v3.3.0 | The `translations/` folder was removed in v3.3.0. Copy `bubble-card-<lang>.json` from `dist/` to sit beside `bubble-card.js`, then clear the browser cache. HACS installs fix this automatically. |
| "Custom element doesn't exist" after updating to v3.3.0 | Stale dashboard resource path pointing at the old file layout. Re-download it (Marketplace or HACS → ⋮ → Redownload), then hard-refresh. |
| A `visibility:` condition shows or hides the card at the wrong times | The type is not supported where it is evaluated: a typo; `template` or a platform condition (`sun.is_up`) in a **card's** `visibility:` (HA supports neither); or a platform condition in a sub-button on Bubble Card < 3.3.0. All fall back to a silent state check | For a card, rewrite as `state` / `numeric_state` (sun: `state` on `sun.sun`). Keep platform conditions and `template` to sub-buttons and pop-up triggers on v3.3.0+ |
| A `for:` duration in a condition fires earlier than expected | Bubble Card evaluates conditions client-side and derives `for:` from `last_changed`/`last_updated`, without the recorder priming pass HA uses server-side. Expect drift on conditions that were already true before the last state change. |
| Tilt buttons configured but not showing on a cover card | The entity does not report tilt support. Bubble Card only renders tilt controls when `supported_features` includes `OPEN_TILT`, `CLOSE_TILT` or `SET_TILT_POSITION` — the editor hides the whole panel too. Check the entity's `supported_features` in **Tools** → States; if the integration doesn't expose tilt, no card option can add it. |
| Tilt slider moves the cover position instead of the tilt angle | `cover_slider_type` is missing or set to `position`. Set `cover_slider_type: tilt_position` on the card or slider sub-button (v3.2.5+). |
| Mushroom switch entities ignore a `mush-rgb-state-switch` override | That variable does not exist in Mushroom. Switches are coloured by `mush-rgb-state-entity` — set that instead. |
| Mushroom cards ignore a `mush-rgb-primary` override | Also nonexistent. Wire the accent through the specific state variables (usually `mush-rgb-state-entity`) via `accent-color-rgb`. |
| Mushroom update entities ignore `mush-rgb-state-update-off` | Upstream naming inconsistency: the correct names are `mush-rgb-update-off` and `mush-rgb-update-installing` (no `state-` segment). Only `mush-rgb-state-update-on` carries it. |
| Mushroom colours correct in dark mode but default in light mode (or vice versa) | The `mush-rgb-*` palette is defined in only one `modes:` block. These must be set in **both** light and dark, or the unset mode falls back to Mushroom's own defaults. |
| Pop-up nested inside `vertical-stack` / `vertical-stack-in-card` and behaving unreliably (not the warning card — a different symptom) | This is a v3.2.0–v3.2.3 bug, fixed in v3.2.4. Update Bubble Card. Not the same issue as true pop-up-in-pop-up nesting above, which is never supported. |

Never generate YAML with a `pop-up` card inside another `pop-up`'s `cards:` array — use hash navigation between separate pop-ups instead.

---

## #hbs-not-ordering

### Symptom: HBS footer doesn't reorder by room activity

| Symptom | Cause | Fix |
|---------|-------|-----|
| `auto_order: true` but order never changes | No `N_pir_sensor` defined for buttons | Add `N_pir_sensor: binary_sensor.room_motion` for each button. Without sensors, disable `auto_order`. |
| Order resets on page load | Expected — `auto_order` sorts by last-triggered sensor at load time | This is correct behaviour. The most recently active room appears first. |
| Buttons not highlighting active view | `highlight_current_view: false` | Set `highlight_current_view: true` |
| HBS overlapping page content | `with_bottom_offset` not set on pop-ups | Set `with_bottom_offset: true` on every pop-up in the view |
| HBS not full-width on desktop | `width_desktop` set | Remove or increase `width_desktop` — default is `100%` |

---

## #sections-layout-issues

### Symptom: cards not laying out as expected in sections view

| Symptom | Cause | Fix |
|---------|-------|-----|
| All cards stacking in one column | `max_columns` not set or set to 1 | Set `max_columns: 3` for "both equally" layouts |
| Pop-up not found / won't open | Pop-up placed in view-level `cards:` instead of a section | In a sections view, view-level `cards:` are rendered only in edit mode. Move pop-ups into the last section |
| Card not spanning full width | `column_span` not set on section | Add `column_span: 3` (or `max_columns` value) to the section containing the card |
| HBS missing outside edit mode | HBS placed in view-level `cards:` | Make it the last card of the last section — it is `position: fixed`, so its place in the grid does not move it |
| Unexpected gaps in grid | Empty sections or mismatched column spans | All column spans across a row should sum to `max_columns` |
| Section row gaps larger than expected after HA update | HA 2026.4 increased the default `ha-view-sections-row-gap` value | Add to your theme: `ha-view-sections-row-gap: "4px"` or set per-view in raw config under `theme_options:` |

---

## #cardmod-overflow-clipping

### Symptom: card border-radius or box-shadow clipped inside pop-ups

When using a global `card-mod-card` theme rule that sets `overflow: hidden`,
`border-radius`, or `box-shadow`, cards inside Bubble Card pop-ups are clipped —
rounded corners and shadows get cut off on all sides.

| Symptom | Cause | Fix |
|---------|-------|-----|
| Card corners clipped inside pop-up | Pop-up container applies its own `overflow: hidden` context | Add `overflow: visible !important` to `.bubble-pop-up-inner` in your card-mod rule |
| `box-shadow` invisible inside pop-up | Same overflow context issue | Same fix — or use `filter: drop-shadow()` instead of `box-shadow` (not affected by overflow) |
| Works on dashboard, fails only in pop-up | Global card-mod rule conflicts with pop-up container | Scope your card-mod rule to exclude pop-up contents: add `:not(.is-popup) ha-card { ... }` |

**Workaround CSS** (add to your global `card-mod-card` or theme `card-mod-theme`):
```css
/* Allow pop-up inner container to show overflow from child cards */
.bubble-pop-up-inner {
  overflow: visible !important;
}
/* or scope your rule to exclude pop-up children */
:not(.bubble-pop-up) ha-card {
  border-radius: 28px;
  overflow: hidden;
  /* your other styles */
}
```

**Skill note:** The skill recommends avoiding `card-mod` on Bubble Cards entirely.
If you need global card styling, use a Bubble Card module (`is_global: true`) instead
of `card-mod-card` — Bubble Card modules do not conflict with the pop-up overflow context.

---

## #general-diagnostic-checklist

When stuck and the specific symptom isn't listed above, run through:

```
1. Run #first-steps (hard refresh, console, HA logs) — see top of file
2. Inspect CSS variables in DevTools:
   - Open DevTools (F12) → Elements tab
   - Click on a `ha-card` element in the DOM
   - In the Styles panel, look at "Computed" tab
   - Search for: --bubble-accent-color, --accent-color, --ha-card-background
   - If --bubble-accent-color shows a hex value (not var()) → theme var() chain broken
   - If --accent-color shows #7B7B7B (HA default) → theme not applied to this element
4. Check HA logs: Settings → System → Logs (filter for "lovelace" or "bubble")
5. Verify YAML syntax: paste into yamlchecker.com or use HA raw editor validation
6. Confirm component versions: Settings → Marketplace → Installed (HACS on older HA) → check Bubble Card, Streamline Card versions
7. Test in a fresh browser profile (rules out extensions interfering)
8. Disable other custom cards temporarily (rules out conflicts)
```

---

## #sub-buttons-not-showing

### Symptom: sub-buttons not rendering or showing incorrectly

| Symptom | Cause | Fix |
|---------|-------|-----|
| Sub-buttons completely missing | `sub_button:` at wrong indentation level | Must be a direct child of the card config, not nested inside another key |
| Main sub-buttons not showing | `main:` block missing or using old flat list syntax | v3.1+ requires `sub_button: main: - ...` and `sub_button: bottom: - ...` structure |
| Bottom sub-buttons not showing | `bottom:` block missing the `group:` key | Bottom sub-buttons require a `group:` list inside the bottom section |
| Sub-button shows wrong icon | `subButtonIcon[N]` index wrong in JS template | v3.1+: bottom sub-buttons are indexed first. Recount from 0 starting at first bottom button |
| Sub-button background always grey | `state_background: false` set, or entity is unavailable | Check entity is available; set `state_background: true` for state-coloured background |
| Sub-button width wrong on bottom | `fill_width: true` (default) stretches each item | Set `fill_width: false` for chip-style buttons in a bottom group |
| Slider sub-button not draggable | `read_only_slider: true` set | Remove or set to `false` to enable interaction |
| Select sub-button shows no options | `select_attribute:` value doesn't match a real attribute | Check actual attribute name in **Tools** → States → entity |
| Bottom group not inline | `buttons_layout: inline` not set | Add `buttons_layout: inline` to the bottom group object |

**Quick sub-button structure reference:**
```yaml
sub_button:
  main:                          # right side of card
    - entity: sensor.battery
      show_icon: true
      show_background: false
  bottom:                        # full-width row below card
    - name: Quick actions
      buttons_layout: inline
      justify_content: center
      group:                     # required for bottom
        - entity: light.room
          fill_width: false
```

---

## #card-state-stale

### Symptom: card state not updating / showing stale values

| Symptom | Cause | Fix |
|---------|-------|-----|
| Card shows old state after entity changes | HA WebSocket connection dropped | Reload the page (not hard refresh) — WebSocket reconnects automatically |
| After an HA update a card's label changed, or a Bubble card and a native tile name the same entity differently | HA 2026.11 composes default names (device + entity) on native cards; Bubble Card still shows `friendly_name`, which HA 2026.12 changed for Matter and ZHA entities | Set `name:` on the card. Not a state problem — see `dashboard-system.md#native-interop` |
| Card permanently stuck on one state | Entity unavailable in HA | Check HA **Tools** → States — if state shows "unavailable", the integration has a problem, not the dashboard |
| Streamline card not updating | `_javascript` expression error returning `undefined` | Open browser console — JS errors from Streamline are logged there. Add null safety: `states['entity']?.state ?? 'off'` |
| Pop-up content not updating when open | Pop-up renders cards on open; some cards don't auto-refresh | Add `background_update: true` on any Bubble Card inside a pop-up that must update live (note: increases resource use) |
| Sensor value updating in HA but not on card | Card render is throttled | This is expected — Lovelace throttles renders. Not a bug. |
| Slider position doesn't match actual brightness | `slider_live_update: false` (default) | The slider updates on release, not while dragging. Set `slider_live_update: true` to change this (not recommended on slow networks). |
| Media player art not refreshing | `cover_background: true` caches the image URL | HA appends a cache-buster to image URLs — if the media player integration doesn't update the artwork URL, the image won't refresh. Integration issue, not Bubble Card. |
| State line shows a **raw** value — `heat_cool` instead of "Heat/Cool", a number with no unit — for a moment after load or reconnect, then corrects itself | Bubble Card v3.4.0/3.4.1 render gate compared a fixed list of `hass` keys that omitted HA's formatters, which arrive late | **Update to v3.4.2+.** It compares everything outside `states` and skips nothing for 10 s after connect. Do not paper over it with a Jinja template — that hides the symptom and costs a render. |
| A calendar card shows an event the user already deleted or moved, until the page is reloaded | Before v3.4.2 the card only refreshed when the **next** event changed, so edits further out were invisible | **Update to v3.4.2+** — the card now subscribes to the event list. Classic wall-panel complaint: a cancelled appointment on screen all day. |
| Sub-button icon or label hard to read on a light background | Pre-v3.4.1 contrast was decided by a luminance threshold, which cut through the whites of a bulb | **Update to v3.4.1+** — contrast is now measured. And **remove any `styles:` override** that forced a dark icon: on v3.4.1+ it fights a correct answer. |

---

## #font-not-loading

### Symptom: font not loading / dashboard showing system font

> **Full troubleshooting is in `typography-ref.md#font-troubleshooting`** — covers
> all symptoms, causes, and fixes for all font loading methods.

**Quick fixes for the most common cases:**

| Symptom | Most likely cause | Quick fix |
|---------|------------------|-----------|
| System font everywhere | `extra_module_url` missing | Add `/local/alexandria-font.js` to `configuration.yaml` → restart HA |
| JS file not found error | File not at `/config/www/` | Create at `/config/www/alexandria-font.js` — see `installation-ref.md#install-order` step 5 |
| Works on desktop, not Companion App | Google Fonts CDN blocked | Self-host font files locally — see `typography-ref.md#alexandria` |
| Theme applies but font still wrong | Legacy `paper-font-*` variables missing | Add all 7 `paper-font-*` variables to mode-independent theme block |
| Font flashes on load | Google Fonts async loading (expected) | Use `font-display: block` with self-hosted files to eliminate |

---

## #popup-z-index

### Symptom: pop-up opens behind other elements or is partially hidden

| Symptom | Cause | Fix |
|---------|-------|-----|
| Pop-up appears behind the HBS footer | HBS footer has a higher z-index | Set `z_index: 5` on the pop-up (default is 3). Only use if confirmed z-index conflict. |
| Pop-up clipped at top or sides | `margin_top_mobile` or `width_desktop` too aggressive | Remove or reduce `margin_top_mobile`. Default width is correct — don't force 100% on desktop. |
| Pop-up visible but backdrop missing | `shadow_opacity` set to 0 | Set `shadow_opacity: 30` for a subtle backdrop |
| Pop-up not dismissing when clicking outside | `close_by_clicking_outside: false` explicitly set | Change to `true` (the default) |
| Pop-up opens at wrong position on tablet | `popup_mode: default` doesn't centre on mid-size screens | Try `popup_mode: centered` for better tablet positioning |
| Multiple pop-ups open simultaneously | `close_by_clicking_outside: false` on all + navigation buttons | Ensure each pop-up's close button is visible, or add `auto_close: 30000` |
| Second pop-up requires two taps to open | v3.2.x behaviour change — navigating to a new hash closes the current pop-up first | Expected. Add a dedicated "go to X" button inside each pop-up that closes the current one and opens the next: use `navigation_path` to the new hash. Users need one more tap; design the navigation flow around this. |
| Cards inside pop-up have clipped corners or shadows | Global card-mod rule with `overflow: hidden` conflicts with pop-up container | See `troubleshooting-ref.md#cardmod-overflow-clipping` |
| Pop-up not visible at all after navigating to hash | Pop-up in view-level `cards:` of a sections view (not rendered outside edit mode), or not in the current view | Put it inside a section of the view you navigate from — not in view-level `cards:`, not inside another pop-up. See Iron Law: PLACEMENT. |
