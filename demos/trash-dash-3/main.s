; Trash Dash 3. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,32,32,$41
.res 9,0
.segment "LEVELS"
.incbin "levels"
.segment "SAMPLE"
.incbin "kick"
.segment "TILES"
.incbin "tiles"
.segment "VECTORS"
.word latchFrame,reset,horizonIRQ

.segment "ZEROPAGE"
TD3 = 1
partner = $80
mode: .res 1
player: .res 1
duo: .res 1
stage: .res 2
lives: .res 2
gems: .res 2
checkpoint: .res 2
pad: .res 2
old: .res 2
press: .res 2
timer: .res 1
pulse: .res 1
beat: .res 1
tick: .res 1
fx: .res 1
songptr: .res 16
map: .res 2
attrs: .res 2
ptr: .res 2
source: .res 2
round:
px: .res 1
py: .res 1
vx: .res 1
vy: .res 1
fracx: .res 1
fracy: .res 1
ground: .res 1
facing: .res 1
cam: .res 1
fine: .res 1
shield: .res 1
immune: .res 1
jumpbuf: .res 1
anim: .res 1
steps: .res 1
dir: .res 1
probeX: .res 1
probeY: .res 1
world: .res 1
block: .res 1
input: .res 1
edge: .res 1
limit: .res 1
pending: .res 1
col: .res 1
nt: .res 1
offset: .res 1
attrlo: .res 1
oam: .res 1
sx: .res 1
sy: .res 1
ink: .res 1
pattern: .res 1
actor: .res 1
kind: .res 1
origin: .res 1
count: .res 1
temp: .res 1
shot: .res 1
shotX: .res 1
shotY: .res 1
seconds: .res 1
subsec: .res 1
eraseCount: .res 1
spring: .res 1
rush: .res 1
extraJump: .res 1
dashed: .res 1
dash: .res 1
dashDir: .res 1
burst: .res 1
burstX: .res 1
burstY: .res 1
bossX: .res 1
bossY: .res 1
bossHP: .res 1
bossTick: .res 1
bossSide: .res 1
bossHurt: .res 1
bossKind: .res 1
endround:
topOne: .res 1
topTwo: .res 1
topBass: .res 1
tempo: .res 1
muted: .res 1
startLives: .res 1
startCookies: .res 1
section: .res 1
course: .res 1
realm: .res 1
waiting: .res 1
roomChanged: .res 1
roomForms: .res 2
denCount: .res 1
savedProbe: .res 1
candidateX: .res 1
critterPose: .res 1
bossPhase: .res 1
hazardX: .res 1
hazardY: .res 1
hazardTile: .res 1
.assert * <= $80, lderror, "Player registers overlap shared memory"


; $200 OAM, $300 spent blocks, $380 collected objects, $400 column buffer
.segment "CODE"
; The active bubble and its partner are separated by the usual $80.
shotVY = $46c
demo = $482
jukebox = $48b
track = $48c
trackCount = 112
screen = $48d
launch = $48e
district = $48f
crew = $490
readyCrew = $492
menuSong = $494
unlocked = $495
paper = $496
floatTime = $497
swing = $499
baseTempo = $49a
mapBase = $49b
foeKey = $49c
foeClock = $49d
target = $49e
returnCrew = $49f
clears = $700
dens = $770
restored = $778
floats = $780
dock = $788
evBoard = $65c
evRescue = $65d
onBoard = $666
tipTime = $667
tipItem = $668
hudPage = $669

.macro set addr, value
    lda #value
    sta addr
.endmacro
.macro waitframe
.local loop
loop:
    bit $2002
    bpl loop
.endmacro
.macro point addr
    set $2006, >addr
    set $2006, <addr
.endmacro
reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $e000
    stx $a000
    stx $2000
    stx $2001
    stx $4010
    stx $4015
    set $4017,$40
    bit $2002
    waitframe
    lda #0
:
    sta 0,x
    sta $400,x
    sta $600,x
    sta $700,x
    inx
    bne :-
    waitframe
    set $4015,15
    set $4001,8
    set $4005,8
    set $4008,$ff
    set $400f,8
    set $4010,15
    set $4011,64
    set $4012,$c0
    set $4013,40
    jsr songSetup
    jsr titleScreen
    cli
main:
    jsr controls
    jsr cvRead
    jsr music
    set $8000,7
    set $8001,58
    jsr rescueBeat
    set eraseCount,0
    jsr cvTitle
    jsr draw
    jsr cvPublish
    ldx district
    lda dock,x
    sta $65e
    lda pending
    beq :+
    lda mode
    beq :+
    jsr prepare
:
    ; Polling PPUSTATUS on the vblank edge can suppress the event.
    ; Wait for a fresh edge even if a crowded update ran into vblank,
    ; so the next DMA and column always get a full blanking interval.
    lda frameEdge
:
    cmp frameEdge
    beq :-
    bit $2002
    set $2003,0
    set $4014,2
    lda mode
    bne :+
    jmp titleScroll
:
    lda pending
    beq :+
    jsr column
    set pending,0
