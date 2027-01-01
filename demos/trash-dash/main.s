; Trash Dash. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "HEADER"
.byte "NES",$1a,16,8,$41
.res 9,0
.segment "LEVELS"
.incbin "levels"
.segment "SAMPLE"
.incbin "kick"
.segment "TILES"
.incbin "tiles"
.segment "VECTORS"
.word latchFrame,reset,reset

.segment "ZEROPAGE"
partner = $80
shotVY = $45a   ; outside the column buffer, partner at $4da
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


onBoard = $666
tipTime = $667
tipItem = $668
hudPage = $669

; $200 OAM, $300 spent blocks, $380 collected objects, $400 column buffer
.segment "CODE"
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
    sta $400,x  ; Start with a closed jukebox even on a warm reset.
    sta $600,x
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
    set $4012,$e0
    set $4013,40
    jsr songSetup
    jsr titleScreen
main:
    jsr controls
    jsr cvRead
    jsr music
    set eraseCount,0
    jsr cvTitle
    jsr draw
    jsr cvPublish
    lda pending
    beq :+
    lda mode
    beq :+
    jsr prepare
:
    ; Polling PPUSTATUS on the vblank edge can lose a whole update.
    ; Wait on the NMI counter, then reset the PPU address latch once.
    lda frameEdge
:
    cmp frameEdge
    beq :-
    bit $2002
    set $2003,0
    set $4014,2
    lda mode
    beq titleScroll
    lda pending
    beq :+
    jsr column
    set pending,0
:
    jsr flushErasures
    set $8000,4
    lda hudPage
    sta $8001
    lda cam
    and #16
    lsr
    lsr
    lsr
    lsr
    ora #$88
    sta $2000
    lda cam
    asl
    asl
    asl
    asl
    ora fine
    jmp scroll
titleScroll:
    ; Switch the top sprite bank alongside OAM during vertical blank.
    set $8000,2
    jsr snackFrame
    lda poses,x
    sta $8001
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

; DMC sample fetches can steal a controller bit. As in Trash Dash 3,
; accept a matching pair of reads, with a bounded retry count.
pollPads:
    set $4016,1
    set $4016,0
    ldx #8
:
    lda $4016
    lsr
    ror pad
    lda $4017
    lsr
    ror pad+1
    dex
    bne :-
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
    lda demo
    beq :+
    jmp playDemo
:
    lda mode
    bne inGame
    jmp titleInput
newGame:
    jsr resetClock
    lda #0
    sta player
    ldx #7
:
    sta stage,x
    dex
    bpl :-
    lda demo
    bne :+
    lda cvCourse
    beq :+
    cmp #10
    bcs :+
    sec
    sbc #1
    sta stage
:
    jsr beginRun
    nop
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
    jmp titleScreen
transition:
    cmp #5
    bcc timed
    lda press
    and #8
    beq skipObjects
    jmp titleScreen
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
    lda lives
    bne start
    inc evOver
    set mode,5
    rts
advance:
    inc stage
    lda #0
    sta checkpoint
    lda stage
    cmp #9
    bcs :+
    jsr resetClock
    jmp start
:
    dec stage
    inc evWin
    set mode,6
    rts
start:
    lda checkpoint
    sta section
loadRoom:
    set onBoard,0
    set tipTime,0
    set roomChanged,1
    jsr rememberForms
    nop  ; Keep subsequent instructions at their saved addresses.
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
    lda cam
    sta col
    set count,18
:
    jsr prepare
    jsr column
    inc col
    dec count
    bne :-
    ldy stage
    ldx tints,y
    jmp palette

titleScreen:
    jsr resetTitle
    waitframe
    set $2001,0
    set mode,0
    set player,0
    set stage,0
    set section,0
    jsr banks
    set $8000,0
    set $8001,36
    set $8000,1
    set $8001,38
    set $8000,2
    set $8001,44
    jsr songSetup
    set pending,0
    set $2000,0
    point $2000
    ldx #0
.repeat 4,n
:
    lda title+256*n,x
    sta $2007
    inx
    bne :-
.endrepeat
    ldx #96
palette:
    set $2000,0
    point $3f00
    lda colors,x
    sta temp
    ldy #16
:
    lda colors,x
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
    set $2000,$88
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
    lda #4  ; cracked face on breakable timber only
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

.include "erasures.s"
.include "coop.s"
.include "world.s"
.include "boss.s"
.include "physics.s"
.include "actors.s"
.include "critters.s"
.include "hud.s"
promptPage = 7
.include "tips.s"
.include "race.s"
.include "powers.s"
.include "music.s"
scenery: .incbin "scenery"
tints: .byte 0,112,128,32,144,160,48,176,192
spriteColors:
.byte 15,$0f,$10,$30, 15,$0f,$16,$30, 15,$0f,$2a,$30, 15,$0f,$27,$30
colors:
.byte $21,$25,$37,$30, $21,$0b,$1a,$39, $21,$07,$19,$39, $21,$06,$27,$38
.byte $31,$25,$38,$30, $31,$06,$16,$37, $31,$07,$17,$28, $31,$06,$27,$38
.byte $01,$11,$31,$30, $01,$0c,$1c,$30, $01,$02,$11,$31, $01,$06,$27,$38
.byte $22,$25,$37,$30, $22,$04,$25,$34, $22,$03,$14,$34, $22,$06,$27,$38
.byte $13,$03,$25,$36, $13,$02,$12,$32, $13,$02,$11,$31, $13,$06,$27,$38
.byte $0f,$14,$24,$34, $0f,$04,$15,$35, $0f,$06,$16,$36, $0f,$06,$27,$38
.byte $03,$0f,$10,$30, $03,$0f,$27,$38, $03,$12,$2c,$39, $03,$0f,$15,$36
; Quartz, honeycomb, lagoon, frost, magma and the final keep.
.byte $0f,$02,$12,$32, $0f,$03,$23,$34, $0f,$02,$12,$31, $0f,$06,$27,$38
.byte $07,$06,$17,$38, $07,$06,$17,$28, $07,$0f,$17,$38, $07,$06,$27,$38
.byte $01,$11,$21,$31, $01,$0c,$1a,$2a, $01,$02,$1c,$38, $01,$06,$27,$38
.byte $02,$01,$12,$31, $02,$01,$11,$31, $02,$0f,$11,$30, $02,$06,$27,$38
.byte $0f,$06,$16,$28, $0f,$05,$15,$26, $0f,$04,$14,$35, $0f,$06,$27,$38
.byte $0f,$06,$16,$28, $0f,$04,$14,$26, $0f,$01,$12,$31, $0f,$06,$27,$38
title: .incbin "title"

; Keep existing code and data addresses stable for saved co-op games.
.include "mushroom.s"
.include "assist.s"

.include "title.s"
.include "jukebox.s"
.include "genie.s"
