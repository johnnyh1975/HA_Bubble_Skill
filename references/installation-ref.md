# Installation Reference
# ha-bubble-dashboard skill
# Covers: install order, optional components, life without Bubble Card Tools,
#         Streamline Card limits. Required components + where to install
#         (Marketplace / HACS) stay in SKILL.md §1.

---

## #install-order

### Installation order

1. Install **Bubble Card** from the Marketplace. Clear browser cache.
   *Manual installs, v3.3.0+ only:* the editor dictionaries no longer live in a
   `translations/` folder. Delete the old folder, and if you want a localised
   editor, copy `bubble-card-<lang>.json` from `dist/` next to `bubble-card.js`.
   Marketplace/HACS users need do nothing — the resource path is fixed on update.
2. Install **Bubble Card Tools** from the Marketplace (default catalogue, no
   URL needed). 2026.11+: Install opens its setup flow. HACS: restart, then
   Settings → Devices & Services → Add Integration → "Bubble Card Tools".
   This creates `/config/bubble_card/modules/` for module YAML files.
3. Install **Streamline Card** from the Marketplace. After install, copy the example
   template file:
   ```
   /config/www/community/streamline-card/streamline_templates.example.yaml
     → rename to →
   /config/www/community/streamline-card/streamline_templates.yaml
   ```
   Hard-refresh the browser — no HA restart needed: the browser fetches this
   file itself and revalidates it in the background (`templateLoader.js`).
   This is the auto-load path for UI-mode users.
4. Install **Sidebar Card** (added by link). The Marketplace registers its
   resource (`/local/community/sidebar-card/sidebar-card.js`; `/hacsfiles/…`
   still works). HACS or YAML-mode resources: add it as JavaScript Module.
5. Create the **font loader file** at `/config/www/alexandria-font.js`.
   See `typography-ref.md#alexandria` for the exact file content (CDN and
   self-hosted variants). This file is separate from the theme YAML — both
   are required for the font to load.
6. Add the **Casa5HeyneV2 theme** (or your merged theme YAML) to `/config/themes/`.
   In `configuration.yaml` add (if not already present):
   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
     extra_module_url:
       - /local/alexandria-font.js    # loads the font created in step 5
   ```
   Restart HA after editing `configuration.yaml`.
   Reload themes: **Tools** → Actions → `frontend.reload_themes`.
7. Set the theme: Profile → Theme → select your theme name.
8. **(Optional) Install Mushroom** from the Marketplace if you want Mushroom chip
   cards. After install, **restart HA** — the ZONE 6 Mushroom integration is not
   hot-reloaded. The state colour mapping activates after restart.

---

## #optional-components

### Optional components — enhance theme integration

| Component | Type | Search term | Adds |
|-----------|------|-----------------|------|
| Mushroom | Frontend | `Mushroom` | Chip cards, compact entity cards. **5.5.0+ needs HA 2026.9** — on older HA stay on 5.4.0. Fully integrated with the Casa5HeyneV2 theme via the Mushroom ↔ HA ZONE 6 bridge. Without it, mushroom-theme-ref.md applies only if Mushroom is already installed. |
| mini-graph-card | Frontend | `mini-graph-card` | Compact history graphs — small, open source, auditable. The placeholder in the Activity view and Energy extension scaffolds. Substitute the native `history-graph` / `statistics-graph` if the user wants no dependency. |
| Statistics Graph Chart Card | Frontend | `Statistics Graph Chart Card` (add by link if not found: `https://github.com/cataseven/Statistics-Graph-Chart-Card`) | Feature-rich graphs — multiple entities, dual axes, period comparison, 14 chart modes, plus a chrome-free `sparkline` mode. Only when the graph needs more than mini-graph-card gives. Heavy (~3.5 MB with translations) — see `graphs-ref.md#sgcc-status`. |
| Advanced History | Integration | `Advanced History` | Sidebar panel for ad-hoc history exploration, rendered with SGCC (requires it, v3.32+). Often the better answer than adding graph cards. See `graphs-ref.md#advanced-history`. |

Declare any optional dependency before generating YAML that uses it
(SKILL.md §1).

---

## #without-bct

### What you get without Bubble Card Tools

Bubble Card Tools enables the Module Editor and Module Store in the Bubble Card UI
editor. Without it, Bubble Card still works fully — you just cannot install or create
modules through the UI. Module Store descriptions are machine-translated: the
browser's built-in translator first, then (BCT 1.1+) a server-side relay with a
disk cache shared by every browser, then a public translation endpoint. Modules can be written manually as YAML and placed in
`/config/bubble_card/modules/` if the integration is installed.

---

## #streamline-limits

### What Streamline Card does not support

- Visual editor in the HA dashboard UI (always shows "Visual editor not supported")
- Template inheritance (templates are self-contained, no base template chaining)
- `!include_dir_named` in UI-mode Lovelace dashboards (YAML-mode only)
