; Raster Dreams. NTSC MMC3. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.ifdef SONAR
.byte "NES",$1a,2,16,$48
.else
.byte "NES",$1a,32,16,$48
.endif
.res 9,0

.segment "MAPS"
.incbin "maps"
.ifndef SONAR
mixes: .incbin "mixes"
.endif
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
awake = $78
found = $79
reach_out = $7a
discovery_out = $7b
complete = $7c

.segment "ZEROPAGE"
tick: .res 1
pad: .res 2
press: .res 2
old: .res 1
paused: .res 1
mute: .res 1
offset_x: .res 1
offset_y: .res 1
scroll_y: .res 1
front: .res 1
nearby: .res 1
discovery: .res 1
target: .res 1
dx: .res 1
dy: .res 1
distance: .res 1
temp: .res 1
timer: .res 1
reply: .res 1
reply_note: .res 1
envelope: .res 2
chime: .res 1
bank: .res 1
scroll: .res 1
radius: .res 2
step: .res 1
previous: .res 1
colors: .res 32
.ifndef SONAR
cursor: .res 2
beat: .res 1
countdown: .res 1
.endif

.segment "AUDIO"
.incbin "swells"
.segment "CODE"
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
.ifdef SONAR
    lda #6
    sta $8000
    stx $8001
    lda #7
    sta $8000
    lda #1
    sta $8001
.else
    ; Keep bank 62 at $8000. R6 switches the DMC window at $c000.
    lda #$46
    sta $8000
    lda #60
    sta $8001
    lda #$47
    sta $8000
    lda #61
    sta $8001
    lda #1
.endif
    sta $a000
    lda #$20
    sta $2006
    stx $2006
    .repeat 16, page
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
    lda #12
    sta $4011
    lda #15
    sta $4010
    lda #255
    sta $4013
    lda #0
    sta $4012
    lda #19
    sta $4015
    lda #24
    sta timer
    lda #$80
    sta $2000
    jsr animate

frame:
    lda tick
:
    cmp tick
    beq :-
    bit $2002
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
    .ifdef SONAR
    lda #0
    .else
    lda #$40
    .endif
    sta $8000
    lda bank
    sta $8001
    .ifdef SONAR
    ldx #1
    .else
    ldx #$41
    .endif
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
    lda scroll_y
    sta $2005
    lda #$1e
    sta $2001
    ; Publish complete gates once per vblank, independent of search length.
    lda nearby
    sta reach_out
    lda discovery
    sta discovery_out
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
    and #4
    beq :+
    lda mute
    eor #1
    sta mute
:
    lda press
    and #8
    beq :+
    lda complete
    beq resume
    lda #0
    sta awake
.ifndef SONAR
    sta beat
    sta countdown
    sta $4015
.endif
    sta complete
    sta found
    sta chime
    sta reply
    lda #12
    sta timer
    rts
resume:
    lda paused
    eor #1
    sta paused
:
    lda paused
    bne done
    lda press
    and #1
    beq :+
    sta impulse
:
    ; Thrust moves two screen pixels per tick. Hold B for fine approach.
    lda pad
    and #2
    beq steer
    lda tick
    and #3
    bne player_two
steer:
    bit pad
    bpl :+
    inc offset_x
:
    bvc :+
    dec offset_x
:
    lda pad
    and #16
    beq :+
    dec offset_y
:
    lda pad
    and #32
    beq player_two
    inc offset_y
player_two:
    ldx #5
:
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
    bpl :-
    lda press+1
    and #8
    beq done
    lda #0
    sta offset_x
    sta offset_y
done:
    rts
masks:   .byte 1,2,16,32,64,128
targets: .byte 6,6,5,5,1,1
deltas:  .byte 2,254,2,254,255,1

animate:
    lda #0
    sta discovery
    sta cycle
    sta event
    lda paused
    beq :+
    lda #0
    sta impulse
    jmp sound
:
    lda phase
    sta previous
    lda rate
    sec
    sbc #8
    sta step
    lda phase
    clc
    adc step
    sta phase
    eor previous
    sta old
    and #$e0
    beq pulse
    ; Different subdivisions per scene, including reverse crossings.
    lda scene
    and #7
    tax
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
    jsr explore
    jsr sound
    lda phase
    lsr
    and #$7c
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
    ; Keep the ship and awakened eyes distinct from the scenery.
    .repeat 8, i
    lda colors
    sta colors+4*i
    lda colors+1
    sta colors+4*i+1
    lda colors+2
    sta colors+4*i+2
    lda colors+3
    sta colors+4*i+3
    .endrepeat
    ; Give each region its own tint in the default deep-water palette.
    lda palette
    and #15
    bne :+
    lda #$1c
    sta colors+6
    lda #$12
    sta colors+10
    lda #$24
    sta colors+14
