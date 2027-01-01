; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
.segment "AI"
speedCap: .byte 96,96,88,104
impulse: .byte <-90,<-100,<-90,<-86
braking: .byte 5,3,5,8
parachute:
    lda shield
    cmp #featherForm
    bne :+
    lda input
    and #1
    bne fanTail
:
    lda vy
    cmp #96
    bcs keepSpeed
    ; Pollination's drifting pollen carries any runner on the way down.
    lda section
    cmp #2
    bcs :+
    ldx stage
    lda fields,x
    cmp #6
    bne :+
    lda input
    and #1
    bne fanTail
:
    lda input
    and #1
    beq normalFall
    lda dashed
    bne normalFall
    lda paper
    bne fanTail
    ldx player
    lda crew,x
    cmp #2
    bne normalFall
    lda floatTime,x
    cmp #30
    bcs normalFall
    inc floatTime,x
fanTail:
    lda #12
    rts
normalFall:
    lda vy
    clc
    adc #7
keepSpeed:
    rts

encounterObject:
    lda kind
    cmp #$10
    beq basic
    cmp #$60
    beq basic
    lda mapBase
    cmp #$80
    beq firstSlot
    cmp #$8a
    beq secondSlot
    set ptr+1,$9f
    set ptr,0
    beq findKey
firstSlot:
    set ptr+1,$9e
    set ptr,0
    beq findKey
secondSlot:
    set ptr+1,$9e
    set ptr,128
findKey:
    lda actor
    ldx section
    beq :+
    clc
    adc #64
:
    tay
    lda (ptr),y
    sta foeKey
    ldx kind
    cpx #$50
    beq basic
    clc
    adc anim
    adc actor
    and #127
    sta foeClock
    ldx foeKey
    lda families,x
    cmp #'T'
    beq movingPad
    cmp #'H'
    bne :+
    jmp engine
:
    cmp #'M'
    bne :+
    jmp advanced
:
    cmp #'R'
    bne :+
    jmp react
:
    jmp walker
basic:
    jmp object

; The kind identifies a pickup, the per-column key identifies its form.
; Enemy keys still take the regular family dispatch above.
formPickup:
    ldx foeKey
    bne :+
    inx
:
    rts

movingPad:
    lda foeClock
    cmp #64
    bcc :+
    eor #127
:
    lsr
    sta temp
    lda foeKey
    and #1
    beq rise
    lda sx
    clc
    adc temp
    bcs noPad
    cmp #240
    bcs noPad
    sta sx
    jmp ride
rise:
    lda sy
    sec
    sbc temp
    sta sy
ride:
    lda waiting
    bne paintPad
    lda vy
    bmi paintPad
    lda px
    sec
    sbc sx
    clc
    adc #13
    cmp #27
    bcs paintPad
    lda py
    clc
    adc #16
    sec
    sbc sy
    cmp #9
    bcs paintPad
    lda sy
    sec
    sbc #15
    sta py
    set vy,0
    ; Finish a dive on a moving pad just as on solid ground. Otherwise
    ; the remaining dash ticks swallow the next buffered jump.
    set ground,5
    set fracy,0
    set dash,0
    set dashed,0
    set extraJump,0
paintPad:
    lda player
    bne noPad
    set ink,3
    lda #31
    jsr sprite
    lda #31
    jmp nextSprite
noPad:
    rts
.segment "CODE"

.segment "AI"
families: .incbin "families"
saveX = $4a2
saveY = $4a3
dx = $4a4
dy = $4a5
phase = $4a6

; Keep threats on a predictable track. A missed pass cannot reappear
; immediately behind the player when an eight-bit coordinate wraps.
shiftX:
    bmi subtractX
    clc
    adc sx
    bcs absent
    bcc checkX
subtractX:
    clc
    adc sx
    bcc absent
checkX:
    cmp #241
    bcs absent
    sta sx
active:
    jmp overlap
absent:
    rts

walker:
    cpx #$6d
    beq edgeWalk
    cpx #$7b
    beq edgeWalk
    cpx #$70
    beq roll
    cpx #$77
    beq fish
    cpx #$3b
    beq fish
    cpx #$80
    beq fish
    cpx #$9f
    beq fish
    cpx #$39
    beq edgeWalk
    cpx #$7a
    beq roll
    cpx #$7c
    beq roll
    jmp object
roll:
    lda foeClock
    and #31
    sec
    sbc #16
    jmp shiftX
fish:
    jsr wobble
    clc
    adc sy
    sta sy
edgeWalk:
    lda foeClock
    cmp #64
    bcc :+
    eor #127
:
    lsr
    sec
    sbc #16
    jmp shiftX

; A private wake counter per home column. Only the visible pass updates it.
trigger:
    ldx actor
    lda player
    bne readCounter
    lda $680,x
    bne advanceCounter
    lda sx
    sec
    sbc px
    clc
    adc #48
    cmp #130
    bcs readCounter
