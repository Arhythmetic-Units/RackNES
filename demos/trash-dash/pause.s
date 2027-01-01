; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each action is a single row of eight sprites. The counters stay in R5.
pauseMenu:
    set ink,3
.ifdef TD3
    set hudPage,110
.else
    set hudPage,24
    lda stage
    asl
    asl
    asl
    asl
    clc
    adc #56
    tax
    set sy,39
    jsr pauseRow
    set sy,49
    jsr pauseRow
.endif
    set sy,70
    ldx #40
    jsr pauseRow
    set sy,88
    ldx #0
    jsr pauseRow
    set sy,100
    lda muted
    beq :+
    ldx #16
:
    jsr pauseRow
    set sy,112
    lda duo
    bne :+
    ldx #24
    jsr pauseRow
    set sy,124
:
    ldx #32
    jsr pauseRow
    set sy,162
    ldx #48
pauseRow:
    set sx,96
    set count,8
:
    lda pauseTiles,x
    beq :+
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
pauseTiles:
.incbin "pause"
