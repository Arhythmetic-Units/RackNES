; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; The guardian crosses the arena, then recovers on the opposite ledge.
; Latch the attack at each turn so a stomp cannot change a jump in flight.
; A second checkpoint in Ember Keep survives a lost life or solo retry.
; newGame clears both checkpoint bytes. A world retry enters a street.
throne = checkpoint+1
bossInit:
    lda section
    cmp #7
    beq :+
    set throne,0
    rts
:
    inc evBoss
    set shield,1
    set bossX,192
    set bossY,176
    ldx realm
    lda throne
    beq :+
    ; banks loaded the boar. Switch R5 while rendering is still off.
    ldx #1
    set $8000,5
    lda guardianArt,x
    sta $8001
    lda #4
    bne setHealth
:
    lda health,x
setHealth:
    stx bossKind
    sta bossHP
    sta bossPhase
    set hazardTile,0
noBoss:
    rts
.segment "SAMPLE"
; Beetle, owl, frog, crab, bat, dragon, porcupine, boar.
health:    .byte 3,3,3,3,3,4,4,4
speeds:    .byte 2,3,2,2,4,4,4,4
durations: .byte 80,54,80,80,40,40,40,40
paints:    .byte 1,3,2,1,0,3,0,1
.segment "CODE"

bossStep:
    lda mode
    cmp #1
    bne noBoss
    lda bossHurt
    beq :+
    dec bossHurt
:
    set hazardTile,0
    inc bossTick
    ldx bossKind
    lda bossTick
    cmp #34
    bne :+
    inc evAttack
    set fx,217
:
    lda bossTick
    cmp #60
    bcc height
    sec
    sbc #60
    cmp durations,x
    bcs recovery
    ; Last beetle charge brakes in the middle for a second wind-up.
    ldy speeds,x
    cpx #0
    bne advanceBoss
    ldy bossPhase
    cpy #1
    bne normalCharge
    ldy #4
    cmp #20
    bcc advanceBoss
    cmp #60
    bcc height
    bcs advanceBoss
normalCharge:
    ldy #2
advanceBoss:
    sty temp
    lda bossSide
    bne goRight
    lda bossX
    sec
    sbc temp
    sta bossX
    jmp height
goRight:
    lda bossX
    clc
    adc temp
    sta bossX
    jmp height
recovery:
    sec
    sbc durations,x
    cmp #54
    bcc height
    set bossTick,0
    lda bossHP
    sta bossPhase
    lda bossSide
    eor #1
    sta bossSide
height:
    set bossY,176
    cpx #0
    bne airborne
    lda bossPhase
    cmp #2
    bne checkBeetle
    lda bossTick
    sec
    sbc #80
    cmp #40
    bcc shortHop
checkBeetle:
    jmp contact
airborne:
    cpx #7
    beq jumpArc
    cpx #1
    beq :+
    jmp middleWorlds
:
    jsr owlAttack
    ; The owl climbs in place, then swoops to the floor.
    lda bossTick
    cmp #24
    bcs :+
    asl
    asl
    sta temp
    lda #176
    sec
    sbc temp
    sta bossY
    jmp contact
:
    cmp #60
    bcs dive
hover:
    set bossY,80
    jmp contact
dive:
    cmp #92
    bcs contact
    sec
    sbc #60
    ldx bossPhase
    cpx #3
    bcs glide
    cmp #16
    bcc hover
    sbc #16
    asl
glide:
    sta temp
    asl
    adc temp
    adc #80
    sta bossY
    jmp contact
jumpArc:
    jsr quake
    lda bossTick
    sec
    sbc #60
    cmp #40
    bcs contact
    ldx bossPhase
    cpx #3
    bcs singleHop
    asl
    cmp #40
    bcc shortHop
    sbc #40
shortHop:
    tay
    lda arc,y
    lsr
    clc
    adc #88
    sta bossY
    jmp contact
singleHop:
    tay
    lda arc,y
    sta bossY
contact:
    lda waiting
    ora immune
    beq :+
    rts
:
    jsr hazardContact
    bcs wound
    lda bossHurt
    bne safe
    lda px
    sec
    sbc bossX
    clc
    adc #12
    cmp #40
    bcs safe
    lda py
    sec
    sbc bossY
    clc
    adc #14
    cmp #42
    bcs safe
    lda bossKind
    cmp #6
    bcc open
    lda bossTick
    cmp #34
    bcc open
    cmp #100
    bcc wound
