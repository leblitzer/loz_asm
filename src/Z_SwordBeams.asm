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


; Extension ca65 : huit boomerangs simultanes.
; A inclure a la fin de src/Z_SwordBeams.asm.
; Variables.inc est deja inclus dans ce fichier.
; Ce code et ses donnees sont copies en PRG-RAM.
.SEGMENT "BANK_01_CODE"

.IMPORT UpdateBoomerangOrFood
.IMPORT UpdateArrowOrBoomerang
.IMPORT CheckMonsterBoomerangOrFoodCollision
.EXPORT FireEightBoomerangs
.EXPORT UpdateAllBoomerangs
.EXPORT CheckMonsterAllBoomerangs
.EXPORT AnyBoomerangOrFoodActive

B8_SLOT = $0F
B8_COUNT = 7

B8State: .RES B8_COUNT, 0
B8Dir:   .RES B8_COUNT, 0
B8X:     .RES B8_COUNT, 0
B8Y:     .RES B8_COUNT, 0
B8Speed: .RES B8_COUNT, 0
B8Frac:  .RES B8_COUNT, 0
B8Grid:  .RES B8_COUNT, 0
B8Limit: .RES B8_COUNT, 0
B8Anim:  .RES B8_COUNT, 0
B8Index: .BYTE 0
B8Monster: .BYTE 0
B8CenterX: .BYTE 0
B8CenterY: .BYTE 0

; droite, gauche, bas, haut, bas-droite, bas-gauche,
; haut-droite, haut-gauche


; Trampolines de l'extension. La RAM ne contient pas les routines
; de vol : elles sont dans BANK_00_EXTRA.
.IMPORT SwitchBank
.IMPORT TryTakeItem
.EXPORT B8PublicCall
B8CallerBank: .BYTE 0

AnySwordShotActive:
    LDY #$00
    JMP B8PublicCall
CheckMonsterAllSwordShots:
    LDY #$01
    JMP B8PublicCall
FireFourSwordShots:
    LDY #$02
    JMP B8PublicCall
ResetSwordShots:
    LDY #$03
    JMP B8PublicCall
UpdateAllSwordShots:
    LDY #$04
    JMP B8PublicCall
FireEightBoomerangs:
    LDY #$05
    JMP B8PublicCall
UpdateAllBoomerangs:
    LDY #$06
    JMP B8PublicCall
CheckMonsterAllBoomerangs:
    LDY #$07
    JMP B8PublicCall
AnyBoomerangOrFoodActive:
    LDY #$08
    JMP B8PublicCall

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
B8OldLo: .BYTE <CheckMonsterSwordShotOrMagicShotCollision,<SetUpWeaponWithState,<UpdateSwordShotOrMagicShot,<UpdateBoomerangOrFood,<UpdateArrowOrBoomerang,<CheckMonsterBoomerangOrFoodCollision,<TryTakeItem
B8OldHi: .BYTE >CheckMonsterSwordShotOrMagicShotCollision,>SetUpWeaponWithState,>UpdateSwordShotOrMagicShot,>UpdateBoomerangOrFood,>UpdateArrowOrBoomerang,>CheckMonsterBoomerangOrFoodCollision,>TryTakeItem
B8OldY: .BYTE $0E,$00,$00,$00,$00,$0F,$00

.SEGMENT "BANK_00_EXTRA"
; Le RTS transfere le controle a la routine selectionnee.
; Pas de pointeur modifiable dans la ROM.
B8Dispatch:
    LDA B8EntryHi,Y
    PHA
    LDA B8EntryLo,Y
    PHA
    RTS
