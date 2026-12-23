#!/usr/bin/env bash
set -euo pipefail

# Toujours travailler depuis le dossier du dépôt.
cd "$(dirname "$0")"

NO_VERIFY=0
NO_EXTRACT=0

for arg in "$@"; do
    case "$arg" in
        --no-verify)  NO_VERIFY=1 ;;
        --no-extract) NO_EXTRACT=1 ;;
        *)
            echo "Option inconnue : $arg"
            echo "Usage : $0 [--no-verify] [--no-extract]"
            exit 2
            ;;
    esac
done

# Vérifier les outils et fichiers nécessaires.
for tool in ext/ca65 ext/ld65; do
    if [[ ! -x "$tool" ]]; then
        echo "Erreur : $tool absent ou non exécutable."
        echo "Vérifie les fichiers dans le dossier ext/."
        exit 1
    fi
done

if [[ ! -f OriginalNesHeader.bin ]]; then
    echo "Erreur : OriginalNesHeader.bin introuvable à la racine du dépôt."
    exit 1
fi

if (( NO_VERIFY == 0 )) && [[ ! -f ext/Original.nes ]]; then
    echo "Erreur : ext/Original.nes est nécessaire pour la vérification."
    exit 1
fi

mkdir -p obj bin

# Extraire les fichiers binaires référencés dans src/bins.xml.
if (( NO_EXTRACT == 0 )); then
    echo "Extraction des fichiers binaires..."

    python3 - <<'PY'
import os
import xml.etree.ElementTree as ET

rom_path = "ext/Original.nes"
xml_path = "src/bins.xml"

if not os.path.isfile(rom_path):
    raise SystemExit(f"Erreur : {rom_path} introuvable.")

rom = open(rom_path, "rb").read()
root = ET.parse(xml_path).getroot()

for binary in root.findall("Binary"):
    filename = binary.attrib["FileName"]
    offset = int(binary.attrib["Offset"]) + 16
    length = int(binary.attrib["Length"])

    if offset + length > len(rom):
        raise SystemExit(f"Erreur : données hors limites pour {filename}")

    os.makedirs(os.path.dirname(os.path.join("bin", filename)), exist_ok=True)

    output_path = os.path.join("bin", filename)
    with open(output_path, "wb") as output:
        output.write(rom[offset:offset + length])

print("Extraction terminée.")
PY
fi

# Assembler tous les fichiers ASM, dans l'ordre alphabétique.
shopt -s nullglob
sources=(src/*.asm)

if (( ${#sources[@]} == 0 )); then
    echo "Erreur : aucun fichier src/*.asm trouvé."
    exit 1
fi

objects=()

for src in "${sources[@]}"; do
    base="$(basename "$src" .asm)"
    obj="obj/$base.o"

    echo "Assemblage de $src"
    if ! ./ext/ca65 "$src" -o "$obj" --bin-include-dir ./bin; then
        echo "Échec de l'assemblage : $src"
        exit 1
    fi

    objects+=("$obj")
done

# Lier les fichiers objets.
echo "Édition des liens..."
./ext/ld65 -o bin/Z.bin -C src/Z.cfg "${objects[@]}"

# Ajouter l'en-tête NES au binaire.
echo "Création de la ROM bin/Z.nes..."
cat OriginalNesHeader.bin bin/Z.bin > bin/Z.nes

# Comparer avec la ROM originale, si demandé.
if (( NO_VERIFY == 0 )); then
    echo "Comparaison avec ext/Original.nes..."

    if cmp -s bin/Z.nes ext/Original.nes; then
        echo "ROM image is OK"
    else
        echo "ROM image mismatch"
    fi
fi

echo "Compilation terminée : bin/Z02.nes"
