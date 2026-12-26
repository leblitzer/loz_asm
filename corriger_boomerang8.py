#!/usr/bin/env python3
"""Correction de BANK_01_CODE pour le patch huit boomerangs.
A lancer APRES appliquer_boomerang8.py, sur le meme depot.
Usage : python3 corriger_boomerang8.py [chemin_du_depot]
Ne change pas les adresses des routines d'origine ni les donnees de sauvegarde.
"""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
src = root / "src"
names = ("Z.cfg", "Z_07.asm", "Z_SwordBeams.asm")
original = {name:(src/name).read_text(encoding="utf-8") for name in names}
cfg = original["Z.cfg"]
fixed = original["Z_07.asm"]
both = original["Z_SwordBeams.asm"]

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Point de modification absent ou ambigu : {old!r}")
    return text.replace(old, new, 1)

if "BANK_00_EXTRA" in cfg or "B8PublicCall:" in both:
    raise SystemExit("Correction deja installee.")
marker = "; Extension ca65 : huit boomerangs simultanes."
if both.count(marker) != 1:
    raise SystemExit("Installez d'abord le patch huit boomerangs precedent.")
sword, boom_rest = both.split(marker,1)
boom = marker + boom_rest

# Garde uniquement les champs modifiables et les declarations dans
# BANK_01_CODE. Les routines et les tables constantes iront en ROM.
def split_at_macro(code, macro):
    token = ".MACRO " + macro
    if code.count(token) != 1:
        raise RuntimeError(f"Macro introuvable : {macro}")
    a,b = code.split(token,1)
    return a, token+b

sword_data, sword_code = split_at_macro(sword, "SwapField")
boom_data, boom_code = split_at_macro(boom, "B8SwapField")

# Les deux petites tables du boomerang ne sont pas modifiables.
tables = []
for name in ("B8Directions", "B8Limits"):
    pat = rf"(?m)^{name}:\s*\.BYTE[^\n]*\n"
    match = re.search(pat, boom_data)
    if not match:
        raise RuntimeError(f"Table absente : {name}")
    tables.append(match.group())
    boom_data = boom_data[:match.start()] + boom_data[match.end():]

entries = [
    "AnySwordShotActive", "CheckMonsterAllSwordShots",
    "FireFourSwordShots", "ResetSwordShots", "UpdateAllSwordShots",
    "FireEightBoomerangs", "UpdateAllBoomerangs",
    "CheckMonsterAllBoomerangs", "AnyBoomerangOrFoodActive",
]
# Routine originale, valeur de Y nécessaire au moment de l'appel.
# Les autres routines n'exigent pas Y en entree.
callbacks = [
    ("CheckMonsterSwordShotOrMagicShotCollision", 0x0E),
    ("SetUpWeaponWithState", 0x00),
    ("UpdateSwordShotOrMagicShot", 0x00),
    ("UpdateBoomerangOrFood", 0x00),
    ("UpdateArrowOrBoomerang", 0x00),
    ("CheckMonsterBoomerangOrFoodCollision", 0x0F),
]

code = sword_code + "\n" + boom_code
for label in entries:
    if code.count(label + ":") != 1:
        raise RuntimeError(f"Routine publique absente : {label}")
    code = re.sub(rf"\b{label}\b", "Banked_"+label, code)

# Avant chaque appel d'origine, remappe la banque qu'avait le jeu.
# Apres cet appel, remappe la banque 00 pour poursuivre l'extension.
for i,(label,y) in enumerate(callbacks):
    pat = rf"(?m)^(\s*)(JSR|JMP)\s+{label}\b[^\n]*$"
    code,n = re.subn(pat, lambda m:
        f"{m[1]}LDY #${i:02X}" +
        f"\n{m[1]}{m[2]} B8OldCall", code)
    if n == 0:
        raise RuntimeError(f"Appel d'origine absent : {label}")

