; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Jump for the top of the flagpole. Rank is latched once for both players.
prize = $4b6
finishPrize:
    ldx #5
    lda section
    cmp #7
    beq earned
    lda py
    cmp #97
    bcc earned
    ldx #3
    cmp #145
    bcc earned
    ldx #1
earned:
    stx prize
:
    jsr collect
    dex
    bne :-
    rts

; The pole is painted at world column 64. Its pennant goes from
; gray at the base to red at the finial when either runner passes.
checkpointFlag:
    lda section
    bne noFlag
    lda #64
    sec
    sbc cam
    cmp #16
    bcs noFlag
    asl
    asl
    asl
    asl
    sec
    sbc fine
    bcc noFlag
    clc
    adc #8
    sta sx
    ldx checkpoint
    stx ink
    lda flagHeight,x
    sta sy
    lda #35
    jmp sprite
noFlag:
    rts
flagHeight: .byte 174,149

; Slide first. A 56-line panel and a 24-line runner fit one third
; of a frame. At least one of the three lanes is free, even in co-op.
finishLane:
    jsr slidePole
    lda duo
    beq :+
    jsr switchHero
    jsr slidePole
    jsr switchHero
    lda py+partner
    cmp #73
    bcc checkMiddle
:
    lda py
    cmp #73
    bcc checkMiddle
    set sy,8
    rts
checkMiddle:
    lda py
    jsr inMiddle
    bcc lowerLane
    lda duo
    beq :+
    lda py+partner
    jsr inMiddle
    bcc lowerLane
:
    set sy,88
    rts
lowerLane:
    set sy,168
    rts
inMiddle:
    sec
    sbc #73
    cmp #80
    rts

; cardRows leaves sy immediately below the control strip.
streetPrize:
    set sx,128
    lda prize
    jsr digit
    lda sy
    clc
    adc #4
    sta sy
    set sx,117
    lda #136
    jsr sprite
    ldy stage
    lda notes,y
    cmp #7
    bne :+
    set sx,143
    lda #34
    jsr sprite
:
    jsr heroSprites
    lda duo
    beq :+
    jsr switchHero
    jsr heroSprites
    jsr switchHero
:
    jmp drawTails

; Only the player touching the pole slides. The partner may still
; be on a high platform and the captains have no pole in their rooms.
slidePole:
    lda section
    cmp #1
    bne offPole
    lda px
    clc
    adc fine
    lsr
    lsr
    lsr
    lsr
    clc
    adc cam
    cmp #46
    bcc offPole
    lda py
    clc
    adc #4
    cmp #192
    bcc sliding
    set ground,4
    set vx,0
    lda #192
sliding:
    sta py
offPole:
    rts

; R3 page 91 is shared by the jukebox and endings.
bow:
    lda danceStart,x
    sta pattern
    txa
    asl
    asl
    eor pulse
    and #8
    beq :+
    lda pattern
    clc
    adc #6
    sta pattern
:
    ldx #3
    jmp rows
danceStart: .byte 64,76,88,100
footlights: .byte 49,91,145,187

; Stars are shared by both players and survive retries.
; Keep them outside of the per-room actor windows.
notes = $790
.segment "AI"
noteX: .incbin "noteX"
noteY: .incbin "noteY"
noteBit: .byte 1,2,4
findNote:
    lda mode
    cmp #1
    bne noteDone
    lda section
    cmp #2
    bcs noteDone
    ldy stage
    ldx #0
    lda section
    beq firstHalf
    ldx #2
    lda noteX+198,y
    sec
    sbc #64
    jmp locateNote
firstHalf:
    lda cam
    cmp #28
    bcc :+
    inx
    lda noteX+99,y
    jmp locateNote
:
    lda noteX,y
locateNote:
    sec
    sbc cam
    cmp #16
    bcs noteDone
    asl
    asl
    asl
    asl
    sec
    sbc fine
    bcc noteDone
    adc #3
    sta sx
    lda notes,y
    and noteBit,x
    bne noteDone
    lda noteY,y
    cpx #0
    beq noteHeight
    lda noteY+99,y
    cpx #1
    beq noteHeight
    lda noteY+198,y
noteHeight:
    sta sy
    lda anim
    and #16
    beq :+
    dec sy
    dec sy
:
    ldy #0
    jsr touchNote
    bcs pocket
    lda duo
    beq offerNote
    ldy #partner
    jsr touchNote
    bcs pocket
offerNote:
    set ink,3
    lda #34
    jmp sprite
noteDone:
    rts
touchNote:
    lda waiting,y
    bne missedNote
    lda sx
    sec
    sbc px,y
    clc
    adc #9
    cmp #27
    bcs missedNote
    lda sy
    sec
    sbc py,y
    clc
    adc #14
    cmp #31
    bcs missedNote
    sec
    rts
missedNote:
    clc
    rts
pocket:
    ldy stage
    lda notes,y
    ora noteBit,x
    sta notes,y
    cmp #7
    bne singleNote
    lda lives
    cmp #9
    bcs :+
    inc lives
:
    set fx,145
    jmp sparkle
singleNote:
    set fx,121
    jmp sparkle
.segment "CODE"
