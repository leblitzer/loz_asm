#!/usr/bin/env python3
"""Etend le ramassage aux sept boomerangs supplementaires.
A appliquer APRES corriger_boomerang8.py sur loz_asm.
Usage : python3 corriger_ramassage_boomerang8.py [chemin_du_depot]
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
p = root / "src"
names = ("Z_04.asm", "Z_SwordBeams.asm")
original = {name:(p/name).read_text(encoding="utf-8") for name in names}
item_code = original["Z_04.asm"]
multishot = original["Z_SwordBeams.asm"]

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Point de modification absent ou ambigu : {old!r}")
    return text.replace(old, new, 1)

if "Banked_B8CheckItemPickup:" in multishot:
    raise SystemExit("Correction de ramassage deja installee.")
if "B8PublicCall:" not in multishot or 'BANK_00_EXTRA' not in multishot:
    raise SystemExit("Installez d'abord corriger_boomerang8.py.")

# Apres le test original, Link a retrouve sa position.
# Remplace LDX absolu (3 octets) + LDA zero-page,X (2 octets)
# par LDY immediat (2 octets) + JSR (3 octets).
# Le nouvel appel rend X et A identiques au bloc remplace.
item_code = replace_once(item_code, ".IMPORT TryTakeItem",
    ".IMPORT TryTakeItem\n.IMPORT B8PublicCall")
pat = (r"(?m)^    LDX CurObjIndex[^\n]*\n"
       r"(?:\s*;[^\n]*\n|\n)*"
       r"    LDA Item_ObjItemId, X\n(?=    CMP #\$FF)")
item_code,n = re.subn(pat,
    "    LDY #$09                     ; test des boomerangs supplementaires\n"
    "    JSR B8PublicCall             ; X = objet, A = type de l'objet\n",
    item_code)
if n != 1:
    raise RuntimeError("Le bloc de fin de UpdateItem ne correspond pas au depot inspecte.")

multishot = replace_once(multishot, ".IMPORT SwitchBank",
    ".IMPORT SwitchBank\n.IMPORT TryTakeItem\n.EXPORT B8PublicCall")

# Ajoute l'appel original TryTakeItem (index 6) au trampoline RAM.
# Ajoute une seule entree publique (index 9) a la table ROM.
for table,extra,expected in [
    ("B8OldLo", "<TryTakeItem", 6),
    ("B8OldHi", ">TryTakeItem", 6),
    ("B8OldY", "$00", 6),
    ("B8EntryLo", "<(Banked_B8CheckItemPickup-1)", 9),
    ("B8EntryHi", ">(Banked_B8CheckItemPickup-1)", 9),
]:
    pat = rf"(?m)^({table}:\s*\.BYTE\s+)([^\n]+)$"
    matches = list(re.finditer(pat,multishot))
    if len(matches) != 1 or len(matches[0][2].split(",")) != expected:
        raise RuntimeError(f"Table de transition inattendue : {table}")
    multishot = re.sub(pat, lambda m:m[1]+m[2]+","+extra,
                        multishot, count=1)

# Donnees deja presentes : B8State, B8X, B8Y et B8Index.
# La routine reste dans BANK_00_EXTRA, pas dans BANK_01_CODE.
routine = """
; Ramassage par chacun des sept boomerangs supplementaires.
; Appelee dans UpdateItem, apres le test original du projectile.
; ObjState,X = Item_ObjItemId,X (les deux sont a $AC).
Banked_B8CheckItemPickup:
    LDX CurObjIndex
    LDA ObjState,X
    CMP #$FF
    BEQ @done                   ; objet deja ramasse
    LDA $0D
    CMP #$02
    BNE @done                   ; iteration boomerang seule

    ; Sauvegarde la position reelle du joueur.
    LDA ObjX
    PHA
    LDA ObjY
    PHA
    LDA #$06
    STA B8Index

@next:
    LDX B8Index
    LDA B8State,X
    BEQ @skip
    BMI @skip

    ; Prefiltre a la meme distance que TryTakeItem.
    ; Evite des changements de banque inutiles.
    LDY CurObjIndex
    LDA B8X,X
    SEC
    SBC a:ObjX,Y
    CMP #$09
    BCC @vertical
    CMP #$F8
    BCC @skip
@vertical:
    LDA B8Y,X
    CLC
    ADC #$03
    SEC
    SBC a:ObjY,Y
    CMP #$09
    BCC @take
    CMP #$F8
    BCC @skip

@take:
    ; Simule la position du boomerang comme le fait UpdateItem.
    LDA B8X,X
    STA ObjX
    LDA B8Y,X
    STA ObjY
    LDX CurObjIndex
    LDA ObjState,X
    STA $04
    LDY #$06                    ; TryTakeItem dans B8OldCall
    JSR B8OldCall

    LDX CurObjIndex
    LDA ObjState,X
    CMP #$FF
    BEQ @restore                ; un objet ne peut compter qu'une fois

@skip:
    DEC B8Index
    BPL @next

@restore:
    PLA
    STA ObjY
    PLA
    STA ObjX
@done:
    LDX CurObjIndex
    LDA ObjState,X
    RTS

"""
multishot = replace_once(multishot,
    '.SEGMENT "BANK_00_ID"', routine+'.SEGMENT "BANK_00_ID"')
out = {"Z_04.asm":item_code, "Z_SwordBeams.asm":multishot}
for name in names:
    f = p/name
    if f.with_suffix(f.suffix+".before_pickup_fix").exists():
        raise RuntimeError(f"Sauvegarde deja presente : {f}")
for name in names:
    f = p/name
    f.with_suffix(f.suffix+".before_pickup_fix").write_bytes(f.read_bytes())
    f.write_text(out[name], encoding="utf-8")
    print("Modifie :", f)
print("Ramassage des objets etendu aux huit boomerangs.")
print("Relancez la compilation.")
