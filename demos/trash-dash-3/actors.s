; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Actor origins are stored with the terrain, independent of camera motion.
draw:
    set eraseCount,0
    lda #255
    ldx #0
:
    sta $200,x
    inx
    bne :-
    stx oam
    lda mode
    bne gameDraw
    jmp titleSprites
gameDraw:
    cmp #1
    beq :+
    jmp results
:
    lda py
    cmp #36
    bcc drawHero
    jsr hud
drawHero:
    jsr heroSprites
    lda duo
    beq sceneryPass
    jsr switchHero
    jsr heroSprites
    ; Resolve P2 contacts before the single visible pass. Collected
    ; objects disappear for both players on this same frame.
    lda section
    cmp #7
    beq :+
    lda waiting
    bne :+
    jsr objects
:
    jsr switchHero
sceneryPass:
    lda section
    cmp #7
    bne objectsNear
    jsr bossDraw
    jmp drawTails
    ; The NES shows eight sprites per scanline. Reserve four for the
    ; two faces and four for the boss before spending slots on tails.
drawTails:
    lda duo
    beq arenaTail
    jsr arenaTail
    jsr switchHero
    jsr arenaTail
    jmp switchHero
arenaTail:
    lda immune
    and #4
    ora waiting
    bne tailDone
    ldx player
    lda crew,x
    ora facing
    sta ink
    jmp tail
tailDone:
    rts
objectsNear:
    jsr objects
    jsr findNote
    jsr chime
    jsr drawTails
    jsr hintAndSparks
    lda duo
    bne tailDone
    lda rush
    beq :+
    jmp aura
:
    jmp trail

heroSprites:
    lda waiting
    beq :+
    rts
:
    set ink,3
    lda shot
    beq :+
    lda shotX
    sta sx
    lda shotY
    sta sy
    lda #138
    jsr sprite
:
    lda immune
    and #4
    beq :+
    rts
:
    jsr costume
    lda px
    sta sx
    lda py
    sec
    sbc #9
    sta sy
    lda duo
    beq soloTint
    ; Keep gray and cinnamon recognizable even with both shields up.
    lda shield
    beq :+
    jsr badge
:
    ldx player
    lda crew,x
    jmp tint
soloTint:
    lda crew
    ldx rush
    beq :+
    lda anim
    lsr
    lsr
    lsr
    and #3
:
tint:
    ora facing
    sta ink
    lda #96
    ldx ground
    bne :+
    jsr inWater
    bcc airbornePose
    lda anim
    and #8
    beq airbornePose
    lda #108
    jmp hero
airbornePose:
    lda #114
    jmp hero
:
    ldx vx
    beq hero
    lda anim
    and #8
    beq :+
    lda #102
    jmp hero
:
    lda #108
hero:
    sta pattern
    ldx #3
    ; The compact shield pose leaves six slots for passing threats.
    lda shield
    beq :+
    lda pattern
    sec
    sbc #28
    sta pattern
:
    jsr rows
    jsr inWater
    bcc noBubble
    lda anim
    and #31
    sta temp
    lda py
    sec
    sbc #11
    bcc noBubble
    sbc temp
    bcc noBubble
    cmp #27
    bcc noBubble
    sta sy
    lda px
    clc
    adc #4
    sta sx
    set ink,0
    lda #16
    jsr sprite
noBubble:
    rts
badge:
    lda py
    sec
    sbc #19
    sta sy
    lda px
    clc
    adc #4
    sta sx
    set ink,2
    lda #138
    jsr sprite
    lda px
    sta sx
    lda py
    sec
    sbc #9
    sta sy
    rts

objects:
    lda cam
    sta actor
    lda #0
    sec
    sbc fine
    sta origin
    set count,16
objectLoop:
    lda origin
    cmp #241
    bcs skip
    ldx actor
    lda $380,x
    bne skip
    txa
    jsr address
    ldy #15
    lda (ptr),y
    beq skip
    pha
    and #$f0
    sta kind
    pla
    asl
    asl
    asl
    asl
    sec
    sbc #1
    sta sy
    lda origin
    sta sx
    jsr encounterObject
skip:
    inc actor
    lda origin
    clc
    adc #16
    sta origin
    dec count
    bne objectLoop
    rts

object:
    lda kind
    cmp #$70
    bcc :+
    jmp critter
:
    cmp #$50
    bcc :+
    jmp pickup
:
    cmp #$10
    bne :+
    ldx actor
    lda $500,x
    bne pullingAgain
    jsr magnet
    ldx actor
    lda $500,x
    beq :+
    jsr eraseCookie
    jmp :+
pullingAgain:
    jsr magnet
:
    lda kind
    cmp #$20
    beq patrol
    cmp #$30
    bne overlap
    jsr wobble
    asl
    clc
    adc sy
    sta sy
    jmp overlap
patrol:
    jsr wobble
    clc
    adc sx
    sta sx
    cmp #241
    bcc overlap
    rts
overlap:
    lda waiting
    beq :+
    jmp show
:
    lda shot
    beq body
    lda kind
    cmp #$10
    beq body
    lda shotX
    sec
    sbc sx
    clc
    adc #6
    cmp #21
    bcs body
    lda shotY
    sec
    sbc sy
    clc
    adc #6
    cmp #21
    bcs body
    set shot,0
    jmp grab
