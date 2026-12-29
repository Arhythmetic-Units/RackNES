; Noise Department, NTSC NROM-128. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Startup and controller handling adapted from Pulse Bay.
.segment "HEADER"
.byte "NES", $1a, 1, 1
.res 10, 0

.segment "ZEROPAGE"
tick: .res 1
pad: .res 1
old: .res 1
pressed: .res 1
row: .res 1
knob: .res 6
phase: .res 1
delay: .res 1
patch: .res 2
seed: .res 1
delta: .res 1
prev: .res 1
index: .res 1
running: .res 1
pending: .res 1
roll: .res 1
flow = $78

cv = $60
fire = $66
burst = $67
effect = $70
active = $71
hit = $72
pitch = $73
pulse = $74
hiss = $75
level = $76
auto = $77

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
    jsr defaults
    lda #$ab
    sta seed
    sta roll
    bit $2002
    lda #$80
    sta $2000
frame:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
    jsr draw
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$0a
    sta $2001
    jsr controls
    jsr sound
    jmp frame

wait_frame:
    bit $2002
    bpl wait_frame
    rts
nmi:
    inc tick
irq:
    rti

defaults:
    ldx #5
:
    lda initial,x
    sta knob,x
    dex
    bpl :-
    rts

controls:
    lda pad
    sta old
    lda #1
    sta $4016
    lda #0
    sta $4016
    ldx #8
:
    lda $4016
    lsr
    ror pad
    dex
    bne :-
    lda old
    eor #$ff
    and pad
    sta pressed
    ; Defer Select until release so chords do not fire an extra shot.
    lda pad
    and #4
    beq released
    lda pressed
    and #4
    beq :+
    sta pending
:
    lda pressed
    and #8
    beq reset_chord
    lda flow
    eor #1
    sta flow
    sta auto
    lda #0
    sta pending
    rts
reset_chord:
    lda pressed
    and #2
    beq editing
    lda #0
    sta pending
    sta flow
    sta auto
    jmp defaults
released:
    lda pending
    beq start_key
    lda #0
    sta pending
    sta flow
    jsr randomize
    lda pressed
    ora #1
    sta pressed
start_key:
    lda pressed
    and #8
    beq editing
    lda auto
    eor #1
    sta auto
    lda #0
    sta flow
editing:
    ldx row
    lda pressed
    and #16
    beq :+
    dex
    bpl :+
    ldx #5
:
    lda pressed
    and #32
    beq :+
    inx
    cpx #6
    bcc :+
    ldx #0
:
    stx row
    lda pressed
    and #64
    beq :+
    dec knob,x
    bpl :+
    lda maximum,x
    sta knob,x
:
    lda pressed
    and #128
    beq :+
    inc knob,x
    lda maximum,x
    cmp knob,x
    bcs :+
    lda #0
    sta knob,x
:
    rts

; Use a separate stream so changing decay never changes the next patch.
randomize:
    ldx #5
roll_next:
    lda roll
    asl
    bcc :+
    eor #$1d
:
    sta roll
    and #15
    cpx #0
    bne slider
    cmp #9
    bcc store
    sbc #9
    jmp store
slider:
    cpx #4
    bne :+
    and #7
    ora #4
:
    cpx #5
    bne store
    and #7
store:
    sta knob,x
    dex
    bpl roll_next
    rts

read_cv:
    ; One-based writes leave zero available for an unpatched control.
    ldx #5
:
    ldy cv,x
    beq skip
    lda #0
    sta cv,x
    dey
    tya
    cmp maximum,x
    beq accept
    bcs skip
accept:
    sta knob,x
skip:
    dex
    bpl :-
    lda knob
    sta effect
    rts

sound:
    lda #0
    sta hit
    lsr fire
    bcs strike
    lda pressed
    and #1
    bne strike
    lda pad
    and #6
    cmp #2
    beq repeat_pad
    lda #0
    beq check_auto
repeat_pad:
    lda pressed
    and #2
    bne strike
    lda #2
check_auto:
    ora auto
    lsr burst
    bcs repeat
    cmp #0
    bne repeat
    sta delay
    beq render
