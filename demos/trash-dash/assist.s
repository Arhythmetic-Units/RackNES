; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Start leaves the final score or game over. Only a team wipe offers a world retry.
; Roll back dens to the last world boundary so a repeated den counts once.
endingInput:
    lda mode
    cmp #6
    bne :+
    lda scene
    cmp #12
    bcc :+
    jmp lastDiveInput
:
    lda press
    and #8
    beq :+
    jmp titleScreen
:
    lda mode
    cmp #5
    bne noContinue
    lda press
    and #1
    beq noContinue
    lda stage
    and #$fc
    sta stage
    lda worldDens
    sta denCount
    set checkpoint,0
    set gems,0
    set lives,4
    jsr resetClock
    jmp start
noContinue:
    rts

beginRun:
    set denCount,0
    set worldDens,0
    set lives,4
    rts

; The exit commits the flag beyond this den, so a retry cannot farm it.
finishDen:
    inc denCount
    jmp start

denValue:
    set sy,158
    set sx,108
    lda denCount
    ldx #0
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    pha
    txa
    jsr digit
    pla
    jsr digit
    set sy,162
    lda #15
    jsr sprite
    set sx,132
    set sy,158
    lda #3
    jsr digit
    lda #2
    jsr digit
    lda denCount
    cmp #32
    bne doneResults
    set sx,124
    set sy,180
    lda #29
    jmp sprite
doneResults:
    rts

hintAndSparks:
    jsr sparks
    lda section
    bne doneResults
    ldy stage
    lda entrance,y
    sec
    sbc cam
    cmp #16
    bcs doneResults
    asl
    asl
    asl
    asl
    clc
    adc #4
    sec
    sbc fine
    bcc doneResults
    sta sx
    lda anim
    lsr
    lsr
    lsr
    and #3
    clc
    adc denHeight,y
    adc #33
    sta sy
    set ink,3
    lda #14
    jmp sprite

stompBounce:
    lda input
    and #1
    beq shortBounce
    set vy,$a6
    rts
shortBounce:
    set vy,$bf
    rts

; If one ear catches the last 1-3 pixels of an overhead tile, slide
; into the opening. Never correct landings or consume an intentional
; brick break. Test the far shoulder and foot before shifting the body.
verticalProbe:
    jsr solid
    bcc noCorrection
    lda dir
    bpl keepHit
    lda shield
    beq corner
    lda block
    cmp #5
    bne corner
    cpy #9
    beq keepHit
corner:
    lda probeX
    sta savedProbe
    sec
    sbc px
    cmp #2
    beq leftProbe
    lda probeX
    clc
    adc fine
    and #15
    cmp #3
    bcs keepHit
    bcc shiftLeft
leftProbe:
    lda probeX
    clc
    adc fine
    and #15
    cmp #13
    bcc keepHit
    ; Left probe touches the right edge. Move to the next column.
    eor #15
    sec
    adc px
    ldx duo
    cmp followX,x
    bcs keepHit
    sta candidateX
    clc
    adc #13
    jmp shoulder
shiftLeft:
    eor #255
    clc
    adc px
    bcc keepHit
    sta candidateX
    clc
    adc #2
shoulder:
    sta probeX
    jsr solid
    bcs blocked
    lda py
    clc
    adc #15
    sta probeY
    jsr solid
    php
    lda py
    sec
    sbc #1
    sta probeY
    plp
    bcs blocked
    lda candidateX
    sta px
    clc
    rts
blocked:
    lda savedProbe
    sta probeX
    jmp solid
keepHit:
    sec
noCorrection:
    rts
