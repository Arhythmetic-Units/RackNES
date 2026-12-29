; Dream Dive. Shared shields, independent thrusters. Gates wrap offscreen.
setup:
    set pos,104
    set pos+1,128
    set bx,232
    set by,120
    rts
update:
    lda invuln
    beq :+
    dec invuln
:
    ldx duo
thrust:
    lda clock
    and #3
    bne drift
    lda pad,x
    and #1
    beq sink
    lda speed,x
    cmp #$fd
    beq drift
    dec speed,x
    jmp drift
sink:
    lda speed,x
    cmp #3
    beq drift
    inc speed,x
drift:
    lda pos,x
    clc
    adc speed,x
    cmp #32
    bcc top
    cmp #199
    bcc store
    lda #198
    bne clamp
top:
    lda #32
clamp:
    ldy #0
    sty speed,x
store:
    sta pos,x
    lda bx
    sec
    sbc columns,x
    clc
    adc #7
    cmp #15
    bcs safe
    lda pos,x
    sec
    sbc by
    clc
    adc #28
    cmp #57
    bcc safe
    jsr damage
    lda state
    cmp #1
    bne finished
safe:
    dex
    bpl thrust
    dec bx
    dec bx
    lda score
    cmp #6
    bcc :+
    dec bx
:
    lda bx
    cmp #4
    bcs finished
    jsr pointup
    lda score
    cmp #12
    bcc :+
    jmp won
:
    tax
    lda centers,x
    sta by
    set bx,240
finished:
    rts
centers: .byte 120,80,144,96,152,120,88,136,80,112,160,104
columns: .byte 48,64
draw:
    ldx duo
:
    stx color
    lda columns,x
    sta sx
    lda pos,x
    sta sy
    lda invuln
    and #4
    bne :+
    lda #6
    jsr sprite
:
    dex
    bpl :--
    set color,2
    lda bx
    sta sx
    set sy,32
pillar:
    lda sy
    sec
    sbc by
    clc
    adc #32
    cmp #65
    bcc skip
    lda #5
    jsr sprite
skip:
    lda sy
    clc
    adc #8
    sta sy
    cmp #208
    bcc pillar
    rts
