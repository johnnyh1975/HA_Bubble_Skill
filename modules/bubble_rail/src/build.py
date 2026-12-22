"""Builds ../bubble_rail.yaml from main.js, i18n.js and the form below."""
import json, pathlib, textwrap
import yaml
HERE = pathlib.Path(__file__).parent
VERSION = "0.12"
# English: German, French, Spanish, Italian, Dutch
T = {
 "Messages": ["Meldungen", "Messages", "Mensajes", "Messaggi", "Meldingen"],
 "Template, one message per line, icon in front if you like (mdi:bell Text)": ["Template, eine Meldung pro Zeile, auf Wunsch mit Icon davor (mdi:bell Text)", "Modèle, un message par ligne, avec une icône devant si souhaité (mdi:bell Texte)", "Plantilla, un mensaje por línea, con un icono delante si se quiere (mdi:bell Texto)", "Template, un messaggio per riga, con un'icona davanti se si vuole (mdi:bell Testo)", "Template, één melding per regel, desgewenst met een icoon ervoor (mdi:bell Tekst)"],
 "Only a floating button on these views": ["Nur schwebender Knopf auf diesen Ansichten", "Seulement un bouton flottant sur ces vues", "Solo un botón flotante en estas vistas", "Solo un pulsante fluttuante in queste viste", "Alleen een zwevende knop op deze weergaven"],
 "Hide the header on": ["Kopfzeile ausblenden auf", "Masquer l'en-tête sur", "Ocultar la cabecera en", "Nascondere l'intestazione su", "Kopregel verbergen op"],
 "What each device shows": ["Was jedes Gerät zeigt", "Affichage par appareil", "Qué muestra cada dispositivo", "Cosa mostra ogni dispositivo", "Wat elk apparaat toont"],
 "Phone": ["Handy", "Téléphone", "Móvil", "Telefono", "Telefoon"],
 "Tablet": ["Tablet", "Tablette", "Tableta", "Tablet", "Tablet"],
 "Desktop": ["Desktop", "Ordinateur", "Escritorio", "Desktop", "Desktop"],
 "Floating button bar": ["Schwebende Button-Leiste", "Barre de boutons flottante", "Barra de botones flotante", "Barra di pulsanti fluttuante", "Zwevende knoppenbalk"],
 "Sidebar, open": ["Seitenleiste, offen", "Barre latérale, ouverte", "Barra lateral, abierta", "Barra laterale, aperta", "Zijbalk, open"],
 "Sidebar, collapsed": ["Seitenleiste, eingeklappt", "Barre latérale, réduite", "Barra lateral, contraída", "Barra laterale, compressa", "Zijbalk, ingeklapt"],
 "Neither": ["Nichts davon", "Aucune", "Ninguna", "Nessuna", "Geen van beide"],
 "Phone up to (empty = automatic)": ["Handy bis (leer = automatisch)", "Téléphone jusqu'à (vide = automatique)", "Móvil hasta (vacío = automático)", "Telefono fino a (vuoto = automatico)", "Telefoon tot (leeg = automatisch)"],
 "Tablet up to (empty = automatic)": ["Tablet bis (leer = automatisch)", "Tablette jusqu'à (vide = automatique)", "Tableta hasta (vacío = automático)", "Tablet fino a (vuoto = automatico)", "Tablet tot (leeg = automatisch)"],
 "Sidebar": ["Seitenleiste", "Barre latérale", "Barra lateral", "Barra laterale", "Zijbalk"],
 "Buttons of the floating bar as a menu": ["Buttons der schwebenden Leiste als Menü", "Boutons de la barre flottante comme menu", "Botones de la barra flotante como menú", "Pulsanti della barra fluttuante come menu", "Knoppen van de zwevende balk als menu"],
 "After the first card": ["Nach der ersten Karte", "Après la première carte", "Después de la primera tarjeta", "Dopo la prima scheda", "Na de eerste kaart"],
 "Above all cards": ["Über allen Karten", "Au-dessus de toutes les cartes", "Encima de todas las tarjetas", "Sopra tutte le schede", "Boven alle kaarten"],
 "Below all cards": ["Unter allen Karten", "Sous toutes les cartes", "Debajo de todas las tarjetas", "Sotto tutte le schede", "Onder alle kaarten"],
 "Do not show": ["Nicht anzeigen", "Ne pas afficher", "No mostrar", "Non mostrare", "Niet tonen"],
 "Width when open (empty = 280)": ["Breite, wenn offen (leer = 280)", "Largeur ouverte (vide = 280)", "Ancho abierta (vacío = 280)", "Larghezza aperta (vuoto = 280)", "Breedte indien open (leeg = 280)"],
 "Background (empty = as cards)": ["Hintergrund (leer = wie Karten)", "Arrière-plan (vide = comme les cartes)", "Fondo (vacío = como las tarjetas)", "Sfondo (vuoto = come le schede)", "Achtergrond (leeg = zoals kaarten)"],
 "Hide the Home Assistant sidebar meanwhile": ["Seitenleiste von Home Assistant solange ausblenden", "Masquer la barre latérale de Home Assistant pendant ce temps", "Ocultar mientras tanto la barra lateral de Home Assistant", "Nascondere intanto la barra laterale di Home Assistant", "Zijbalk van Home Assistant ondertussen verbergen"],
}
def pick(name, label, default, *options):
    return {"name": name, "label": label, "default": default, "selector": {"select": {"mode": "dropdown", "options": [{"value": v, "label": l} for v, l in options]}}}
