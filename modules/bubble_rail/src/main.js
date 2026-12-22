// Runs on every Bubble Card, so the first lines decide quickly
//I18N
const type = this.config.card_type;
let root = card.blRailRoot;
if (!root) {
  let inside = false;
  for (root = card; root && root.tagName !== 'HUI-ROOT'; root = root.parentNode || root.host) if (root.id === 'bubble-rail') inside = true;
  if (!root?.shadowRoot) return '';
  card.blRailRoot = root;
  card.blRailInside = inside;
}

// A card inside the rail: follow the open page, and shrink to the icon with it
if (card.blRailInside) {
  const tap = this.config.button_action?.tap_action || this.config.tap_action;
  const me = card.getRootNode().host;
  me.blRailPath = tap?.action === 'navigate' ? tap.navigation_path : null;
  window.bubbleRail?.join?.(me, this.config.name, tap);
  return `@container (max-width: 120px) {
    .bubble-name-container, .bubble-sub-button-container, .bubble-buttons-container { display: none !important; }
    .bubble-main-icon-container { background: none !important; margin: 0 !important; min-width: 100% !important; min-height: 100% !important; }
    .bubble-main-icon { color: var(--primary-text-color) !important; opacity: 1 !important; }
    ${type === 'button' ? (this.config.button_type === 'slider' ? '.bubble-range-slider { pointer-events: none !important; }' : '.bubble-icon-container { pointer-events: none !important; }') : ''}
    ${type === 'separator' ? '.bubble-icon, .bubble-name { display: none !important; } .bubble-line { margin: 0 8px !important; }' : ''}
  }`;
}

// The floating bar stays the card it is, it only shows on the devices set for it
// and a footer of sub-buttons starts beside the arrow. Dashboards without a rail get none of this.
const css = () => (!window.bubbleRail?.on ? '' : type === 'horizontal-buttons-stack' ? '.horizontal-buttons-stack-card:not(.editor) { display: var(--bubble-rail-bar, block) !important; }' : type === 'sub-buttons' ? `
  ha-card.footer-mode:not(.editor) { --bubble-sub-buttons-content-inline-start: calc(var(--bubble-content-inline-start, var(--ha-sidebar-width, 0px)) + var(--bubble-rail-room, 0px)) !important; }
  @media (max-width: 600px) { ha-card.footer-mode:not(.editor) { inset-inline-start: calc(var(--bubble-sub-buttons-content-inline-start) + 8px) !important; width: calc(100% - var(--bubble-sub-buttons-content-inline-start) - 16px) !important; } }` : '');

// ---------- Settings: the pop-up #sidebar, its cards fill the rail ----------
const dash = root.lovelace?.config || {}, version = '//VERSION';
const old = window.bubbleRail;
if (old && old.root === root && old.dash === dash && old.version === version) return css();
// A dashboard that was left must not touch the rail of the open one
if (!root.isConnected) return css();
let pop = null, bar = null;
const search = (o) => {
  if (!o || typeof o !== 'object') return;
  if (o.type === 'custom:bubble-card') {
    if (!pop && o.card_type === 'pop-up' && o.hash === '#sidebar' && ![].concat(o.modules || []).includes('!bubble_rail')) pop = o;
    if (!bar && o.card_type === 'horizontal-buttons-stack') bar = o;
  }
  for (const v of Object.values(o)) search(v);
};
search(dash.views);
const cfg = pop?.bubble_rail || {};
const key = pop ? JSON.stringify([pop.cards, cfg, bar]) : '';
if (old && old.root === root && old.key === key && old.version === version) { old.dash = dash; old.refresh(); return css(); }
old?.destroy();
if (!pop) { window.bubbleRail = { root, dash, key, version, refresh() {}, update() {}, destroy() {} }; return css(); }

const box = root.shadowRoot.querySelector('#view')?.parentNode;
if (!box) return css();
const ha = document.querySelector('home-assistant');
const stops = [];
const listen = (target, name, fn) => { target.addEventListener(name, fn); stops.push(() => target.removeEventListener(name, fn)); };
const el = (tag, cls, parent) => { const e = document.createElement(tag); if (cls) e.className = cls; parent?.appendChild(e); return e; };
const addStyle = (where, text) => { const s = el('style', '', where); s.textContent = text; return () => s.remove(); };
const num = (v, f) => (Number(v) > 0 ? Number(v) : f);

