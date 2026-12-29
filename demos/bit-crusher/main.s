; Bit Crusher, NTSC NROM-256. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,2,1
.res 10,0
.segment "SAMPLES"
.incbin "bank"
.segment "TILES"
.incbin "tiles"
.segment "VECTORS"
.word nmi,reset,reset

.segment "ZEROPAGE"
tick: .res 1
pad: .res 1
second: .res 1
edge: .res 1
first_read: .res 1
cursor: .res 1
track: .res 1
menu: .res 1
field: .res 1
pause: .res 1
ptr: .res 2
phase: .res 2
limit: .res 2
speed: .res 2
seed: .res 1
fill: .res 1
barpos: .res 1
base: .res 1
cell: .res 1
temp: .res 1
setting: .res 1
last_hold: .res 1
repeat_delay: .res 1
triangle_hi: .res 1
pos: .res 5
play: .res 5
life: .res 5
preset: .res 5
repeats: .res 5
remaining: .res 5
flash: .res 5
volume: .res 5
pitch: .res 5
lengths: .res 5
muted: .res 5
; Genie mailboxes. Trigger and hold bytes are consumed each frame.
tempo = $60
swing = $61
kit = $62
pattern = $63
tune = $64
decay = $65
chaos = $66
request = $67
hold = $68
advance = $69
restart = $6a
generate = $6b
toggle = $6c
hits = $70
accent = $75
step = $76
bar = $77
clock = $78
flow = $79
changed = $7a
groove_seed = $7b
grid = $200
machines = $250
hud = $280
bpm = $2a0
data = $300

.segment "CODE"
.macro point address
    lda #>(address)
    sta $2006
    lda #<(address)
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
    sta $200,x
    inx
    bne :-
:
    .repeat 5,i
    lda patterns+256*i,x
    sta data+256*i,x
    .endrepeat
    inx
    bne :-
    jsr wait_frame
    point $3f00
:
    lda palette,x
    sta $2007
    inx
    cpx #16
    bne :-
    point $2000
    ldx #0
    .repeat 4,i
:
    lda screen+256*i,x
    sta $2007
    inx
    bne :-
    .endrepeat
    lda #$63
    sta groove_seed
    lda #128
    sta tempo
    lda #50
    sta swing
    lda #8
    sta tune
    sta decay
    lda #16
    ldx #4
:
    sta lengths,x
    dex
    bpl :-
    lda #$0f
    sta $4015
    lda #8
    sta $4001
    sta $4005
    jsr rewind
    jsr draw
    bit $2002
    ; Enable sprites with a blank CHR page for RackNES scroll reload.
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
    jsr transport
    jsr sound
    jsr draw
    jmp frame
nmi:
    inc tick
    rti
wait_frame:
    bit $2002
    bpl wait_frame
    rts

; Two matching reads guard against NTSC DMC controller glitches.
controls:
    ldy #1
    jsr stable_read
    tax
    eor second
    stx second
    and second
    and #8
    beq :+
    jsr rewind
:
    ldy #0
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
:
    lda edge
    and #4
    beq :+
    lda menu
    eor #1
    sta menu
:
    lda menu
    bne edit
    lda edge
    and #$10
    beq :+
    dec track
    bpl :+
    lda #4
    sta track
:
    lda edge
    and #$20
    beq :+
    inc track
    lda track
    cmp #5
    bcc :+
    lda #0
    sta track
:
    lda edge
    and #$40
    beq :+
    dec cursor
:
    bit edge
    bpl :+
    inc cursor
:
    lda cursor
    and #15
    sta cursor
    jsr address
    lda edge
    and #3
    eor (ptr),y
    sta (ptr),y
    rts

edit:
    lda edge
    and #1
    beq :+
    sta generate
:
    lda edge
    and #2
    beq :+
    sta toggle
:
    lda pad
    and #$c0
    beq @reset
    bit edge
    bmi @reset
    bvs @reset
    dec repeat_delay
    bne @adjust
    ora edge
    sta edge
    lda #3
    bne @delay
@reset:
    lda #18
@delay:
    sta repeat_delay
@adjust:
    lda edge
    and #$10
    beq :+
    dec field
    bpl :+
    lda #11
    sta field
:
    lda edge
    and #$20
    beq :+
    inc field
    lda field
    cmp #12
    bcc :+
    lda #0
    sta field
:
    lda edge
    and #$c0
    beq done
    jsr get_value
    bit edge
    bmi increase
    cmp minimum,x
    bne :+
    lda maximum,x
    jmp store
:
    sec
    sbc #1
    jmp store
increase:
    cmp maximum,x
    bne :+
    lda minimum,x
    jmp store