def px(name, label, low, high):
    return {"name": name, "label": label, "selector": {"number": {"min": low, "max": high, "mode": "box", "unit_of_measurement": "px"}}}
MODES = [("bar", "Floating button bar"), ("open", "Sidebar, open"), ("small", "Sidebar, collapsed"), ("none", "Neither")]
FORM = [
 {"type": "expandable", "title": "What each device shows", "icon": "mdi:devices", "expanded": True, "schema": [
  pick("phone", "Phone", "bar", *(m for m in MODES if m[0] != "open")), pick("tablet", "Tablet", "small", *MODES), pick("desktop", "Desktop", "open", *MODES),
  {"name": "hide_header", "label": "Hide the header on", "selector": {"select": {"multiple": True, "mode": "list", "options": [{"value": v, "label": l} for v, l in (("phone", "Phone"), ("tablet", "Tablet"), ("desktop", "Desktop"))]}}},
  {"type": "grid", "schema": [px("phone_max", "Phone up to (empty = automatic)", 300, 4000), px("tablet_max", "Tablet up to (empty = automatic)", 300, 4000)]}]},
 {"type": "expandable", "title": "Sidebar", "icon": "mdi:dock-left", "expanded": True, "schema": [
  pick("menu", "Buttons of the floating bar as a menu", "first", ("first", "After the first card"), ("top", "Above all cards"), ("bottom", "Below all cards"), ("none", "Do not show")),
  {"name": "float_on", "label": "Only a floating button on these views", "selector": {"select": {"multiple": True, "custom_value": True, "mode": "dropdown", "options": []}}},
  px("width", "Width when open (empty = 280)", 160, 600),
  {"name": "background", "label": "Background (empty = as cards)", "selector": {"ui_color": {}}},
  {"name": "hide_ha_sidebar", "label": "Hide the Home Assistant sidebar meanwhile", "selector": {"boolean": {}}}]},
 {"type": "expandable", "title": "Messages", "icon": "mdi:bell-outline", "schema": [
  {"name": "messages", "label": "Template, one message per line, icon in front if you like (mdi:bell Text)", "selector": {"template": {}}}]},
]
ABOUT = """One module for phone, tablet and desktop: your floating button bar or a
collapsible sidebar on the left, whichever you choose per device.
<br><br>
<b>Setup:</b> add a pop-up with the hash <b>#sidebar</b> and put the cards for the
sidebar into it. The settings are in the form of this pop-up. The buttons of
your floating bar (horizontal buttons stack) appear in the sidebar by
themselves.
<br><br>
Keep the module active on all cards (green icon). A view that is opened
directly needs at least one Bubble Card, the floating bar counts.
"""
def used(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("label", "title", "description") and isinstance(v, str): yield v
            else: yield from used(v)
    elif isinstance(o, list):
        for v in o: yield from used(v)
assert set(used(FORM)) == set(T), set(used(FORM)) ^ set(T)
assert all(len(v) == 5 for v in T.values())
js = (HERE / "main.js").read_text().replace("//VERSION", VERSION).replace("//I18N", (HERE / "i18n.js").read_text().replace("//WORDS", json.dumps(T, ensure_ascii=False, indent=1)).strip())
assert not any(s in js for s in ("{{", "{%", "{#")), "Bubble Card would read this as Jinja"
code = "${(() => {\n" + textwrap.indent(js.strip(), "  ") + "\n})()}"
class Plain(yaml.SafeDumper):
    def ignore_aliases(self, data): return True
pad = lambda s: textwrap.indent(s, "    ")
out = (f'bubble_rail:\n  name: "Bubble Rail"\n  version: "{VERSION}"\n  creator: "johnnyh1975"\n  is_global: true\n'
       f'  description: |\n{pad(ABOUT)}  editor:\n{pad(yaml.dump(FORM, Dumper=Plain, allow_unicode=True, sort_keys=False, width=1000))}  code: |\n{pad(code)}\n')
assert yaml.safe_load(out)["bubble_rail"]["code"].strip() == code
(HERE.parent / "bubble_rail.yaml").write_text(out)
print("bubble_rail.yaml", len(out))
