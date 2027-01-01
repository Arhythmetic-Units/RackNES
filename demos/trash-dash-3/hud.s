; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each counter occupies a pair of vertically stacked sprites.
tall:
    ; Counters and overlay text always start on a fresh OAM page.
    ldy oam
    cpy #248
    bcs tallDone
    sta $201,y
    adc #1
    sta $205,y
    lda sy
    sta $200,y
    clc
    adc #8
    sta $204,y
    lda ink
    sta $202,y
    sta $206,y
    lda sx
    sta $203,y
    sta $207,y
    clc
    adc #8
    sta sx
    tya
    clc
    adc #8
    sta oam
tallDone:
    rts
.include "../trash-dash/scoreboard.s"
.include "../trash-dash/pause.s"
.segment "AI"
promptPage = 95
.include "../trash-dash/tips.s"
.segment "CODE"