repeat:
    lda delay
    beq strike
    dec delay
    jmp render
strike:
    lda flow
    beq :+
    jsr randomize
:
    jsr read_cv
    lda #0
    sta phase
    lda #1
    sta running
    sta hit
    lda #$ff
    sta prev
    sta $400f
    lda knob+4
    asl
    eor #31
    sta delay
    jmp play
render:
    jsr read_cv
play:
    lda running
    sta active
    beq silence
    lda #<patches
    sta patch
    lda #>patches
    clc
    adc effect
    sta patch+1
    lda phase
    lsr
    lsr
    lsr
    sta index
    lsr
    sta delta
    lda knob+3
    asl
    asl
    asl
    asl
    ora delta
    tax
    ; A deterministic LFSR adds bipolar jitter up to the mutation depth.
    lda seed
    asl
    bcc :+
    eor #$1d
:
    sta seed
    and #15
    cmp knob+5
    bcc :+
    lda knob+5
:
    bit seed
    bpl :+
    eor #$ff
    clc
    adc #1
:
    clc
    adc bend,x
    clc
    adc knob+1
    clc
    ldy index
    adc (patch),y
    sec
    sbc #8
    cmp #33
    bcs :+
    lda #33
:
    cmp #109
    bcc :+
    lda #108
:
    sta pitch
    jmp voices
silence:
    sta level
    sta pulse
    sta hiss
    lda #$30
    sta $4000
    sta $400c
    rts
voices:
    tax
    lda periods,x
    sta $4002
    lda periods+128,x
    cmp prev
    beq :+
    sta prev
    sta $4003
:
    lda #108
    sec
    sbc pitch
    lsr
    lsr
    cmp #16
    bcc :+
    lda #15
:
    sta $400e
    tya
    ora #32
    tay
    lda (patch),y
    sta pulse
    tya
    ora #64
    tay
    lda (patch),y
    ora pulse
    sta $4000
    tya
    and #$df
    tay
    lda (patch),y
    sta hiss
    ora #$30
    sta $400c
    lda hiss
    cmp pulse
    bcs :+
    lda pulse
:
    sta level
    lda #16
    sec
    sbc knob+2
    clc
    adc phase
    sta phase
    bcc :+
    ; Defer silencing until the last frame has played.
    lda #0
    sta running
:
    rts

.macro address line, col
    lda #>($2000+32*(line)+col)
    sta $2006
    lda #<($2000+32*(line)+col)
    sta $2006
.endmacro

draw:
    address 10, 12
    ldx effect
    ldy offsets,x
    .repeat 10
    lda names,y
    sta $2007
    iny
    .endrepeat
    address 10, 22
    ldx flow
    .repeat 4, i
    lda mode+i*2,x
    sta $2007
    .endrepeat
    address 10, 27
    ldx auto
    lda lamps+1,x
    sta $2007
    .repeat 6, i
    address 10+i*2, 2
    ldx #0
    lda row
    cmp #i
    bne :+
    ldx #2
:
    lda lamps,x
    sta $2007
    .endrepeat
    .repeat 5, i
    address 12+i*2, 12
    ldx knob+1+i
    .repeat 16, j
    lda lamps+1
    cpx #j
    bne :+
    lda lamps+3
:
    sta $2007
    .endrepeat
    .endrepeat
    address 23, 12
    ldx level
    .repeat 15, j
    lda lamps+1
    cpx #j+1
    bcc :+
    lda lamps+2
:
    sta $2007
    .endrepeat
    rts

initial: .byte 0,8,8,8,10,0
maximum: .byte 8,15,15,15,15,15
offsets: .byte 0,10,20,30,40,50,60,70,80
palette: .byte $0f,$13,$2a,$30, $0f,$03,$28,$30
         .byte $0f,$02,$2a,$30, $0f,$03,$26,$30
names: .incbin "labels"
lamps = names+90
mode = lamps+4
screen: .incbin "screen"
bend: .incbin "bend"
periods: .incbin "periods"
patches: .incbin "patches"

.segment "VECTORS"
.addr nmi,reset,irq
.segment "TILES"
.incbin "tiles"
