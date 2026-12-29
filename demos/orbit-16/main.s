; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Orbit 16 - NTSC NROM-128
.segment "HEADER"
.byte "NES",$1a,1,1
.res 10,0
.segment "TILES"
.incbin "tiles"
.segment "VECTORS"
.word nmi,reset,irq

.segment "ZEROPAGE"
ready: .res 1
pad: .res 1
previous: .res 1
edge: .res 1
seed: .res 2
paused: .res 1
locked: .res 1
mute: .res 1
cursor: .res 1
tempo: .res 1
mode: .res 1
wave: .res 1
density: .res 1
step: .res 1
phase: .res 2
repeatDelay: .res 1
bar: .res 1
lead: .res 1
echo: .res 1
drum: .res 1
offset: .res 1
notes: .res 16
chance: .res 16
; Stable CV Genie interface. Copy input bytes once per video frame so
; asynchronous writes cannot change table indices during music or drawing.
settings = $60                  ; tempo, mode, wave, density
freeze = $64
quiet = $65
stop = $66
reroll = $67                    ; consumed command
melody = $70                    ; absolute MIDI pitches held across rests
answer = $71
lowNote = $72
melodyGate = $73
answerGate = $74
lowGate = $75
hitGate = $76
clockGate = $77
grid = $300
panel = $400

.segment "CODE"
.macro set addr, value
    lda #value
    sta addr
.endmacro
.macro point addr
    set $2006, >addr
    set $2006, <addr
.endmacro

nmi:
    inc ready
irq:
    rti

reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $2000
    stx $2001
    stx $4010
    stx $4015
    set $4017,$40
    bit $2002
:
    bit $2002
    bpl :-
    lda #0
:
    sta 0,x
    inx
    bne :-
:
    bit $2002
    bpl :-
    point $3f00
    ldx #0
:
    lda palette,x
    sta $2007
    inx
    cpx #4
    bne :-
    point $2000
    ldx #0
    .repeat 4, page
:
        lda screen+256*page,x
        sta $2007
        inx
        bne :-
    .endrepeat
    set $4001,8
    set $4005,8
    set $4015,15
    set seed,$ad
    set seed+1,$53
    set settings,113
    set settings+3,2
    set settings+2,1
    jsr readSettings
    set step,15
    jsr restartClock
    set bar,3
    jsr generate
    jsr prepare
    bit $2002
    set $2000,$80
frame:
    lda ready
    beq frame
    set ready,0
    bit $2002
    ; Unrolled writes fit NTSC vblank. Separate groups of four steps.
    ldx #0
    .repeat 9, row
        point ($2106+32*row)
        .repeat 16, col
            .if col = 4 .or col = 8 .or col = 12
                stx $2007
            .endif
            lda grid+16*row+col
            sta $2007
        .endrepeat
    .endrepeat
    .repeat 2, half
        .repeat 4, row
            point ($2252+64*row+32*half)
            lda panel+64*half+row
            sta $2007
            .repeat 5, col
                lda panel+64*half+4+5*row+col
                sta $2007
            .endrepeat
        .endrepeat
        point ($20a8+32*half)
        .repeat 16, col
            lda panel+64*half+24+col
            sta $2007
        .endrepeat
    .endrepeat
    lda #0
    sta $2005
    sta $2005
    point $0000
    set $2001,$0a
    jsr controls
    jsr music
    jsr prepare
    jmp frame

; A free-running 16-bit Galois LFSR makes a tap depend on its timing.
random:
    lsr seed+1
    ror seed
    bcc :+
    lda seed+1
    eor #$b4
    sta seed+1
:
    lda seed
    eor seed+1
    rts

generate:
    ldx #15
:
    jsr mutate
    dex
    bpl :-
    rts
mutate:
    jsr random
    and #7
    sta notes,x
    jsr random
    and #3
    sta chance,x
    txa
    and #3
    bne :+
    ; Keep quarter-note anchors audible at every density.
    sta chance,x
:
    rts

