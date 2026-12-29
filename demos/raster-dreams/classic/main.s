; Raster Dreams. NTSC MMC3. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,2,32,$40
.res 9,0

.segment "MAPS"
.incbin "maps"
.segment "TABLES"
.incbin "orbits"

scene = $60
palette = $61
rate = $62
center_x = $63
center_y = $64
depth = $65
warp = $66
impulse = $67
phase = $70
sine_out = $71
cosine_out = $72
motion_x = $73
motion_y = $74
energy = $75
cycle = $76
event = $77

.segment "ZEROPAGE"
tick: .res 1
pad: .res 2
press: .res 2
old: .res 1
paused: .res 1
gentle: .res 1
automatic: .res 1
laps: .res 1
mode: .res 1
active: .res 1
pending: .res 1
front: .res 1
source: .res 2
dest: .res 1
remaining: .res 1
bank: .res 1
scroll: .res 1
radius: .res 2
angle: .res 1
stride: .res 1
step: .res 1
previous: .res 1
previous_mode: .res 1
noise: .res 1
colors: .res 32

.segment "CODE"
.incbin "hit"
nmi:
    inc tick
irq:
    rti

wait_frame:
    bit $2002
    bpl wait_frame
    rts

reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $2000
    stx $2001
    stx $4015
    stx $e000
    lda #$40
    sta $4017
    bit $2002
    jsr wait_frame
    lda #0
:
    sta $00,x
    inx
    bne :-
    jsr wait_frame
    ; Fix the two lower PRG windows to nametables and scaled sine waves.
    lda #6
    sta $8000
    stx $8001
    lda #7
    sta $8000
    lda #1
    sta $8001
    sta $a000
    lda #$20
    sta $2006
    stx $2006
    .repeat 4, page
:
    lda $8000+256*page,x
    sta $2007
    inx
    bne :-
    .endrepeat
    lda #$ff
:
    sta $0200,x
    inx
    bne :-
    lda #128
    sta center_x
    sta center_y
    lda #160
    sta depth
    lda #10
    sta rate
    lda #8
    sta $4001
    sta $4005
    lda #$ff
    sta previous_mode
    lda #$40
    sta $4011
    lda #$0d
    sta $4010
    lda #$80
    sta $4012
    lda #8
    sta $4013
    lda #$80
    sta $2000
    jsr animate

frame:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
    lda remaining
    bne :+
    jmp show
:
    ; Stream 64 bytes per vblank to the hidden horizontal nametable.
    lda dest
    sta $2006
    lda source
    sta $2006
    ldy #0
    .repeat 64
    lda (source),y
    sta $2007
    iny
    .endrepeat
    clc
    lda source
    adc #64
    sta source
    bcc :+
    inc source+1
    inc dest
:
    dec remaining
show:
    lda #0
    sta $2003
    lda #2
    sta $4014
    lda #$3f
    sta $2006
    lda #0
    sta $2006
    .repeat 32, i
    lda colors+i
    sta $2007
    .endrepeat
    ; Two 2 KiB background banks, plus the last 1 KiB for sprites.
    lda #0
    sta $8000
    lda bank
    sta $8001
    ldx #1
    stx $8000
    ora #2
    sta $8001
    inx
    stx $8000
    ora #1
    sta $8001
    lda front
    ora #$88
    sta $2000
    lda scroll
    sta $2005
    lda #0
    sta $2005
    lda #$1e
    sta $2001
    jsr controls
    jsr animate
    jmp frame

controls:
    lda #1
    sta $4016
    lda #0
    sta $4016
    ldx #1
read:
    lda pad,x
    sta old
    ldy #8
:
    lda $4016,x
    lsr
    ror pad,x
    dey
    bne :-
    lda old
    eor #$ff
    and pad,x
    sta press,x
    dex
    bpl read
    lda press
    and #1
    beq :+
    sta impulse
:
    lda press
    and #8
    beq start_done
    lda pad
    and #4
    beq :+
    lda gentle
    eor #1
    sta gentle
    jmp start_done
:
    lda pad
    and #2
    beq freeze
    inc mode
    lda mode
    cmp #3
    bcc start_done
    lda #0
    sta mode
    beq start_done
freeze:
    lda paused
    eor #1
    sta paused
start_done:
    lda press
    and #4
    beq :+
    lda pad
    and #8
    bne :+
    lda automatic
    eor #1
    sta automatic
:
    .repeat 4, i
    lda press
    and #(16 << i)
    beq :+
    .if i = 0
    inc palette
    .elseif i = 1
    dec palette
    .elseif i = 2
    dec scene
    .else
    inc scene
    .endif
:
    .endrepeat
    lda scene
    and #7
    sta scene
    lda palette
    and #15
    sta palette
    ldx #7
move:
    lda pad+1
    and masks,x
    beq next
    ldy targets,x
    lda scene,y
    clc
    adc deltas,x
    sta scene,y
next:
    dex
    bpl move
    lda press+1
    and #8
    beq :+
    lda #128
    sta center_x
    sta center_y
    sta depth
    lda #0
    sta warp
:
    rts
masks:   .byte 1,2,4,8,16,32,64,128
targets: .byte 6,6,5,5,4,4,3,3
deltas:  .byte 2,254,2,0,254,2,254,2

animate:
    lda remaining
    bne clock
    lda pending
    cmp active
    beq :+
    sta active
    lda front
    eor #2
    sta front
:
    lda scene
    and #7
    cmp active
    beq clock
    sta pending
    asl
    asl
    ora #$80
    sta source+1
    lda front
    eor #2
    asl
    asl
    ora #$20
    sta dest
    lda #16
    sta remaining
