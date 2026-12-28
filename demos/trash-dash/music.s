; Eight 128-byte columns per course. Even columns occupy the low half-page.
songSetup:
    ldx player
    ldy stage,x
    lda tempos,y
    sta tempo
    lda #$a8
    ldx #0
:
    sta songptr+1,x
    sta songptr+3,x
    pha
    lda #128
    sta songptr+2,x
    pla
    clc
    adc #1
    inx
    inx
    inx
    inx
    cpx #16
    bne :-
    set tick,0
    set beat,0
    set fx,0
    rts

music:
    ldy beat
    ldx tick
    lda muted
    bne silent
    lda mode
    cmp #2
    bcs silent
    jsr band
    jmp effects
silent:
    set $4000,$30
    set $400c,$30
    set $4008,$80
    set $4004,$30
effects:
    ldx fx
    beq clockMusic
    lda sounds+512,x
    beq release
    sta $4004
    lda sounds,x
    sta $4006
    lda sounds+256,x
    jsr highTwo
    inc fx
    jmp clockMusic
release:
    set fx,0
clockMusic:
    inc tick
    lda tick
    cmp tempo
    bcc :+
    set tick,0
    inc beat
    lda beat
    and #127
    sta beat
:
    rts
band:
    lda (songptr),y
    sta $4002
    lda (songptr+2),y
    pha
    and #7
    ora #8
    cmp topOne
    beq :+
    sta topOne
    sta $4003
:
    pla
    lsr
    lsr
    lsr
    lsr
    beq attack
    tax
    lda sustain,x
    ldx tick
    jmp volume
attack:
    lda lead,x
volume:
    ora #$b0
    sta $4000
    lda (songptr+4),y
    sta $4006
    lda (songptr+6),y
    bpl rest
    and #7
    ora #8
    jsr highTwo
    lda comp,x
    jmp harmony
rest:
    lda #0
harmony:
    ora #$70
    sta $4004
    lda (songptr+10),y
    bmi bassRest
    ora #8
    cmp topBass
    beq :+
    sta topBass
    sta $400b
:
    lda (songptr+8),y
    sta $400a
    set $4008,$ff
    jmp drums
bassRest:
    set $4008,$80
drums:
    lda (songptr+12),y
    sta $400e
    beq noDrum
    cmp #9
    beq snare
    lda hat,x
    jmp noDrum
snare:
    lda clap,x
noDrum:
    ora #$30
    sta $400c
    cpx #0
    bne :+
    lda (songptr+14),y
    beq :+
    set $4015,15
    set $4015,31
:
    rts
highTwo:
    cmp topTwo
    beq :+
    sta topTwo
    sta $4007
:
    rts
tempos: .byte 9,8,9,10,9,10,8,9,7
lead: .byte 5,6,6,5,5,5,4,4,4,4
sustain: .byte 0,4,3,2,2,1,1,0
comp: .byte 3,3,3,2,2,1,1,0,0,0
clap: .byte 7,6,4,3,2,1,1,0,0,0
hat: .byte 3,2,1,0,0,0,0,0,0,0
sounds: .incbin "effects"
