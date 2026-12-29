; Radio 1985, NTSC NROM-128. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES", $1a, 1, 1
.res 10, 0

.segment "ZEROPAGE"
tick: .res 1
pad: .res 1
edge: .res 1
repeat: .res 1
phase: .res 1
step: .res 1
ptr: .res 2
voices: .res 4
last: .res 3
gain: .res 1
distance: .res 1
random: .res 2
arrangement: .res 1
fade: .res 1
burst: .res 1
index: .res 1
digits: .res 3
needle: .res 24
history: .res 24

; Genie inputs and telemetry, respectively.
dial = $60
duration = $61
hiss = $62
squelch = $63
hold = $64
mute = $65
seek = $66
rewind = $67
position = $70
station = $71
strength = $72
locked = $73
pitch = $74
gate = $75
clock = $76
noise = $77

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
    lda #$40
    sta $4017
    bit $2002
    jsr wait_frame
    lda #0
clear:
    sta $00,x
    inx
    bne clear
    jsr wait_frame
    lda #$3f
    sta $2006
    stx $2006
colors:
    lda palette,x
    sta $2007
    inx
    cpx #16
    bne colors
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
    lda #$0f
    sta $4015
    lda #8
    sta $4001
    sta $4005
    lda #$30
    sta $4000
    sta $4004
    sta $400c
    lda #16
    sta dial
    lda #7
    sta duration
    ; RackNES supplies a seed on fresh loads. Standalone zeroed RAM
    ; starts from a fixed seed, then tuning gestures perturb the stream.
    lda $0300
    sta random
    lda $0301
    sta random+1
    ora random
    bne :+
    lda #85
    sta random
:
    lda #$80
    sta $2000
frame:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
    jsr display
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$0a
    sta $2001
    jsr controls
    jsr receive
    jsr play
    jsr prepare
    jmp frame

wait_frame:
    bit $2002
    bpl wait_frame
    rts
nmi:
    inc tick
irq:
    rti

controls:
    lda #1
    sta $4016
    lda #0
    sta $4016
    lda pad
    eor #$ff
    sta edge
    ldx #8
:
    lda $4016
    lsr
    ror pad
    dex
    bne :-
    lda pad
    and edge
    sta edge
    and #1
    eor hold
    sta hold
    lda edge
    and #2
    lsr
    eor squelch
    sta squelch
    lda edge
    and #8
    beq :+
    lda mute
    eor #1
    sta mute
:
    lda edge
    and #4
    ora rewind
    beq :+
    lda #0
    sta rewind
    sta step
    sta phase
:
    lda edge
    and #16
    ora seek
    beq backward
    lda #0
    sta seek
    lda dial
    and #$e0
    clc
    adc #48
    cmp #192
    bcc tuned
    lda #16
    bne tuned
backward:
    lda edge
    and #32
    beq fine
    lda dial
    and #$e0
    sec
    sbc #16
    bcs tuned
    lda #176
    bne tuned
fine:
    lda edge
    and #$c0
    bne move
    lda repeat
    beq move
    dec repeat
    rts
move:
    lda #2
    sta repeat
    lda pad
    and #$c0
    beq done
    bmi right
    lda dial
    beq done
    dec dial
    rts
right:
    lda dial
    cmp #191
    bcs done
    adc #1
tuned:
    sta dial
done:
    rts

; Slowly changing propagation and short crackles run independently of Hold.
weather:
    lda dial
    cmp position
    beq :+
    eor tick
    ora #1
    eor random
    sta random
    lda #3
    sta burst
:
    asl random
    rol random+1
    bcc :+
    lda random
    eor #$2d
    sta random
:
    lda random
    ora random+1
    bne :+
    inc random
:
    lda burst
    beq :+
    dec burst
:
    lda tick
    and #31
    bne :+
    lda random+1
    and #3
    sta fade
    lda random
    and #7
    bne :+
    lda #4
    sta burst
:
    rts

receive:
    jsr weather
    lda dial
    cmp #192
    bcc :+
    lda #191
:
    sta position
    lsr
    lsr
    lsr
    lsr
    lsr
    sta station
    lda position
    and #31
    sec
    sbc #16
    bcs :+
    eor #$ff
    adc #1
:
    sta distance
    lda #16
    sec
    sbc distance
    sta strength
    cmp #12
    lda #0
    rol
    sta locked
    ; The band shares a transport. Hold freezes the current slice.
    lda #0
    sta clock
    lda hold
    bne fetch
    lda phase
    cmp duration
    bcc advance
    lda #0
    sta phase
    inc step
    lda step
    and #63
    sta step
advance:
    lda phase
    bne :+
    inc clock
    lda step
    and #15
    bne :+
    lda random+1
    eor random
    and #3
    tax
    lda pages,x
    sta arrangement
:
    inc phase
