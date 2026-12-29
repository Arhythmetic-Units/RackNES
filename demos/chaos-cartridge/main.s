; Chaos Cartridge, NTSC NROM-256. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,2,1
.res 10,0
.segment "ZEROPAGE"
tick: .res 1
pad: .res 2
edge: .res 2
cursor: .res 1
editing: .res 1
phase: .res 1
active: .res 1
oldSeed: .res 1
changed: .res 1
ptr: .res 2
temp: .res 8
old: .res 4
rng: .res 2
lhs: .res 2
rhs: .res 2
product: .res 4
sign: .res 1
index: .res 1
row: .res 1
tail: .res 1
count: .res 1
voice: .res 1
level: .res 1
dirty: .res 1
editPending: .res 1
repeatDelay: .res 1
divider: .res 1
; Per-system workspace, cleared on restart.
state: .res 32
.assert * - tick <= $60, error, "Genie overlap"

engine=$60
rate=$61
chaos=$62
shape=$63
coupling=$64
bias=$65
clockIn=$66
restart=$67
seed=$68
freeze=$69
reseed=$6a
single=$6b
scale=$6c
root=$6d
audio=$6e
impulse=$6f
vx=$90
vy=$91
vz=$92
vw=$93
energy=$94
pitch=$95
eventA=$96
eventB=$97
heads=$98
events=$a0
steps=$a2
; Latch the parameters for a whole iteration, including lookup table indices.
amount=$83
form=$84
link=$85
offset=$86
mode=$87
tonic=$88
key=$89
oam=$200
cells=$300
future=$320
px=$340
py=$350
dx=$360
dy=$370
hud=$380
trailX=$400
trailY=$500
phosphor=$600
.segment "CODE"
reset:
    sei
    cld
    ldx #255
    txs
    inx
    stx $2000
    stx $2001
    stx $4015
    lda #$40
    sta $4017
    bit $2002
    jsr waitFrame
    lda #0
:
    sta 0,x
    sta $300,x
    inx
    bne :-
    jsr waitFrame
    lda #$3f
    sta $2006
    stx $2006
:
    lda palette,x
    sta $2007
    inx
    cpx #32
    bne :-
    lda #$20
    sta $2006
    lda #0
    sta $2006
    tax
    .repeat 4,i
:
    lda screen+256*i,x
    sta $2007
    inx
    bne :-
    .endrepeat
    lda #8
    sta $4001
    sta $4005
    lda #$40
    sta $4011
    lda #$0f
    sta $4015
    lda #$30
    sta $4000
    sta $4004
    sta $400c
    lda #255
    sta active
    lda #192
    sta rate
    lda #176
    sta chaos
    lda #128
    sta bias
    sta shape
    lda #80
    sta coupling
    lda #7
    sta seed
    lda #4
    sta scale
    lda #128
    sta $2000
loop:
    jsr controls
    jsr simulate
    ; Publish only finished values. Avoid spurious byte-change triggers
    ; while building an automaton byte or summing a swarm centroid.
    ldx #18
:
    lda vx,x
    sta $70,x
    dex
    bpl :-
    jsr sound
    jsr prepare
    lda tick
:
    cmp tick
    beq :-
    jsr display
    jmp loop

waitFrame:
    bit $2002
    bpl waitFrame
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
    ldx #1
:
    lda pad,x
    eor #255
    sta edge,x
    ldy #8
read:
    lda $4016,x
    lsr
    ror pad,x
    dey
    bne read
    lda edge,x
    and pad,x
    sta edge,x
    dex
    bpl :-
    lda edge+1
    beq primary
    and #1
    ora impulse
    sta impulse
    lda edge+1
    and #2
    ora single
    sta single
    lda edge+1
    and #4
    ora restart
    sta restart
    lda edge+1
    and #8
    ora reseed
    sta reseed
primary:
    ; Commit Start on release so Start+A can step without entering edit.
    lda edge
    and #8
    beq :+
    sta editPending
:
    lda pad
    and #8
    bne :+
    lda editPending
    beq :+
    lda #0
    sta editPending
    lda editing
    eor #1
    sta editing
:
    lda pad
    and #3
    cmp #3
    bne normal
    lda edge
    and #3
    ora restart
    sta restart
    jmp buttons
normal:
    lda edge
    and #1
    beq :+
    lda pad
    and #8
    beq toggle
    inc single
    lda #0
    sta editPending
    jmp :+
toggle:
    lda freeze
    eor #1
    sta freeze
:
    lda edge
    and #2
    beq buttons
    sta reseed
buttons:
    lda edge
    and #4
    beq :+
    inc audio
    lda audio
    cmp #3
    bcc :+
    lda #0
    sta audio
:
    lda edge
    and #$30
    beq horizontal
    cmp #$20
    lda cursor
    bcs next
    sec
    sbc #2
next:
    clc
    adc #1
    and #7
    cmp #3
    bne :+
    ldx active
    cpx #1
    bne :+
    lda edge
    and #$20
    beq previousField
    lda #4
    bne :+
previousField:
    lda #2
:
    sta cursor
horizontal:
    lda edge
    and #$c0
    beq held
    ldx editing
    beq system
    ldx #20
    stx repeatDelay
    bne adjust
