; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; R1 holds two otherwise identical scenes. Open the lid and replace
; Hoot's mask with a paw as the runners reach the top of the jump.
claimGoal:
    lda section
    cmp #1
    bne :+
    lda timer
    cmp #80
    bcs :+
    set $8000,1
    lda $8a22
    clc
    adc #2
    sta $8001
:
    rts

; A purely visual sequence. Neither runner moves, collects another
; cookie or loses a shield while the clock and controls stay on screen.
dumpsterDive:
    lda section
    cmp #1
    bne goalDone
    ldy stage
    lda finish,y
    sec
    sbc cam
    asl
    asl
    asl
    asl
    sec
    sbc fine
    sta origin
    ; Four ticks per pose. Index 23 opens the scene and 0 ends it.
    lda timer
    lsr
    lsr
    sta actor
    lda duo
    beq :+
    set ink,65
    lda origin
    clc
    adc #9
    ldy shield+partner
    jsr divePose
    lda origin
    sec
    sbc #9
    jmp leftDiver
:
    lda origin
leftDiver:
    ldx #0
    stx ink
    ldy shield
    beq :+
    ldx duo
    bne :+
    ldx #2
    stx ink
:
    jsr divePose
    ldx actor
    cpx #16
    bcs goalDone
    cpx #9
    bcs scatter
    ; A recovered crown rises with the raccoons.
    lda origin
    clc
    adc #4
    sta sx
    lda diveHeight,x
    sec
    sbc #10
    sta sy
    set ink,3
    lda #29
    jmp sprite
goalDone:
    rts

scatter:
    lda lootHeight-9,x
    sta sy
    lda origin
    sec
    sbc spread-9,x
    sta sx
    set ink,3
    lda #136
    jsr sprite
    lda origin
    clc
    adc spread-9,x
    adc #8
    sta sx
    set ink,1
    lda #222
    jmp sprite

divePose:
    sta sx
    ldx actor
    lda diveHeight,x
    sta sy
    beq goalDone
    cpy #0
    beq :+
    lda burgerTile,x
    bne poseReady
:
    lda diveTile,x
poseReady:
    sta pattern
    cpx #9
    bcc peeking
    cpx #15
    bcs :+
    ; Let the dumpster's opaque front cover the descending faces.
    lda ink
    ora #32
    sta ink
:
    ldx #3
    jmp rows
peeking:
    ldx #2
    jmp rows

diveHeight:
.byte 165,165,165,165,164,161,159,163,168,0,0,0
.byte 0,0,167,153,141,131,126,125,129,138,152,172
diveTile:
.byte 96,96,96,96,96,96,96,96,96,0,0,0
.byte 0,0,170,170,170,114,114,114,114,114,114,114
burgerTile:
.byte 128,128,128,128,128,128,128,128,128,0,0,0
.byte 0,0,182,182,182,176,176,176,176,176,176,176
lootHeight: .byte 173,154,141,136,140,153,169
spread: .byte 40,34,28,22,16,10,4