:
    lda #$30
    sta colors+19
    lda #$28
    sta colors+23
    lda #$17
    sta colors+21
    lda #$3c
    sta colors+27
    lda #$25
    sta colors+31
    rts

divisions: .byte $20,$40,$80,$20,$40,$80,$40,$20
palettes:
    .byte $0f,$02,$14,$3c, $0f,$0a,$1a,$3a, $0f,$07,$17,$38, $0f,$11,$2c,$30
    .byte $0f,$06,$16,$28, $0f,$24,$2c,$35, $0f,$14,$1a,$29, $0f,$01,$1c,$3b
    .byte $0f,$15,$26,$38, $0f,$00,$10,$30, $0f,$02,$13,$34, $0f,$09,$19,$39
    .byte $0f,$05,$25,$36, $0f,$00,$17,$30, $0f,$16,$2a,$31, $0f,$03,$11,$36

; Camera coordinates wrap in a 256-unit square. Scale Y to 480 pixels
; before splitting the scroll into nametable select and fine position.
explore:
    lda center_x
    clc
    adc offset_x
    sta motion_x
    sec
    sbc #64
    asl
    sta scroll
    lda #0
    rol
    sta front
    lda center_y
    clc
    adc offset_y
    sta motion_y
    sec
    sbc #64
    bpl :+
    inc front
    inc front
:
    and #127
    sta temp
    lsr
    lsr
    lsr
    sta old
    lda temp
    asl
    sec
    sbc old
    sta scroll_y
    ; Center reticle, then eight progress lights and eight world markers.
    lda #116
    sta $0200
    lda #57
    sta $0201
    lda #0
    sta $0202
    lda #125
    sta $0203
    lda #255
    sta distance
    ldx #7
search:
    txa
    asl
    asl
    tay
    lda #14
    sta $0204,y
    lda #1
    sta $0206,y
    txa
    asl
    asl
    asl
    clc
    adc #100
    sta $0207,y
    lda #255
    sta $0224,y
    lda awake
    and flags,x
    beq asleep
    lda #58
    sta $0205,y
    jsr marker
    jmp following
asleep:
    lda #63
    sta $0205,y
    ; Chebyshev distance along the shortest path across both seams.
    jsr delta_x
    jsr magnitude
    sta temp
    jsr delta_y
    jsr magnitude
    cmp temp
    bcs :+
    lda temp
:
    cmp distance
    bcs following
    sta distance
    stx target
following:
    dex
    bpl search
    lda #0
    sta nearby
    lda found
    cmp #8
    beq halo
    ldx target
    jsr delta_x
    sta dx
    jsr delta_y
    sta dy
    lda distance
    cmp #10
    bcs halo
    inc nearby
    lda energy
    cmp #248
    bne halo
    lda flags,x
    ora awake
    sta awake
    inc discovery
    inc found
    lda #48
    sta chime
    lda found
    cmp #8
    bne halo
    inc complete
    .ifdef SONAR
    lda #180
    .else
    lda #64
    .endif
    sta chime
halo:
    ; A ring of scattered motes blooms outward on a sonar call.
    lda energy
    beq idle
    eor #$ff
    jmp scale
idle:
    lda depth
    lsr
    lsr
    clc
    adc #24
scale:
    lsr
    lsr
    lsr
    ora #$a0
    sta radius+1
    lda warp
    .repeat 4
    lsr
    .endrepeat
    clc
    adc #16
    sta temp
    ldx #0
    ldy phase
    sty old
mote:
    lda (radius),y
    clc
    adc #125
    sta $0247,x
    tya
    clc
    adc #64
    tay
    lda (radius),y
    clc
    adc #116
    sta $0244,x
    lda #61
    ldy complete
    bne bright
    ldy energy
    bne bright
    ldy nearby
    beq :+
bright:
    lda #60
:
    sta $0245,x
    lda #2
    sta $0246,x
    txa
    clc
    adc #4
    tax
    cpx #64
    beq compass
    lda old
    clc
    adc temp
    sta old
    tay
    jmp mote
compass:
    lda #255
    sta $0284
    lda complete
    bne :+
    lda dx
    jsr half
    clc
    adc #125
    sta $0287
    lda dy
    jsr half
    clc
    adc #116
    sta $0284
    lda #62
    sta $0285
    lda #1
    sta $0286
:
    rts

half:
    cmp #128
    ror
    rts
magnitude:
    cmp #128
    bcc :+
    eor #255
    clc
    adc #1
:
    rts
delta_x:
    lda sites,x
    sec
    sbc motion_x
    rts
delta_y:
    lda sites+8,x
    sec
    sbc motion_y
    rts