held:
    lda editing
    beq done
    lda pad
    and #$c0
    beq done
    dec repeatDelay
    bne done
    ldx #4
    stx repeatDelay
adjust:
    sta temp
    ldy cursor
    ldx fields,y
    lda increments,y
    ldy active
    cpy #1
    bne :+
    cpx #3
    bne growth
    lda #32
    bne :+
growth:
    cpx #2
    bne :+
    lda #1
:
    sta temp+1
    ldy cursor
    lda engine,x
    bit temp
    bmi increase
    sec
    sbc temp+1
    bcs save
    lda #0
    beq save
increase:
    clc
    adc temp+1
    bcs maximum
    cmp limits,y
    bcc save
maximum:
    lda limits,y
save:
    sta engine,x
done:
    rts
system:
    cmp #128
    bcs :+
    dec engine
    dec engine
:
    inc engine
    lda engine
    and #7
    sta engine
    rts
divisions: .byte 24,16,12,8,6,4,2,1
fields: .byte 1,2,3,4,5,8,12,13
increments: .byte 8,8,8,8,8,1,1,1
limits: .byte 255,255,255,255,255,255,7,11

simulate:
    lda #0
    sta changed
    sta eventA
    sta eventB
    lda chaos
    sta amount
    lda shape
    sta form
    lda coupling
    sta link
    lda bias
    sta offset
    lda audio
    sta mode
    lda scale
    and #7
    sta key
    lda root
    and #15
    sta tonic
    lda reseed
    beq :+
    lda #0
    sta reseed
    inc seed
:
    lda engine
    and #7
    cmp active
    bne init
    lda seed
    cmp oldSeed
    bne init
    lda restart
    beq timing
init:
    jsr initialize
    jmp advance
timing:
    lda single
    bne advance
    lda freeze
    beq :+
    lda #0
    sta clockIn
    jmp idle
:
    lda clockIn
    bne advance
    lda rate
    cmp #255
    beq internal
    clc
    adc phase
    sta phase
    bcc idle
internal:
    lda active
    cmp #1
    bne advance
    ; Slow the map's internal clock only. External triggers remain 1:1.
    lda form
    lsr
    lsr
    lsr
    lsr
    lsr
    tax
    inc divider
    lda divider
    cmp divisions,x
    bcs advance
idle:
    jmp quantize
advance:
    lda #0
    sta divider
    sta single
    sta clockIn
    inc changed
    ldx #3
:
    lda vx,x
    sta old,x
    dex
    bpl :-
    lda impulse
    beq :+
    lda #0
    sta impulse
    lda vx
    eor #64
    sta vx
    lda #24
    sta dx
    sta state+4
    lda cells+12
    eor #1
    sta cells+12
:
    lda active
    asl
    tax
    lda engines,x
    sta ptr
    lda engines+1,x
    sta ptr+1
    jsr dispatch
    inc steps
    lda #0
    sta energy
    ldx #3
motion:
    lda vx,x
    sec
    sbc old,x
    bcs :+
    jsr negate
:
    clc
    adc energy
    bcc :+
    lda #255
:
    sta energy
    dex
    bpl motion
    ldx #1
:
    lda eventA,x
    beq skip
    inc events,x
skip:
    dex
    bpl :-
quantize:
    lda vx
    jsr note
    sta pitch
    rts
dispatch:
    jmp (ptr)
engines: .word lorenz,logistic,automata,particles,walk,register,pendulum,swarm

initialize:
    lda engine
    and #7
    cmp active
    beq :+
    inc dirty
:
    sta active
    bne :+
    inc dirty
:
    cmp #1
    bne :+
    lda cursor
    cmp #3
    bne :+
    dec cursor
:
    lda seed
    sta oldSeed
    sta rng
    lda #$b7
    sta rng+1
    lda #0
    sta events
    sta events+1
    sta restart
    sta phase
    sta steps
    sta row
    sta tail
    sta count
    sta level
    ldx #31
:
    sta state,x
    sta cells,x
    dex
    bpl :-
    ldx #7
:
    sta heads,x
    dex
    bpl :-
    lda active
    cmp #2
    bne :+
    jsr random
    and #15
    tax
    inc cells+4,x
:
    ldx #11
:
    jsr random
    sta px,x
    jsr random
    sta py,x
    jsr random
    and #7
    sec
    sbc #3
    sta dx,x
    jsr random
    and #7
    sec
    sbc #3
    sta dy,x
    dex
    bpl :-
    ldx #3
:
    lda px,x
    sta vx,x
    dex
    bpl :-
    lda #0
    tax
:
    sta trailX,x
    sta trailY,x
    sta phosphor,x
    sta phosphor+256,x
    inx
    bne :-
    lda active
    bne :+
    lda vx
    and #31
    ora #128
    sta vx
    lda #144
    sta vy
    lda #92
    sta vz
:
    rts

random:
    lsr rng+1
    ror rng
    bcc :+
    lda rng+1
    eor #$b4
    sta rng+1
:
    lda rng
    eor rng+1
    rts
negate:
    eor #255
    clc
    adc #1
    rts
.include "engines.s"
.include "sound.s"
.include "display.s"
.segment "SAMPLE"
.incbin "kick"
.segment "VECTORS"
.word nmi,reset,irq
.segment "TILES"
.incbin "tiles"
