# Health-Check Mode

**Trigger:** user pastes existing dashboard YAML and asks for a review, audit,
or says "what's wrong with my dashboard", "health check", "improve this",
"review my YAML", or similar.
**Do not trigger** for new dashboard generation — use §2#full-dashboard-workflow.

Health-check mode audits existing YAML and returns a prioritised findings list.
Work with whatever YAML is provided. Start immediately — do not ask scoping
questions upfront. Note incomplete coverage at the end if the YAML appears partial.

---

## #parse-steps

The five parse steps below are sequential and mandatory — complete all of them
before writing a single finding.

### Step 1 — Complete the structured parse first

**Before generating any findings**, fill in this parse template mentally.
This forces full structural reading before conclusions — reduces false positives
and missed findings.

```
PARSE PASS — complete before generating findings:

View structure:
  View type: [sections / masonry / panel / unspecified]
  max_columns: [value or MISSING]
  theme: [view-level / card-level / missing]
  View-level cards: (sections view) [count and types — any here are NOT rendered]
  HBS present: [yes/no] — position: [last card of last section / elsewhere / view-level / missing]
  Sections count: [N]
  Pop-up count: [N]
  Pop-up hashes: [list all hash: values found]
  Navigation targets: [list all navigation_path: '#...' values found]

Cross-reference check:
  Every navigation_path: '#hash' has a matching pop-up hash: '#hash'? [yes/no/partial]
  Every HBS N_link: '/lovelace/path' is a valid view path? [yes/no/unknown]

Colour scan:
  Hardcoded hex (#rrggbb) on colour properties: [yes/no — list locations]
  Hardcoded rgb()/rgba(): [yes/no — list locations]
  Hardcoded named colours on colour properties: [yes/no — list locations]
  var(--...) chains present: [yes/no]

Performance flags:
  background_update: true found: [yes/no — list entities]
  rise_animation: true found: [yes/no]

Entity scan (interactive cards only — button_type: switch/slider or toggle tap_action):
  binary_sensor.* on interactive card: [list]
  sensor.* on interactive card: [list]
  automation-territory patterns: [list]

Card count per view (if multiple views present):
  [View name]: [N cards / N sections]

Chip bar present: [yes/no — mushroom-chips-card or sub-buttons chip strip]

Pop-up format:
  hash: present on all pop-ups: [yes/no]
  cards: is a list on every pop-up: [yes/no — missing or bare `cards:` = legacy]
  with_bottom_offset: set only with popup_mode fit-content / adaptive-dialog
    or popup_style: home-assistant (ignored otherwise): [yes/no/n.a.]

THEN generate findings from this completed parse.
```

---

### Step 2 — Structural patterns — correct vs incorrect

Use these reference patterns during the parse pass. YAML indentation determines
structure — read indentation carefully before flagging placement issues.

**Pop-up and HBS placement (sections view) — Critical if wrong:**
Home Assistant renders a sections view's view-level `cards:` **only in edit
mode** (as a greyed "imported cards" block). A pop-up there never connects and
its hash never opens; an HBS there never shows.
```yaml
# CORRECT — pop-ups and HBS inside the last section
type: sections
sections:
  - type: grid
    cards:
      - type: custom:bubble-card
        card_type: button          # visible content
  - type: grid                     # last section
    cards:
      - type: custom:bubble-card
        card_type: pop-up          # 0×0 cell — takes no space
        hash: '#living-room'
        cards: []
      - type: custom:bubble-card
        card_type: horizontal-buttons-stack   # last card
        1_link: '#living-room'

# WRONG — view-level cards: in a sections view (not rendered outside edit mode)
type: sections
cards:
  - type: custom:bubble-card
    card_type: pop-up
    hash: '#living-room'
    cards: []
sections:
  - type: grid
    cards: []
```

**Theme placement — Significant if on individual cards:**
```yaml
# CORRECT — theme at view level
- title: Overview
  theme: Casa5HeyneV2            # ← view level
  cards: [...]

# WRONG — theme on individual card
- type: custom:bubble-card
  theme: Casa5HeyneV2            # ← card level: Significant finding
```

