; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Shared 128-frame title chase. Both games map the mascot into R2 and
; switch its pose in vertical blank using the same pulse as the OAM pass.
snackDance:
    ; The snack goes first in OAM so it passes in front of the smile.
    jsr snack
    ; Omit the empty left column and the space above the tail.
    ; Six face sprites plus two cookie sprites fill a scanline exactly.
    jsr snackFrame
    lda heights,x
    sta sy
    lda stride,x
    sta origin
    set ink,furPalette
    ldx #0
snackRow:
    lda origin
    sta sx
snackTile:
    txa
    and #7
    beq skipTile
    cpx #24
    bcs drawTile
    cmp #2
    bcc skipTile
drawTile:
    txa
    jsr sprite
skipTile:
    lda sx
    clc
    adc #8
    sta sx
    inx
    txa
    and #7
    bne snackTile
    lda sy
    clc
    adc #8
    sta sy
    cpx #48
    bne snackRow
    rts

snack:
    jsr snackFrame
    lda heights,x
    clc
    adc #8
    sta sy
    lda pulse
    and #127
    cmp #80
    bcs happy
    sta temp
    lda #216
    sec
    sbc temp
    sta sx
    set ink,3
    lda temp
    cmp #64
    bcc whole
    ; The last morsel fits between the tail and the six body tiles.
    lda sy
    clc
    adc #13
    sta sy
    lda #136
    jmp sprite
whole:
    set pattern,218
    ldx #2
    jmp rows
happy:
    ; A little heart floats away after the bite.
    cmp #108
    bcs snackDone
    sec
    sbc #80
    lsr
    lsr
    sta temp
    lda #13+snackOffset
    sec
    sbc temp
    sta sy
    set sx,156
    set ink,1
    set pattern,48
    ldx #2
    jmp rows
snackDone:
    rts
snackFrame:
    lda pulse
    and #127
    lsr
    lsr
    tax
    rts
poses:
.repeat 4
.byte stepA,stepA,stepB,stepB
.endrepeat
.byte snackLeap,snackLeap,snackLeap,snackLeap,snackLeap,snackLeap,stepB,smile
.byte smile,smile,smile,smile,stepB,stepB,stepA,stepA
heights:
.repeat 16
.byte snackOffset+15
.endrepeat
.byte snackOffset+10,snackOffset+7,snackOffset+5,snackOffset+4,snackOffset+5,snackOffset+9
.repeat 10
.byte snackOffset+15
.endrepeat
stride:
.byte 88,88,89,89,90,90,91,91,92,92,93,93,94,94,95,95
.byte 96,97,98,99,100,100,100,100,100,100,100,100,97,94,91,89