// ---------- What each device shows ----------
// By itself: narrow or a small touch screen (also turned sideways) is a phone, any
// other touch screen a tablet, the rest a desktop. Own limits go by width alone.
const touch = window.matchMedia('(pointer: coarse)');
const device = () => {
  const phone = num(cfg.phone_max, 0), tablet = num(cfg.tablet_max, 0);
  if (innerWidth <= (phone || (touch.matches ? 599 : 767))) return 'phone';
  if (!phone && touch.matches && Math.min(screen.width, screen.height) < 600) return 'phone';
  return (tablet ? innerWidth <= tablet : touch.matches) ? 'tablet' : 'desktop';
};
const wanted = (d) => cfg[d] || { phone: 'bar', tablet: 'small', desktop: 'open' }[d];
const slot = (d) => 'bubble-rail-' + d;
// The choice made with the arrow, valid until the form asks for something else
const local = {};
const remembered = (d) => {
  let v = local[d];
  if (!v) try { v = localStorage.getItem(slot(d)); } catch (e) { /* no storage */ }
  const [from, to] = String(v || '').split(':');
  return from === wanted(d) && ['open', 'small'].includes(to) ? to : null;
};
const wide = num(cfg.width, 280), narrow = 80;

stops.push(addStyle(root.shadowRoot, `
  #bubble-rail { position: fixed; z-index: 5; bottom: 0; top: var(--bubble-rail-top, 56px); inset-inline-start: var(--ha-sidebar-width, 0px); width: var(--bubble-rail-width); transition: width .25s ease; }
  #bubble-rail[hidden] { display: none; }
  #bubble-rail:not([hidden]) ~ #view { margin-inline-start: var(--bubble-rail-space); width: calc(100% - var(--bubble-rail-space)); transition: margin .25s ease, width .25s ease; }
  @media (prefers-reduced-motion: reduce) { #bubble-rail, #bubble-rail ~ #view { transition: none !important; } }`));

// Header off per device. Edit mode always keeps it, that is the way back
const bare = el('style', '', root.shadowRoot);
bare.media = 'not all';
bare.textContent = `
  div:not(.edit-mode) { --header-height: 0px; }
  div:not(.edit-mode) > .header { display: none !important; }
  div:not(.edit-mode) > #view { padding-top: var(--safe-area-inset-top, 0px) !important; margin-top: 0 !important; min-height: 100vh !important; }`;
stops.push(() => bare.remove());