**Colour values — Critical if hardcoded on colour properties:**
```yaml
# CORRECT — var() chain
styles: |
  .bubble-button { background: var(--accent-color); }

# WRONG — hardcoded hex
styles: |
  .bubble-button { background: #D9BE8B; }   # ← Critical

# WRONG — hardcoded RGB
styles: |
  .bubble-button { color: rgb(217, 190, 139); }  # ← Critical
```

**Pop-up format — Critical if legacy (no `cards:` list):**
```yaml
# CORRECT — v3.2+ standalone: cards: is a LIST (Bubble Card's own test)
- type: custom:bubble-card
  card_type: pop-up
  hash: '#living-room'
  entity: light.living_room      # optional — fine on the pop-up root
  cards:
    - type: custom:bubble-card
      card_type: separator
      name: Lights

# WRONG — legacy: no cards list (missing, or a bare `cards:` = null)
- type: custom:bubble-card
  card_type: pop-up
  hash: '#living-room'
  cards:                         # ← null, not a list → migration notice
```

**Navigation cross-reference — Significant if broken:**
```yaml
# CORRECT — button hash matches pop-up hash
- card_type: button
  button_action:
    tap_action:
      navigation_path: '#living-room'   # ← must match ↓

- card_type: pop-up
  hash: '#living-room'                  # ← matched: correct
  cards: []

# WRONG — broken navigation reference
- card_type: button
  tap_action:
    navigation_path: '#bedroom'         # ← no matching pop-up hash: broken link
```

---

### Step 3 — Colour scan exclusions

**Do NOT flag as hardcoded colour:**
```
- YAML comment lines:          # this is a comment with #hex values
- Entity IDs:                  entity: binary_sensor.front_door_0abc
- Icon values:                 icon: mdi:home-variant
- Pop-up hash values:          hash: '#living-room'
- Navigation paths:            navigation_path: '#bedroom'
- HBS link values:             1_link: /lovelace/overview
- Anchor references:           &anchor or *anchor
- HA service names:            service: light.turn_on
- Template strings:            value_template: "{{ '#' ~ state }}"
```

**DO flag as hardcoded colour** — only when the property name is colour-related:
```
Colour property names to scan:
  color, colour, background, background-color, fill, stroke,
  border-color, box-shadow, text-color, icon-color,
  --bubble-*, --mush-*, --ha-*  (CSS variable overrides with hardcoded values)

Pattern: [colour-property]: "#[0-9a-fA-F]{3,6}"   → Critical
Pattern: [colour-property]: "rgb(...)"              → Critical
Pattern: [colour-property]: "rgba(...)"             → Critical
Pattern: [colour-property]: "[named colour]"        → Critical
  Named colours to catch: red, blue, green, yellow, orange, purple,
                           white, black, grey, gray, gold, amber
```

**Borderline cases — do not flag:**
```
icon_color: "amber"    → this is a Mushroom semantic colour token, not hardcoded
icon_color: "red"      → same — Mushroom uses named tokens: do not flag
  Exception: if inside a styles: | CSS block → flag it
```

---

### Step 4 — Entity scan rules

**Only flag interactive cards** — not read-only state displays:

```
INTERACTIVE (flag if automation-territory entity):
  button_type: switch
  button_type: slider
  tap_action: action: toggle
  tap_action: action: call-service (service: light.turn_on / switch.toggle etc.)

NOT INTERACTIVE (do not flag — read-only display):
  button_type: state
  tap_action: action: none
  tap_action: action: more-info
  show_state: true (alone, without toggle action)
```

**Automation-territory entity patterns:**
```
binary_sensor.*_motion     → Advisory — automation trigger, not a control
binary_sensor.*_presence   → Advisory — automation trigger
binary_sensor.*_occupancy  → Advisory — automation trigger
binary_sensor.*_door       → Advisory — state display at most, not a button
binary_sensor.*_window     → Advisory — state display at most
binary_sensor.*_contact    → Advisory — state display at most
sensor.*_temperature       → Advisory if interactive — sensors are read-only
sensor.*_humidity          → Advisory if interactive
sensor.*_power             → Advisory if interactive
sensor.*_energy            → Advisory if interactive
```

