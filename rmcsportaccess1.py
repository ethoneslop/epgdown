import requests
import xml.etree.ElementTree as ET

SOURCE_URL = "https://xmltvfr.fr/xmltv/xmltv_fr.xml"
CHANNEL_ID = "RMCSportAccess1.fr"
OUTPUT_FILE = "rmcsportaccess.xml"


def main():
    print("Téléchargement de l'EPG...")

    response = requests.get(SOURCE_URL, timeout=120)
    response.raise_for_status()

    print("Lecture du XML...")
    root = ET.fromstring(response.content)

    # Récupération de la chaîne
    channel = root.find(f"./channel[@id='{CHANNEL_ID}']")

    if channel is None:
        raise ValueError(f"Chaîne introuvable : {CHANNEL_ID}")

    # Création du XML de sortie
    output_root = ET.Element("tv")

    output_root.append(channel)

    # Récupération des programmes de cette chaîne
    programmes = root.findall(
        f"./programme[@channel='{CHANNEL_ID}']"
    )

    for programme in programmes:
        output_root.append(programme)

    print(f"{len(programmes)} programmes récupérés.")

    # Génération du fichier XML
    tree = ET.ElementTree(output_root)
    ET.indent(tree, space="  ")

    tree.write(
        OUTPUT_FILE,
        encoding="UTF-8",
        xml_declaration=True
    )

    print(f"Fichier généré : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