const host = document.createElement('div');
host.id = 'bubble-rail';
const shadow = host.attachShadow({ mode: 'open' });
addStyle(shadow, `
  :host { display: flex; box-sizing: border-box; padding-block: 8px calc(8px + var(--safe-area-inset-bottom, 0px)); padding-inline: 8px 0; container-type: inline-size; }
  .panel { flex: 1; min-width: 0; display: flex; flex-direction: column; overflow: hidden; box-sizing: border-box; border-radius: 36px; background: var(--bubble-rail-background, var(--ha-card-background, var(--card-background-color))); box-shadow: 0 1px 4px rgba(0, 0, 0, .16); }
  .cards { flex: 1; min-height: 0; overflow: hidden auto; scrollbar-width: none; display: flex; flex-direction: column; gap: 8px; padding: 8px; box-sizing: border-box; }
  .cards::-webkit-scrollbar { display: none; }
  .cards > * { flex: none; min-width: 0; }
  .wide { --ha-card-background: transparent; --ha-card-border-width: 0; --ha-card-box-shadow: none; }
  .small .wide { display: none !important; }
  .foot:not(:empty) { flex: none; padding: 0 8px 12px; text-align: center; display: flex; flex-direction: column; }
  .foot > * { flex: none; min-width: 0; height: auto; }
  .small .foot { padding: 0 8px; }
  .messages { margin: 0 0 8px; padding: 4px 0; max-height: 216px; overflow: hidden auto; scrollbar-width: none; list-style: none; text-align: start; border-radius: 28px; background: color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); }
  .messages li { display: flex; align-items: center; gap: 14px; min-height: 40px; padding: 4px 16px 4px 17px; box-sizing: border-box; font: 600 13px/1.35 var(--ha-font-family-body, Roboto, sans-serif); color: var(--primary-text-color); overflow-wrap: anywhere; }
  .messages ha-icon { flex: none; }
  .messages[hidden], .bell[hidden], .count[hidden], .panel:not(.small) .bell, .small .messages { display: none; }
  .bell { all: unset; position: relative; display: flex; align-items: center; justify-content: center; width: 56px; height: 56px; margin-bottom: 80px; cursor: pointer; border-radius: 50%; color: var(--primary-text-color); background: color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); }
  .bell:focus-visible { outline: 2px solid var(--primary-color); outline-offset: -2px; }
  .count { position: absolute; top: 0; inset-inline-end: 0; min-width: 20px; height: 20px; padding: 0 5px; box-sizing: border-box; border-radius: 10px; font: 700 12px/20px var(--ha-font-family-body, Roboto, sans-serif); text-align: center; color: #000; background: var(--warning-color, #ffa600); }
  .toggle .count { top: -4px; inset-inline-end: -4px; }
  :host(:not(.float)) .toggle .count, :host(.up) .toggle .count { display: none; }
  .toggle { all: unset; box-sizing: border-box; border: 1px solid var(--divider-color); position: absolute; inset-inline-end: -15px; bottom: calc(44px + var(--safe-area-inset-bottom, 0px)); width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; cursor: pointer; color: var(--primary-text-color); --mdc-icon-size: 20px; border-radius: 50%; background: var(--bubble-rail-background, var(--ha-card-background, var(--card-background-color))); box-shadow: 0 1px 4px rgba(0, 0, 0, .32); }
  .toggle::before { content: ''; position: absolute; inset: -8px; border-radius: 50%; }
  .toggle:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .toggle ha-icon { display: flex; transition: transform .25s ease; }
  .small + .toggle ha-icon { transform: rotate(180deg); }
  :host(:dir(rtl)) .toggle ha-icon { scale: -1 1; }
  /* Floating bar instead of the rail: only the messages, as a bell above the bar */
  .voice { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: pre-line; }
  .tray { display: none; }
  :host(.bar) { pointer-events: none; }
  :host(.bar) .panel, :host(.bar) .toggle { display: none; }
  :host(.bar) .tray { position: absolute; bottom: 79px; inset-inline: 12px; display: flex; flex-direction: column; align-items: flex-end; gap: 12px; }
  .tray > * { pointer-events: auto; box-shadow: 0 2px 12px rgba(0, 0, 0, .3); background: linear-gradient(color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent) 0 0), var(--ha-card-background, var(--card-background-color)); }
  .tray .bell { width: 48px; height: 48px; margin: 0; }
  .tray .count { top: -4px; inset-inline-end: -4px; }
  .tray .messages { width: 100%; max-width: 420px; max-height: 50vh; margin: 0; box-sizing: border-box; }
  .tray:not(.show) .messages { display: none; }
  /* Views that need the whole page: only the button floats, the rail rises over the page */
  :host(.float) { pointer-events: none; }
  :host(.float) .panel, :host(.float) .toggle { pointer-events: auto; }
  :host(.float) .panel { transition: transform .3s ease, visibility .3s; box-shadow: 0 4px 24px rgba(0, 0, 0, .35); }
  :host(.float:not(.up)) .panel { visibility: hidden; transform: translateY(calc(100% + 32px)); }
  :host(.float:not(.up)) .toggle { inset-inline: 16px auto; bottom: calc(16px + var(--safe-area-inset-bottom, 0px)); width: 48px; height: 48px; --mdc-icon-size: 28px; }
  :host(.float) .toggle ha-icon { transform: rotate(-90deg); }
  :host(.float:not(.up)) .toggle ha-icon { transform: rotate(90deg); }
  @media (prefers-reduced-motion: reduce) { .toggle ha-icon, .panel { transition: none !important; } }`);
if (cfg.background) host.style.setProperty('--bubble-rail-background', /^[a-z][a-z-]*$/.test(cfg.background) ? `var(--${cfg.background}-color, ${cfg.background})` : cfg.background);
const panel = el('div', 'panel', shadow);
const list = el('nav', 'cards', panel);
const foot = el('div', 'foot', panel);
const button = el('button', 'toggle', shadow);
button.type = 'button';
const tray = el('div', 'tray', shadow);
const badge = el('span', 'count', button);
badge.hidden = true;
const lang = (ha.hass.locale?.language || 'en').split('-')[0];
const [fold, unfold] = { de: ['Einklappen', 'Ausklappen'], fr: ['Réduire', 'Développer'], es: ['Contraer', 'Expandir'], it: ['Comprimi', 'Espandi'], nl: ['Inklappen', 'Uitklappen'] }[lang] || ['Collapse', 'Expand'];
el('ha-icon', '', button).setAttribute('icon', 'mdi:chevron-left');

