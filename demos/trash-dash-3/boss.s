; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; The guardian crosses the arena, then recovers on the opposite ledge.
; Stomp the beetle in motion, catch the owl low, wait out the boar's spikes.
bossInit:
    lda section
    cmp #7
    beq :+
    set switchPhase,0
    rts
:
    ldx stage
    lda goals,x
    sta goalsFlag
    inc evBoss
    set shield,1
    set bossX,192
    set bossY,176
    ldx bossKind
    lda health,x
    sta bossHP
    sta bossPhase
    set hazardTile,0
    cpx #1
    bne noBoss
    lda stage
    cmp #97
    bne noBoss
    jmp shipPhase
noBoss:
    rts
health: .byte 3,3,3
speeds: .byte 2,3,4
durations: .byte 80,54,40

bossStep:
    lda mode
    cmp #1
    bne noBoss
    lda switchPhase
    cmp #3
    bne :+
    jmp fallingDeck
:
    lda bossHurt
    beq :+
    dec bossHurt
:
    set hazardTile,0
    jsr counterStep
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
    cpx #2
    beq jumpArc
    lda switchPhase
    cmp #1
    bne :+
    jmp cabAttack
:
    jsr feather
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
    beq glide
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
    lda switchPhase
    cmp #3
    bne :+
    jmp escapeContact
:
    jsr springContact
    lda waiting
    ora immune
    beq :+
    rts
:
    jsr hazardContact
    bcs wound
    lda switchPhase
    cmp #1
    beq safe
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
    cmp #2
    bne open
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
bounceHit:
    set vy,$b8
    set ground,0
    set bossHurt,76
    set fx,49
    inc evStrike
    dec bossHP
    bne safe
    lda switchPhase
    beq :+
    inc switchPhase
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
    lda switchPhase
    cmp #3
    bne :+
    jmp drawEscape
:
    jsr counterSprite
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
    lda duo
    bne drawGuardian
    ; Leave a broken trail behind the solid, damaging tip.
    lda hazardTile
    cmp #26
    beq dust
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
    lda #4
    sec
    sbc duo
    sta count
    ldx #4
bossRow:
    lda duo
    asl
    asl
    clc
    adc bossX
    sta sx
    ldy #0
    sty temp
bossCell:
    lda bossSide
    beq :+
    lda count
    sec
    sbc #1
    sbc temp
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
    cmp count
    bne bossCell
    lda pattern
    clc
    adc count
    sta pattern
    lda sy
    clc
    adc #8
    sta sy
    dex
    bne bossRow
    rts
dustOffset: .byte 248,8
paints: .byte 1,3,1

.include "hoot.s"