open:
    lda vy
    bmi wound
    lda py
    clc
    adc #6
    cmp bossY
    bcs wound
    set vy,$b8
    set ground,0
    set bossHurt,76
    set fx,49
    inc evStrike
    dec bossHP
    bne safe
    lda bossKind
    cmp #7
    bne :+
    ; The boar guarded the throne. Only defeating Hoot clears 8-4.
    inc throne
    jmp start
:
    jmp clear
wound:
    lda shield
    beq fatal
    ldx player
    inc evHit,x
    jsr loseForm
    set immune,96
    set fx,97
safe:
    rts
fatal:
    jmp die
arc:
.byte 176,167,158,150,142,135,128,122,116,111
.byte 106,102,98,95,92,90,88,86,85,84
.byte 84,85,86,88,90,92,95,98,102,106
.byte 111,116,122,128,135,142,150,158,167,176

; One shared projectile. Both players see and test the same coordinates.
owlAttack:
    lda throne
    beq feather
    ; Mark a lane on every dive. On the last two passes the quill
    ; gives way to a returning wave as Hoot skids along the ground.
    lda bossTick
    cmp #100
    bcc markLane
    lda bossPhase
    cmp #3
    bcs noHazard
    jmp quake
feather:
    lda bossPhase
    cmp #3
    bcs noHazard
markLane:
    ; Mark one raccoon's lane, then commit to it. Keep moving to bait it.
    lda bossTick
    cmp #30
    bcc noHazard
    bne marked
    lda px
    ldx waiting
    beq :+
    lda px+partner
:
    clc
    adc #4
    sta hazardX
marked:
    lda bossTick
    cmp #56
    bcs quillDrop
    set hazardY,46
    set hazardTile,30
    rts
quillDrop:
    sbc #56
    cmp #40
    bcs noHazard
    asl
    asl
    adc #46
    sta hazardY
    set hazardTile,25
noHazard:
    rts

; A ground wave runs back across the arena from each hard landing.
quake:
    lda bossPhase
    cmp #4
    bcs noHazard
    lda bossTick
    cmp #100
    bcs impact
    ldx bossPhase
    cpx #1
    bne noHazard
    cmp #80
    bcc noHazard
    sbc #80
    asl
    asl
    adc #124
    jmp wave
impact:
    sbc #100
    cmp #45
    bcs noHazard
    asl
    asl
    adc #56
wave:
    ldx bossSide
    beq :+
    sta temp
    lda #248
    sec
    sbc temp
:
    sta hazardX
    set hazardY,197
    set hazardTile,26
    rts

hazardContact:
    lda hazardTile
    beq missHazard
    cmp #30
    beq missHazard
    lda dash
    bne missHazard
    lda hazardX
    sec
    sbc px
    clc
    adc #5
    cmp #18
    bcs missHazard
    lda hazardY
    sec
    sbc py
    clc
    adc #6
    cmp #20
    bcs missHazard
    sec
    rts
missHazard:
    clc
    rts

bossDraw:
    lda hazardTile
    beq drawGuardian
    set ink,3
    lda hazardX
    sta sx
    lda hazardY
    sta sy
    lda hazardTile
    cmp #30
    bne :+
    jsr tall
    jmp drawGuardian
:
    jsr sprite
    ; Leave a broken trail behind the solid, damaging tip.
    lda hazardTile
    cmp #25
    bne dust
    lda sy
    sec
    sbc #8
    sta sy
    lda #27
    jsr sprite
    jmp drawGuardian
dust:
    ldx bossSide
    lda sx
    clc
    adc dustOffset,x
    sta sx
    lda #28
    jsr sprite
drawGuardian:
    lda bossHurt
    and #4
    beq :+
    rts
:
    set pattern,224
    lda bossTick
    cmp #34
    bcc bodyColor
    ldx bossKind
    sec
    sbc #60
    bcc windUp
    cmp durations,x
    bcs bodyColor
    cpx #0
    bne moving
    ldy bossPhase
    cpy #1
    bne moving
    cmp #20
    bcc moving
    cmp #60
    bcc windUp
moving:
    set pattern,240
    jmp bodyColor
