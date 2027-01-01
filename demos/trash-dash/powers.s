; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each runner carries one form in the original shield byte. Values above
; burger lose the special ability first, leaving one more hit in reserve.
burgerForm = 1
sodaForm = 2
featherForm = 3
sockForm = 4
magnetForm = 5
flopSpeed = 112     ; faster than terminal velocity, still safe with fracy

loseForm:
    lda shield
    cmp #2
    lda #0
    adc #0
    sta shield
    rts

; Air moves refresh on landing. A held run button never spends the dash.
powers:
    jsr inWater
    bcc :+
    rts
:
    lda ground
    ora dash
    bne noMove
    ; Down plus a new B press is a dive for every form. Down alone
    ; still belongs to the burger, A alone to the feather.
    lda input
    and #32
    beq :+
    lda edge
    and #2
    bne tryDash
:
    lda shield
    cmp #burgerForm
    bne tryJump
    lda edge
    and #32
    beq tryJump
    set vy,flopSpeed
    set jumpbuf,0
    rts
tryJump:
    lda edge
    and #1
    beq tryDash
    lda extraJump
    bne noMove
    lda shield
    cmp #featherForm
    bne noMove
    set extraJump,1
    set spring,0
    set ground,1
    rts
tryDash:
    lda edge
    and #2
    beq noMove
    lda dashed
    bne noMove
    inc dashed
    lda input
    and #32
    beq :+
    inc dashed
:
    set dash,8
    ldx player
    inc evDash,x
    set fx,193
    set dashDir,1
    lda input
    bmi dashRight
    and #64
    ora facing
    beq dashRight
    set facing,64
    set dashDir,255
    rts
dashRight:
    set facing,0
noMove:
    rts

; A magnetized cookie closes half the remaining distance every frame.
; Coordinates in $500 and $580 are indexed by the home column.
magnet:
    lda waiting
    bne observePull
.ifdef TD3
    ; Ignore non-magnetic partners until Trash Mode makes both eligible.
    ; Finish pulls already in progress even after the last magnet is lost.
    lda rush
    bne comparePull
    lda shield
    cmp #magnetForm
    beq ownMagnet
    lda duo
    beq comparePull
    lda waiting+partner
    bne comparePull
    lda shield+partner
    cmp #magnetForm
    beq observePull
    bne comparePull
ownMagnet:
    lda shield+partner
    cmp #magnetForm
    bne attract
comparePull:
.endif
    ; Only one pull per frame. Prefer the nearer raccoon.
    lda duo
    beq attract
    lda waiting+partner
    bne attract
    lda sx
    sec
    sbc px
    bcs :+
    eor #255
    adc #1
:
    sta temp
    lda sx
    sec
    sbc px+partner
    bcs :+
    eor #255
    adc #1
:
    cmp temp
    bcc observePull
    bne attract
    lda player
    beq attract
observePull:
    ; The partner may already have moved this cookie on this frame.
    ; Render and collide at its current location without a second pull.
    ldx actor
    lda $500,x
    beq leaveCookie
    sta sx
    lda $580,x
    sta sy
leaveCookie:
    rts
attract:
    ldx actor
    lda $500,x
    bne pulling
.ifdef TD3
    lda shield
    cmp #magnetForm
    beq startPull
.endif
    lda rush
    beq leaveCookie
startPull:
    lda sx
    sec
    sbc px
    bcs :+
    eor #255
:
    cmp #50
    bcs leaveCookie
    lda sy
    sec
    sbc py
    bcs :+
    eor #255
:
    cmp #55
    bcs leaveCookie
    lda sy
    sta $580,x
    lda sx
pulling:
    clc
    adc px
    ror
    sta $500,x
    sta sx
    lda $580,x
    clc
    adc py
    ror
    sta $580,x
    sta sy
    rts

pickup:
    lda waiting
    bne icon
    lda sx
    sec
    sbc px
    clc
    adc #14
    cmp #29
    bcs icon
    lda sy
    sec
    sbc py
    clc
    adc #15
    cmp #32
    bcs icon
    ldx actor
    inc $380,x
    jsr sparkle
    lda kind
    cmp #$60
    beq trash
    jsr formPickup
    lda formSounds-1,x
    sta fx
    cpx #burgerForm
    bne upgrade
    inc evBurger
    lda shield
    bne doneForm
    beq equip
upgrade:
    inc evSoda-2,x
