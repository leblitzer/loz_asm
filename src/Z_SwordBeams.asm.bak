.INCLUDE "Variables.inc"

; Tir d'epee dans les 4 directions.
;
; Le jeu n'a qu'un emplacement d'objet pour le tir ($E). Les 3 tirs en plus
; sont gardes dans ExtraShots, puis places tour a tour dans l'emplacement $E
; pour reutiliser le code d'origine (deplacement, dessin, collisions).
;
; Ce segment est copie en PRG-RAM au demarrage : il est donc toujours
; accessible, quelle que soit la banque active, et ExtraShots est modifiable.

.SEGMENT "BANK_01_CODE"

.IMPORT CheckMonsterSwordShotOrMagicShotCollision
.IMPORT SetUpWeaponWithState
.IMPORT UpdateSwordShotOrMagicShot

.EXPORT AnySwordShotActive
.EXPORT CheckMonsterAllSwordShots
.EXPORT FireFourSwordShots
.EXPORT ResetSwordShots
.EXPORT UpdateAllSwordShots

SHOT_SLOT       = $0E
LAST_EXTRA      = 2                 ; index du dernier tir en plus (0 a 2)

; Champs des 3 tirs en plus. Seul ce qui distingue un tir d'un autre est garde.
ExtraState:     .RES 3, 0
ExtraDir:       .RES 3, 0
ExtraX:         .RES 3, 0
ExtraY:         .RES 3, 0
ExtraSpeed:     .RES 3, 0           ; le baton magique change la vitesse de $E

ShotIndex:      .BYTE 0
ShotMonster:    .BYTE 0
ShotDir:        .BYTE 0
ShotPlayerDir:  .BYTE 0

.MACRO SwapField field, extra
    LDY field+SHOT_SLOT
    LDA extra, X
    STA field+SHOT_SLOT
    TYA
    STA extra, X
.ENDMACRO

; Echange l'emplacement $E avec le tir en plus X. Preserve X.
SwapShot:
    SwapField ObjState, ExtraState
    SwapField ObjDir, ExtraDir
    SwapField ObjX, ExtraX
    SwapField ObjY, ExtraY
    SwapField ObjQSpeedFrac, ExtraSpeed
    RTS

; Retourne X = $E, et Z = 1 si aucun tir n'est actif.
AnySwordShotActive:
    LDX #SHOT_SLOT
    LDA ObjState, X
    ORA ExtraState
    ORA ExtraState+1
    ORA ExtraState+2
    RTS

; Efface les tirs en plus. Fait aussi la remise a zero de LadderSlot
; que cet appel remplace dans ResetInvObjState. Retourne A = 0.
ResetSwordShots:
    LDA #$00
    STA LadderSlot
    STA ExtraState
    STA ExtraState+1
    STA ExtraState+2
    RTS

; Lance un tir dans chaque direction. Les 3 qui ne sont pas devant Link vont
; dans les tirs en plus ; celui devant lui reste dans l'emplacement $E.
FireFourSwordShots:
    LDA ObjDir                      ; direction de Link
    STA ShotPlayerDir
    LDA #LAST_EXTRA
    STA ShotIndex
    LDA #$08                        ; haut, puis bas, gauche, droite
    STA ShotDir

@Loop:
    LDA ShotDir
    CMP ShotPlayerDir
    BEQ @Next
    STA ObjDir                      ; PlaceWeapon lit la direction de Link
    LDX #SHOT_SLOT
    LDA #$10
    JSR SetUpWeaponWithState
    LDX ShotIndex
    JSR SwapShot
    DEC ShotIndex

@Next:
    LSR ShotDir
    BNE @Loop

    LDA ShotPlayerDir
    STA ObjDir
    LDX #SHOT_SLOT
    LDA #$10
    JMP SetUpWeaponWithState

; X: emplacement $E
UpdateAllSwordShots:
    JSR UpdateSwordShotOrMagicShot
    LDA #LAST_EXTRA
    STA ShotIndex

@Loop:
    LDX ShotIndex
    LDA ExtraState, X
    BEQ @Next
    JSR SwapShot
    LDX #SHOT_SLOT
    JSR UpdateSwordShotOrMagicShot
    LDX ShotIndex
    JSR SwapShot

@Next:
    DEC ShotIndex
    BPL @Loop
    RTS

; X: emplacement du monstre (preserve), Y: emplacement $E
CheckMonsterAllSwordShots:
    STX ShotMonster
    JSR CheckMonsterSwordShotOrMagicShotCollision
    LDA #LAST_EXTRA
    STA ShotIndex

@Loop:
    ; Un seul coup par image : arreter si le monstre est touche ou meurt.
    LDX ShotMonster
    LDA ObjInvincibilityTimer, X
    ORA ObjMetastate, X
    BNE @Exit
    LDX ShotIndex
    LDA ExtraState, X
    BEQ @Next
    JSR SwapShot
    LDX ShotMonster
    LDY #SHOT_SLOT
    JSR CheckMonsterSwordShotOrMagicShotCollision
    LDX ShotIndex
    JSR SwapShot

@Next:
    DEC ShotIndex
    BPL @Loop

@Exit:
    LDX ShotMonster
    RTS