windUp:
    set pattern,240
    lda bossX
    clc
    adc #12
    sta sx
    lda bossY
    sec
    sbc #20
    sta sy
    set ink,3
    lda #30
    jsr tall
    set pattern,240
bodyColor:
    ldx bossKind
    lda paints,x
    sta ink
    lda bossSide
    beq :+
    lda ink
    ora #64
    sta ink
:
    lda bossY
    sec
    sbc #1
    sta sy
    ldx #4
bossRow:
    lda bossX
    sta sx
    ldy #0
    sty temp
bossCell:
    lda bossSide
    beq :+
    lda temp
    eor #3
    jmp cell
:
    lda temp
cell:
    clc
    adc pattern
    jsr sprite
    lda sx
    clc
    adc #8
    sta sx
    inc temp
    lda temp
    cmp #4
    bne bossCell
    lda pattern
    clc
    adc #4
    sta pattern
    lda sy
    clc
    adc #8
    sta sy
    dex
    bne bossRow
    rts
dustOffset: .byte 248,8

; The fixed bank has room after the drum sample.
.segment "SAMPLE"
middleWorlds:
    cpx #3
    beq pearlCrab
    cpx #4
    beq moonBat
    cpx #5
    bne :+
    jmp brassDragon
:
    cpx #6
    bne honeyFrog
    ; The porcupine rolls under a rain of quills. On its last roll
    ; it also hops over the middle of the arena.
    jsr feather
    lda bossPhase
    cmp #1
    bne checkHit
    jmp jumpArcNoWave

; A low skip followed by a long leap. Reverse them after one hit,
; then step up the tempo to four skips on the final crossing.
honeyFrog:
    lda bossTick
    sec
    sbc #60
    cmp #80
    bcs checkHit
    ldx bossPhase
    cpx #1
    bne :+
    asl
:
    cmp #40
    bcc firstLeap
    sbc #40
    cmp #40
    bcs :-
    cpx #3
    beq highLeap
    jmp shortHop
firstLeap:
    cpx #2
    beq highLeap
    jmp shortHop
highLeap:
    jmp singleHop
checkHit:
    jmp contact

; The pearl outruns the crab. Change its arc on each crossing.
pearlCrab:
    lda bossTick
    sec
    sbc #60
    cmp #40
    bcs checkHit
    tay
    jsr forwardShot
    set hazardTile,16
    lda arc,y
    ldx bossPhase
    cpx #3
    beq lowPearl
    cpx #2
    beq pearlHeight
    lsr
    clc
    adc #88
pearlHeight:
    clc
    adc #19
    sta hazardY
    jmp contact
lowPearl:
    set hazardY,195
    jmp contact

; Climb straight up and skim the floor only at mid-crossing.
moonBat:
    jsr feather
    lda bossTick
    cmp #24
    bcc climb
    cmp #60
    bcc overhead
    sbc #60
    cmp #40
    bcs descend
    tay
    lda #4
    sec
    sbc arc,y           ; 260 - arc, from 84 to 176 and back
    sta bossY
    jmp contact
descend:
    sbc #40
    cmp #24
    bcs checkHit
    eor #$ff
    adc #24             ; 23 - elapsed, carry clear
climb:
    asl
    asl
    sta temp
    lda #176
    sec
    sbc temp
    sta bossY
    jmp contact
overhead:
    set bossY,84
    jmp contact

; The dragon spits before takeoff. Run under a high flame or
; vault the low one. The second half of the fight uses lower jumps.
brassDragon:
    lda bossTick
    sec
    sbc #44
    cmp #47
    bcs jumpArcNoWave
    jsr forwardShot
    set hazardTile,26
    lda bossPhase
    and #1
    beq :+
    set hazardY,151
    jmp jumpArcNoWave
:
    set hazardY,191
jumpArcNoWave:
    lda bossTick
    sec
    sbc #60
    cmp #40
    bcs :+
    ldx bossPhase
    cpx #3
    bcs highFlight
    jmp shortHop
highFlight:
    jmp singleHop
:
    jmp contact

; A is elapsed ticks. Fire from the near side of the body.
forwardShot:
    asl
    asl
    sta temp
    lda #188
    sec
    sbc temp
    ldx bossSide
    beq :+
    sta temp
    lda #248
    sec
    sbc temp
:
    sta hazardX
    rts
.segment "CODE"