:
    clc
    adc #1
store:
    cpx #7
    bcs :+
    sta tempo,x
    rts
:
    ldy track
    cpx #8
    bcs :+
    sta lengths,y
    rts
:
    bne :+
    sta muted,y
    rts
:
    sta temp
    jsr address
    ldx field
    lda (ptr),y
    and keep-9,x
    sta cell
    lda temp
    ldx field
    cpx #9
    beq shifted
    sec
    sbc #1
    cpx #10
    beq :+
    asl
    asl
:
    asl
    asl
    asl
shifted:
    asl
    asl
    ora cell
    sta (ptr),y
done:
    rts

address:
    lda track
    clc
    adc #>data
    sta ptr+1
    lda pattern
    asl
    asl
    asl
    asl
    sta ptr
    ldy cursor
    rts

get_value:
    jsr address
    ldx field
    cpx #7
    bcs :+
    lda tempo,x
    rts
:
    ldy track
    lda lengths,y
    cpx #8
    bcc :+
    lda muted,y
    cpx #8
    beq :+
    ldy cursor
    lda (ptr),y
    cpx #10
    bcs @more
    lsr
    lsr
    and #7
:
    rts
@more:
    bne @chance
    asl
    lsr
    lsr
    lsr
    lsr
    lsr
    lsr
    bpl @one
@chance:
    asl
    lda #0
    rol
@one:
    clc
    adc #1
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

rewind:
    lda #$ad
    sta seed
    lda #0
    sta phase
    sta phase+1
    sta barpos
    sta fill
    ldx #4
:
    sta pos,x
    sta play,x
    sta repeats,x
    dex
    bpl :-
    inc advance
    rts

; A separate Galois LFSR keeps groove edits independent of playback FX.
roll_groove:
    lda groove_seed
    asl
    bcc :+
    eor #$1d
:
    sta groove_seed
    rts

; Generate a fresh page with four kicks, backbeats and offbeat hats.
; All other hits use voice-specific weights. Leave other pages alone.
new_pattern:
    jsr address
    lda #>data
    sta ptr+1
    ldx #0
@voice:
    ldy #15
@step:
    tya
    and masks,x
    cmp anchors,x
    bne @maybe
    lda #3
    bne @write
@maybe:
    jsr roll_groove
    cmp density,x
    lda #0
    bcs @write
    lda #1
@write:
    sta (ptr),y
    dey
    bpl @step
    inc ptr+1
    inx
    cpx #5
    bne @voice
    lda #1
    sta changed
    rts

; Flip one non-anchor per row, keeping accents and parameter locks.
; Move an anchor candidate sideways instead of retrying indefinitely.
evolve:
    lda changed
    bne @done
    lda flow
    beq @done
    inc changed
    lda base
    sta ptr
    lda #>data
    sta ptr+1
    ldx #0
@voice:
    jsr roll_groove
    lsr
    lsr
    lsr
    lsr
    eor groove_seed
    and #15
    tay
    and masks,x
    cmp anchors,x
    bne :+
    iny
:
    lda (ptr),y
    eor #1
    sta (ptr),y
    inc ptr+1
    inx
    cpx #5
    bne @voice
@done:
    rts
masks:   .byte 3,7,0,3,0
anchors: .byte 0,4,1,2,1
density: .byte 30,19,60,100,32

transport:
    lda #0
    sta changed
    lda toggle
    beq :+
    lda #0
    sta toggle
    lda flow
    eor #1
    sta flow
:
    lda generate
    beq :+
    lda #0
    sta generate
    jsr new_pattern
:
    lda #0
    sta bar
    sta clock
    ldx #5
:
    sta hits,x
    dex
    bpl :-
    lda request
    beq :+
    lda #4
    sta fill
    lda #0
    sta request
:
    lda restart
    beq :+
    lda #0
    sta restart
    jsr rewind
:
    lda hold
    sta last_hold
    lda #0
    sta hold
    lda advance
    beq :+
    lda #0
    sta advance
    sta phase
    sta phase+1
    jmp next
:
    lda pause
    bne stopped
    lda last_hold
    bne rolls
    ; 60.1 Hz NTSC. 901 units per sixteenth at one BPM.
    lda tempo
    sta speed
    lda #0
    sta speed+1
    lda second
    and #$20
    bne add_speed
    asl speed
    rol speed+1
    lda second
    and #$10
    beq add_speed
    asl speed
    rol speed+1
add_speed:
    clc
    lda phase
    adc speed
    sta phase
    lda phase+1
    adc speed+1
    sta phase+1
    sec
    lda phase
    sbc limit
    tay
    lda phase+1
    sbc limit+1
    bcc rolls
    sta phase+1
    sty phase
    jmp next
