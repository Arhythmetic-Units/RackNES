; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Six decimal digits MM-SS-FF, one tick per team movement update. Keep
; the clock outside both player windows and the room loader's scratch.
courseTime = $660
resetClock:
    ldx #5
    lda #0
:
    sta courseTime,x
    dex
    bpl :-
    rts

tickClock:
    ldx #5
:
    inc courseTime,x
    lda courseTime,x
    cmp radix,x
    bcc clockDone
    lda #0
    sta courseTime,x
    dex
    bpl :-
    ; Saturate at 99-59-59. A long session must not look like a record.
    ldx #5
:
    lda radix,x
    sec
    sbc #1
    sta courseTime,x
    dex
    bpl :-
clockDone:
    rts
radix: .byte 10,10,6,10,6,10

; Reuse the eight tall HUD positions. The last pair counts updates
; within the second, so a one-frame improvement is visible.
raceHUD:
    set sy,10
    set sx,89
    set ink,3
    ldx #0
:
    lda courseTime,x
    jsr digit
    inx
    lda courseTime,x
    jsr digit
    inx
    cpx #6
    beq clockDone
    lda #212
    jsr tall
    jmp :-

; A fresh Start after the first beat skips only the remaining fanfare.
; Hold Select at the end to inspect the result without leaving the course.
clearWait:
    lda pad
    and #4
    bne clockDone
    lda press
    and #8
    beq countDown
    lda timer
.ifdef TD3
    cmp #49
.else
    cmp #80
.endif
    bcs countDown
    set timer,1
countDown:
    dec timer
    rts