**Do not flag:**
```
binary_sensor.*_lock       → legitimate interactive control (lock state)
binary_sensor.*_alarm      → legitimate interactive control
input_boolean.*            → always legitimate — these are designed for manual control
input_select.*             → always legitimate
input_number.*             → always legitimate
```

---

### Step 5 — Engagement-type mixing detection

For each view in the pasted YAML, classify the card types present:

```
Complications (passive):
  mushroom-chips-card, sub-buttons (chip strip), sensor state cards,
  weather card, picture-glance

Brief interaction (one tap):
  bubble-card button, bubble-card media-player, bubble-card pop-up trigger,
  scene buttons, input_boolean switches

Deep engagement (multi-step):
  history-graph, statistics-graph, logbook, mini-graph-card,
  energy-distribution, automation list, config link cards,
  number input cards, select cards
```

**Flag as Significant** when a single view contains cards from more than one
engagement tier — especially Brief interaction mixed with Deep engagement.

**Do not flag** the Overview view for having both Complications and
Brief interaction chips — chip-level brief interaction (weather tap → more-info)
is acceptable on an otherwise passive view. Flag only when full interactive
controls (room buttons, switches) appear alongside history graphs or config cards.

---

## #finding-types

### Undeclared custom-card dependencies

Flag as **Significant** when the audited YAML references a `custom:` element
that is not part of this skill's declared stack (Bubble Card, Streamline,
Sidebar, Mushroom, mini-graph-card, statistics-graph-chart-card). The dashboard works on the author's
machine and breaks on anyone else's — including their own, after a store
cleanup. List the elements found and note that each needs a Marketplace (or HACS) install.

### Graph-density advisory

Flag as **Advisory** when a view carries more than roughly three graph cards,
or any graph sits on the Overview view. Graphs are deep-engagement content:
they invite study, which is the opposite of what a glanceable surface is for.
Suggest moving them behind a conditional (as the Activity view does) or
pointing the user at the Advanced History panel
(`graphs-ref.md#advanced-history`) instead of a graph wall.

Also advisory: high-frequency sensors (power, price, network counters) graphed
without `data_source: statistics` — a common cause of a slow dashboard
(`graphs-ref.md#graph-performance`).

### Native-feature advisories

Flag these as **Advisory only** — the custom construction works; native HA
now provides the same capability with zero maintenance (see
`dashboard-system.md#native-first`):

```
Battery-level card grid            → native Maintenance dashboard (HA 2026.5+)
Security / door event log section  → Security dashboard Activity list (HA 2026.5+)
Custom weather forecast build      → weather tile forecast features (HA 2026.6+)
Rebuilt media transport controls   → media player tile features (HA 2026.5/2026.6+)
```

Wording pattern: "This works as built. Since HA 2026.x the native <feature>
covers this with no YAML to maintain — worth considering if you don't need
the custom styling." Never mark these Critical or Significant.

---

### Finding categories and severity

**Critical — fix before using**
Functionality broken or Iron Law violated.

| Finding | Source |
|---|---|
| `type: masonry` or no view type | Outdated view type |
| Pop-up or HBS in view-level `cards:` of a sections view | Not rendered outside edit mode — pop-up never opens |
| Pop-up whose `cards` is missing or not a list | Legacy pop-up — migration notice, content not standalone |
| Hardcoded hex / rgb on colour property | Iron Law violation |
| Pop-up missing `hash:` | Pop-up cannot open |
| Broken navigation cross-reference | Dead link — button goes nowhere |

**Significant — fix soon**
UX materially degraded or behaviour unreliable.

| Finding | Source |
|---|---|
| HBS not the last card of the last section | Convention — keeps it out of the content flow |
| `background_update: true` on non-realtime entity | Performance |
| Mixed engagement types on one view | Engagement-type model |
| `theme:` set on individual cards | Theme architecture |
| `with_bottom_offset` missing on a `fit-content` / `adaptive-dialog` / HA-style pop-up with HBS | Pop-up overlap (other modes ignore it) |

