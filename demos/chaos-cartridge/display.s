; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.macro address location
    lda #>(location)
    sta $2006
    lda #<(location)
    sta $2006
.endmacro
.macro copy source,length
    .repeat length,k
    lda source+k
    sta $2007
    .endrepeat
.endmacro

; Switch the background with rendering disabled. All ordinary frames use
; a sprite DMA, a short HUD transfer and at most one automaton row.
display:
    bit $2002
    lda dirty
    bne :+
    jmp update
:
    lda #0
    sta dirty
    sta $2001
    lda active
    cmp #1
    beq :+
    jmp grid
:
    .repeat 16,j
    address $20c2+j*32
    copy plot+j*24,24
    .endrepeat
    jmp sync
grid:
    .repeat 16,j
    address $20c2+j*32
    lda #1
    .repeat 24
    sta $2007
    .endrepeat
    .endrepeat
sync:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
update:
    lda #0
    sta $2003
    lda #2
    sta $4014
    address $205b
    lda active
    clc
    adc #'1'
    sta $2007
    address $2082
    copy hud,28
    address $2302
    copy hud+28,28
    .repeat 4,i
    address $20fb+i*128
    copy hud+56+i*4,4
    .endrepeat
    lda active
    bne checkRow
    jsr plotPoint
    jmp finish
checkRow:
    cmp #2
    bne skipRow
    lda changed
    bne :+
skipRow:
    jmp finish
:
    ldx row
    lda rowHigh,x
    sta $2006
    lda rowLow,x
    sta $2006
    copy hud+72,24
    inc row
    lda row
    and #15
    sta row
finish:
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$1e
    sta $2001
    rts
rowHigh: .repeat 16,i
    .byte >($20c2+i*32)
    .endrepeat
rowLow: .repeat 16,i
    .byte <($20c2+i*32)
    .endrepeat

; A persistent 48 by 32 plot behind the moving sprite trail. Its shadow
; uses the same low nine address bits as the NES nametable.
plotPoint:
    ldx tail
    lda trailY,x
    clc
    adc #4
    sta temp
    lsr
    and #2
    sta temp+1
    lda temp
    lsr
    lsr
    lsr
    sec
    sbc #6
    tay
    lda trailX,x
    clc
    adc #4
    lsr
    lsr
    sta temp
    and #1
    ora temp+1
    tax
    lda rowHigh,y
    sta $2006
    and #1
    ora #>phosphor
    sta ptr+1
    lda temp
    lsr
    sec
    sbc #2
    clc
    adc rowLow,y
    sta ptr
    sta $2006
    ldy #0
    lda (ptr),y
    ora masks,x
    sta (ptr),y
    ora #224
    sta $2007
    rts

prepare:
    lda active
    asl
    asl
    asl
    tax
    ldy #0
:
    lda names,x
    sta hud,y
    inx
    iny
    cpy #8
    bne :-
    lda #32
:
    sta hud,y
    iny
    cpy #72
    bne :-
    lda mode
    cmp #2
    bcc :+
    lda #2
:
    asl
    asl
    asl
    tax
    ldy #0
:
    lda modes,x
    sta hud+12,y
    inx
    iny
    cpy #8
    bne :-
    ldx #0
    lda freeze
    ora rate
    beq external
    lda freeze
    beq status
    ldx #4
    bne status
external:
    ldx #8
status:
    ldy #0
:
    lda states,x
    sta hud+24,y
    inx
    iny
    cpy #4
    bne :-
    lda editing
    beq :+
    lda #8
    sta hud+28
:
    lda cursor
    ldx active
    cpx #1
    bne :+
    clc
    adc #8
:
    asl
    asl
    asl
    tax
    ldy #0
:
    lda labels,x
    sta hud+29,y
    inx
    iny
    cpy #8
    bne :-
    ldx cursor
    lda fields,x
    tax
    lda engine,x
    ldy active
    cpy #1
    bne :+
    cpx #3
    bne :+
    lsr
    lsr
    lsr
    lsr
    lsr
    tax
    lda divisions,x
:
    ldx #38
    jsr hex
    ldx #7
:
    lda legend,x
    sta hud+42,x
    dex
    bpl :-
    lda pitch
    ldx #47
    jsr hex
    lda eventA
    beq :+
    lda #5
    sta hud+51
:
    lda eventB
    beq :+
    lda #5
    sta hud+54
:
    ldx #3
meters:
    stx index
    lda vx,x
    pha
    txa
    asl
    asl
    clc
    adc #57
    tax
    pla
    jsr hex
    ldx index
    dex
    bpl meters
    ldx #0
    lda #255
:
    sta oam,x
    inx
    bne :-
    lda active
    cmp #4
    bne :+
    jmp walkers
:
    cmp #5
    bne :+
    jmp bits
:
    cmp #2
    bne :+
    ldx #23
automaton:
    lda cells,x
    asl
    asl
    clc
    adc #1
    sta hud+72,x
    dex
    bpl automaton
    rts
:
    cmp #3
    beq dots
    cmp #7
    beq dots
    cmp #6
    bne :+
    jmp arms
:
    jmp traces
dots:
    ldy #3
    cmp #3
    beq :+
    ldy #11
:
    ldx #0
