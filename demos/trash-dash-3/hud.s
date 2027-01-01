; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each counter occupies a pair of vertically stacked sprites.
tall:
    ; Counters and overlay text always start on a fresh OAM page.
    ldy oam
    cpy #248
    bcs tallDone
    sta $201,y
    adc #1
    sta $205,y
    lda sy
    sta $200,y
    clc
    adc #8
    sta $204,y
    lda ink
    sta $202,y
    sta $206,y
    lda sx
    sta $203,y
    sta $207,y
    clc
    adc #10
    sta sx
    tya
    clc
    adc #8
    sta oam
tallDone:
    rts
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
    ldx #0
    jmp textRow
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
    lda tipTime
    beq :+
    ldx tipItem
    jmp showTip
:
    lda rush
    bne rushHUD
    lda section
    cmp #7
    beq fightHUD
    set sx,14
    lda course
    cmp #9
    beq :+
    lda #214
    jsr tall
:
    lda lives
    jsr digit
    set sx,106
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
    set sx,200
    lda realm
    clc
    adc #1
    jsr digit
    lda #212
    jsr tall
    lda course
    cmp #9
    bne :+
    lda #1
    jsr digit
    lda #0
    jmp digit
:
    clc
    adc #1
    jmp digit
fightHUD:
    set sx,88
    ldx #bossLabel-messages
    jsr textRow
    set sx,157
    lda bossHP
    jmp digit
rushHUD:
    ldx #trashLabel-messages
    jsr textRow
    set sx,162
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

overlay:
    cmp #2
    bne :+
    jmp pauseMenu
:
    asl
    asl
    asl
    tax
    set sy,85
    set ink,3
    jsr textRow
    lda mode
    cmp #5
    bne doneText
    set sy,112
    ldx #startLabel-messages
textRow:
    set sx,89
    set count,8
letter:
    lda messages,x
    cmp #' '
    beq space
    sec
    sbc #'A'
    asl
    clc
    adc #140
    jsr tall
    jmp moreText
space:
    lda sx
    clc
    adc #10
    sta sx
moreText:
    inx
    dec count
    bne letter
doneText:
    rts
messages:
.byte "  DEMO  ","        "," PAUSE  ","  OUCH  "," CLEAR  ","GAMEOVER","YOU WIN "
densLabel: .byte "DENS    "
trashLabel: .byte " TRASH  "
bossLabel: .byte " BOSS   "
startLabel: .byte " START  "

.include "../trash-dash/pause.s"
.segment "AI"
promptPage = 95
.include "../trash-dash/tips.s"
.segment "CODE"