// ---------- Cards, plus the buttons of the floating bar as a menu ----------
const menu = [];
for (let i = 1; bar && bar[i + '_link'] !== undefined; i++) {
  menu.push({ type: 'custom:bubble-card', card_type: 'button', button_type: 'name', name: bar[i + '_name'] || ' ', icon: bar[i + '_icon'] || 'mdi:circle-small', card_layout: 'large',
    tap_action: { action: 'none' }, button_action: { tap_action: { action: 'navigate', navigation_path: bar[i + '_link'] } } });
}
const cards = [...(pop.cards || [])];
const at = { top: 0, first: 1, bottom: cards.length }[cfg.menu || 'first'];
if (at !== undefined) cards.splice(at, 0, ...menu);
// The weather stays at the lower edge, centered, however long the rail gets
const isWeather = (c) => /weather/.test(c?.type || '');
const center = (e, tries = 0) => {
  const inner = e.firstElementChild?.shadowRoot;
  if (!inner) { if (tries < 50 && host.isConnected) setTimeout(center, 100, e, tries + 1); return; }
  if (!inner.querySelector('.bubble-rail-center')) {
    addStyle(inner, '.content { justify-content: center !important; } .info { flex: 0 1 auto !important; } .forecast { justify-content: safe center !important; }');
    inner.lastElementChild.className = 'bubble-rail-center';
  }
};
let built = null, news = null;

// ---------- Messages: one per line, or one per <li> as in Sidebar Card ----------
const tell = () => {
  const box = el('ul', 'messages', foot), bell = el('button', 'bell', foot);
  const voice = el('div', 'voice', shadow);
  voice.setAttribute('role', 'status');
  bell.type = 'button';
  el('ha-icon', '', bell).setAttribute('icon', 'mdi:bell-outline');
  const count = el('span', 'count', bell);
  bell.addEventListener('click', () => {
    if (host.classList.contains('bar')) { tray.classList.toggle('show'); said(); }
    else button.click();
  });
  // Only as a bell above the bar does it open something of its own
  const said = () => { if (host.classList.contains('bar')) bell.setAttribute('aria-expanded', String(tray.classList.contains('show'))); else bell.removeAttribute('aria-expanded'); };
  const show = (lines) => {
    box.replaceChildren();
    for (const [icon, text] of lines) {
      const li = el('li', '', box);
      el('ha-icon', '', li).setAttribute('icon', icon);
      // Only ever text, a template cannot bring its own markup into the page
      el('span', '', li).textContent = text;
    }
    count.textContent = badge.textContent = lines.length;
    bell.title = voice.textContent = lines.map((l) => l[1]).join('\n');
    bell.setAttribute('aria-label', lines.length + ': ' + lines.map((l) => l[1]).join(', '));
    box.hidden = bell.hidden = badge.hidden = !lines.length;
    if (!lines.length) tray.classList.remove('show');
  };
  const read = (result) => {
    const raw = String(result ?? ''), found = [];
    const add = (text, icon) => {
      const line = text.replace(/\s+/g, ' ').trim();
      let m = /^([a-z][a-z0-9_-]*):[a-z0-9][a-z0-9_-]*(?= |$)/.exec(line);
      // "co2:1200 ppm" is no icon, only sets that exist are
      if (m && !['mdi', 'hass'].includes(m[1]) && !window.customIcons?.[m[1]] && !window.customIconsets?.[m[1]]) m = null;
      const words = m ? line.slice(m[0].length).trim() : line;
      if (words) found.push([icon || m?.[0] || 'mdi:information-outline', words]);
    };
    if (/<li[\s>]/i.test(raw)) {
      for (const li of new DOMParser().parseFromString(raw, 'text/html').querySelectorAll('li')) add(li.textContent, li.querySelector('ha-icon')?.getAttribute('icon'));
    } else raw.split('\n').forEach((line) => add(line));
    return found;
  };
  // A broken template says so instead of silently showing nothing
  const fail = (text) => { console.warn('Bubble Rail: messages', text); show([['mdi:alert-outline', String(text)]]); };
  show([]);
  let end = null;
  const start = () => {
    let stop = null, dead = false;
    end = () => { dead = true; stop?.(); end = null; };
    ha.hass.connection.subscribeMessage((r) => {
      if (dead) return;
      if (r.error) { if (r.level !== 'WARNING') fail(r.error); } else show(read(r.result));
    }, { type: 'render_template', template: String(cfg.messages), report_errors: true })
      .then((f) => { if (dead) f(); else stop = f; }, (e) => { if (!dead) fail(e?.message || e); });
  };
  start();
  stops.push(() => { end?.(); voice.remove(); });
  return {
    seat(place) { if (box.parentNode !== place || place.firstChild !== box) place.prepend(box, bell); said(); },
    said,
    // Nobody listens on a dashboard that was left
    listen(on) { if (on && !end) start(); else if (!on) end?.(); },
  };
};
const build = () => {
  built = cards.map((c) => {
    const e = document.createElement('hui-card');
    e.hass = ha.hass;
    // As many forecast days as fit side by side
    e.config = c.type === 'weather-forecast' && !c.forecast_slots ? { ...c, forecast_slots: Math.max(1, Math.floor((wide - 56) / 64)) } : c;
    e.load();
    // Only Bubble Cards know how to shrink to an icon
    if (!JSON.stringify(c).includes('custom:bubble-card')) e.classList.add('wide');
    (isWeather(c) ? foot : list).appendChild(e);
    if (c.type === 'weather-forecast') { center(e); e.addEventListener('card-updated', () => center(e)); }
    return e;
  });
};

