; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Air moves refresh on landing. A held run button never spends the dash.
powers:
    jsr inWater
    bcs noMove
    lda ground
    ora dash
    bne noMove
    lda edge
    and #1
    beq tryDash
    lda extraJump
    bne noMove
    lda shield
    beq noMove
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
    set dashed,1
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
    bne noMove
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
    bcc noMove
    bne attract
    lda player
    bne noMove
attract:
    ldx actor
    lda $500,x
    bne pulling
    lda rush
    beq noMove
    lda sx
    sec
    sbc px
    clc
    adc #50
    cmp #100
    bcs noMove
    lda sy
    sec
    sbc py
    clc
    adc #55
    cmp #110
    bcs noMove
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
    inc evMushroom
    set shield,1
    set extraJump,0
    set fx,73
    rts
trash:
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
    lda hues,x
    sta ink
    set pattern,17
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
hues: .byte 1,3,2,1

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
    sec
    sbc #10
    clc
    adc burst
    sta sx
    set ink,3
    lda #138
    jsr sprite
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