advanceCounter:
    inc $680,x
    lda $680,x
    cmp #112
    bcc readCounter
    lda #0
    sta $680,x
readCounter:
    lda $680,x
    sta phase
    ldx foeKey
    rts

react:
    jsr trigger
    cpx #$2f
    beq shy
    cpx #$30
    beq shy
    cpx #$8a
    bcc lowGate
    cpx #$90
    bcc pressRam
    cpx #$a2
    bcs regularJaw
    lda phase
    cmp #32
    bcc shut
regularJaw:
    jmp object
shut:
    set critterPose,0
    jmp overlap
lowGate:
    cpx #$68
    bcc regularJaw
    cpx #$70
    bcs regularJaw
pressRam:
    lda phase
    cmp #24
    bcc held
    sbc #24
    cmp #24
    bcc fallRam
    cmp #40
    bcc slammed
    sbc #40
    cmp #24
    bcs held
    jmp raiseRam
held:
    lda #24
    bne raiseRam
fallRam:
    eor #$ff
    clc
    adc #25
    jmp raiseRam
slammed:
    lda #0
raiseRam:
    asl
    sta temp
    cpx #$8b
    beq sweepLeft
    cpx #$8c
    beq sweepRight
    lda sy
    sec
    sbc temp
    sta sy
    cpx #$8f
    beq sweepLeft
    set kind,$40
    jmp overlap
sweepLeft:
    lda temp
    jmp shiftX
sweepRight:
    lda #0
    sec
    sbc temp
    jmp shiftX
shy:
    lda px
    cmp sx
    bcs otherSide
    lda facing
    beq watching
    lda phase
    lsr
    eor #255
    jmp shiftX
otherSide:
    lda facing
    bne watching
    lda phase
    lsr
    jmp shiftX
watching:
    jmp overlap

advanced:
    cpx #$89
    beq tether
    cpx #$2d
    beq breach
    cpx #$50
    beq lit
    cpx #$55
    beq lit
    cpx #$58
    beq lit
    cpx #$3f
    beq skeleton
    cpx #$73
    beq standard
    cpx #$64
    beq standard
    cpx #$2b
    beq standard
    jsr salvo
standard:
    jmp object
skeleton:
    lda foeClock
    cmp #96
    bcc standard
    lda sy
    clc
    adc #8
    sta sy
    jmp show
breach:
    set kind,$b0
    jmp object
lit:
    lda foeClock
    cmp #96
    bcc standard
    set kind,$40
    jsr salvo
    jmp overlap
tether:
    jsr trigger
    lda phase
    cmp #24
    bcc watching
    sbc #24
    cmp #40
    bcs watching
    cmp #20
    bcc :+
    eor #63
    sec
    sbc #24
:
    asl
    asl
    eor #255
    jmp shiftX

; Warning light precedes a clocked shot. Children inherit the source
; lifetime. Recompute position for both controllers from one shared phase.
salvo:
    lda sx
    sta saveX
    lda sy
    sta saveY
    lda foeClock
    cmp #20
    bcc markShot
    sbc #20
    cmp #52
    bcc :+
    rts
:
    sta phase
    asl
    sta dx
    lda foeKey
    cmp #$82
    bne :+
    lda phase
    cmp #26
    bcc :+
    lda #104
    sec
    sbc dx
    sta dx
:
    lda saveX
    sec
    sbc dx
    bcc noShot
    sta sx
    lda phase
    lsr
    tax
    lda leap,x
    lsr
    sta dy
    lda foeKey
    cmp #$74
    beq dropShot
    cmp #$83
    beq dropShot
    cmp #$af
    beq dropShot
    lda saveY
    sec
    sbc dy
    jmp bullet
dropShot:
    lda saveY
    clc
    adc dx
    jmp bullet
markShot:
    lda saveY
    sec
    sbc #12
    sta sy
    lda #30
    bne shotSprite
bullet:
    cmp #220
    bcs noShot
    sta sy
    lda immune
    ora rush
    ora dash
    ora waiting
    bne showBullet
    lda px
    sec
    sbc sx
    clc
    adc #11
    cmp #17
    bcs showBullet
    lda py
    sec
    sbc sy
    clc
    adc #12
    cmp #18
    bcs showBullet
    jsr hurt
showBullet:
    lda #26
shotSprite:
    ldx player
    bne noShot
    ldx #3
    stx ink
    jsr sprite
noShot:
    lda saveX
    sta sx
    lda saveY
    sta sy
    rts

engine:
    cpx #$51
    beq rotor
    cpx #$61
    bcc rotor
    cpx #$bc
    bcs turret
    cpx #$b4
    bcs turret
    lda foeClock
    cmp #72
    bcs exhaust
    cmp #52
    bcc cold
    set ink,3
    lda player
    bne cold
    lda #30
    jmp sprite
