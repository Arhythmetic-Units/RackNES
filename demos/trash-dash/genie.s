; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; CV Genie. Each input has a mailbox and a private frame copy. A connected
; continuous input is refreshed by Rack even when its value hasn't changed.
cvMail = $600
cvTrack = $610
cvPlay = $611
cvNext = $612
cvPrev = $613
cvLatch = $614
cvHold = $615
cvSpeed = $616
cvBack = $617
cvMute = $618
cvStart = $619
cvCourse = $61a
cvJump = $61b
cvAction = $61d
lastTrack = $61f

; Monotonic byte counters survive doors, retries and returns to the title.
; A wrap from 255 to zero is one event too.
evSong = $620
evStep = $621
evBeat = $622
evBar = $623
evJump = $624
evDash = $626
evLand = $628
evSpring = $62a
evCookie = $62b
evEnemy = $62c
evStomp = $62d
evBurger = $62e
evTrash = $62f
evHit = $630
evKO = $632
evLife = $634
evFlag = $635
evDen = $636
evBoss = $637
evStrike = $638
evClear = $639
evWin = $63a
evOver = $63b
evKick = $63c
evShot = $63d
evBlock = $63e
evAttack = $63f
evSnare = $640
; Form order after Burger, indexed together by the pickup routine.
evSoda = $641
evFeather = $642
evSock = $643
evMagnet = $644

; Publish after both players' passes. Never expose transient switchHero swaps.
outX = $650
outY = $652
outBig = $654
outTrack = $656
outTrash = $657
outStep = $658
outHP = $659
outCourse = $65a
outPlaying = $65b

cvRead:
    ldx #14
:
    lda cvMail,x
    sta cvTrack,x
    beq :+
    lda #0
    sta cvMail,x
:
    dex
    bpl :--
    lda cvStart
    beq :+
    lda press
    ora #8
    sta press
:
    lda mode
    cmp #1
    bne doneCV
    lda demo
    bne doneCV
    ldx #1
cvButtons:
    lda cvAction,x
    asl
    ora cvJump,x
    ora press,x
    sta press,x
    ora pad,x
    sta pad,x
    dex
    bpl cvButtons
    lda pad
    sta input
    lda press
    sta edge
doneCV:
    rts

; Use the cartridge's normal screen and bank transitions. Never switch
; music banks under the course loader, physics, or a paused game.
cvTitle:
    lda mode
    beq checkCV
    lda demo
    bne checkCV
    jmp state
checkCV:
    lda cvTrack
    cmp #trackCount+1
    bcc :+
    lda #0
    sta cvTrack
:
    cmp lastTrack
    sta lastTrack
    beq commands
    cmp #0
    beq commands
    lda cvLatch
    bne commands
    inc cvPlay
commands:
    lda cvBack
    beq :+
    lda jukebox
    beq normalState
    set jukebox,0
    jmp titleScreen
:
    lda cvPlay
    ora cvNext
    ora cvPrev
    beq normalState
    lda demo
    beq :+
    jsr titleScreen
:
    lda jukebox
    bne :+
    set track,0
:
    lda cvPlay
    beq stepTrack
    lda cvTrack
    beq launchTrack
    sec
    sbc #1
    sta track
    jmp launchTrack
stepTrack:
    lda cvNext
    beq stepBack
    inc track
    lda track
    cmp #trackCount
    bcc launchTrack
    set track,0
    beq launchTrack
stepBack:
    lda track
    bne :+
    set track,trackCount
:
    dec track
launchTrack:
    lda jukebox
    bne :+
    jmp openAtTrack
:
    jmp updateName
normalState:
    jmp state

cvPublish:
    ldx #0
    lda jukebox
    beq :+
    ldx track
    inx
:
    stx outTrack
    lda mode
    cmp #1
    beq playingCV
    ldx #11
    lda #0
:
    cpx #6
    beq :+
    sta outX,x
:
    dex
    bpl :--
    rts
playingCV:
    sta outPlaying
    lda stage
    clc
    adc #1
    sta outCourse
    lda bossHP
    sta outHP
    lda rush
    beq :+
    lda #1
:
    sta outTrash
    ldx #0
    ldy #0
publishHero:
    lda waiting,y
    bne hideHero
    lda px,y
    sta outX,x
    lda py,y
    sta outY,x
    lda shield,y
    beq :+
    lda #1
:
    sta outBig,x
    jmp nextHero
hideHero:
    lda #0
    sta outX,x
    sta outY,x
    sta outBig,x
nextHero:
    inx
    cpx #2
    beq published
    ldy #partner
    lda duo
    beq hideHero
    bne publishHero
published:
    rts

; Called only when the APU is playing a new sixteenth.
cvClock:
    tya
    and #15
    sta outStep
    inc evStep
    tya
    and #3
    bne :+
    inc evBeat
    tya
    and #15
    bne :+
    inc evBar
:
    lda (songptr+12),y
    cmp #9
    bne :+
    inc evSnare
:
    rts
