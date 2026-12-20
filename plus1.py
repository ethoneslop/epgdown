
import copy
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
SOURCE_URL = "https://xmltvfr.fr/xmltv/xmltv_tnt.xml"
OUTPUT_DIR = Path(".")

SHIFT_HOURS = -1

CHANNELS = {
    "TMC.fr": {
        "output_id": "tmcplus1.ethone",
        "filename": "tmc1.xml"
    },
    "TF1.fr": {
        "output_id": "tf1plus1.ethone",
        "filename": "TF1.xml"
    }
}


def download_xml():
    """Télécharge le fichier XMLTV source."""

    print(f"Téléchargement de {SOURCE_URL}...")

    request = urllib.request.Request(
        SOURCE_URL,
        headers={
            "User-Agent": "Ethone-EPG-Generator/1.0"
        }
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read()

    print(f"Téléchargement terminé : {len(data)} octets")

    return data


def shift_timestamp(value):
    """Décale un timestamp XMLTV d'une heure en arrière."""

    if len(value) < 14:
        raise ValueError(f"Timestamp invalide : {value}")

    original = datetime.strptime(
        value[:14],
        "%Y%m%d%H%M%S"
    )

    shifted = original + timedelta(hours=SHIFT_HOURS)

    return shifted.strftime("%Y%m%d%H%M%S") + value[14:]


def generate_channel(root, source_id, output_id, filename):
    """Génère un fichier XMLTV pour une chaîne."""

    output_root = ET.Element(root.tag, root.attrib)

    # Récupération des informations de la chaîne
    source_channels = [
        channel
        for channel in root.findall("channel")
        if channel.get("id") == source_id
    ]

    if not source_channels:
        raise ValueError(f"Chaîne introuvable : {source_id}")

    # Copie de la chaîne avec son nouvel identifiant
    for channel in source_channels:
        channel_copy = copy.deepcopy(channel)
        channel_copy.set("id", output_id)

        output_root.append(channel_copy)

    # Extraction des programmes
    programme_count = 0

    for programme in root.findall("programme"):

        if programme.get("channel") != source_id:
            continue

        programme_copy = copy.deepcopy(programme)

        # Remplacement de l'identifiant
        programme_copy.set("channel", output_id)

        # Décalage des horaires
        for attribute in ("start", "stop"):

            if attribute in programme_copy.attrib:
                programme_copy.set(
                    attribute,
                    shift_timestamp(
                        programme_copy.get(attribute)
                    )
                )

        output_root.append(programme_copy)
        programme_count += 1

    if programme_count == 0:
        raise ValueError(
            f"Aucun programme trouvé pour {source_id}"
        )

    # Formatage XML
    ET.indent(output_root, space="  ")

    # Écriture du fichier
    output_path = OUTPUT_DIR / filename

    tree = ET.ElementTree(output_root)

    tree.write(
        output_path,
        encoding="UTF-8",
        xml_declaration=True
    )

    print(
        f"[OK] {filename} | "
        f"ID : {output_id} | "
        f"Programmes : {programme_count}"
    )


def main():

    print("====================================")
    print("       ETHONE XMLTV GENERATOR")
    print("====================================")

    # Téléchargement
    xml_data = download_xml()

    # Analyse XML
    print("Analyse du fichier XMLTV...")

    root = ET.fromstring(xml_data)

    # Génération des chaînes
    for source_id, config in CHANNELS.items():

        generate_channel(
            root=root,
            source_id=source_id,
            output_id=config["output_id"],
            filename=config["filename"]
        )

    print("====================================")
    print("Génération terminée avec succès !")
    print("====================================")


if __name__ == "__main__":
    try:
        main()

    except Exception as error:
        print(f"[ERREUR] {error}")
        raise