equip:
    stx tipItem
.ifdef TD3
    set tipTime,120
.else
    set tipTime,240
.endif
    stx shield
    set extraJump,0
doneForm:
    rts
trash:
    set tipItem,6
.ifdef TD3
    set tipTime,90
.else
    ; The illustrated countdown follows rush directly.
    set tipTime,0
.endif
    inc evTrash
    set rush,240
    set immune,0
    set fx,145
    rts
icon:
    lda player
    bne donePickup
    lda anim
    lsr
    lsr
    lsr
    lsr
    and #3
    tax
    lda float,x
    clc
    adc sy
    sta sy
    lda kind
    cmp #$60
    beq bag
    jsr formPickup
    lda formPalettes-1,x
    sta ink
    lda formTiles-1,x
    sta pattern
    jmp drawPickup
bag:
    set ink,0
    set pattern,21
drawPickup:
    ; The sprite row routine expects an even tile pair. Draw these explicitly.
    lda sx
    sta temp
    lda pattern
    jsr sprite
    inc pattern
    lda pattern
    jsr nextSprite
    lda temp
    sta sx
    lda sy
    clc
    adc #8
    sta sy
    inc pattern
    lda pattern
    jsr sprite
    inc pattern
    lda pattern
    jmp nextSprite
donePickup:
    rts
float: .byte 0,255,254,255
formSounds: .byte 73,25,121,1,193
.ifdef TD3
formPalettes: .byte 3,1,2,1,1
formTiles: .byte 17,158,120,0,12
.else
formPalettes: .byte 3,1,2
formTiles: .byte 17,68,72
; The two unused actor classes above ember store Soda and Feather.
formPickup:
    ldx #burgerForm
    lda kind
    cmp #$d0
    bcc :+
    inx
    cmp #$e0
    bcc :+
    inx
:
    rts
.endif

; A bubble moves six pixels sideways, then arcs between floor contacts.
; Check its center before the vertical step to stop on a wall.
bubbleStep:
    lda shotX
    clc
    adc #3
    sta probeX
    lda shotY
    clc
    adc #3
    sta probeY
    jsr solid
    bcs popBubble
    lda shotVY
    cmp #5
    beq :+
    inc shotVY
:
    lda shotY
    clc
    adc shotVY
    cmp #232
    bcs popBubble
    sta temp
    ldx shotVY
    bmi bubbleProbe
    clc
    adc #7
bubbleProbe:
    sta probeY
    jsr solid
    bcc moveBubble
    lda shotVY
    bmi popBubble
    set shotVY,$fa
    rts
moveBubble:
    lda temp
    sta shotY
    rts
popBubble:
    set shot,0
    rts

sparkle:
    set burst,10
    lda sx
    sta burstX
    lda sy
    sta burstY
    rts
sparks:
    lda burst
    beq doneSpark
    dec burst
    lda burstY
    sec
    sbc #2
    sta burstY
    sta sy
    lda burstX
.ifdef TD3
    sec
    sbc #10
    clc
    adc burst
.else
    ; Clip the left spark before its coordinate wraps across the screen.
    clc
    adc burst
    sec
    sbc #10
    bcc rightSpark
.endif
    sta sx
    set ink,3
    lda #138
    jsr sprite
rightSpark:
    lda burstX
    clc
    adc #15
    sec
    sbc burst
    sta sx
    set ink,1
    lda #138
    jmp sprite
doneSpark:
    rts


; Paired orbiting sparks and a golden crown above the raccoon. The
; countdown in the HUD remains distinct from ordinary hit immunity.
aura:
    lda px
    cmp #12
    bcc auraDone
    lda anim
    lsr
    and #15
    tax
    lda px
    clc
    adc orbit,x
    sta sx
    lda py
    clc
    adc orbit+4,x
    sta sy
    set ink,3
    lda #138
    jsr sprite
    lda px
    clc
    adc orbit+8,x
    sta sx
    lda py
    clc
    adc orbit+12,x
    sta sy
    set ink,2
    lda #138
    jsr sprite
    lda px
    clc
    adc #4
    sta sx
    lda py
    sec
    sbc #19
    sta sy
    set ink,3
    lda #29
    jmp sprite
auraDone:
    rts
orbit:
.repeat 2
.byte 4,10,15,19,20,19,15,10,4,254,249,245,244,245,249,254
.endrepeat