stopped:
    rts

; Space extra strikes two frames apart. Leave a low frame
; between gates, even at tempos where some subdivisions cannot fit.
rolls:
    ldx #4
@loop:
    lda repeats,x
    beq @skip
    dec repeats,x
    bne @skip
    lda #2
    sta repeats,x
    dec remaining,x
    bne :+
    lda #0
    sta repeats,x
:
    jsr strike
@skip:
    dex
    bpl @loop
    rts

next:
    inc clock
    lda barpos
    sta step
    bne :+
    inc bar
    lda pattern
    asl
    asl
    asl
    asl
    sta base
    jsr evolve
:
    lda barpos
    and #1
    beq :+
    lda #100
    sec
    sbc swing
    jmp duration
:
    lda swing
duration:
    tay
    lda #2
    sta limit
    lda #0
    sta limit+1
:
    clc
    lda limit
    adc #36
    sta limit
    bcc :+
    inc limit+1
:
    dey
    bne :--
    ldx #0
    stx ptr
@voice:
    txa
    clc
    adc #>data
    sta ptr+1
    lda second
    and #1
    bne @jam
    lda pos,x
    sta play,x
@jam:
    lda second
    and #$40
    beq :+
    lda play,x
    eor #15
    jmp @read
:
    lda play,x
@read:
    clc
    adc base
    tay
    lda (ptr),y
    sta cell
    lda #0
    sta repeats,x
    lda muted,x
    bne @skip
    jsr random
    cmp chaos
    bcs :+
    lda cell
    eor #1
    sta cell
:
    lda fill
    beq :+
    cpx #0
    beq :+
    lda cell
    ora #$21
    sta cell
:
    lda cell
    and #1
    beq @skip
    bit cell
    bpl :+
    jsr random
    bmi @skip
:
    lda cell
    lsr
    lsr
    clc
    adc kit
    sta temp
    lda second
    and #2
    beq :+
    jsr random
    sta temp
:
    lda temp
    and #7
    sta preset,x
    lda cell
    and #2
    sta volume,x
    beq :+
    lda #1
    sta accent
:
    lda cell
    and #$60
    lsr
    lsr
    lsr
    lsr
    lsr
    bit second
    bpl :+
    lda #3
:
    sta remaining,x
    beq :+
    lda #2
    sta repeats,x
:
    jsr strike
@skip:
    inc pos,x
    lda pos,x
    cmp lengths,x
    bcc :+
    lda #0
    sta pos,x
:
    inx
    cpx #5
    beq :+
    jmp @voice
:
    lda fill
    beq :+
    dec fill
:
    inc barpos
    lda barpos
    and #15
    sta barpos
    rts

random:
    lda seed
    asl
    bcc :+
    eor #$1d
:
    sta seed
    rts

strike:
    lda second
    and #4
    bne @return
    lda #1
    sta hits,x
    lda #4
    sta flash,x
    lda decay
    lsr
    clc
    adc #3
    adc volume,x
    sta life,x
    ldy preset,x
    cpx #4
    bne @synth
    lda #$0f
    sta $4015
    lda #64
    sta $4011
    lda tune
    lsr
    clc
    adc #8
    sta $4010
    lda offsets,y
    sta $4012
    lda decay
    asl
    asl
    clc
    adc #36
    sta $4013
    lda #$1f
    sta $4015
@return:
    rts
@synth:
    lda periods,y
    sec
    sbc tune
    sta pitch,x
    cpx #0
    bne :+
    lda #0
    sta triangle_hi
    lda #$ff
    sta $4008
    lda #$f8
    sta $400b
    rts
:
    cpx #3
    bne :+
    lda noises,y
    eor tune
    sta $400e
    lda #$f8
    sta $400f
    rts
:
    lda #$f8
    cpx #1
    bne :+
    sta $4003
    rts
:
    sta $4007
    rts

sound:
    lda second
    and #4
    beq @play
    lda #$0f
    sta $4015
    lda #0
    ldx #4
:
    sta life,x
    dex
    bpl :-
@play:
    lda life
    beq @quiet
    dec life
    lda flash
    cmp #4
    beq @low
    cmp #1
    bcc @low
    clc
    lda pitch
    adc #237
    sta pitch
    bcc @low
    inc triangle_hi
    lda triangle_hi
    ora #$f8
    sta $400b
@low:
    lda pitch
    sta $400a
    jmp @pulses
@quiet:
    lda #0
    sta $4008
    sta $400b
@pulses:
    ldx #1
@loop:
    lda life,x
    beq @silent
    dec life,x
    clc
    adc volume,x
    adc #1
