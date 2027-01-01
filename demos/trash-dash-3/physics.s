; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; The air pocket behind the reef door uses ordinary land controls.
inWater:
    ldx stage
    lda water,x
    beq dry
    lda section
    cmp #2
    bcs dry
    sec
    rts
dry:
    clc
    rts

; Signed X speed in 32nds, Y in sixteenths. Sweep one pixel at a time.
physics:
    lda immune
    beq :+
    dec immune
:
    jsr inWater
    bcc dryLand
    ; Swim rather than walking off the floor with residual jump grace.
    lda ground
    beq acceleration
    dec ground
    jmp acceleration
dryLand:
    lda jumpbuf
    beq :+
    dec jumpbuf
:
    lda edge
    and #1
    beq :+
    set jumpbuf,6
:
    lda ground
    beq acceleration
    dec ground
    lda jumpbuf
    beq acceleration
    set jumpbuf,0
    set ground,0
    ldx player
    ldy crew,x
    lda impulse,y
    sta vy
    ldx player
    inc evJump,x
    set fx,1
acceleration:
    lda dash
    beq walking
    lda dashDir
    sta dir
    lda #6
    sta steps
    jmp xStep
walking:
    set limit,56
    lda input
    and #2
    beq :+
    ldx player
    ldy crew,x
    lda speedCap,y
    sta limit
:
    lda input
    bmi right
    and #64
    bne left
    jsr inWater
    bcs brake
    lda ground
    beq horizontal
    ; Freezer Pier slides on release. Countersteering stays responsive.
    lda realm
    cmp #5
    bne brake
    lda section
    cmp #2
    bcs brake
    lda anim
    and #3
    bne horizontal
brake:
    ldx player
    ldy crew,x
    lda vx
    beq horizontal
    bmi brakeLeft
    cmp braking,y
    bcc stop
    sbc braking,y
    jmp velocity
brakeLeft:
    clc
    adc braking,y
    bmi velocity
stop:
    lda #0
    beq velocity
right:
    ldx player
    ldy crew,x
    set facing,0
    lda vx
    bmi brakeLeft
    cmp limit
    bcs :+
    adc #3
    cmp limit
    bcc velocity
:
    lda limit
    jmp velocity
left:
    ldx player
    ldy crew,x
    set facing,64
    lda vx
    beq :+
    bpl slowRight
:
    eor #255
    sec
    adc #0
    clc
    adc #3
    cmp limit
    bcc :+
    lda limit
:
    eor #255
    clc
    adc #1
    jmp velocity
slowRight:
    cmp braking,y
    bcc stop
    sbc braking,y
velocity:
    sta vx
horizontal:
    jsr driftSpeed
    clc
    adc fracx
    pha
    and #31
    sta fracx
    ldx #1
    pla
    bpl :+
    ldx #$ff
    eor #255
    clc
    adc #32
:
    stx dir
    lsr
    lsr
    lsr
    lsr
    lsr
    sta steps
    beq vertical
xStep:
    lda dir
    bmi moveLeft
    lda px
    clc
    adc #14
    jmp side
moveLeft:
    lda px
    beq wall
    clc
    adc #1
side:
    sta probeX
    lda py
    sta probeY
    jsr solid
    bcs wall
    lda py
    clc
    adc #15
    sta probeY
    jsr solid
    bcs wall
    lda px
    clc
    adc dir
    ldx section
    cpx #7
    bne scrolling
    cmp #241
    bcs wall
    bcc onScreen
scrolling:
    ldx duo
    cmp followX,x
    bcc onScreen
    jsr pan
    lda fine
    cmp #16
    bcc more
    set fine,0
    inc cam
    lda cam
    cmp #64
    bne :+
    jsr rollWindow
:
    lda cam
    clc
    adc #17
    sta col
    set pending,1
    jmp more
onScreen:
    sta px
more:
    dec steps
    bne xStep
    jmp vertical
wall:
    set vx,0
    set fracx,0

vertical:
    lda dash
    beq gravity
    dec dash
    set vy,0
    set fracy,0
    jmp progress
gravity:
    jsr inWater
    bcc dryGravity
    ; Ease into the stroke, drift down on release, dive with Down.
    lda input
    and #1
    beq sink
    lda vy
    bpl lift
    cmp #$d8
    bcc swimLimit
lift:
    sec
    sbc #4
    jmp integrate