cold:
    rts
exhaust:
    set kind,$c0
    jmp object
turret:
    set kind,$40
    jsr salvo
    jmp overlap
rotor:
    set kind,$40
    lda foeClock
    lsr
    lsr
    and #31
    tax
    lda leap,x
    lsr
    sta dy
    lda sy
    sec
    sbc dy
    sta sy
    txa
    clc
    adc #8
    and #31
    tax
    lda leap,x
    sec
    sbc #24
    jmp shiftX
.segment "CODE"

; Rescue mode is a selectable performance aid. A bar restores a shield.
; The regular rules never consult the score clock.
.segment "AI"
rescueMode = $4a7
switchX = $4a8
switchY = $4a9
switchPhase = $4aa
switchAge = $4ab
switchOwner = $4ac
circuit = $4ad
circuitAge = $4ae
rescueBeat:
    lda rescueMode
    beq noRescue
    lda mode
    cmp #1
    bne noRescue
    lda beat
    and #15
    ora tick
    bne noRescue
grantShields:
    lda shield
    bne :+
    inc shield
:
    lda shield+partner
    bne noRescue
    inc shield+partner
noRescue:
    rts

; Each captain drives a different recovery mechanism. Land on a bouncing
; contact to send the load back. The contact moves after each successful hit.
contactX:
.byte 56,184,112, 192,64,144, 72,176,112, 40,200,120
.byte 48,136,208, 176,64,144, 64,192,120, 184,40,128
counterStep:
    lda bossHurt
    beq :+
    rts
:
    lda bossHP
    bne :+
    rts
:
    lda realm
    asl
    clc
    adc realm
    adc #3
    sec
    sbc bossHP
    tax
    lda contactX,x
    sta switchX
    lda #180
    sta switchY
    ldx realm
    lda goalsFlag
    beq noCounter
    lda anim
    and #63
    cmp #32
    bcc :+
    eor #63
:
    sta temp
    cpx #0
    beq lineHook
    cpx #1
    beq beltHook
    cpx #2
    beq corkHook
    cpx #3
    beq pivotHook
    cpx #4
    beq fanHook
    cpx #5
    beq iceHook
    cpx #6
    beq vineHook
    ; A polarity switch swaps sides on each magnet reversal.
    lda anim
    and #128
    beq fanHook
    lda #240
    sec
    sbc switchX
    sta switchX
fanHook:
    asl temp
vineHook:
    lda temp
    clc
    adc #16
    sta temp
corkHook:
    lda switchY
    sec
    sbc temp
    sta switchY
    rts
pivotHook:
    lda bossX
    cmp #112
    bcs noCounter
    set switchY,146
    rts
iceHook:
    asl temp
beltHook:
    lda switchX
    sec
    sbc temp
    sta switchX
    rts
lineHook:
    lda bossHP
    cmp #3
    beq noCounter
    lda switchX
    clc
    adc temp
    sta switchX
noCounter:
    rts

goalsFlag = $4af
springContact:
    lda waiting
    ora bossHurt
    bne noContact
    lda goalsFlag
    beq noContact
    lda vy
    bmi noContact
    lda px
    sec
    sbc switchX
    clc
    adc #14
    cmp #29
    bcs noContact
    lda py
    clc
    adc #16
    sec
    sbc switchY
    cmp #14
    bcs noContact
    set immune,60
    set spring,1
    inc evSpring
    jmp bounceHit
noContact:
    rts

counterSprite:
    lda goalsFlag
    beq noContact
    lda bossHurt
    bne noContact
    set ink,3
    lda switchX
    sta sx
    lda switchY
    sta sy
    lda duo
    beq :+
    lda sx
    clc
    adc #4
    sta sx
    lda #31
    jmp sprite
:
    lda #31
    jsr sprite
    lda #31
    jsr nextSprite
    lda switchX
    clc
    adc #4
    sta sx
    lda switchY
    sec
    sbc #11
    sta sy
    lda #32
    jmp sprite
.segment "CODE"
.segment "AI"
pitFall:
    lda rescueMode
    beq pitDeath
    lda shield
    beq pitDeath
    jsr loseForm
    set immune,72
    set spring,1
    set py,204
    set vy,$93
    set dash,0
    set dashed,0
    set fx,73
    inc evSpring
    rts
pitDeath:
    jmp die
.segment "CODE"

.segment "AI"
costume:
    ; Leave the badge or crown visible while gliding.
    lda shield
    ora rush
    bne bare
    lda paper
    beq bare
    lda input
    and #1
    beq bare
    lda vy
    cmp #12
    bne bare
    set ink,0
    lda px
    clc
    adc #4
    sta sx
    lda py
    sec
    sbc #16
    sta sy
    lda #31
    jmp sprite
bare:
    rts
.segment "CODE"