:
    jsr flushErasures
    set $8000,4
    lda hudPage
    sta $8001
    ldx stage
    lda pulse
    lsr
    lsr
    and #4
    ora scenery,x
    ldx #0
    stx $8000
    sta $8001
    inx
    stx $8000
    ; Keep the pennants waving until the finish can scroll into view.
    ; The den exit already belongs to the crew. R0 keeps animating
    ; pickups and hazards regardless of which flag flies in R1.
    ldx section
    beq sceneReady
    cpx #7
    beq sceneReady
    and #$fb
    cpx #6
    beq pawFlag
    ldx mode
    cpx #4
    bne sceneReady
pawFlag:
    ora #4
sceneReady:
    ora #2
    sta $8001
    lda cam
    and #16
    lsr
    lsr
    lsr
    lsr
    ora #$88
    sta roadPage
    lda cam
    asl
    asl
    asl
    asl
    ora fine
    sta roadScroll
    ; The first four metatile rows repeat every screen. Their low byte
    ; advances one pixel per four pixels on the foreground road.
    set $e000,0
    set $c000,59
    sta $c001
    sta $e001
    set $2000,$88
    lda cam
    asl
    asl
    sta skyScroll
    lda fine
    lsr
    lsr
    ora skyScroll
    jmp scroll
titleScroll:
    jsr flipArt
    set $e000,0
    set $2000,$88
    lda #0
scroll:
    sta $2005
    set $2005,0
    set $2001,$1e
    inc pulse
    jmp main

frameEdge = $4be
latchFrame:
    inc frameEdge
    rti

; A12 clocks once per scanline with BG low and sprites high. The seam
; is in the empty band below the moon. Never change banks in the IRQ.
roadPage = $4b0
roadScroll = $4b1
skyScroll = $4b2
horizonIRQ:
    pha
    sta $e000
    lda roadPage
    sta $2000
    lda roadScroll
    sta $2005
    lda #0
    sta $2005
    pla
    rti

; With sampled drums, NTSC DMC DMA can clock an extra bit out of
; either pad. Keep adjacent polls shorter than a sample-byte interval
; and accept only a matching pair. See NESdev "Controller reading code".
pollPads:
    set $4016,1
    set $4016,0
    .repeat 8
    lda $4016
    lsr
    ror pad
    lda $4017
    lsr
    ror pad+1
    .endrepeat
    rts

controls:
    jsr pollPads
    ldy #3
verifyPads:
    lda pad
    sta sx
    lda pad+1
    sta sy
    jsr pollPads
    lda pad
    cmp sx
    bne retryPads
    lda pad+1
    cmp sy
    beq padsReady
retryPads:
    dey
    bne verifyPads
    ; Bound the cost even if the controller never settles.
    lda old
    sta pad
    lda old+1
    sta pad+1
padsReady:
    ldx #1
:
    lda old,x
    eor #255
    and pad,x
    sta press,x
    lda pad,x
    sta old,x
    dex
    bpl :-
    ldx player
    lda pad,x
    sta input
    lda press,x
    sta edge
    rts

state:
    lda mode
    bne inGame
    jsr menuInput
    lda launch
    bne enterStreet
    rts
enterStreet:
    jsr resetClock
    set launch,0
    set checkpoint,0
    set paper,0
    ldx district
    lda dens,x
    sta paper
    ldx stage
    lda goals,x
    cmp #1
    bne :+
    inc evBoard
:
    set mode,4
    jmp start
inGame:
    cmp #3
    bcs transition
    lda duo
    beq :+
    lda press+1
:
    ora press
    and #8
    beq :+
    lda mode
    eor #3
    sta mode
    rts
:
    lda mode
    cmp #2
    beq paused
    ; Age the lesson even when Select or the den prompt hides the HUD.
    lda tipTime
    beq :+
    dec tipTime
:
    set onBoard,0
    jmp teamStep
skipObjects:
    rts
paused:
    lda edge
    and #2
    beq :+
    lda muted
    eor #1
    sta muted
:
    lda duo
    bne noRetry
    lda edge
    and #1
    beq noRetry
    lda startLives
    sta lives
    lda startCookies
    sta gems
    jmp start
noRetry:
    lda press
    and #4
    beq skipObjects
    lda input
    and #32
    bne quitGame
    jmp city
quitGame:
    jmp titleScreen
transition:
    cmp #5
    bcc timed
    lda press
    and #8
    beq skipObjects
    set lives,5
    set shield,0
    set shield+partner,0
    set gems,0
    jmp city
timed:
    cmp #4
    bne deathWait
    jsr clearWait
    lda timer
    beq advance
    rts
deathWait:
    dec timer
    bne skipObjects
    inc evLife
    dec lives
    bne start
    inc evOver
    set mode,5
    rts
advance:
    jsr menuBank
    jmp markClear
start:
    lda checkpoint
    sta section
loadRoom:
    set onBoard,0
    set tipTime,0
    set roomChanged,1
    jsr rememberForms
    nop
    set waiting,0
    set waiting+partner,0
    waitframe
    set $2001,0
    lda #0
    ldx #0
:
    sta $300,x
    sta $500,x
    inx
    bne :-
    ldx #127
