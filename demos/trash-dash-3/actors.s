; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Actor origins are stored with the terrain, independent of camera motion.
draw:
    lda #255
    ; Only Y needs clearing to hide a sprite. Leave the other bytes
    ; untouched until sprite writes all four attributes.
    .repeat 64, i
        sta $200+4*i
    .endrepeat
    set oam,0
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
    jsr composeStreet
    jmp budgetSprites
composeStreet:
    lda py
    cmp #36
    bcc drawHero
    jsr hud
drawHero:
    lda oam
    sta hudEnd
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
    lda oam
    sta crowdStart
    sta crowdSplit
    lda anim
    asl
    asl
    clc
    adc anim
    and #15
    clc
    adc #1
    sta splitColumn
    lda section
    cmp #7
    bne objectsNear
    jsr bossDraw
    lda oam
    sta crowdEnd
    jmp drawTails
    ; The NES shows eight sprites per scanline. Reserve four for the
    ; two faces and four for the boss before spending slots on tails.
drawTails:
    ; Index the two poses directly instead of exchanging physics state
    ; twice just to draw accessories.
    ldx #0
    ldy #0
    jsr trim
    lda duo
    beq tailDone
    ldx #partner
    ldy #1
trim:
    lda waiting,x
    bne tailDone
    lda crew,y
    ora facing,x
    sta ink
    lda runnerBase,y
    clc
    adc #22
    sta pattern
    jsr indexedTail
    lda shot,x
    beq :+
    set ink,3
    lda shotX,x
    sta sx
    lda shotY,x
    sta sy
    lda #16
    jsr sprite
:
    ; The solo Trash crown occupies the badge slot.
    lda duo
    bne :+
    lda rush
    bne tailDone
:
    lda shield,x
    beq tailDone
    lda py,x
    sec
    sbc #19
    sta sy
    lda px,x
    clc
    adc #4
    sta sx
    ldy shield,x
    lda badgeInk-1,y
    sta ink
    lda formBadge-1,y
    jmp sprite
formBadge: .byte 138,222,223,186,187
badgeInk: .byte 2,1,2,1,1
tailDone:
    rts
objectsNear:
    jsr objects
    lda oam
    sta crowdEnd
    jsr findNote
    jsr checkpointFlag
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
    jsr costume
    lda px
    sta sx
    lda py
    sec
    sbc #9
    sta sy
    lda duo
    beq soloTint
    ; Keep both runners recognizable even with both shields up.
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
    ; Flash the palette on a hit. Neither runner disappears during
    ; spawn protection or while moving through a dense wave.
    ldx immune
    beq :+
    pha
    txa
    and #7
    tax
    pla
    cpx #2
    bcs :+
    eor #2
:
    ora facing
    sta ink
    ; Share the ears between all poses. The two lower rows change
    ; together on a burger or during the shared trash rush.
    ldx player
    ldy crew,x
    lda runnerBase,x
    clc
    adc #8
    sta pattern
    lda shield
    ora rush
    beq normalSize
    lda anim
    and strideMask,y
    beq :+
    lda #2
:
    ldy #6
    bne splitPose
normalSize:
    lda ground
    beq flying
    lda vx
    bne running
    lda beat
    and idleMask,y
    beq resting
    ; Crumbs nods, Pop Top hops, Lint rises, Zip Tie crouches.
    lda sy
    clc
    adc idleLift,y
    sta sy
    lda #14
    ldy #4
    bne splitPose
resting:
    lda #12
    bne pose
flying:
    jsr inWater
    bcc leapPose
    lda anim
    and #8
    bne leapPose
    lda #18
    bne movingPose
leapPose:
    lda #20
    bne movingPose
running:
    lda anim
    and strideMask,y
    beq extended
    lda #18
    bne movingPose
extended:
    cpy #3
    bne :+
    ; Lean into the fast stride without changing the collision box.
    lda facing
    bne leanLeft
    inc sx
    bne :+
leanLeft:
    lda sx
    beq :+
    dec sx
:
    lda #16
movingPose:
    ldx player
pose:
    clc
    adc runnerBase,x
    pha
    ldx #2
    jsr rows
    jmp drawJacket
splitPose:
    clc
    adc runnerBase,x
    pha
    tya
    clc
    adc runnerBase,x
    pha
    ldx #1
    jsr rows
    pla
    sta pattern
    ldx #1
    jsr rows
drawJacket:
    pla
    sta pattern
    lda px
    sta sx
    ; Keep both feet planted during a head nod.
    ldx player
    ldy crew,x
    cpy #1
    beq feet
    cpy #2
    beq feet
    lda py
    clc
    adc #7
    sta sy
feet:
    ldx #1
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
idleLift: .byte 1,<-2,<-2,1
idleMask: .byte 4,1,4,2
strideMask: .byte 8,8,8,4

objects:
    lda cam
    sta actor
    lda #0
    sec
    sbc fine
    sta origin
    set count,16
objectLoop:
    lda count
    cmp splitColumn
    bne :+
    lda oam
    sta crowdSplit
:
    lda origin
    cmp #241
    bcs skip
    ldx actor
    lda $380,x
    bne skip
    ; Column metadata is byte 15 of each packed sixteen-byte column.
    lda objectLow,x
    sta ptr
    lda objectPage,x
    clc
    adc map+1
    sta ptr+1
    ldy #0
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
    ; Emit a 16-pixel row together. Leave entry 63 unused just as
    ; sprite does, so advancing the OAM byte offset cannot wrap.
    ldy oam
row:
    cpy #248
    bcs rowsDone
    lda sy
    sta $200,y
    sta $204,y
    adc #8
    sta sy
    lda ink
    sta $202,y
    sta $206,y
    and #64
    beq :+
    lda pattern
    ora #1
    bne rowTiles
:
    lda pattern
rowTiles:
    sta $201,y
    eor #1
    sta $205,y
    inc pattern
    inc pattern
    lda sx
    sta $203,y
    clc
    adc #8
    sta $207,y
    tya
    clc
    adc #8
    tay
    dex
    bne row
rowsDone:
    sty oam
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

; Tap B on solid ground to launch a single bouncing soda bubble.
fire:
    lda shot
    bne travel
    lda ground
    beq quiet
    lda shield
    cmp #sodaForm
    bne quiet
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
    set shotVY,0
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
    ldx #0
indexedTail:
    lda px,x
    ldy facing,x
    bne leftTail
    cmp #4
    bcc noTail
    sec
    sbc #4
    jmp indexedPos
leftTail:
    clc
    adc #12
    bcs noTail
    bcc indexedPos
tailPos:
    ldx #0
indexedPos:
    sta sx
    ; Lint fans her tail up behind her while gliding.
    lda ink
    and #3
    cmp #2
    bne wag
    lda vy,x
    cmp #12
    bne wag
    lda anim
    and #2
    sec
    sbc #6
    jmp tailHeight
wag:
    lda anim
    lsr
    lsr
    lsr
    and #3
tailHeight:
    clc
    adc py,x
    sec
    sbc #2
    sta sy
    lda pattern
    jsr sprite
    lda sy
    clc
    adc #8
    sta sy
    inc pattern
    lda pattern
    jsr sprite
noTail:
    rts

.include "scanlines.s"