// ---------- Open page ----------
const members = new Set();
const plain = (path) => { try { return decodeURI(path); } catch (e) { return path; } };
const paint = () => {
  const page = plain(location.pathname), hash = plain(location.hash);
  for (const c of members) {
    if (!c.isConnected) { members.delete(c); continue; }
    const p = plain(c.blRailPath || '');
    const on = !!p && (p.startsWith('#') ? p === hash : p === page + hash);
    if (on === c.blRailOn) continue;
    c.blRailOn = on;
    if (on) c.style.setProperty('--bubble-button-main-background-color', 'color-mix(in srgb, var(--bubble-accent-color, var(--primary-color)) 30%, var(--card-background-color, transparent))');
    else c.style.removeProperty('--bubble-button-main-background-color');
    if (on) c.setAttribute('aria-current', 'page'); else c.removeAttribute('aria-current');
  }
};

// HA's own sidebar: gone while this rail shows, back everywhere else
let showHa = null;
const hideHa = (want) => {
  if (want === !!showHa) return;
  if (!want) { showHa(); showHa = null; return; }
  const main = ha.shadowRoot?.querySelector('home-assistant-main');
  const drawer = main?.shadowRoot?.querySelector('ha-drawer');
  if (!drawer?.shadowRoot) return;
  const undo = [
    addStyle(main.shadowRoot, ':host(:not([modal])) { --ha-sidebar-width: 0px !important; }'),
    addStyle(drawer.shadowRoot, ':host(:not([type="modal"])) .sidebar-shell { display: none !important; } :host(:not([type="modal"])) .app-content { padding-inline-start: 0 !important; }'),
  ];
  showHa = () => undo.forEach((f) => f());
};

