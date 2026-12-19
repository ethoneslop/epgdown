
from datetime import datetime, timedelta, timezone
from xml.etree.ElementTree import (
    Element, SubElement, ElementTree
)

CHANNEL_ID = "ferme.off"
OUTPUT = "ferme.xml"
DAYS = 730

channel_name = "Chaîne fermée"

description = (
    "Cette chaîne a définitivement cessé sa diffusion. "
    "Elle n'est actuellement plus disponible. "
    "Ce programme est un indicateur informatif destiné "
    "à signaler la fermeture de cette chaîne."
)

root = Element("tv", {
    "source-info-name": "Ferme EPG",
    "generator-info-name": "Ferme EPG Generator"
})

channel = SubElement(root, "channel", {
    "id": CHANNEL_ID
})

SubElement(channel, "display-name").text = channel_name

now = datetime.now(timezone.utc).replace(
    hour=0, minute=0, second=0, microsecond=0
)

for day in range(DAYS):
    start = now + timedelta(days=day)
    end = start + timedelta(days=1)

    def xml_date(date):
        return date.strftime("%Y%m%d%H%M%S +0000")

    programme = SubElement(root, "programme", {
        "start": xml_date(start),
        "stop": xml_date(end),
        "channel": CHANNEL_ID
    })

    SubElement(programme, "title", {
        "lang": "fr"
    }).text = "⛔ Chaîne fermée"

    SubElement(programme, "sub-title", {
        "lang": "fr"
    }).text = "Fin de diffusion"

    SubElement(programme, "desc", {
        "lang": "fr"
    }).text = description

    SubElement(programme, "category", {
        "lang": "fr"
    }).text = "Information"

    SubElement(programme, "icon", {
        "src": "https://raw.githubusercontent.com/"
               "REMPLACER/ferme-epg/main/closed.png"
    })

ElementTree(root).write(
    OUTPUT,
    encoding="utf-8",
    xml_declaration=True
)

print(f"EPG généré : {OUTPUT} ({DAYS} jours)")
