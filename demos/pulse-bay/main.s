; Pulse Bay, NTSC NROM-128. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES", $1a, 1, 1
.res 10, 0

.segment "ZEROPAGE"
pad:     .res 2
tick:    .res 1
held:    .res 1
pressed: .res 2
note:    .res 2
tone:    .res 1
mode:    .res 1             ; ready, recording, playing
cursor:  .res 2             ; absolute address in $0400..$05ff
finish:  .res 2
voice:   .res 2             ; tone * 8 + note
last:    .res 2
volume:  .res 2
bass:    .res 1
drum:    .res 1
marker:  .res 1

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
    jsr rewind
    bit $2002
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
    lda #1
    sta $4016
    lda #0
    sta $4016
    ldx #1
read_pad:
    lda pad,x
    sta held
    ldy #8
:
    lda $4016,x
    lsr
    ror pad,x
    dey
    bne :-
    lda held
    eor #$ff
    and pad,x
    sta pressed,x
    ; Prefer a new key. Return to the previous note while still held.
    and #$f3
    bne choose
    ldy note,x
    lda keys,y
    and pad,x
    bne next_pad
    lda pad,x
choose:
    sta held
    ldy #6
:
    lda held
    and keys,y
    bne store
    dey
    bne :-
store:
    sty note,x
next_pad:
    dex
    bpl read_pad
    lda pressed
    and #4
    beq :+
    inc tone
    lda tone
    and #3
    sta tone
:
    lda tone
    asl
    asl
    asl
    ora note
    sta voice
    jsr cv_tape
    ldx #0
    jsr pulse
    ldx #1
    jsr pulse
    jsr cv_rhythm
    jmp frame

nmi:
    inc tick
    rti

wait_frame:
    bit $2002
    bpl wait_frame
    rts

rewind:
    lda #0
    sta cursor
    lda #4
    sta cursor+1
    rts

tape:
    lda #0
    sta voice+1
    lda pressed
    and #8
    beq process
    inc mode
    lda mode
    cmp #2
    beq close_loop
    bcc start
    lda #0
    sta mode
start:
    jsr rewind
process:
    ldy #0
    lda mode
    beq done
    cmp #1
    bne playback
    lda voice
    sta (cursor),y
    jsr advance
    lda cursor+1
    cmp #6
    bne done
close_loop:
    lda cursor
    sta finish
    lda cursor+1
    sta finish+1
    lda #2
    sta mode
    jsr rewind
    ; At capacity the last recorded frame is still sounding.
    lda finish+1
    cmp #6
    beq done
playback:
    ldy #0
    lda (cursor),y
    sta voice+1
    jsr advance
    lda cursor
    cmp finish
    bne done
    lda cursor+1
    cmp finish+1
    beq rewind
done:
    rts
advance:
    inc cursor
    bne done
    inc cursor+1
    rts

; Avoid restarting a sustained pulse's phase every frame.
pulse:
    lda voice,x
    cmp last,x
    beq sustain
    sta last,x
    and #7
    tay
    beq mute
    lda levels,x
    sta volume,x
    lda low,y
    cpx #0
    bne second
    sta $4002
    lda high,y
    sta $4003
    jmp gain
second:
    sta $4006
    lda high,y
    sta $4007
    jmp gain
mute:
    sta volume,x
sustain:
    lda voice,x
    cmp #24
    bcc gain
    lda volume,x
    beq gain
    dec volume,x
gain:
    lda voice,x
    lsr
    lsr
    lsr
    tay
    lda duty,y
    ora volume,x
    cpx #0
    bne :+
    sta $4000
    rts
:
    sta $4004
    rts

rhythm:
    ldy note+1
    cpy bass
    beq kit
    sty bass
    cpy #0
    beq release
    ; Identical timer values put triangle one octave below pulse.
    lda #$ff
    sta $4008
    lda low,y
    sta $400a
    lda high,y
    sta $400b
    jmp kit
release:
    lda #$80
    sta $4008
kit:
    lda pressed+1
    and #12
    beq decay
    and #8
    beq hat
    lda #8
    ldy #15
    bne hit
hat:
    lda #2
    ldy #6
hit:
    sta $400e
    sty drum
    lda #0
    sta $400f
decay:
    lda drum
    ora #$30
    sta $400c
    lda drum
    beq :+
    dec drum
:
    rts

