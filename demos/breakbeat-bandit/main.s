; Breakbeat Bandit, NTSC NROM-256. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,2,1
.res 10,0
.segment "SAMPLES"
.incbin "drums"
.segment "TILES"
tile_start:
.incbin "tiles"
.res $1000-(*-tile_start),0
.byte $ff,$ff,$7e,$3c,$18,0,0,0
.res 8,0
.segment "VECTORS"
.word nmi,reset,reset

.segment "ZEROPAGE"
tick: .res 1
pad: .res 1
edge: .res 1
pause: .res 1
phase: .res 2
cursor: .res 1
repeat_timer: .res 1
second: .res 1
first_read: .res 1
commands: .res 1
select_tap: .res 1
seed: .res 1
mode: .res 1               ; 0 BASE, 1 LOCK, 2 FLOW
groove = $30               ; sixteen generated slice indices
tempo = $60
rate = $61
mix = $62
slice = $63
fire = $64
roll = $65
hold = $66
advance = $67
position = $70
playing = $71
clock = $72
downbeat = $73
kick = $74
snare = $75
hat = $76
strike = $77

.segment "CODE"
.macro point address
    lda #>address
    sta $2006
    lda #<address
    sta $2006
.endmacro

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
    lda #$40
    sta $4017
    bit $2002
    jsr wait_frame
    lda #0
:
    sta 0,x
    sta $0200,x
    inx
    bne :-
    jsr wait_frame
    point $3f00
:
    lda palette,x
    sta $2007
    inx
    cpx #20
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
    lda #$ff
    ldx #8
:
    sta $0200,x
    inx
    bne :-
    lda #$93
    sta seed
    lda #164
    sta tempo
    lda #14
    sta rate
    lda #1
    sta advance
    bit $2002
    lda #$88
    sta $2000
frame:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
    jsr display
    jsr controls
    jsr sequence
    ; Connected gates refresh every sample. Release unplugged gates.
    lda #0
    sta roll
    sta hold
    jmp frame
nmi:
    inc tick
    rti
wait_frame:
    bit $2002
    bpl wait_frame
    rts

controls:
    ; Require two equal reads to reject DMC DMA glitches on NTSC pads.
    ldy #1
    jsr stable_read
    tax
    eor second
    stx second
    and second
    and #3
    sta commands
    dey
    jsr stable_read
    tax
    eor pad
    stx pad
    and pad
    sta edge
    and #8
    beq :+
    lda pause
    eor #1
    sta pause
    eor #1
    sta advance
    lda #0
    sta cursor
    sta $4015
    lda #64
    sta $4011
:
    ; Defer a single Select tap until release to distinguish chords.
    lda pad
    and #4
    beq released
    lda edge
    and #4
    beq :+
    sta select_tap
:
    lda edge
    and #$30
    beq actions
    ldx #0
    stx select_tap
    lsr
    lsr
    lsr
    lsr
    ora commands
    sta commands
    jmp actions
released:
    lda select_tap
    beq rate_keys
    lda #0
    sta select_tap
    ldx mode
    sta mode
    cpx #0
    bne rate_keys
    inc mix
rate_keys:
    lda edge
    and #16
    beq :+
    inc rate
:
    lda edge
    and #32
    beq :+
    dec rate
:
actions:
    jsr generator
    lda edge
    and #64
    beq :+
    dec slice
:
    lda edge
    and #128
    beq :+
    inc slice
:
    lda edge
    and #1
    beq :+
    sta fire
:
    rts
stable_read:
    jsr read
    sta first_read
    jsr read
    cmp first_read
    beq :+
    lda pad
    cpy #0
    beq :+
    lda second
:
    rts
read:
    lda #1
    sta $4016
    lda #0
    sta $4016
    ldx #8
:
    pha
    lda $4016,y
    lsr
    pla
    ror
    dex
    bne :-
    rts

; P2 A or Select+Up rerolls. P2 B or Select+Down toggles evolution.
generator:
    lda commands
    beq finish
    and #1
    bne fresh
    lda mode
    bne toggle
fresh:
    ; Mix in the request frame. A nonzero seed keeps the LFSR running.
    lda seed
    eor tick
    bne :+
    lda #1
:
    sta seed
    ldx #15
:
    jsr random
    and #15
    sta groove,x
    dex
    bpl :-
    ; Keep kick and snare on alternating quarter notes.
    ldx #6
:
    lda anchors,x
    sta groove,x
    sta groove+8,x
    dex
    dex
    bpl :-
    lda mode
    bne toggle
    inc mode
