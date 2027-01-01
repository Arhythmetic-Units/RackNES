; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each counter occupies a pair of vertically stacked sprites.
tall:
    sta pattern
    jsr sprite
    lda sy
    clc
    adc #8
    sta sy
    inc pattern
    lda pattern
    jsr sprite
    lda sy
    sec
    sbc #8
    sta sy
    lda sx
    clc
    adc #8
    sta sx
    rts
.include "scoreboard.s"
.include "pause.s"