swimLimit:
    lda #$d8
    jmp integrate
sink:
    ldx #28
    lda input
    and #32
    beq :+
    ldx #48
:
    stx limit
    lda vy
    bmi settle
    cmp limit
    bcc settle
    txa
    jmp integrate
settle:
    clc
    adc #3
    jmp integrate
dryGravity:
    lda vy
    bpl falling
    lda spring
    bne floatUp
    lda input
    and #1
    beq falling
floatUp:
    lda vy
    clc
    adc #3
    jmp integrate
falling:
    lda vy
    bmi cutJump
    cmp #96
    bcs integrate
    jmp fast
cutJump:
    clc
    adc #11
    jmp integrate
fast:
    jsr parachute
integrate:
    sta vy
    clc
    adc fracy
    pha
    and #15
    sta fracy
    ldx #1
    pla
    bpl :+
    ldx #$ff
    eor #255
    clc
    adc #16
:
    stx dir
    lsr
    lsr
    lsr
    lsr
    sta steps
    bne yStep
    jmp progress
yStep:
    lda dir
    bmi up
    lda py
    clc
    adc #16
    jmp testY
up:
    lda py
    cmp #25
    bcs testUp
    jmp ceiling
testUp:
    sec
    sbc #1
testY:
    sta probeY
    lda px
    clc
    adc #2
    sta probeX
    jsr verticalProbe
    bcs surface
    lda px
    clc
    adc #13
    sta probeX
    jsr verticalProbe
    bcs surface
    lda py
    clc
    adc dir
    sta py
    cmp #224
    bcc :+
    jmp pitFall
:
    dec steps
    bne yStep
    jmp progress
surface:
    lda dir
    bmi head
    set extraJump,0
    set dashed,0
    lda block
    cmp #8
    bne land
    set spring,1
    set ground,0
    set vy,$92
    inc evSpring
    set fx,73
    jmp progress
land:
    ldx player
    lda #0
    sta floatTime,x
    lda ground
    bne :+
    ldx player
    inc evLand,x
:
    set ground,5
    jmp ceiling
head:
    ; Only timber can break. The amber den entrance is permanent.
    lda shield
    beq ceiling
    lda block
    cmp #5
    bne ceiling
    cpy #9
    bne ceiling
    ldx world
    lda #2
    sta $300,x
    lda pending
    sta delayed
    stx col
    set pending,1
    inc evBlock
    set fx,217
ceiling:
    set spring,0
    set vy,0
    set fracy,0
progress:
    lda px
    clc
    adc fine
    lsr
    lsr
    lsr
    lsr
    clc
    adc cam
    jmp route
clear:
    ; Both players can reach the same exit on one frame.
    lda mode
    cmp #4
    beq :+
    jsr finishPrize
    inc evClear
:
    set fx,145
    set mode,4
    set timer,95
    rts
followX: .byte 113,145

solid:
    lda probeX
    clc
    adc fine
    lsr
    lsr
    lsr
    lsr
    clc
    adc cam
    sta world
    jsr address
    lda probeY
    lsr
    lsr
    lsr
    lsr
    tay
    cpy #15
    bcs air
    lda (ptr),y
    sta block
    beq air
    cmp #8
    beq solidTile
    cmp #6
    bcs air
    cmp #5
    bne :+
    cpy #9
    bne :+
    ldx world
    lda $300,x
    cmp #2
    beq air
:
solidTile:
    sec
    rts
air:
    clc
    rts

; Apply the local flow to displacement only. Momentum, dash and the
; partner's state survive a transition between lanes unchanged.
.segment "AI"
fields: .incbin "fields"
driftSpeed:
    lda section
    cmp #2
    bcs stillAir
    ldx stage
    lda fields,x
    beq stillAir
    cmp #1
    beq sticky
    lda ground
    bne stillAir
    lda fields,x
    cmp #6
    beq stillAir
    cmp #4
    beq crosswind
    lda py
    cmp #144
    bcs stillAir
    lda fields,x
    cmp #3
    beq against
withWind:
    lda vx
    clc
    adc #16
    rts
crosswind:
    lda py
    cmp #128
    bcc withWind
against:
    lda vx
    sec
    sbc #16
    rts
sticky:
    lda ground
    beq stillAir
    lda py
    cmp #192
    bne stillAir
    lda vx
    cmp #128
    ror
    rts
stillAir:
    lda vx
    rts
.segment "CODE"