body:
    lda sx
    sec
    sbc px
    clc
    adc #13
    cmp #27
    bcc :+
    jmp show
:
    lda sy
    sec
    sbc py
    clc
    adc #14
    cmp #30
    bcs show
    lda kind
    cmp #$10
    beq grab
    ldx rush
    bne grab
    ldx dash
    bne grab
    cmp #$40
    beq hurt
    cmp #$c0
    beq hurt
    cmp #$a0
    bne :+
    ldx critterPose
    bne hurt
:
    lda vy
    bmi hurt
    lda py
    clc
    adc #7
    cmp sy
    bcs hurt
    inc evStomp
    jsr stompBounce
    nop
    set ground,0
grab:
    jsr sparkle
    ldx actor
    inc $380,x
    jsr collect
    lda kind
    cmp #$10
    beq :+
    inc evEnemy
    set fx,49
    rts
:
    ldx actor
    lda $500,x
    bne :+
    jsr eraseCookie
:
    inc evCookie
    rts
hurt:
    lda immune
    bne show
    lda shield
    bne :+
    jmp die
:
    ldx player
    inc evHit,x
    set shield,0
    set immune,96
    set fx,97
gone:
    rts
show:
    lda player
    bne gone
    lda kind
    cmp #$10
    bne enemy
    ldx actor
    lda $500,x
    beq gone
    set ink,3
    lda sx
    clc
    adc #4
    sta sx
    lda sy
    clc
    adc #4
    sta sy
    lda #136
    jmp sprite
enemy:
    cmp #$c0
    bne :+
    ; Heat vents use the spiked silhouette even while breaching.
    lda #$40
:
    cmp #$20
    bne otherEnemy
    ldx realm
    lda streetPose,x
    sta pattern
    lda anim
    and #8
    lsr
    clc
    adc pattern
    sta pattern
    set ink,3
    ldx #2
    jmp rows
streetPose: .byte 36,44,52,44,36,52,36,60
otherEnemy:
    cmp #$70
    bcc :+
    jmp drawCritter
:
    lsr
    lsr
    clc
    adc #112
    sta pattern
    lda anim
    and #8
    beq :+
    lda pattern
    sec
    sbc #120
    sta pattern
:
    set ink,1
    lda kind
    cmp #$30
    bne :+
    set ink,3
:
    ldx #2
    jmp rows

wobble:
    lda anim
    lsr
    and #31
    cmp #16
    bcc :+
    eor #31
:
    sec
    sbc #7
    rts

collect:
    set fx,25
    inc gems
    lda gems
    cmp #50
    bcc :+
    lda #0
    sta gems
    lda lives
    cmp #9
    bcs :+
    inc lives
:
    rts

rows:
    lda sx
    sta temp
row:
    lda ink
    and #64
    beq :+
    lda pattern
    ora #1
    jsr sprite
    lda pattern
    jmp second
:
    lda pattern
    jsr sprite
    lda pattern
    ora #1
second:
    jsr nextSprite
    inc pattern
    inc pattern
    lda temp
    sta sx
    lda sy
    clc
    adc #8
    sta sy
    dex
    bne row
    rts
nextSprite:
    pha
    lda sx
    clc
    adc #8
    sta sx
    pla
sprite:
    ldy oam
    cpy #252
    bcs goneSprite
    sta $201,y
    lda sy
    sta $200,y
    lda ink
    sta $202,y
    lda sx
    sta $203,y
    tya
    clc
    adc #4
    sta oam
goneSprite:
    rts

; A charged raccoon can tap B to send one star across the screen.
fire:
    lda shot
    bne travel
    lda dash
    bne quiet
    lda shield
    beq quiet
    lda edge
    and #2
    beq quiet
    lda px
    clc
    adc #4
    sta shotX
    lda py
    clc
    adc #5
    sta shotY
    inc evShot
    set fx,193
    set shot,6
    lda facing
    beq travel
    set shot,$fa
travel:
    lda shotX
    clc
    adc shot
    sta shotX
    cmp #237
    bcs expire
    clc
    adc #3
    sta probeX
    lda shotY
    sta probeY
    jsr solid
    bcc quiet
expire:
    set shot,0
quiet:
    rts

; Sparkles fan out behind a sprint. Draw them after the player for OAM priority.
trail:
    lda duo
    bne quietTrail
    lda dash
    bne streak
    lda vx
    cmp #96
    bne quietTrail
streak:
    lda px
    cmp #38
    bcc quietTrail
    ldx #2
:
    lda px
    sec
    sbc distance,x
    sta sx
    lda anim
    lsr
    clc
    adc distance,x
    and #15
    clc
    adc py
    sec
    sbc #6
    sta sy
    txa
    clc
    adc #1
    sta ink
    lda #138
    jsr sprite
    dex
    bpl :-
quietTrail:
    rts
distance: .byte 9,19,31

tail:
    lda px
    ldx facing
    bne leftTail
    cmp #4
    bcc noTail
    sec
    sbc #4
    jmp tailPos
leftTail:
    clc
    adc #12
tailPos:
    sta sx
    lda anim
    lsr
    lsr
    lsr
    and #3
    clc
    adc py
    sec
    sbc #2
    sta sy
    lda #12
    jsr sprite
    lda sy
    clc
    adc #8
    sta sy
    lda #13
    jsr sprite
noTail:
    rts
