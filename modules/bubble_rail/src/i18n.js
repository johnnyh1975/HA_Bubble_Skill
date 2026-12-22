// Form labels in the user's language. Bubble Card has no hook for this yet, so
// the editor's schema step is extended; without it the form stays in English.
if (!window.bubbleRailForm) {
  const proto = customElements.get('bubble-card-editor')?.prototype;
  const base = proto?._getProcessedSchema;
  if (typeof base === 'function') {
    window.bubbleRailForm = true;
    const langs = ['de', 'fr', 'es', 'it', 'nl'];
    const words = //WORDS;
    const flag = (k) => { try { return localStorage.getItem(k) === '1'; } catch (e) { return false; } };
    proto._getProcessedSchema = function (id, ...rest) {
      const schema = base.call(this, id, ...rest);
      if (id !== 'bubble_rail') return schema;
      try {
        const lang = flag('bubble-card-editor-english') ? 'en' : this.hass?.locale?.language || 'en';
        // Bubble Card's own machine translation is on: leave the English text to it
        const at = flag('bubble-card-module-translation') ? -1 : langs.indexOf(lang.split('-')[0]);
        const walk = (o) => {
          if (!o || typeof o !== 'object') return;
          // Offer the views of this dashboard, nobody should have to type a path
          if (o.name === 'float_on') o.selector.select.options = (window.bubbleRail?.dash?.views || []).map((v, i) => ({ value: v.path || String(i), label: v.title || v.path || String(i + 1) }));
          if (at >= 0) for (const k of ['label', 'title', 'description', 'warn_text']) if (typeof o[k] === 'string') o[k] = words[o[k]]?.[at] || o[k];
          for (const v of Object.values(o)) walk(v);
        };
        walk(schema);
      } catch (e) { console.warn('Bubble Rail: form texts', e); }
      return schema;
    };
  }
}
