; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Eight sprites across the HUD, including two-character map markers.
digit:
    asl
    clc
    adc #192
    jmp tall
hud:
    set sy,10
    set ink,3
    lda demo
    beq :+
    set sx,112
    ldx #140
    jmp shortLabel
:
    lda pad
    and #4
    beq :+
    jmp raceHUD
:
    lda onBoard
    beq :+
    ldx #0
    jmp showTip
:
.ifdef TD3
    lda tipTime
    beq :+
    ldx tipItem
    jmp showTip
:
    lda rush
    bne rushHUD
.else
    lda rush
    bne rushHUD
    ; Only spend a tick when the control strip is actually drawn.
    lda tipTime
    beq :+
    ldx tipItem
    cpx shield
    beq showForm
    lda duo
    beq dropTip
    cpx shield+partner
    bne dropTip
showForm:
    dec tipTime
    jmp showTip
dropTip:
    set tipTime,0
:
.endif
    lda section
    cmp #7
    beq fightHUD
    set sx,16
    lda #214
    jsr tall
    lda lives
    jsr digit
    set sx,116
    lda #216
    jsr tall
    lda gems
    ldx #0
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    pha
    txa
    jsr digit
    pla
    jsr digit
    set sx,216
    lda realm
    clc
    adc #1
    jsr digit
.ifdef TD3
    ldx stage
    lda prefixes,x
.else
    lda #212
.endif
    jsr tall
.ifdef TD3
    lda course
    cmp #192
    bcs :+
    set hudPage,114
    lda course
:
    jmp tall
.else
    lda course
    clc
    adc #1
    jmp digit
.endif
fightHUD:
.ifdef TD3
    lda switchPhase
    beq :+
    jmp shipHUD
:
.endif
    set sx,108
    ldx #174
    jsr shortLabel
    lda bossHP
    jmp digit
rushHUD:
.ifdef TD3
    set sx,104
    ldx #162
    set count,5
.else
    set hudPage,7
    set sx,96
    ldx #162
    set count,7
.endif
    jsr labelLoop
    lda rush
    ldx #1
:
    cmp #61
    bcc :+
    sbc #60
    inx
    bne :-
:
    txa
    jmp digit

shortLabel:
    set count,4
labelLoop:
    txa
    jsr tall
    inx
    inx
    dec count
    bne labelLoop
    rts

results:
    set ink,3
    lda mode
    cmp #2
    bne :+
    jsr pauseMenu
    jmp denValue
:
    cmp #3
    bne :+
    set sy,85
    set sx,112
    ldx #150
    jmp shortLabel
:
    cmp #4
    beq finishCard
    set sy,78
.ifdef TD3
    set hudPage,111
.else
    lda mode
    cmp #5
    bne victory
    set hudPage,26
.endif
    ldx #128
    lda #7
    jmp cardRows
.ifndef TD3
victory:
    set hudPage,27
    ldx #128
    lda #6
    jsr cardRows
    ; Leave room in OAM for the den fraction and optional crown.
    set sy,144
    set sx,112
    ldx #184
:
    txa
    jsr sprite
    lda sx
    clc
    adc #8
    sta sx
    inx
    cpx #188
    bne :-
    jmp denValue
.endif

finishCard:
.ifdef TD3
    set hudPage,107
    jsr finishLane
.else
    jsr dumpsterDive
    set ink,3
    set hudPage,25
    set sy,10
.endif
    ldx #140
    lda #2
    jsr cardRows
    jsr raceHUD
    lda sy
    clc
    adc #16
    sta sy
    ldx #162
    lda #1
.ifdef TD3
    jsr cardRows
    jmp streetPrize
.endif
; Draw A rows of contiguous tiles beginning at X. The R4 page changes
; during vblank, leaving the scene and the R5 counter digits intact.
cardRows:
    sta count
nextRow:
    set sx,96
:
    txa
    jsr sprite
    inx
    lda sx
    clc
    adc #8
    sta sx
    cmp #160
    bne :-
    lda sy
    clc
    adc #8
    sta sy
    dec count
    bne nextRow
    rts
