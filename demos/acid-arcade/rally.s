; Lava Rally. Deflect with the tip to accelerate or change the angle.
setup:
    set pos,104
    set pos+1,104
serve:
    set bx,124
    set by,116
    set timer,45
    set dx,3
    set dy,2
    rts
update:
    ldx #1
    lda duo
    bne paddle
    ; The rival is slow to recover from steep returns.
    lda clock
    and #3
    beq human
    lda by
    sec
    sbc #12
    cmp pos+1
    beq human
    bcc cpuUp
    lda pos+1
    cmp #173
    bcs human
    inc pos+1
    inc pos+1
    jmp human
cpuUp:
    lda pos+1
    cmp #32
    bcc human
    dec pos+1
    dec pos+1
human:
    dex
paddle:
    set tmp,3
    lda pad,x
    and #1
    beq :+
    set tmp,5
:
    lda pad,x
    and #2
    beq :+
    set tmp,1
:
    lda pad,x
    and #16
    beq :+
    lda pos,x
    cmp #35
    bcc :+
    sec
    sbc tmp
    sta pos,x
:
    lda pad,x
    and #32
    beq :+
    lda pos,x
    cmp #170
    bcs :+
    clc
    adc tmp
    sta pos,x
:
    dex
    bpl paddle
    lda timer
    beq move
    dec timer
    rts
move:
    lda by
    clc
    adc dy
    sta by
    cmp #33
    bcc bounce
    cmp #198
    bcc horizontal
bounce:
    lda dy
    eor #255
    clc
    adc #1
    sta dy
horizontal:
    lda bx
    clc
    adc dx
    sta bx
    ldx #0
    lda dx
    bmi left
    inx
    lda bx
    cmp #225
    bcs check
    rts
left:
    lda bx
    cmp #24
    bcc check
    rts
check:
    lda by
    sec
    sbc pos,x
    clc
    adc #7
    cmp #39
    bcs miss
    lsr
    lsr
    lsr
    tay
    lda angles,y
    sta dy
    lda returns,x
    sta dx
    set fx,4
    rts
miss:
    txa
    eor #1
    tax
    inc score,x
    set fx,14
    lda score,x
    cmp #7
    bcc :+
    cpx #0
    bne p2
    jmp won
p2:
    jmp lost
:
    jsr serve
    cpx #0
    beq :+
    set dx,$fd
:
    rts
angles: .byte $fc,$fe,1,2,4
returns: .byte 4,$fc
draw:
    set color,2
    lda bx
    sta sx
    lda by
    sta sy
    lda #3
    jsr sprite
    ldx #1
side:
    stx color
    lda walls,x
    sta sx
    lda pos,x
    sta sy
.repeat 4
    lda #4
    jsr sprite
    lda sy
    clc
    adc #8
    sta sy
.endrepeat
    dex
    bpl side
    rts
walls: .byte 16,232
