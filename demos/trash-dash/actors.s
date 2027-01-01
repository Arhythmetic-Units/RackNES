; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Actor origins are stored with the terrain, independent of camera motion.
draw:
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
    set hudPage,32
    lda mode
    cmp #1
    beq :+
    jmp results
:
    ; The HUD uses all eight sprites on its scanlines. Make room for
    ; either active runner, including the badge above a powered-up one.
    ldx #0
checkRunner:
    lda waiting,x
    bne nextRunner
    lda py,x
    cmp #36
    bcc drawHero
    cmp #46
    bcs nextRunner
    lda shield,x
    bne drawHero
nextRunner:
    cpx #partner
    beq drawHUD
    ldx #partner
    lda duo
    bne checkRunner
drawHUD:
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
    jsr hintAndSparks
    lda section
    cmp #7
    beq drawArena
    jsr objects
    jmp drawTails
drawArena:
    jsr bossDraw
drawTails:
    ; The NES shows eight sprites per scanline. Reserve four for the
    ; two faces and four for the boss, or six for two wide bodies
    ; and two for a street enemy, before spending slots on tails.
    lda duo
    beq tailDone
    jsr coopTail
    jsr switchHero
    jsr coopTail
    jmp switchHero
coopTail:
    lda immune
    and #4
    ora waiting
    bne tailDone
    lda player
    ora facing
    sta ink
    lda section
    cmp #7
    beq :+
    jmp heroTail
:
    jmp tail
tailDone:
    rts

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
    lda #16
    jsr sprite
:
    lda immune
    and #4
    beq :+
    rts
:
    lda px
    sta sx
    lda py
    sec
    sbc #9
    sta sy
    lda rush
    bne noBadge
    lda shield
    beq noBadge
    lda duo
    bne drawBadge
    lda shield
    cmp #burgerForm
    beq noBadge
drawBadge:
    jsr badge
noBadge:
    lda duo
    beq soloTint
    ; Keep gray and cinnamon recognizable even with both shields up.
    lda player
    jmp tint
soloTint:
    lda player
    ldx shield
    beq :+
    lda #2
:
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
    jsr heroBody
    lda duo
    beq :+
    lda section
    cmp #7
    beq label
    jmp bubbles
:
    jsr heroTail
bubbles:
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
    lda rush
    beq :+
    jsr aura
    jmp label
:
    jmp trail
label:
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
    ldx shield
    lda badgeInk-1,x
    sta ink
    lda badgeTile-1,x
    jsr sprite
    lda px
    sta sx
    lda py
    sec
    sbc #9
    sta sy
    rts

badgeInk: .byte 2,1,2
badgeTile: .byte 138,222,223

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
    jsr object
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
    cmp #$d0
    bcs powerItem
    cmp #$70
    bcc :+
    jmp critter
:
    cmp #$50
    bcc :+
powerItem:
    jmp pickup
:
    cmp #$10
    bne :+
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
    ldx vy
    cpx #flopSpeed
    beq grab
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
    jsr loseForm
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
    set ink,3
    set pattern,218
    ldx #2
    jmp rows
enemy:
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

; Soda fires one bouncing bubble. An airborne B tap belongs to the dash.
fire:
    lda shot
    bne travel
    lda dash
    bne quiet
    lda shield
    cmp #sodaForm
    bne quiet
    lda ground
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
    set shotVY,0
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
    jmp bubbleStep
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