readSettings:
    ldx #3
:
    lda settings,x
    and #3
    sta tempo,x
    dex
    bne :-
    lda settings
    jsr limitTempo
    sta tempo
    rts

limitTempo:
    cmp #40
    bcs :+
    lda #40
:
    cmp #241
    bcc :+
    lda #240
:
    rts

controls:
    jsr readSettings
    ldx #4
    lda #0
:
    sta melodyGate,x
    dex
    bpl :-
    jsr random
    set $4016,1
    set $4016,0
    ldx #8
:
    lda $4016
    lsr
    ror pad
    dex
    bne :-
    lda previous
    eor #$ff
    and pad
    sta edge
    lda pad
    sta previous
    lda edge
    and #1
    ora reroll
    beq :+
    set reroll,0
    jsr generate
:
    .repeat 3, flag
        lda edge
        and #(2 << flag)
        beq :+
        lda freeze+flag
        eor #1
        sta freeze+flag
:
    .endrepeat
    lda freeze
    and #1
    sta locked
    lda quiet
    and #1
    sta mute
    beq :+
    set drum,0
:
    lda stop
    and #1
    cmp paused
    beq :+
    sta paused
    set $4015,0
    jsr restartClock
    set lead,0
    set echo,0
    set drum,0
:
    lda edge
    and #16
    beq :+
    dec cursor
:
    lda edge
    and #32
    beq :+
    inc cursor
:
    lda cursor
    and #3
    sta cursor
    tax
    bne edit
    lda pad
    and #$c0
    beq release
    lda edge
    and #$c0
    beq held
    set repeatDelay,18
    jmp edit
held:
    dec repeatDelay
    bne unchanged
    set repeatDelay,2
    lda pad
    sta edge
    jmp edit
release:
    set repeatDelay,0
edit:
    lda edge
    and #$c0
    beq unchanged
    and #64
    beq :+
    dec tempo,x
:
    lda edge
    bpl :+
    inc tempo,x
:
    lda tempo,x
    cpx #0
    bne :+
    jsr limitTempo
    jmp saveSetting
:
    and #3
saveSetting:
    sta tempo,x
    sta settings,x
unchanged:
    rts

restartClock:
    set phase,0
    set phase+1,0
    rts

; 60.0988 NTSC frames/sec * 60 sec/min / 4 steps/beat = 901.482.
; Count down in half units, carrying fractional step time across beats.
music:
    lda paused
    beq :+
    rts
:
    lda tempo
    asl
    sta offset
    lda #0
    rol
    tax
    sec
    lda phase
    sbc offset
    sta phase
    stx offset
    lda phase+1
    sbc offset
    sta phase+1
    bcc advance
    jmp envelopes
advance:
    lda phase
    adc #<1803
    sta phase
    lda phase+1
    adc #>1803
    sta phase+1
    set $4015,15
    set clockGate,1
    inc step
    lda step
    and #15
    sta step
    bne play
    inc bar
    lda bar
    and #3
    sta bar
    lda locked
    bne play
    jsr random
    and #15
    tax
    jsr mutate
play:
    ldx step
    jsr pitch
    bcs rest
    tya
    clc
    adc #60
    sta melody
    set melodyGate,1
    lda periods+12,y
    sta $4002
    lda periods+60,y
    sta $4003
    set lead,12
rest:
    lda step
    clc
    adc #13
    and #15
    tax
    jsr pitch
    bcs bass
    tya
    clc
    adc #72
    sta answer
    set answerGate,1
    lda periods+24,y
    sta $4006
    lda periods+72,y
    sta $4007
    set echo,6
bass:
    lda step
    and #3
    bne kit
    ldx bar
    lda roots,x
    tax
    lda mode
    asl
    asl
    asl
    sta offset
    txa
    ora offset
    tax
    ldy scales,x
    lda step
    and #4
    beq :+
    tya
    clc
    adc #12
    tay
