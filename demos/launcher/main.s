; RackNES cartridge launcher, NROM-128. SPDX-License-Identifier: GPL-3.0-or-later
.segment "HEADER"
.byte "NES", $1a, 1, 1
.res 10, 0

.segment "ZEROPAGE"
choice: .res 1
pad: .res 1
old: .res 1
tick: .res 1
window: .res 2

; RackNES supplies 20-character titles at 32-byte intervals, with two
; wraparound rows at either end. Requests are one-based menu positions.
count = $03fe
request = $03ff
names = $0400

.segment "CODE"
reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $2000
    stx $2001
    stx $4015
    stx tick
    stx choice
    stx request
    dex
    stx pad                 ; ignore controls already held on entry
    inx
    bit $2002
    jsr wait
    jsr wait
    lda #$3f
    sta $2006
    stx $2006
:
    lda palette,x
    sta $2007
    inx
    cpx #16
    bne :-
    lda #$20
    sta $2006
    ldx #0
    stx $2006
    .repeat 4, page
:
    lda screen+256*page,x
    sta $2007
    inx
    bne :-
    .endrepeat

frame:
    lda pad
    sta old
    lda #1
    sta $4016
    lda #0
    sta $4016
    ldx #8
:
    lda $4016
    ora $4017
    lsr
    ror pad
    dex
    bne :-
    lda choice
    cmp count
    bcc :+
    lda #0
    sta choice
:
    lda old
    eor #$ff
    and pad
    tax
    and #$10
    beq down
    lda choice
    bne :+
    lda count
:
    sta choice
    dec choice
    jmp draw
down:
    txa
    and #$20
    beq play
    inc choice
    lda choice
    cmp count
    bcc draw
    lda #0
    sta choice
    jmp draw
play:
    txa
    and #9                  ; A or Start
    beq draw
    ldx choice
    inx
    stx request
draw:
    lda choice
    and #7
    .repeat 5
    asl
    .endrepeat
    sta window
    lda choice
    lsr
    lsr
    lsr
    ora #>names
    sta window+1
    jsr wait
    ; Pulse the arrows, leaving the selected name steady.
    inc tick
    lda #$3f
    sta $2006
    lda #10
    sta $2006
    lda tick
    and #$20
    beq :+
    lda #$16
:
    ora #$20
    sta $2007
    ; Unroll the five rows to fit all 100 tiles in NTSC vblank.
    .repeat 5, row
    lda #>($2106+96*row)
    sta $2006
    lda #<($2106+96*row)
    sta $2006
    ldy #32*row
    .repeat 20
    lda (window),y
    sta $2007
    iny
    .endrepeat
    .endrepeat
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$0a
    sta $2001
    jmp frame

wait:
    bit $2002
    bpl wait
    rts

palette:
.byte $0f,$11,$26,$30, $0f,$11,$21,$21
.byte $0f,$11,$26,$28, $0f,$11,$26,$30
screen:
.incbin "screen"
.segment "VECTORS"
.word reset, reset, reset
.segment "TILES"
.incbin "tiles"