marker:
    jsr delta_x
    clc
    adc #62
    cmp #125
    bcs hidden
    asl
    sta $0227,y
    jsr delta_y
    clc
    adc #62
    cmp #124
    bcs hidden
    sta temp
    lsr
    lsr
    lsr
    sta old
    lda temp
    asl
    sec
    sbc old
    sta $0224,y
    lda #59
    sta $0225,y
    lda #1
    sta $0226,y
hidden:
    rts

sites: .incbin "sites"
flags: .byte 1,2,4,8,16,32,64,128

; Two soft calls encode the shortest horizontal and vertical directions.
; The second voice arrives sooner at close range. No free-running drone.
sound:
    lda paused
    ora mute
    beq listening
    lda #0
    sta $4015
    sta envelope
    sta envelope+1
    sta reply
    rts
listening:
.ifndef SONAR
    jsr music
.endif
    lda discovery
    bne sing
    lda chime
    beq listen
    dec chime
    lda chime
    and #15
    bne fade_jump
    lda chime
    lsr
    lsr
    lsr
    lsr
    and #7
    tay
    lda chord,y
    tay
    ldx #1
    jsr call
fade_jump:
    jmp fade
sing:
    lda #0
    sta reply
    lda #32
    sta timer
    ldy target
    ldx #0
    jsr call
    jmp breathe
listen:
    lda complete
    beq guiding
    lda energy
    cmp #248
    beq breathe
    jmp fade
guiding:
    lda energy
    cmp #248
    beq ping
    lda reply
    beq count
    dec reply
    bne count
    ldy reply_note
    ldx #1
    jsr call
count:
    dec timer
    bne fade
ping:
    lda distance
    lsr
    clc
    adc #108
    sta timer
    lda dx
    jsr direction
    ldx #0
    jsr call
    lda dy
    eor #255
    clc
    adc #1
    jsr direction
    sty reply_note
    lda distance
    lsr
    clc
    adc #12
    sta reply
    lda energy
    cmp #248
    bne fade
breathe:
.ifndef SONAR
    ; Once the score starts, a ping must never cut off a musical phrase.
    lda awake
    bne fade
    lda #$46
    sta $8000
    lda #60
    sta $8001
.endif
    ; Choose one of two low resonances from the current location.
    lda #3
    sta $4015
    lda motion_x
    eor motion_y
    and #128
    lsr
    sta $4012
    lda #19
    sta $4015
fade:
    ldx #1
voice:
    lda envelope,x
    beq :+
    dec envelope,x
:
    lsr
    lsr
    lsr
    lsr
    tay
    lda volumes,y
    ora #$b0
    cpx #0
    beq :+
    sta $4004
    jmp next_voice
:
    sta $4000
next_voice:
    dex
    bpl voice
    rts

.ifndef SONAR
; The first creature enters on its own downbeat. Later voices join the
; running cycle at their next entrance, without restarting the other parts.
music:
    lda awake
    beq rest
    lda countdown
    beq first
    dec countdown
    bne rest
    inc beat
    lda beat
    and #15
    sta beat
    jmp play_mix
first:
    ldx target
    lda entrances,x
    sta beat
play_mix:
    lda #60
    sta countdown
    lda beat
    clc
    adc #>mixes
    sta cursor+1
    ldy awake
    lda (cursor),y
    cmp #255
    beq rest
    ; Two 4081-byte samples per 8 KiB bank. The low bit chooses a half.
    ldx #3
    stx $4015
    ldx #$46
    stx $8000
    lsr
    sta $8001
    lda #0
    bcc :+
    lda #64
:
    sta $4012
    lda #19
    sta $4015
rest:
    rts
entrances: .byte 0,3,6,1,4,7,2,5
.endif

direction:
    ldy #3
    cmp #10
    bcc aligned
    cmp #247
    bcs aligned
    ldy #6
    cmp #128
    bcc aligned
    ldy #1
aligned:
    rts
call:
    lda #63
    sta envelope,x
    lda $4015
    and #16
    ora #3
    sta $4015
    lda scene
    and #7
    sta temp
    tya
    clc
    adc temp
    tay
    txa
    asl
    asl
    tax
    lda periods_lo,y
    sta $4002,x
    lda periods_hi,y
    sta $4003,x
    rts
; Descending envelope counter, with a quiet attack and a silent tail.
volumes: .byte 0,1,2,1
chord: .byte 7,5,3,2,4,0,1,5
periods_lo: .lobytes 1523,1281,1140,1015,854,761,640,570,507,427,380,319,284,253,213
periods_hi: .hibytes 1523,1281,1140,1015,854,761,640,570,507,427,380,319,284,253,213
sine: .incbin "sine"

.segment "VECTORS"
.addr nmi, reset, irq
.segment "TILES"
.incbin "graphics"