**Advisory — consider improving**
Improvement opportunities — never prescriptive.

| Finding | Source |
|---|---|
| Interactive card on automation-territory entity | Automate-first |
| No chip bar / complications tier found | Engagement-type model |
| `rise_animation: true` on likely fixed display | Wall panel best practice |
| Section type not `grid` | Sections anatomy |
| `column_span` not set on sections | Layout reliability |
| `max_columns` not set on view | Device-type profile |
| `name:` missing on cards | Accessibility / naming |
| 5-view alignment opportunity | Optional restructure |

---

## #output-format

### Output format

Always deliver findings in this structure. Never free-form prose for findings.

```
## Dashboard Health Check

[If partial YAML: "Note: auditing [N] cards / [N] views provided.
Findings may be incomplete if this is a partial dashboard."]

---

### 🔴 Critical ([N] findings)

**[Finding title]**
Where: [card name / view name / line context]
Issue: [one sentence — what is wrong]
Fix:
  [specific YAML change or instruction]

[repeat per Critical finding]

---

### 🟡 Significant ([N] findings)

**[Finding title]**
Where: [card name / view name]
Issue: [one sentence]
Fix:
  [specific YAML change or instruction]

[repeat per Significant finding]

---

### 🟢 Advisory ([N] findings)

**[Finding title]**
Where: [card name / view name / general]
Issue: [one sentence]
Suggestion:
  [what to consider — not a command]

[repeat per Advisory finding]

---

### Summary

[2–3 sentences: overall assessment, most important action to take first,
and what is working well — always note what is correct, not only problems]

[If applicable: "This dashboard maps well to the 5-view system —
if you want to restructure, [specific suggestion for which views
the existing content would move to]."]

[If partial YAML: "To get a complete audit, paste the full dashboard YAML
including all views and the HBS footer card."]
```

---

## #tone-guides

Read when a finding falls into one of these two categories. Not needed for a
purely structural audit.

### Automate-first findings — tone guide

When flagging an interactive card on an automation-territory entity, always:
1. Name the entity and card specifically
2. Note what it typically indicates
3. Suggest the automation alternative neutrally
4. Acknowledge the user may have a reason for it

Example Advisory finding:
```
**Motion sensor on interactive card**
Where: Living Room pop-up — switch card on binary_sensor.living_room_motion
Issue: Motion sensors are typically automation triggers, not manual controls.
Suggestion:
  If this light is already motion-triggered, this card may be unnecessary.
  Consider removing it and relying on the automation.
  If you need a manual override, use input_boolean.override_motion_lights
  as the card entity instead — hand off the boolean logic to ha-yaml.
  (Keep the card if you have a specific reason for manual motion sensor control.)
```

---

### 5-view alignment — advisory only

If the user's dashboard does not follow the 5-view structure, note it once
at the end of the Advisory section — never as Critical or Significant.
Frame it as an option, not a requirement.

```
**5-view system alignment opportunity**
Where: Overall dashboard structure
Issue: Current dashboard uses [N] view(s) with mixed purposes.
Suggestion:
  The 5-view system (Overview / Rooms / Scenes / Activity / Settings)
  separates engagement types across dedicated views. Your current content
  maps approximately as:
    Overview → [list chips and state cards]
    Rooms    → [list room buttons and pop-ups]
    Settings → [list config and automation cards]
  See references/dashboard-system.md for the full structure and
  Recipes 7–12 for copy-paste scaffolds.
  This is optional — your current structure is valid if it works for you.
```

---

## #partial-yaml

### Partial YAML handling

Never ask the user to provide more YAML before starting. Start immediately.

After delivering findings, add one of these closers if the YAML appears partial:

- Single pop-up only: "This audit covers one pop-up. Paste the full view
  YAML to check view type, HBS placement, and chip bar presence."
- Single view only: "This audit covers one view. Paste all views to check
  cross-view engagement-type mixing and the 5-view alignment."
- Full dashboard: no caveat needed.

If the user then pastes more YAML, run a delta audit — only report new findings
not already covered in the first pass.
