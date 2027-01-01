; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Jump for the top of the chime. Rank is latched once for both players.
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

; Put the two bonus targets on the same column as the stage bell.
chime:
    lda section
    cmp #1
    bne quietChime
    ldy stage
    lda guardians,y
    bne quietChime
    lda #46
    sec
    sbc cam
    cmp #16
    bcs quietChime
    asl
    asl
    asl
    asl
    sec
    sbc fine
    bcc quietChime
    sta sx
    set ink,3
    set sy,95
    lda #29
    jsr sprite
    lda #14
    jsr nextSprite
    lda sx
    sec
    sbc #4
    sta sx
    set sy,143
    lda #14
    jmp sprite
quietChime:
    rts

; The band jumps onto the stage in a shower of notes. The number
; of cookies shown under the banner matches the awarded score.
curtainCall:
    set sy,52
    set ink,3
    ldy stage
    lda notes,y
    cmp #7
    bne rankBanner
    ldx #128
    bne :+
rankBanner:
    ldx #112
    lda prize
    cmp #5
    bne :+
    ldx #120
:
    jsr textRow
    lda prize
    asl
    asl
    asl
    sta temp
    lda #132
    sec
    sbc temp
    sta sx
    set sy,79
    ldx prize
:
    lda #136
    jsr sprite
    lda sx
    clc
    adc #16
    sta sx
    dex
    bne :-
    set target,3
dancers:
    lda target
    asl
    asl
    asl
    adc timer
    and #31
    tax
    lda #181
    sec
    sbc leap,x
    sta sy
    ldx target
    lda footlights,x
    sta sx
    stx ink
    jsr bow
    dec target
    bpl dancers
    ldx #11
:
    txa
    and #3
    sta ink
    lda confetti,x
    sta sx
    lda timer
    asl
    clc
    adc confetti,x
    eor #255
    ; The banner and the dancers can each fill an entire scanline.
    cmp #125
    bcs skipNote
    cmp #45
    bcc dropNote
    cmp #68
    bcc skipNote
dropNote:
    sta sy
    lda #34
    jsr sprite
skipNote:
    dex
    bpl :-
    rts
; R3 page 91 is shared by the course clear, jukebox and endings.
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
confetti: .byte 21,54,87,113,150,179,222,39,77,128,192,232

; The band's missing notes are shared by the crew and survive retries.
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