// ---------- Apply ----------
let shown = false, float = false, up = false, gone = false;
const apply = () => {
  if (gone) return;
  const d = device(), want = wanted(d);
  shown = want === 'open' || want === 'small';
  const mode = shown ? remembered(d) || want : want;
  root.style.setProperty('--bubble-rail-bar', want === 'bar' ? 'block' : 'none');
  hideHa(shown && cfg.hide_ha_sidebar === true && root.isConnected);
  const editing = box.classList.contains('edit-mode');
  bare.media = !editing && [].concat(cfg.hide_header || []).includes(d) ? 'all' : 'not all';
  const bar = want === 'bar' && !!cfg.messages && !editing;
  host.classList.toggle('bar', bar);
  host.hidden = !shown && !bar;
  if (cfg.messages && (shown || bar)) { news ??= tell(); news.seat(bar ? tray : foot); }
  if (!shown) {
    up = float = false;
    host.classList.remove('float', 'up');
    root.style.removeProperty('--bubble-content-inline-start');
    root.style.setProperty('--bubble-rail-width', 'calc(100% - var(--ha-sidebar-width, 0px))');
    root.style.setProperty('--bubble-rail-space', '0px');
    return;
  }
  // The open view, found the way Home Assistant does
  const at = plain(location.pathname).split('/')[2] || '0', views = me.dash.views || [];
  const index = Math.max(views.findIndex((v, i) => v.path === at || i === Number(at)), 0), view = views[index];
  float = [].concat(cfg.float_on || []).map(String).some((p) => p === view?.path || p === String(index) || plain(p) === plain(location.pathname));
  if (!float) up = false;
  host.classList.toggle('float', float);
  host.classList.toggle('up', up);
  const small = mode === 'small' && !float, folded = small || (float && !up);
  const w = (small ? narrow : wide) + 'px';
  // On a phone the open rail lies over the page instead of squeezing it
  // Sections keep their distance, in other views the arrow needs its own room
  const room = d !== 'phone' && view?.type === 'sections' && innerWidth > 600 ? 0 : 16;
  const space = (float ? 0 : (small || d === 'phone' ? narrow : wide) + room) + 'px';
  root.style.setProperty('--bubble-rail-width', w);
  root.style.setProperty('--bubble-rail-space', space);
  root.style.setProperty('--bubble-rail-room', float ? '0px' : 16 - room + 'px');
  // Pop-ups center themselves on what is left of the page
  root.style.setProperty('--bubble-content-inline-start', `calc(var(--ha-sidebar-width, 0px) + ${space})`);
  panel.classList.toggle('small', small);
  button.setAttribute('aria-expanded', String(!folded));
  button.title = folded ? unfold : fold;
  button.setAttribute('aria-label', button.title);
  const area = root.shadowRoot.querySelector('#view');
  if (area) host.style.setProperty('--bubble-rail-top', getComputedStyle(area).paddingTop);
  if (!built) build();
  paint();
};
const sink = (back) => {
  tray.classList.remove('show');
  news?.said();
  if (!up) return;
  up = false;
  // Keyboard users continue at the button, not at the top of the page
  if (back && shadow.activeElement) button.focus();
  apply();
};
listen(button, 'click', () => {
  if (float) { up = !up; apply(); return; }
  const d = device();
  local[d] = wanted(d) + ':' + (panel.classList.contains('small') ? 'open' : 'small');
  try { localStorage.setItem(slot(d), local[d]); } catch (e) { /* then only until the page is reloaded */ }
  apply();
});
listen(window, 'resize', apply);
listen(touch, 'change', apply);
listen(window, 'pointerdown', (e) => { if (!e.composedPath().includes(host)) sink(); });
listen(window, 'keydown', (e) => { if (e.key === 'Escape') sink(true); });
for (const name of ['location-changed', 'popstate']) listen(window, name, () => { sink(); setTimeout(apply, 50); });
listen(window, 'hashchange', paint);
const watch = new MutationObserver(apply);
watch.observe(box, { attributes: true, attributeFilter: ['class'] });
stops.push(() => watch.disconnect());

const me = window.bubbleRail = {
  root, dash, key, version, on: true, refresh: apply,
  join(c, name, tap) {
    // A template as name would only show its source as a tooltip
    if (name?.trim?.() && !/\{[%{]/.test(name)) c.title = name;
    if (members.has(c)) return;
    members.add(c);
    // Bubble buttons only know pointers, the menu has to work with the keyboard as well
    if (tap?.action === 'navigate') {
      c.tabIndex = 0;
      c.setAttribute('role', 'link');
      c.addEventListener('keydown', (e) => {
        if (e.key !== 'Enter' || e.composedPath()[0] !== c) return;
        history.pushState(null, '', c.blRailPath);
        window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
      });
    }
    paint();
  },
  update(h) {
    // Home Assistant parks a panel after five minutes in the background and brings it back
    const here = root.isConnected;
    hideHa(here && shown && cfg.hide_ha_sidebar === true);
    news?.listen(here);
    if (here && shown && built) for (const e of built) e.hass = h;
  },
  destroy() {
    gone = true;
    stops.forEach((f) => f());
    hideHa(false);
    host.remove();
    for (const v of ['bar', 'width', 'space', 'room']) root.style.removeProperty('--bubble-rail-' + v);
    root.style.removeProperty('--bubble-content-inline-start');
  },
};
if (!window.bubbleRailFeed) {
  window.bubbleRailFeed = { set hass(h) { if (h) window.bubbleRail?.update?.(h); } };
  ha.provideHass(window.bubbleRailFeed);
}
box.insertBefore(host, root.shadowRoot.querySelector('#view'));
apply();
return css();