B8EntryLo: .BYTE <(Banked_AnySwordShotActive-1),<(Banked_CheckMonsterAllSwordShots-1),<(Banked_FireFourSwordShots-1),<(Banked_ResetSwordShots-1),<(Banked_UpdateAllSwordShots-1),<(Banked_FireEightBoomerangs-1),<(Banked_UpdateAllBoomerangs-1),<(Banked_CheckMonsterAllBoomerangs-1),<(Banked_AnyBoomerangOrFoodActive-1),<(Banked_B8CheckItemPickup-1)
B8EntryHi: .BYTE >(Banked_AnySwordShotActive-1),>(Banked_CheckMonsterAllSwordShots-1),>(Banked_FireFourSwordShots-1),>(Banked_ResetSwordShots-1),>(Banked_UpdateAllSwordShots-1),>(Banked_FireEightBoomerangs-1),>(Banked_UpdateAllBoomerangs-1),>(Banked_CheckMonsterAllBoomerangs-1),>(Banked_AnyBoomerangOrFoodActive-1),>(Banked_B8CheckItemPickup-1)
B8Directions: .BYTE $01,$02,$04,$08,$05,$06,$09,$0A
B8Limits: .BYTE $31,$FF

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
Banked_AnySwordShotActive:
    LDX #SHOT_SLOT
    LDA ObjState, X
    ORA ExtraState
    ORA ExtraState+1
    ORA ExtraState+2
    RTS

; Efface les tirs en plus. Fait aussi la remise a zero de LadderSlot
; que cet appel remplace dans ResetInvObjState. Retourne A = 0.
Banked_ResetSwordShots:
    LDA #$00
    STA LadderSlot
    STA ExtraState
    STA ExtraState+1
    STA ExtraState+2
    JMP ResetExtraBoomerangs

; Lance un tir dans chaque direction. Les 3 qui ne sont pas devant Link vont
; dans les tirs en plus ; celui devant lui reste dans l'emplacement $E.
Banked_FireFourSwordShots:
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
    LDY #$01
    JSR B8OldCall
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
    LDY #$01
    JMP B8OldCall

; X: emplacement $E
Banked_UpdateAllSwordShots:
    LDY #$02
    JSR B8OldCall
    LDA #LAST_EXTRA
    STA ShotIndex

@Loop:
    LDX ShotIndex
    LDA ExtraState, X
    BEQ @Next
    JSR SwapShot
    LDX #SHOT_SLOT
    LDY #$02
    JSR B8OldCall
    LDX ShotIndex
    JSR SwapShot

@Next:
    DEC ShotIndex
    BPL @Loop
    RTS

; X: emplacement du monstre (preserve), Y: emplacement $E
Banked_CheckMonsterAllSwordShots:
    STX ShotMonster
    LDY #$00
    JSR B8OldCall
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
    LDY #$00
    JSR B8OldCall
    LDX ShotIndex
    JSR SwapShot

@Next:
    DEC ShotIndex
    BPL @Loop

@Exit:
    LDX ShotMonster
    RTS



.MACRO B8SwapField field, array
    LDY field+B8_SLOT
    LDA array,X
    STA field+B8_SLOT
    TYA
    STA array,X
.ENDMACRO

; X = index supplementaire. Tous les champs qui changent
; pendant le vol sont propres a chaque boomerang.
B8Swap:
    B8SwapField ObjState, B8State
    B8SwapField ObjDir, B8Dir
    B8SwapField ObjX, B8X
    B8SwapField ObjY, B8Y
    B8SwapField ObjQSpeedFrac, B8Speed
    B8SwapField ObjPosFrac, B8Frac
    B8SwapField ObjGridOffset, B8Grid
    B8SwapField ObjMovingLimit, B8Limit
    B8SwapField ObjAnimCounter, B8Anim
    RTS

; A = combinaison des etats ; Z = aucun objet actif.
; Retourne X = emplacement $0F. Utilise aussi par WieldFood.
Banked_AnyBoomerangOrFoodActive:
    LDA ObjState+B8_SLOT
    LDX #B8_COUNT-1
@scan:
    ORA B8State,X
    DEX
    BPL @scan
    LDX #B8_SLOT
    CMP #$00
    RTS