# Un octet reserve avant les vecteurs identifie la banque actuelle,
# y compris si le jeu a utilise ses propres SwitchBank_LocalN.
# ROM_00 : $8000-$8D5F etait rempli de $FF par le linker.
cfg = replace_once(cfg,
    "    BANK_00_00: load = ROM_00, type = ro, start = $8D60 ;",
    "    BANK_00_EXTRA: load = ROM_00, type = ro, start = $8000 ;\n"
    "    BANK_00_00: load = ROM_00, type = ro, start = $8D60 ;")
for i in range(8):
    n = f"{i:02d}"
    addr = "$FFEA" if i == 7 else "$BFEA"
    pat = rf"(?m)^(    BANK_{n}_VEC:.*)$"
    cfg,count = re.subn(pat,
        lambda m:f"    BANK_{n}_ID: load = ROM_{n}, type = ro, start = {addr} ;\n"+m[0],
        cfg)
    if count != 1:
        raise RuntimeError(f"Segment vecteur manquant : {n}")

if not re.search(r"(?m)^\.EXPORT\s+SwitchBank\s*(?:;.*)?$",fixed):
    fixed = replace_once(fixed,"\nSwitchBank:\n","\n.EXPORT SwitchBank\nSwitchBank:\n")

# Code resident, copie une seule fois au demarrage avec BANK_01_CODE.
gate = """
; Trampolines de l'extension. La RAM ne contient pas les routines
; de vol : elles sont dans BANK_00_EXTRA.
.IMPORT SwitchBank
B8CallerBank: .BYTE 0

"""
for i,label in enumerate(entries):
    gate += f"{label}:\n    LDY #${i:02X}\n    JMP B8PublicCall\n"

gate += """
B8PublicCall:
    LDA $BFEA
    STA B8CallerBank
    LDA #$00
    JSR SwitchBank
    JSR B8Dispatch
    PHA
    LDA B8CallerBank
    JSR SwitchBank
    PLA
    RTS

; A et X gardent les parametres d'origine.
; Y selectionne une des routines d'origine.
B8OldCall:
    PHA
    LDA B8OldLo,Y
    STA B8Invoke+1
    LDA B8OldHi,Y
    STA B8Invoke+2
    LDA B8OldY,Y
    TAY
    LDA B8CallerBank
    JSR SwitchBank
    PLA
B8Invoke:
    JSR $FFFF
    PHA
    LDA $BFEA
    STA B8CallerBank
    LDA #$00
    JSR SwitchBank
    PLA
    RTS
"""
gate += "B8OldLo: .BYTE " + ",".join("<"+label for label,y in callbacks)+"\n"
gate += "B8OldHi: .BYTE " + ",".join(">"+label for label,y in callbacks)+"\n"
gate += "B8OldY: .BYTE " + ",".join(f"${y:02X}" for label,y in callbacks)+"\n"

rom = """
.SEGMENT "BANK_00_EXTRA"
; Le RTS transfere le controle a la routine selectionnee.
; Pas de pointeur modifiable dans la ROM.
B8Dispatch:
    LDA B8EntryHi,Y
    PHA
    LDA B8EntryLo,Y
    PHA
    RTS
"""
rom += "B8EntryLo: .BYTE " + ",".join("<(Banked_"+x+"-1)" for x in entries)+"\n"
rom += "B8EntryHi: .BYTE " + ",".join(">(Banked_"+x+"-1)" for x in entries)+"\n"
rom += "".join(tables) + "\n" + code + "\n"
for i in range(8):
    rom += f'\n.SEGMENT "BANK_{i:02d}_ID"\n    .BYTE ${i:02X}\n'

out = {"Z.cfg":cfg, "Z_07.asm":fixed,
       "Z_SwordBeams.asm":sword_data + "\n" + boom_data + gate + rom}

for name in names:
    p = src/name
    if p.with_suffix(p.suffix+".before_bank_fix").exists():
        raise RuntimeError(f"Sauvegarde deja presente : {p}")
for name in names:
    p = src/name
    p.with_suffix(p.suffix+".before_bank_fix").write_bytes(p.read_bytes())
    p.write_text(out[name], encoding="utf-8")
    print("Modifie :", p)

print("Correction appliquee. Relancez la compilation.")
print("Les sauvegardes des trois fichiers portent le suffixe .before_bank_fix.")
