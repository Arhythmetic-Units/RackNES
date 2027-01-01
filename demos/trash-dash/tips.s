; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Two eight-pixel lines instead of a tall counter row. Use the same
; scanline budget even with both runners and a full street of actors.
showTip:
    set hudPage,promptPage
    txa
    asl
    asl
    asl
    sta temp
    asl
    clc
    adc temp
    tax
    jsr tipLine
    set sy,18
tipLine:
    set sx,80
    set count,12
:
    lda tips,x
    cmp #' '
    beq :+
    sec
    sbc #'A'
    cmp #18
    bcc skipCan
    adc #3  ; Carry is set. Skip the four soda tiles at 158-161.
skipCan:
    clc
    adc #140
    jsr sprite
:
    lda sx
    clc
    adc #8
    sta sx
    inx
    dec count
    bne :--
    rts
tips:
.byte "    DEN     "," HOLD DOWN  "
.byte "   BURGER   "," DOWN FLOP  "
.byte "    SODA    ","  B SHOOT   "
.byte "  FEATHER   ","  A TWICE   "
.byte "  RED SOCK  "," A ON WALL  "
.byte "   MAGNET   ","  UP CLING  "
.byte "   TRASH    ","  RAM FOES  "
.assert *-tips = 7*24, error, "Expected seven pairs of twelve columns"