@silent:
    ora #$30
    cpx #3
    beq @noise
    ldy preset,x
    ora duty,y
    cpx #1
    bne @gear
    sta $4000
    lda pitch,x
    sta $4002
    clc
    adc #12
    bcs @next
    sta pitch,x
    jmp @next
@gear:
    sta $4004
    lda pitch,x
    lsr
    sta $4006
@next:
    inx
    jmp @loop
@noise:
    sta $400c
    rts

; Prepare the next frame outside vblank. Each grid row is one RAM page.
draw:
    lda #0
    sta temp
    ldx #0
@row:
    txa
    clc
    adc #>data
    sta ptr+1
    lda pattern
    asl
    asl
    asl
    asl
    sta ptr
    ldy #0
@column:
    lda (ptr),y
    and #3
    sta cell
    lda muted,x
    beq :+
    lda #0
    sta cell
:
    tya
    clc
    adc ptr
    sta setting
    clc
    lda base
    adc play,x
    cmp setting
    bne :+
    lda cell
    ora #4
    sta cell
:
    cpx track
    bne :+
    cpy cursor
    bne :+
    lda cell
    ora #8
    sta cell
:
    stx setting
    ldx cell
    lda cells,x
    ldx temp
    sta grid,x
    inc temp
    ldx setting
    iny
    cpy #16
    bne @column
    inx
    cpx #5
    bne @row
    ldx #0
    stx temp
@machine:
    lda starts,x
    ldy flash,x
    beq :+
    dec flash,x
    clc
    adc #9
:
    tay
    stx setting
    ldx temp
    .repeat 9
    lda frames,y
    sta machines,x
    iny
    inx
    .endrepeat
    stx temp
    ldx setting
    inx
    cpx #5
    bne @machine

    ldx #0
    lda tempo
    jsr decimal
    .repeat 3,i
    lda hud+i
    sta bpm+i
    .endrepeat
    lda menu
    beq @status
    jsr get_value
    ldx #9
    jsr decimal
    lda field
    jmp @name
@status:
    lda pattern
    ldx #9
    jsr decimal
    lda pause
    clc
    adc #12
    ldx flow
    beq @name
    clc
    adc #10
@name:
    ldx #0
    jsr name
    lda #0
    sta hud+13
    sta hud+14
    sta hud+15
    sta hud+24
    sta hud+25
    sta hud+26
    lda kit
    clc
    adc #14
    ldx menu
    beq :+
    lda #24
    ldx #13
    jsr name
    lda flow
    clc
    adc #25
    ldx #19
    jmp name
:
    ldx #16
    jmp name

name:
    asl
    asl
    asl
    tay
    .repeat 8
    lda names,y
    sta hud,x
    inx
    iny
    .endrepeat
    rts
decimal:
    ldy #0
:
    cmp #100
    bcc :+
    sbc #100
    iny
    bne :-
:
    pha
    lda digits,y
    sta hud,x
    pla
    ldy #0
:
    cmp #10
    bcc :+
    sbc #10
    iny
    bne :-
:
    pha
    lda digits,y
    sta hud+1,x
    pla
    tay
    lda digits,y
    sta hud+2,x
    rts

; Unrolled transfers keep the nametable writes inside NTSC vblank.
.macro copy address, source, count
    point address
    .repeat count,i
    lda source+i
    sta $2007
    .endrepeat
.endmacro
display:
    .repeat 5,k
    copy $2000+32*(13+2*k)+10, grid+k*16, 16
    .repeat 3,j
    copy $2000+32*(5+j)+3+5*k, machines+k*9+j*3, 3
    .endrepeat
    .endrepeat
    copy $2040+23,bpm,3
    copy $2000+32*25+3,hud,27
    lda #0
    sta $2006
    sta $2006
    sta $2005
    sta $2005
    lda #$1e
    sta $2001
    rts

palette: .byte $0f,$11,$28,$30, $0f,$12,$27,$3c, $0f,$01,$2b,$30, $0f,$11,$27,$30
minimum: .byte 40,50,0,0,0,0,0,1,0,0,1,1
maximum: .byte 240,75,7,15,15,15,255,64,1,7,4,2
keep: .byte $e3,$9f,$7f
starts: .byte 0,18,36,54,72
periods: .byte 94,44,138,72,29,180,58,113
noises: .byte 10,13,14,1,$8a,$8e,$82,3
duty: .byte $40,$80,$00,$c0,$80,$40,$00,$80
offsets: .byte 0,25,50,75,100,125,150,175
patterns: .incbin "patterns"
screen: .incbin "screen"
digits: .incbin "digits"
names: .incbin "names"
cells: .incbin "cells"
frames: .incbin "frames"