; Appeler a la fin de Banked_ResetSwordShots. A = 0 en sortie ;
; X est conserve.
ResetExtraBoomerangs:
    LDA #$00
    LDY #B8_COUNT-1
@clear:
    STA B8State,Y
    DEY
    BPL @clear
    RTS

; Reutilise le slot $0F pour initialiser huit etats distincts.
Banked_FireEightBoomerangs:
    LDA InvBoomerang
    ORA InvMagicBoomerang
    BEQ @exit
    JSR Banked_AnyBoomerangOrFoodActive
    BEQ @fire
    BPL @exit                 ; pas de nouvelle rafale en vol
                              ; comme avant, nourriture remplacable
@fire:
    LDA #$07
    STA B8Index
@next:
    LDX #B8_SLOT
    JSR B8InitOne
    DEC B8Index
    BMI @finish
    LDX B8Index
    JSR B8Swap
    JMP @next
@finish:
    LDA #$10
    STA ObjState              ; animation du joueur
    LDA #$01
    STA ObjAnimCounter
@exit:
    RTS

; Chaque projectile part de la position de Link, sans modifier
; sa direction. Cela evite de faire apparaitre un tir hors
; de l'ecran lors d'un lancer pres d'un bord.
B8InitOne:
    LDY B8Index
    LDA B8Directions,Y
    STA ObjDir,X
    LDA ObjX
    STA ObjX,X
    LDA ObjY
    STA ObjY,X
    LDA #$10
    STA ObjState,X
    LDY InvMagicBoomerang
    LDA B8Limits,Y
    STA ObjMovingLimit,X
    LDA #$C0
    STA ObjQSpeedFrac,X
    LDA #$03
    STA ObjAnimCounter,X
    LDA #$00
    STA ObjPosFrac,X
    STA ObjGridOffset,X
    RTS

; Execute le mouvement et le dessin d'origine pour les huit.
Banked_UpdateAllBoomerangs:
    LDX #B8_SLOT
    LDY #$03
    JSR B8OldCall
    LDA #B8_COUNT-1
    STA B8Index
@next:
    LDX B8Index
    LDA B8State,X
    BEQ @skip
    JSR B8Swap
    LDX #B8_SLOT
    LDY #$04
    JSR B8OldCall
    LDX B8Index
    JSR B8Swap
@skip:
    DEC B8Index
    BPL @next
    RTS

; Reutilise le test d'origine sur chacun des sept etats.
; Conserve X = monstre et les coordonnees de collision.
Banked_CheckMonsterAllBoomerangs:
    STX B8Monster
    LDA $02
    STA B8CenterX
    LDA $03
    STA B8CenterY
    LDY #B8_SLOT
    LDY #$05
    JSR B8OldCall
    LDA #B8_COUNT-1
    STA B8Index
@next:
    LDX B8Monster
    LDA ObjInvincibilityTimer,X
    ORA ObjMetastate,X
    BNE @done
    LDX B8Index
    LDA B8State,X
    BEQ @skip
    JSR B8Swap
    LDA B8CenterX
    STA $02
    LDA B8CenterY
    STA $03
    LDX B8Monster
    LDY #B8_SLOT
    LDY #$05
    JSR B8OldCall
    LDX B8Index
    JSR B8Swap
@skip:
    DEC B8Index
    BPL @next
@done:
    LDX B8Monster
    LDA B8CenterX
    STA $02
    LDA B8CenterY
    STA $03
    RTS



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

.SEGMENT "BANK_00_ID"
    .BYTE $00

.SEGMENT "BANK_01_ID"
    .BYTE $01

.SEGMENT "BANK_02_ID"
    .BYTE $02

.SEGMENT "BANK_03_ID"
    .BYTE $03

.SEGMENT "BANK_04_ID"
    .BYTE $04

.SEGMENT "BANK_05_ID"
    .BYTE $05

.SEGMENT "BANK_06_ID"
    .BYTE $06

.SEGMENT "BANK_07_ID"
    .BYTE $07
