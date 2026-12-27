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
B8Directions: .BYTE $01,$02,$04,$08,$05,$06,$09,$0A
B8Limits: .BYTE $31,$FF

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
AnyBoomerangOrFoodActive:
    LDA ObjState+B8_SLOT
    LDX #B8_COUNT-1
@scan:
    ORA B8State,X
    DEX
    BPL @scan
    LDX #B8_SLOT
    CMP #$00
    RTS

; Appeler a la fin de ResetSwordShots. A = 0 en sortie ;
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
FireEightBoomerangs:
    LDA InvBoomerang
    ORA InvMagicBoomerang
    BEQ @exit
    JSR AnyBoomerangOrFoodActive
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
UpdateAllBoomerangs:
    LDX #B8_SLOT
    JSR UpdateBoomerangOrFood
    LDA #B8_COUNT-1
    STA B8Index
@next:
    LDX B8Index
    LDA B8State,X
    BEQ @skip
    JSR B8Swap
    LDX #B8_SLOT
    JSR UpdateArrowOrBoomerang
    LDX B8Index
    JSR B8Swap
@skip:
    DEC B8Index
    BPL @next
    RTS

; Reutilise le test d'origine sur chacun des sept etats.
; Conserve X = monstre et les coordonnees de collision.
CheckMonsterAllBoomerangs:
    STX B8Monster
    LDA $02
    STA B8CenterX
    LDA $03
    STA B8CenterY
    LDY #B8_SLOT
    JSR CheckMonsterBoomerangOrFoodCollision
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
    JSR CheckMonsterBoomerangOrFoodCollision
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