; All nametable edits take place at the beginning of vertical blank.
display:
    lda #$21
    sta $2006
    lda #$88
    sta $2006
    ldx tone
    ldy offset,x
    jsr word
    lda #$21
    sta $2006
    lda #$98
    sta $2006
    ldx mode
    ldy offset+4,x
    jsr word
    lda #$21
    sta $2006
    lda #$c8
    sta $2006
    lda cursor+1
    lsr
    lda cursor
    ror
    lsr
    lsr
    lsr
    lsr
    sta marker
    ldx #0
bar:
    ldy #0
    lda mode
    beq draw
    cpx marker
    beq current
    bcs draw
    iny
    bne draw
current:
    ldy #2
draw:
    lda lamps,y
    sta $2007
    inx
    cpx #16
    bne bar
    ldx #6
lights:
    lda #$22
    sta $2006
    lda positions,x
    sta $2006
    ldy #2
    cpx note
    beq light
    dey
    cpx bass
    beq light
    lda voice+1
    and #7
    sta marker
    cpx marker
    beq light
    dey
light:
    lda lamps,y
    sta $2007
    dex
    bne lights
    rts
word:
    ldx #6
:
    lda labels,y
    sta $2007
    iny
    dex
    bne :-
    rts

keys:      .byte 0,64,32,16,128,2,1
positions: .byte 0,$23,$28,$2d,$32,$37,$3c
levels:    .byte 12,9
duty:      .byte $b0,$70,$30,$70
offset:    .byte 0,6,12,18,24,30,36
palette:   .byte $0f,$12,$25,$38, $0f,$01,$2c,$30
           .byte $0f,$12,$28,$30, $0f,$12,$26,$2c
low:       .incbin "pitch"
high = low+7
labels:    .incbin "labels"
lamps = labels+42
screen:    .incbin "screen"
irq:
    rti
; Append the interface after the original code and tables so older snapshots
; retain their program counters, return addresses and tape format.
cv_note     = $60           ; lead and bass degrees, 0..5
cv_gate     = $62           ; lead and bass gates, refreshed by connected rows
cv_tone     = $64           ; 1..4, zero leaves Select in control
cv_loop     = $65
cv_hat      = $66
cv_snare    = $67
pitch_out   = $70           ; held MIDI notes, lead / loop / bass
gate_out    = $73
drum_out    = $76
loop_out    = $77

cv_tape:
    ldx #1
cv_key:
    ; Consume the gate so disconnecting a high cable releases the voice.
    lsr cv_gate,x
    bcc pad_key
    lda cv_note,x
    cmp #6
    bcs pad_key
    tay
    iny
    sty note,x
pad_key:
    dex
    bpl cv_key
    ldy cv_tone
    beq encode
    lda #0
    sta cv_tone
    dey
    cpy #4
    bcs encode
    sty tone
encode:
    lda tone
    asl
    asl
    asl
    ora note
    sta voice

    ; Merge latched triggers with the same button edges used by the pads.
    lsr cv_loop
    bcc :+
    lda pressed
    ora #8
    sta pressed
:
    lda #0
    sta loop_out
    lda pressed
    and #8
    beq continuing
    lda mode
    cmp #1
    beq first_sample       ; manual close plays frame zero immediately
    jmp tape
continuing:
    lda mode
    cmp #2
    bne run_tape
    lda cursor
    bne run_tape
    lda cursor+1
    cmp #4
    bne run_tape
first_sample:
    inc loop_out
run_tape:
    jmp tape

cv_rhythm:
    lda pressed+1
    lsr cv_hat
    bcc :+
    ora #4
:
    lsr cv_snare
    bcc :+
    ora #8
:
    sta pressed+1
    and #12
    beq :+
    lda #1
:
    sta drum_out
    jsr rhythm

    ; Publish pitch before gate. A decayed pluck closes its gate even when
    ; the button is still down. Rests retain the last sounding pitch.
    ldx #1
publish:
    lda volume,x
    beq silent
    lda voice,x
    and #7
    tay
    lda midi,y
    sta pitch_out,x
    lda #1
silent:
    sta gate_out,x
    dex
    bpl publish
    lda bass
    beq bass_off
    tay
    lda midi,y
    sec
    sbc #12
    sta pitch_out+2
    lda #1
bass_off:
    sta gate_out+2
    rts

midi: .byte 0,60,62,64,67,69,72

.segment "VECTORS"
.addr nmi,reset,irq
.segment "TILES"
.incbin "tiles"
