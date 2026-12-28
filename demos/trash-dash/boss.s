; The guardian crosses the arena, then recovers on the opposite ledge.
; Stomp the beetle in motion, catch the owl low, wait out the boar's spikes.
bossInit:
    lda section
    cmp #7
    bne noBoss
    set shield,1
    set bossX,192
    set bossY,176
    ldx realm
    stx bossKind
    lda health,x
    sta bossHP
noBoss:
    rts
health: .byte 3,3,4
speeds: .byte 2,3,4
durations: .byte 80,54,40

bossStep:
    lda mode
    cmp #1
    bne noBoss
    lda bossHurt
    beq :+
    dec bossHurt
:
    inc bossTick
    ldx bossKind
    lda bossTick
    cmp #34
    bne :+
    set fx,217
:
    lda bossTick
    cmp #60
    bcc height
    sec
    sbc #60
    cmp durations,x
    bcs recovery
    lda bossSide
    bne goRight
    lda bossX
    sec
    sbc speeds,x
    sta bossX
    jmp height
goRight:
    lda bossX
    clc
    adc speeds,x
    sta bossX
    jmp height
recovery:
    sec
    sbc durations,x
    cmp #54
    bcc height
    set bossTick,0
    lda bossSide
    eor #1
    sta bossSide
height:
    set bossY,176
    cpx #0
    beq contact
    cpx #2
    beq jumpArc
    ; The owl climbs in place, then swoops to the floor.
    lda bossTick
    cmp #24
    bcs :+
    asl
    asl
    sta temp
    lda #176
    sec
    sbc temp
    sta bossY
    jmp contact
:
    cmp #60
    bcs dive
    set bossY,80
    jmp contact
dive:
    cmp #92
    bcs contact
    sec
    sbc #60
    sta temp
    asl
    adc temp
    adc #80
    sta bossY
    jmp contact
jumpArc:
    lda bossTick
    sec
    sbc #60
    cmp #40
    bcs contact
    tay
    lda arc,y
    sta bossY
contact:
    lda waiting
    ora bossHurt
    ora immune
    bne safe
    lda px
    sec
    sbc bossX
    clc
    adc #12
    cmp #40
    bcs safe
    lda py
    sec
    sbc bossY
    clc
    adc #14
    cmp #42
    bcs safe
    lda bossKind
    cmp #2
    bne open
    lda bossTick
    cmp #34
    bcc open
    cmp #100
    bcc wound
open:
    lda vy
    bmi wound
    lda py
    clc
    adc #6
    cmp bossY
    bcs wound
    set vy,$b8
    set ground,0
    set bossHurt,76
    set fx,49
    dec bossHP
    bne safe
    jmp clear
wound:
    lda shield
    beq fatal
    set shield,0
    set immune,96
    set fx,97
safe:
    rts
fatal:
    jmp die
arc:
.byte 176,167,158,150,142,135,128,122,116,111
.byte 106,102,98,95,92,90,88,86,85,84
.byte 84,85,86,88,90,92,95,98,102,106
.byte 111,116,122,128,135,142,150,158,167,176

bossDraw:
    lda bossHurt
    and #4
    bne safe
    set pattern,224
    lda bossTick
    cmp #34
    bcc bodyColor
    ldx bossKind
    sec
    sbc #60
    bcc windUp
    cmp durations,x
    bcs bodyColor
    set pattern,240
    jmp bodyColor
windUp:
    set pattern,240
    lda bossX
    clc
    adc #12
    sta sx
    lda bossY
    sec
    sbc #20
    sta sy
    set ink,3
    lda #30
    jsr tall
    set pattern,240
bodyColor:
    ldx bossKind
    lda paints,x
    sta ink
    lda bossSide
    beq :+
    lda ink
    ora #64
    sta ink
:
    lda bossY
    sec
    sbc #1
    sta sy
    ldx #4
bossRow:
    lda bossX
    sta sx
    ldy #0
    sty temp
bossCell:
    lda bossSide
    beq :+
    lda temp
    eor #3
    jmp cell
:
    lda temp
cell:
    clc
    adc pattern
    jsr sprite
    lda sx
    clc
    adc #8
    sta sx
    inc temp
    lda temp
    cmp #4
    bne bossCell
    lda pattern
    clc
    adc #4
    sta pattern
    lda sy
    clc
    adc #8
    sta sy
    dex
    bne bossRow
    rts
paints: .byte 1,3,1