:
    lda px,y
    jsr mapX
    sta oam+3,x
    lda py,y
    lsr
    clc
    adc #44
    sta oam,x
    tya
    and #3
    sta oam+2,x
    lda #5
    sta oam+1,x
    txa
    clc
    adc #4
    tax
    dey
    bpl :-
    rts
mapX:
    sta temp
    lsr
    lsr
    sta temp+1
    lda temp
    sec
    sbc temp+1
    cmp #192
    bcc :+
    lda #191
:
    clc
    adc #12
    rts

; Four rolling 16-step strips share all 64 sprites. Keep the newest
; points first in OAM so they survive the per-scanline sprite limit.
walkers:
    lda changed
    beq drawWalk
    inc tail
    lda tail
    and #15
    sta tail
    asl
    asl
    tax
    ldy #0
:
    lda vx,y
    eor #255
    lsr
    clc
    adc #44
    sta trailY,x
    inx
    iny
    cpy #4
    bne :-
    lda count
    cmp #16
    bcs drawWalk
    inc count
drawWalk:
    lda tail
    asl
    asl
    tay
    lda #198
    sta temp
    lda count
    sta temp+1
    ldx #0
strip:
    lda trailY,y
    sta oam,x
    tya
    and #3
    sta oam+2,x
    lda temp
    sta oam+3,x
    lda #4
    cpx #16
    bcs :+
    lda #5
:
    sta oam+1,x
    inx
    inx
    inx
    inx
    iny
    tya
    and #3
    bne strip
    tya
    sec
    sbc #8
    and #63
    tay
    lda temp
    sec
    sbc #12
    sta temp
    dec temp+1
    bne strip
    rts

; 48 recent samples in a ring.
traces:
    lda changed
    beq draw
    inc tail
    lda count
    cmp #48
    bcs :+
    inc count
:
    ldx tail
    lda active
    beq butterfly
    jmp bifurcate
butterfly:
    lda vx
    jsr mapX
    sta trailX,x
    lda vz
    jmp vertical
bifurcate:
    lda amount
    jsr mapX
    sta trailX,x
    lda vx
vertical:
    eor #255
    lsr
    clc
    adc #44
    sta trailY,x
draw:
    ldy tail
    ldx #0
:
    lda trailX,y
    sta oam+3,x
    lda trailY,y
    sta oam,x
    lda #5
    cpx #4
    bcc bright
    lda #4
    cpx #48
    bcc bright
    lda #7
bright:
    sta oam+1,x
    txa
    lsr
    lsr
    lsr
    lsr
    lsr
    lsr
    sta oam+2,x
    dey
    txa
    clc
    adc #4
    tax
    lsr
    lsr
    cmp count
    bcc :-
    rts

; Display all 32 stages in four rows, most significant bit first.
bits:
    ldx #0
    ldy #0
bitRow:
    lda vx,y
    sta temp
    lda #35
    sta temp+1
    tya
    asl
    asl
    asl
    asl
    asl
    clc
    adc #59
    sta temp+2
bitCell:
    asl temp
    lda #7
    bcc :+
    lda #6
:
    sta oam+1,x
    lda temp+1
    sta oam+3,x
    clc
    adc #20
    sta temp+1
    tya
    sta oam+2,x
    lda temp+2
    sta oam,x
    txa
    clc
    adc #4
    tax
    and #31
    bne bitCell
    iny
    cpy #4
    bne bitRow
    rts

arms:
    lda #104
    sta temp+4
    lda #107
    sta temp+5
    ldx #0
    stx index
armDraw:
    ldy index
    lda vx,y
    tay
    lda sine,y
    jsr delta
    sta temp+2
    tya
    clc
    adc #64
    tay
    lda sine,y
    jsr delta
    sta temp+3
    ldy #6
:
    lda temp+4
    clc
    adc temp+2
    sta temp+4
    sta oam+3,x
    lda temp+5
    clc
    adc temp+3
    sta temp+5
    sta oam,x
    lda index
    sta oam+2,x
    lda #4
    cpy #1
    bne small
    lda #5
small:
    sta oam+1,x
    txa
    clc
    adc #4
    tax
    dey
    bne :-
    inc index
    lda index
    cmp #2
    bne armDraw
    rts
delta:
    clc
    adc #8
    .repeat 4
    cmp #128
    ror
    .endrepeat
    rts
hex:
    pha
    lsr
    lsr
    lsr
    lsr
    tay
    lda digits,y
    sta hud,x
    pla
    and #15
    tay
    lda digits,y
    sta hud+1,x
    rts
digits: .byte "0123456789ABCDEF"
names: .byte "LORENZ  LOGISTICAUTOMATAPARTICLEWALK    REGISTERPENDULUMSWARM   "
labels: .byte "RATE    CHAOS   SHAPE   COUPLINGBIAS    SEED    SCALE   ROOT    "
labelsMap: .byte "RATE    GROWTH  DIVIDER UNUSED  THRESH  SEED    SCALE   ROOT    "
legend: .byte "NOTE    "
states: .byte "RUN HOLD EXT"
modes: .byte "MUSIC   LAB     SILENT  "
palette:
    .byte $0f,$11,$2b,$30, $0f,$12,$28,$3c
    .byte $0f,$11,$2b,$30, $0f,$11,$28,$21
    .byte $0f,$21,$2c,$30, $0f,$12,$2a,$39
    .byte $0f,$11,$25,$36, $0f,$16,$27,$38
screen: .incbin "screen"
plot: .incbin "plot"
