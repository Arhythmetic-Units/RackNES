; A shield changes the silhouette, never the collision probes. The four
; poses arrive as tile IDs 96, 102, 108 and 114 with X = 3 rows.
heroBody:
    lda shield
    bne mushroomBody
    jmp rows
mushroomBody:
    lda duo
    beq wideBody
    lda section
    cmp #7
    bne wideBody
    ; Both raccoons must fit beside a four-sprite-wide boss.
    lda pattern
    sec
    sbc #28
    sta pattern
    jmp rows
wideBody:
    lda pattern
    sec
    sbc #96
    sta temp
    lsr
    clc
    adc temp
    adc #32
    sta pattern
    lda px
    sec
    sbc #4
    bcs :+
    lda #0
:
    sta temp
wideRow:
    lda temp
    sta sx
    lda facing
    beq normalRow
    lda pattern
    clc
    adc #2
    jsr sprite
    lda pattern
    clc
    adc #1
    jsr nextSprite
    lda pattern
    jmp endRow
normalRow:
    lda pattern
    jsr sprite
    lda pattern
    clc
    adc #1
    jsr nextSprite
    lda pattern
    clc
    adc #2
endRow:
    jsr nextSprite
    lda pattern
    clc
    adc #3
    sta pattern
    lda sy
    clc
    adc #8
    sta sy
    dex
    bne wideRow
    rts

; Move the striped tail out from behind the new belly.
heroTail:
    lda shield
    bne wideTail
    jmp tail
wideTail:
    lda px
    ldx facing
    bne tailRight
    sec
    sbc #8
    bcc tailOffscreen
    jmp tailPos
tailRight:
    clc
    adc #16
    bcs tailOffscreen
    jmp tailPos
tailOffscreen:
    rts