:
    set $4008,$ff
    tya
    clc
    adc #36
    sta lowNote
    set lowGate,1
    lda periods,y
    sta $400a
    lda periods+48,y
    sta $400b
kit:
    lda mute
    bne envelopes
    lda step
    and #7
    tax
    lda hits,x
    sta drum
    beq envelopes
    set hitGate,1
    lda noise,x
    sta $400e
    set $400f,8
envelopes:
    ldx wave
    ; Sweep duty from square to narrow as the note fades.
    cpx #3
    bne :+
    lda lead
    lsr
    lsr
    tax
:
    lda shapes,x
    ora lead
    sta $4000
    lda echo
    ora #$70
    sta $4004
    lda drum
    ora #$30
    sta $400c
    lda lead
    beq :+
    dec lead
:
    lda echo
    beq :+
    dec echo
:
    lda drum
    beq :+
    dec drum
    beq :+
    dec drum
:
    rts

; Carry set denotes a rest. Otherwise Y is a scale interval in semitones.
pitch:
    lda density
    cmp chance,x
    bcc silent
    lda mode
    asl
    asl
    asl
    ora notes,x
    tay
    lda scales,y
    tay
    clc
    rts
silent:
    sec
    rts

prepare:
    ldx #15
column:
    lda #6
    cpx step
    bne :+
    lda #7
:
    .repeat 8, row
        sta grid+16*row,x
    .endrepeat
    lda #0
    cpx step
    bne :+
    lda #4
:
    sta grid+128,x
    lda density
    cmp chance,x
    bcc next
    lda notes,x
    eor #7
    asl
    asl
    asl
    asl
    sta offset
    txa
    ora offset
    tay
    lda #2
    cpx step
    bne :+
    lda #3
:
    sta grid,y
next:
    dex
    bpl column
    ldx #3
fields:
    lda #0
    sta panel,x
    sta panel+64,x
    dex
    bpl fields
    ldx cursor
    lda #5
    sta panel,x
    lda #9
    sta panel+64,x
    set panel+4,32
    set panel+5,32
    ldx tempo
    .repeat 3, digit
        lda digits+256*digit,x
        sta panel+6+digit
    .endrepeat
    .repeat 3, fieldIndex
        row .set fieldIndex+1
        lda tempo+row
        asl
        asl
        clc
        adc tempo+row
        tax
        .repeat 5, col
            lda labels+20*(row-1)+col,x
            sta panel+4+5*row+col
        .endrepeat
    .endrepeat
    .repeat 3, field
        lda paused+field
        asl
        asl
        tax
        .repeat 4, col
            lda flags+8*field+col,x
            sta panel+24+6*field+col
        .endrepeat
    .endrepeat
    lda #32
    sta panel+28
    sta panel+29
    sta panel+34
    sta panel+35
    ldx #39
:
    lda panel,x
    clc
    adc #64
    sta panel+64,x
    dex
    cpx #3
    bne :-
    rts

palette: .byte $0f,$21,$30,$28
digits:
.repeat 256, n
    .byte '0'+n/100
.endrepeat
.repeat 256, n
    .byte '0'+(n/10) .mod 10
.endrepeat
.repeat 256, n
    .byte '0'+n .mod 10
.endrepeat
roots: .byte 0,3,4,2
shapes: .byte $30,$70,$b0,$b0
hits: .byte 10,0,4,0,12,0,4,2
noise: .byte 13,0,2,0,8,0,2,3
scales:
    .byte 0,3,5,7,10,12,15,17
    .byte 0,2,4,7,9,12,14,16
    .byte 0,2,3,5,7,9,10,12
    .byte 0,2,4,6,7,9,11,12
labels:
    .byte "MIN P","MAJ P","  DOR","  LYD"
    .byte "  1/8","  1/4","  1/2","  PWM"
    .byte "  LOW","  MID"," HIGH"," FULL"
flags:
    .byte "PLAY","STOP","FLOW","LOCK","DRUM","MUTE"
periods: .incbin "periods"
screen: .incbin "screen"
