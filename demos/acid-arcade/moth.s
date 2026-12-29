; Hex Moth DX. One bullet per pilot, six falling hazards.
setup:
    set pos,100
    set pos+1,148
    set target,124
    rts
update:
    lda invuln
    beq :+
    dec invuln
:
    ldx clock
    lda wave,x
    sta target
    ldx duo
pilot:
    set tmp,3
    lda pad,x
    and #2
    beq :+
    set tmp,1
:
    lda pad,x
    and #64
    beq :+
    lda pos,x
    cmp #10
    bcc :+
    sec
    sbc tmp
    sta pos,x
:
    lda pad,x
    bpl :+
    lda pos,x
    cmp #238
    bcs :+
    clc
    adc tmp
    sta pos,x
:
    lda by,x
    bne fly
    lda pad,x
    and #1
    beq next
    lda pos,x
    sta bx,x
    lda #184
    sta by,x
fly:
    lda by,x
    sec
    sbc #6
    sta by,x
    cmp #100
    bcs next
    lda #0
    sta by,x
    lda bx,x
    sec
    sbc target
    clc
    adc #13
    cmp #27
    bcs next
    jsr pointup
    lda score
    cmp #48
    bcc next
    jmp won
next:
    dex
    bpl pilot
    dec timer
    lda timer
    bpl falling
    ; Each sixteen hits raises the density of incoming fire.
    lda score
    lsr
    lsr
    lsr
    lsr
    tay
    lda delay,y
    sta timer
    ldx #5
:
    lda shotsY,x
    beq spawn
    dex
    bpl :-
    jmp falling
spawn:
    lda #102
    sta shotsY,x
    ldy clock
    lda wave,y
    sta shotsX,x
    lda clock
    and #2
    beq falling
    lda clock
    lsr
    lsr
    and duo
    tay
    lda pos,y
    sta shotsX,x
falling:
    ldx #5
hazard:
    lda shotsY,x
    beq advance
    clc
    adc #2
    sta shotsY,x
    cmp #185
    bcc advance
    cmp #201
    bcc collide
    lda #0
    sta shotsY,x
    jmp advance
collide:
    ldy duo
:
    lda shotsX,x
    sec
    sbc pos,y
    clc
    adc #6
    cmp #13
    bcc hit
    dey
    bpl :-
    jmp advance
hit:
    lda #0
    sta shotsY,x
    jsr damage
    lda state
    cmp #1
    bne done
advance:
    dex
    bpl hazard
done:
    rts
delay: .byte 25,18,12
draw:
    ldx duo
:
    stx color
    lda pos,x
    sta sx
    set sy,193
    lda invuln
    and #4
    bne :+
    lda #0
    jsr sprite
:
    lda by,x
    beq :+
    sta sy
    lda bx,x
    sta sx
    lda #2
    jsr sprite
:
    dex
    bpl :---
    set color,3
    lda target
    sta sx
    set sy,94
    lda fx
    beq :+
    lda #8
    jsr sprite
    jmp drops
:
    lda #3
    jsr sprite
drops:
    set color,2
    ldx #5
:
    lda shotsY,x
    beq :+
    sta sy
    lda shotsX,x
    sta sx
    lda #1
    jsr sprite
:
    dex
    bpl :--
    rts
