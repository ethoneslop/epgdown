
import copy
import gzip
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE_URL = "https://epgx.net/epg.xml.gz"
OUTPUT_FILE = Path("wsport.xml")

SEARCH_TERMS = ("w-sport", "wsport")


def download_xml():
    print("Téléchargement de EPGX...")

    request = urllib.request.Request(
        SOURCE_URL,
        headers={
            "User-Agent": "Ethone-EPG-Generator/1.0"
        }
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        compressed_data = response.read()

    print(f"Archive téléchargée : {len(compressed_data)} octets")

    print("Décompression GZIP...")
    xml_data = gzip.decompress(compressed_data)

    print(f"XML décompressé : {len(xml_data)} octets")

    return xml_data


def matches_channel(channel):
    """Recherche W-Sport dans l'identifiant et les noms."""

    channel_id = channel.get("id", "").lower()

    if any(term in channel_id for term in SEARCH_TERMS):
        return True

    for display_name in channel.findall("display-name"):
        name = "".join(display_name.itertext()).strip().lower()

        if any(term in name for term in SEARCH_TERMS):
            return True

    return False


def generate_epg(xml_data):
    print("Analyse du XMLTV...")

    root = ET.fromstring(xml_data)

    output_root = ET.Element(root.tag, root.attrib)

    # Recherche des chaînes W-Sport
    matching_channels = [
        channel
        for channel in root.findall("channel")
        if matches_channel(channel)
    ]

    if not matching_channels:
        raise ValueError(
            "Aucune chaîne W-Sport trouvée dans le XMLTV."
        )

    channel_ids = {
        channel.get("id")
        for channel in matching_channels
    }

    print(f"Chaînes trouvées : {len(channel_ids)}")

    # Copie des informations des chaînes
    for channel in matching_channels:
        output_root.append(copy.deepcopy(channel))

        print(f"Chaîne : {channel.get('id')}")

    # Extraction des programmes associés
    programme_count = 0

    for programme in root.findall("programme"):
        if programme.get("channel") not in channel_ids:
            continue

        output_root.append(copy.deepcopy(programme))
        programme_count += 1

    if programme_count == 0:
        raise ValueError(
            "La chaîne W-Sport existe mais aucun programme "
            "n'a été trouvé."
        )

    # Formatage XML
    ET.indent(output_root, space="  ")

    # Génération du fichier
    ET.ElementTree(output_root).write(
        OUTPUT_FILE,
        encoding="UTF-8",
        xml_declaration=True
    )

    print("-----------------------------------")
    print("GÉNÉRATION TERMINÉE")
    print(f"Chaînes : {len(channel_ids)}")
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