fetch:
    lda #<score
    sta ptr
    lda #>score
    clc
    adc station
    adc arrangement
    sta ptr+1
    lda step
    asl
    asl
    tay
    ldx #0
:
    lda (ptr),y
    sta voices,x
    iny
    inx
    cpx #4
    bne :-
    ; Keep the tuning and lock telemetry stable while the audio fades.
    lda strength
    lsr
    sec
    sbc fade
    bcs :+
    lda #0
:
    sta gain
    lda distance
    lsr
    clc
    adc hiss
    ldx burst
    beq :+
    clc
    adc #3
    cmp #16
    bcc :+
    lda #15
:
    cmp #0
    beq drum
    sta noise
    lda random
    and #7
    sta voices+3
    jmp cutoff
drum:
    lda voices+3
    beq :+
    lda #4
:
    sta noise
cutoff:
    lda mute
    bne quiet
    lda squelch
    beq receive_done
    lda locked
    bne receive_done
quiet:
    lda #0
    sta gain
    sta noise
receive_done:
    rts

play:
    lda #0
    sta gate
    ldx #0
    ldy #0
pulse:
    lda gain
    beq off
    lda voices,x
    beq off
    cpx #0
    bne :+
    sta pitch
    inc gate
:
    cmp last,x
    beq volume
    sta last,x
    sty index
    tay
    lda periods,y
    ldy index
    sta $4002,y
    lda voices,x
    tay
    lda periods+96,y
    ldy index
    sta $4003,y
volume:
    lda gain
    cpx #0
    beq :+
    lsr
:
    ora duty,x
    bne write
off:
    lda #$30
write:
    sta $4000,y
    ldy #4
    inx
    cpx #2
    bne pulse
    lda gain
    cmp #4
    bcc bass_off
    ldy voices+2
    beq bass_off
    lda #$ff
    sta $4008
    cpy last+2
    beq static
    sty last+2
    lda periods,y
    sta $400a
    lda periods+96,y
    sta $400b
    jmp static
bass_off:
    lda #$80
    sta $4008
    sta last+2
static:
    lda noise
    ora #$30
    sta $400c
    lda voices+3
    sta $400e
    lda #0
    sta $400f
    rts
pages: .byte 0,6,12,18
duty: .byte $b0,$70

prepare:
    ; Scroll the received pulse pitch, leaving holes for rests.
    lda tick
    and #3
    bne pointer
    ldx #0
:
    lda history+1,x
    sta history,x
    inx
    cpx #23
    bne :-
    lda gate
    beq level
    lda pitch
    sec
    sbc #48
    lsr
    lsr
    lsr
    clc
    adc #3
level:
    tay
    lda labels+128,y
    sta history+23
pointer:
    ldx #23
    lda labels+96
:
    sta needle,x
    dex
    bpl :-
    lda position
    lsr
    lsr
    lsr
    tay
    lda position
    and #7
    tax
    lda labels+118,x
    sta needle,y
    lda position
    ldx #0
    cmp #100
    bcc :+
    sbc #100
    inx
:
    stx digits
    ldx #0
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    stx digits+1
    sta digits+2
    rts

.macro locate row, col
    lda #>($2000+32*row+col)
    sta $2006
    lda #<($2000+32*row+col)
    sta $2006
.endmacro

display:
    locate 14,4
    .repeat 24, i
    lda needle+i
    sta $2007
    .endrepeat
    locate 17,4
    ldx station
    lda locked
    bne :+
    ldx #6
:
    lda mute
    beq :+
    ldx #7
:
    ldy offsets,x
    .repeat 12
    lda labels,y
    sta $2007
    iny
    .endrepeat
    locate 17,20
    ldx hold
    ldy offsets+8,x
    .repeat 4
    lda labels,y
    sta $2007
    iny
    .endrepeat
    ldx squelch
    ldy offsets+10,x
    .repeat 4
    lda labels,y
    sta $2007
    iny
    .endrepeat
    locate 20,8
    .repeat 3, i
    ldx digits+i
    lda labels+108,x
    sta $2007
    .endrepeat
    locate 20,21
    lda strength
    lsr
    tay
    ldx #0
:
    lda labels+126
    cpy #0
    beq :+
    dey
    lda labels+127
:
    sta $2007
    inx
    cpx #8
    bne :--
    locate 22,4
    .repeat 24, i
    lda history+i
    sta $2007
    .endrepeat
    rts

offsets: .byte 0,12,24,36,48,60,72,84,96,100,96,104
palette: .byte $0f,$12,$26,$38, $0f,$11,$2c,$30
         .byte $0f,$02,$2c,$38, $0f,$12,$27,$30
screen: .incbin "screen"
labels: .incbin "labels"
periods: .incbin "pitch"
score: .incbin "score"
.segment "VECTORS"
.addr nmi,reset,irq
.segment "TILES"
.incbin "tiles"