clock:
    lda #0
    sta cycle
    sta event
    lda paused
    bne pulse
    lda phase
    sta previous
    lda rate
    sec
    sbc #8
    sta step
    lda pad
    and #2
    beq :+
    lda #0
    sec
    sbc step
    sta step
:
    lda phase
    clc
    adc step
    sta phase
    eor previous
    sta old
    and #$e0
    beq pulse
    ; Different subdivisions per scene, including reverse crossings.
    ldx active
    lda old
    and divisions,x
    beq :+
    inc event
:
    lda phase
    cmp previous
    ldx step
    bmi backwards
    bcs pulse
    bcc wrapped
backwards:
    bcc pulse
wrapped:
    inc cycle
    lda automatic
    beq pulse
    inc laps
    lda laps
    and #3
    bne pulse
    inc scene
pulse:
    lda energy
    beq :+
    sec
    sbc #8
    sta energy
:
    lda impulse
    beq :+
    lda #0
    sta impulse
    lda #248
    sta energy
    lda #1
    sta event
:
    ldx phase
    lda sine,x
    sta sine_out
    txa
    clc
    adc #64
    tax
    lda sine,x
    sta cosine_out
    jsr particles
    jsr sound
    ; Depth scrubs the loop, warp bends its time axis with a sine.
    lda center_x
    eor #$80
    cmp #128
    ror
    sta scroll
    lda warp
    lsr
    lsr
    lsr
    ora #$a0
    sta radius+1
    ldy phase
    lda (radius),y
    clc
    adc phase
    asl
    ldx gentle
    beq moving
    lda #0
    jmp still
moving:
    clc
    adc depth
    clc
    adc energy
still:
    and #$e0
    lsr
    lsr
    lsr
    sta bank
    lda active
    .repeat 5
    asl
    .endrepeat
    ora bank
    sta bank
    lda palette
    and #15
    asl
    asl
    tax
    ldy #0
:
    lda palettes,x
    sta colors,y
    inx
    iny
    cpy #4
    bne :-
    .repeat 8, i
    lda colors
    sta colors+4*i
    lda colors+1+(i .mod 2)
    sta colors+4*i+1
    lda colors+1+((i+1) .mod 2)
    sta colors+4*i+2
    lda colors+3
    sta colors+4*i+3
    .endrepeat
    rts

divisions: .byte $20,$40,$80,$20,$40,$80,$40,$20
palettes:
    .byte $0f,$12,$25,$3c, $0f,$0a,$1a,$3a, $0f,$07,$17,$38, $0f,$11,$2c,$30
    .byte $0f,$06,$16,$28, $0f,$24,$2c,$35, $0f,$14,$1a,$29, $0f,$01,$1c,$3b
    .byte $0f,$15,$26,$38, $0f,$00,$10,$30, $0f,$02,$13,$34, $0f,$09,$19,$39
    .byte $0f,$05,$25,$36, $0f,$00,$17,$30, $0f,$16,$2a,$31, $30,$11,$03,$0f

; The first of 32 points is the Genie probe. Warp changes the Y frequency.
particles:
    lda depth
    lsr
    sta old
    lda energy
    lsr
    clc
    adc old
    lsr
    lsr
    lsr
    ora #$a0
    sta radius+1
    lda warp
    lsr
    lsr
    lsr
    clc
    adc #16
    sta stride
    lda phase
    clc
    adc #64
    sta angle
    ldx #0
point:
    txa
    asl
    clc
    adc phase
    tay
    lda (radius),y
    clc
    adc center_x
    sta $0203,x
    ldy angle
    lda (radius),y
    clc
    adc center_y
    sta $0200,x
    lda angle
    clc
    adc stride
    sta angle
    ldy active
    lda shapes,y
    sta $0201,x
    txa
    lsr
    lsr
    and #3
    sta $0202,x
    inx
    inx
    inx
    inx
    bpl point
    lda $0203
    sta motion_x
    lda $0200
    sta motion_y
    rts
shapes: .byte 61,60,61,62,63,60,62,63

; Sonify the two coordinates. Demo mode quantizes the voices to a moving
; pentatonic figure. Both use a triangle pedal and short noise accents.
sound:
    lda mode
    cmp #2
    bne play
    sta previous_mode
    lda #0
    sta $4015
    rts
play:
    lda previous_mode
    cmp mode
    beq :+
    lda #15
    sta $4015
:
    lda energy
    cmp #248
    bne :+
    lda #15
    sta $4015
    lda #31
    sta $4015
:
    lda #$76
    sta $4000
    lda #$b4
    sta $4004
    lda #$ff
    sta $4008
    ldx motion_x
    ldy motion_y
    lda mode
    beq tune
    lda phase
    .repeat 4
    lsr
    .endrepeat
    clc
    adc active
    and #15
    tay
    ldx notes,y
    tya
    eor #3
    tay
    lda notes,y
    tay
tune:
    stx $4002
    sty $4006
    lda depth
    sta $400a
    lda event
    bne strike
    lda previous_mode
    cmp mode
    beq decay
strike:
    lda #1
    sta $4003
    sta $4007
    lda #2
    sta $400b
    lda active
    ora #4
    sta $400e
    lda #0
    sta $400f
    lda #10
    sta noise
decay:
    lda mode
    sta previous_mode
    lda noise
    ora #$30
    sta $400c
    lda noise
    beq :+
    dec noise
:
    rts

notes: .byte 223,171,82,28,124,82,171,124,223,124,28,82,171,82,124,171
sine: .incbin "sine"

.segment "VECTORS"
.addr nmi, reset, irq
.segment "TILES"
.incbin "graphics"