toggle:
    lda commands
    and #2
    beq finish
    lda mode
    eor #3
    sta mode
finish:
    rts

random:
    lda seed
    lsr
    bcc :+
    eor #$b8
:
    sta seed
    rts

; Mutate one offbeat in the upcoming bar, even under a manual roll.
evolve:
    lda mode
    cmp #2
    bne finish
    lda position
    and #7
    bne finish
    jsr random
    and #6
    ora #1
    ora position
    tax
    jsr random
    and #15
    cmp groove,x
    bne :+
    eor #1
:
    sta groove,x
    rts

sequence:
    lda #0
    ; Clear drum and aggregate gates together, minimizing skew at the host.
    sta clock
    sta downbeat
    sta kick
    sta snare
    sta strike
    sta hat
    lda advance
    beq internal
    lda #0
    sta advance
    sta phase
    sta phase+1
    jmp step
internal:
    lda pause
    ora hold
    bne manual
    ; 60.1 frames/sec * 30 seconds per eighth at 1 BPM.
    clc
    lda phase
    adc tempo
    sta phase
    bcc :+
    inc phase+1
:
    lda phase+1
    cmp #>1803
    bcc manual
    bne wrap
    lda phase
    cmp #<1803
    bcc manual
wrap:
    sec
    lda phase
    sbc #<1803
    sta phase
    lda phase+1
    sbc #>1803
    sta phase+1
step:
    inc clock
    lda cursor
    and #15
    sta position
    bne :+
    inc downbeat
:
    inc cursor
    jsr evolve
manual:
    lda fire
    beq :+
    lda #0
    sta fire
    lda slice
    jmp play
:
    lda pad
    and #2
    ora roll
    beq normal
    lda repeat_timer
    beq :+
    dec repeat_timer
    rts
:
    lda #2
    sta repeat_timer
    lda playing
    jmp play
normal:
    lda #0
    sta repeat_timer
    lda clock
    beq done
    lda mode
    beq :+
    ldx position
    lda groove,x
    jmp play
:
    lda mix
    and #3
    asl
    asl
    asl
    asl
    ora position
    tax
    lda patterns,x
play:
    and #15
    sta playing
    tax
    ldy hits,x
    lda #1
    sta kick,y
    sta strike
    lda #0
    sta $4015
    lda #64
    sta $4011
    lda rate
    and #15
    sta $4010
    txa
    asl
    asl
    asl
    asl
    sec
    sbc playing
    sta $4012
    lda #59
    sta $4013
    lda #16
    sta $4015
done:
    rts

display:
    lda #0
    sta $2003
    tay
    ldx #0
:
    lda markers,x
    sta $0200,y
    lda position,x
    asl
    asl
    asl
    asl
    sec
    sbc position,x
    sec
    sbc position,x
    clc
    adc #18
    sta $0203,y
    iny
    iny
    iny
    iny
    inx
    cpx #2
    bne :-
    lda #2
    sta $4014
    point $2362
    ldx #0
    lda pad
    and #4
    beq default_row
:
    lda help_row,x
    sta $2007
    inx
    cpx #28
    bne :-
    jmp values
default_row:
    lda screen+$362,x
    sta $2007
    inx
    cpx #28
    bne default_row
values:
    point $22c3
    lda tempo
    ldx #0
:
    cmp #100
    bcc :+
    sbc #100
    inx
    bne :-
:
    ldy digits,x
    sty $2007
    jsr number
    point $22ca
    lda rate
    and #15
    jsr number
    point $20d0
    lda mode
    asl
    asl
    tax
    .repeat 4, index
    lda modes+index,x
    sta $2007
    .endrepeat
    point $22d1
    lda mix
    and #3
    jsr number
    point $22d8
    lda slice
    and #15
    jsr number
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$1e
    sta $2001
    rts
number:
    ldx #0
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    ldy digits,x
    sty $2007
    tax
    lda digits,x
    sta $2007
    rts
markers: .byte 141,73
palette:
.byte $0f,$12,$27,$30, $0f,$01,$2c,$30
.byte $0f,$12,$27,$30, $0f,$12,$2c,$30
.byte $0f,$26,$30,$30
patterns:
.byte 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
.byte 0,1,2,7,9,6,2,5,0,3,10,11,6,13,15,14
.byte 6,6,2,5,1,0,10,10,12,9,14,13,7,3,2,15
.byte 15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,0
anchors: .byte 0,0,2,0,5,0,6
help_row: .incbin "help"
modes: .incbin "modes"
hits: .incbin "hits"
digits: .incbin "digits"
screen: .incbin "screen"
