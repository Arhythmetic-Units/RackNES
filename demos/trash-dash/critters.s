; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; P1 and P2 evaluate the same position from the shared animation clock.
; Neither collision pass advances the creature. Pose also controls thorns.
critter:
    set critterPose,0
    lda anim
    clc
    adc actor
    and #$7f
    tax
    lda kind
    cmp #$70
    beq frog
    cmp #$80
    beq bat
    cmp #$90
    beq crayfish
    cmp #$b0
    bcs puffer
    ; The flower is safe to stomp for half the cycle. Flash before opening.
    cpx #64
    bcc ready
    inc critterPose
ready:
    jmp overlap

; Bob just below the lip to signal the lane, then breach once per second.
puffer:
    cmp #$c0
    bne :+
    txa
    eor #32
    tax
:
    txa
    and #63
    cmp #32
    bcs ready
    tax
    inc critterPose
    lda leap,x
    asl
    sta temp
    lda sy
    sec
    sbc temp
    sta sy
    jmp overlap

frog:
    txa
    and #63
    cmp #32
    bcs ready
    tax
    inc critterPose
    lda sy
    sec
    sbc leap,x
    sta sy
    jmp overlap
leap:
.byte 0,6,12,17,22,26,30,33,36,39,41,43,45,46,47,48
.byte 48,48,47,46,45,43,41,39,36,33,30,26,22,17,12,6

bat:
    txa
    lsr
    lsr
    lsr
    and #1
    sta critterPose
    txa
    cmp #64
    bcc :+
    eor #127
:
    clc
    adc sy
    sta sy
    jsr wobble
    asl
    jmp drift

crayfish:
    ; Wait with claws raised, then sprint across three tiles of flat ground.
    txa
    cmp #64
    bcc :+
    eor #127
:
    cmp #20
    bcc low
    cmp #44
    bcs high
    sec
    sbc #32
    asl
    jmp drift
low:
    inc critterPose
    lda #232
    bne drift
high:
    inc critterPose
    lda #24
drift:
    bmi leftDrift
    clc
    adc sx
    bcs offEdge
    bcc checkEdge
leftDrift:
    clc
    adc sx
    bcc offEdge
checkEdge:
    sta sx
    cmp #241
    bcs offEdge
    jmp overlap
offEdge:
    rts

drawCritter:
    cmp #$c0
    bne :+
    set ink,1
    lda critterPose
    asl
    asl
    adc #224
    jmp specialPose
:
    cmp #$b0
    bne regularCritter
    set ink,3
    lda #92
    ldx critterPose
    beq :+
    lda #132
:
specialPose:
    sta pattern
    ldx #2
    jmp rows
regularCritter:
    sec
    sbc #$70
    lsr
    lsr
    lsr
    lsr
    tax
    lda critterColors,x
    sta ink
    lda kind
    cmp #$a0
    bne :+
    lda anim
    clc
    adc actor
    and #127
    cmp #52
    bcc :+
    cmp #64
    bcs :+
    set ink,3
:
    txa
    asl
    ora critterPose
    asl
    asl
    clc
    adc #224
    sta pattern
    ldx #2
    jmp rows
critterColors: .byte 2,0,1,2
