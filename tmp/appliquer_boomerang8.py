#!/usr/bin/env python3
"""Installe le module ASM dans le checkout leblitzer/loz_asm.
Usage : python appliquer_boomerang8.py [chemin_du_depot]
Placer Z_Boomerang8.asm a cote de ce script.
Les fichiers sont verifies avant toute ecriture.
"""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
src = root / "src"
module = Path(__file__).with_name("Z_Boomerang8.asm").read_text(encoding="utf-8")
files = {n: (src / n).read_text(encoding="utf-8") for n in
         ["Z_01.asm", "Z_05.asm", "Z_07.asm", "Z_SwordBeams.asm"]}

def once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Point de raccordement introuvable ou ambigu : {old!r}")
    return text.replace(old, new, 1)

if "FireEightBoomerangs" in files["Z_SwordBeams.asm"]:
    raise SystemExit("Extension deja installee.")

s = files["Z_01.asm"]
s = once(s, ".IMPORT CheckMonsterAllSwordShots",
         ".IMPORT CheckMonsterAllSwordShots\n.IMPORT CheckMonsterAllBoomerangs\n.EXPORT CheckMonsterBoomerangOrFoodCollision")
s = once(s, "    JSR CheckMonsterBoomerangOrFoodCollision",
         "    JSR CheckMonsterAllBoomerangs")
files["Z_01.asm"] = s

s = files["Z_07.asm"]
s = once(s, ".IMPORT UpdateAllSwordShots",
         ".IMPORT UpdateAllSwordShots\n.IMPORT UpdateAllBoomerangs\n.EXPORT UpdateBoomerangOrFood")
s = once(s, "    JSR UpdateBoomerangOrFood", "    JSR UpdateAllBoomerangs")
files["Z_07.asm"] = s

s = files["Z_05.asm"]
s = once(s, ".IMPORT ResetSwordShots",
         ".IMPORT ResetSwordShots\n.IMPORT FireEightBoomerangs\n.IMPORT AnyBoomerangOrFoodActive")
# Corps existant de WieldBoomerang : 57 octets, remplaces
# par JMP (3 octets) + 54 octets de remplissage.
pattern = r"(?ms)^WieldBoomerang:\n.*?(?=^L14E71_Exit:)"
matches = list(re.finditer(pattern, s))
if len(matches) != 1 or "STA ObjDir, X" not in matches[0].group():
    raise RuntimeError("WieldBoomerang ne correspond pas a la version inspectee.")
s = re.sub(pattern, "WieldBoomerang:\n    JMP FireEightBoomerangs\n    .RES 54, $EA\n\n", s, count=1)
# Remplace 4 octets (LDX #imm / LDA zp,X) par JSR + NOP.
pattern = r"(?m)(^WieldFood:\n[^\n]*\n)    LDX #\$0F\n\n[^\n]*\n    LDA ObjState, X\n"
s, n = re.subn(pattern, r"\g<1>    JSR AnyBoomerangOrFoodActive\n    NOP\n", s, count=1)
if n != 1:
    raise RuntimeError("WieldFood ne correspond pas a la version inspectee.")
files["Z_05.asm"] = s

s = files["Z_SwordBeams.asm"]
s = once(s, "    STA ExtraState+2\n    RTS",
         "    STA ExtraState+2\n    JMP ResetExtraBoomerangs")
# Le module est ajoute au fichier deja assemble par le Makefile,
# pour ne pas ajouter d'objet ni de modification au linker.
s += "\n\n" + module.rstrip() + "\n"
files["Z_SwordBeams.asm"] = s

for n, content in files.items():
    p = src / n
    backup = p.with_suffix(p.suffix + ".bak")
    if backup.exists():
        raise RuntimeError(f"Sauvegarde deja presente : {backup}")
for n, content in files.items():
    p = src / n
    p.with_suffix(p.suffix + ".bak").write_bytes(p.read_bytes())
    p.write_text(content, encoding="utf-8")
    print("Modifie :", p)
print("Termine. Recompiler le projet et verifier dans un emulateur.")
