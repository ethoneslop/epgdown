
import copy
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE_URL = (
    "https://raw.githubusercontent.com/Permanently/"
    "sky-epg-xmltv/main/guides/london_hd.xml"
)

SOURCE_CHANNEL_ID = "1066.sky.uk"
OUTPUT_CHANNEL_ID = "ArirangTV.ethone"
OUTPUT_FILE = Path("arirang.xml")


def download_xml():
    print("Téléchargement du guide Sky...")

    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Ethone-EPG-Generator/1.0"}
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def generate_epg(xml_data):
    print("Analyse du XMLTV...")

    root = ET.fromstring(xml_data)

    output_root = ET.Element(root.tag, root.attrib)

    # Récupération des informations de la chaîne
    channels = [
        channel
        for channel in root.findall("channel")
        if channel.get("id") == SOURCE_CHANNEL_ID
    ]

    if not channels:
        raise ValueError(
            f"Chaîne introuvable : {SOURCE_CHANNEL_ID}"
        )

    # Copie de la chaîne avec son nouvel identifiant
    for channel in channels:
        channel_copy = copy.deepcopy(channel)
        channel_copy.set("id", OUTPUT_CHANNEL_ID)
        output_root.append(channel_copy)

    # Extraction des programmes
    programme_count = 0

    for programme in root.findall("programme"):
        if programme.get("channel") != SOURCE_CHANNEL_ID:
            continue

        programme_copy = copy.deepcopy(programme)

        # Remplacement de l'identifiant
        programme_copy.set("channel", OUTPUT_CHANNEL_ID)

        output_root.append(programme_copy)
        programme_count += 1

    if programme_count == 0:
        raise ValueError(
            f"Aucun programme trouvé pour {SOURCE_CHANNEL_ID}"
        )

    # Formatage et génération
    ET.indent(output_root, space="  ")

    ET.ElementTree(output_root).write(
        OUTPUT_FILE,
        encoding="UTF-8",
        xml_declaration=True
    )

    print("-----------------------------------")
    print("Génération terminée !")
    print(f"Chaîne : {OUTPUT_CHANNEL_ID}")
    print(f"Programmes : {programme_count}")
    print(f"Fichier : {OUTPUT_FILE}")
    print("-----------------------------------")


def main():
    xml_data = download_xml()
    generate_epg(xml_data)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"[ERREUR] {error}")
        raise