:
    sta $680,x
    dex
    bpl :-
    ldx #(endround-round-1)
:
    sta round,x
    sta round+partner,x
    dex
    bpl :-
    lda lives
    sta startLives
    lda gems
    sta startCookies
    jsr banks
    jsr mapWindow
    jsr bossInit
    jsr songSetup
    set px,40
    set py,192
    set ground,4
    set px+partner,16
    set py+partner,192
    set ground+partner,4
    jsr restoreForms
    nop
    set mode,1
    set immune,60
    set immune+partner,60
    lda rescueMode
    beq :+
    jsr grantShields
:
    ldx stage
    lda goals,x
    cmp #1
    bne :+
    lda section
    bne :+
    ldx realm
    lda dock,x
    cmp #1
    bne :+
    set py,80
    set py+partner,80
:
    lda cam
    sta col
    set count,32
:
    jsr prepare
    jsr column
    inc col
    dec count
    bne :-
    ldy stage
    ldx tints,y
    jmp palette

menuBank:
    set $8000,6
    set $8001,54
    rts
titleScreen:
    jsr menuBank
    jmp intro
city:
    jsr menuBank
    jmp openMap

palette:
    set $2000,0
    point $3f00
    jsr readColor
    sta temp
    ldy #16
:
    jsr readColor
    sta $2007
    inx
    dey
    bne :-
    lda temp
    sta $2007
    ldx #1
:
    lda spriteColors,x
    sta $2007
    inx
    cpx #16
    bne :-
    bit $2002
    set $2000,$88
    rts

readColor:
    lda mode
    bne levelColor
    lda atlasColors,x
    rts
levelColor:
    lda colorTable,x
    rts

; One pointer per 16-pixel column, including the object byte.
address:
    sta ptr
    lsr
    lsr
    lsr
    lsr
    clc
    adc map+1
    sta ptr+1
    lda ptr
    asl
    asl
    asl
    asl
    sta ptr
    rts

prepare:
    lda col
    jsr address
    ldy #0
    ldx #0
nextTile:
    lda (ptr),y
    cmp #7
    bne :+
    stx temp
    ldx col
    lda $380,x
    ora $500,x
    ldx temp
    cmp #0
    beq cookieTile
    lda #0
    beq tileReady
cookieTile:
    lda #7
:
    cmp #5
    bne :+
    cpy #9
    bne :+
    stx temp
    ldx col
    lda $300,x
    ldx temp
    cmp #2
    bne intact
    lda #0
    beq tileReady
intact:
    ; Row nine uses the cracked face of the otherwise solid ledge.
    lda #4
:
    cmp #3
    bne :+
    stx temp
    ldx col
    lda $300,x
    clc
    adc #3
    ldx temp
:
tileReady:
    asl
    asl
    sta $400,x
    clc
    adc #1
    sta $420,x
    adc #1
    sta $401,x
    adc #1
    sta $421,x
    inx
    inx
    iny
    cpy #15
    bne nextTile
    lda col
    and #16
    lsr
    lsr
    ora #$20
    sta nt
    lda col
    and #15
    asl
    sta offset
    lsr
    lsr
    ora #$c0
    sta attrlo
    lda col
    and #$7e
    asl
    asl
    sta source
    lda attrs+1
    adc #0
    sta source+1
    ldy #7
:
    lda (source),y
    sta $440,y
    dey
    bpl :-
    rts

column:
    set $2000,4
.repeat 2,j
    lda nt
    sta $2006
    lda offset
    ora #j
    sta $2006
.repeat 30,i
    lda $400+32*j+i
    sta $2007
.endrepeat
.endrepeat
.repeat 8,i
    lda nt
    ora #3
    sta $2006
    lda attrlo
    ora #(8*i)
    sta $2006
    lda $440+i
    sta $2007
.endrepeat
    rts

.include "../trash-dash/coop.s"
.include "world.s"
.include "boss.s"
.include "physics.s"
.include "../trash-dash/erasures.s"
.include "actors.s"
.include "../trash-dash/critters.s"
.include "hud.s"
.include "../trash-dash/race.s"
.segment "AI"
.include "../trash-dash/powers.s"
.segment "CODE"
.include "music.s"
scenery: .incbin "scenery"
tints: .incbin "tints"
spriteColors:
.byte 15,$0f,$10,$30, 15,$0f,$16,$30, 15,$0f,$24,$30, 15,$0f,$27,$30
colorTable: .incbin "colors"
.include "../trash-dash/mushroom.s"
.include "assist.s"
.include "encore.s"
.include "../trash-dash/genie.s"
.include "menu.s"
.include "motion.s"
.segment "TABLES"
.incbin "screens"
.segment "CODE"
prefixes: .incbin "prefixes"

; Banks 34..39 use the same three-room layout as the streets.
; Reuse their first sixteen table entries for the two docks per district.
selectDen:
    lda realm
    asl
    clc
    adc docks,y
    tax
    lda levelBanks-1,x
    adc #34
    sta $8001
    lda offsets-1,x
    jmp storeBase
.segment "EXTRA"
.incbin "hints"
.res 8192-99*80,0
.incbin "pictures"
