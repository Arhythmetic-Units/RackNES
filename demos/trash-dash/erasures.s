; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Both players can smash a board in one frame, even while scrolling.
; Queue up to two blocks plus a cookie from each visible column.
eraseHigh = $448
; Classic has only the two boards. Leave room for more entries in TD3.
.ifdef TD3
eraseLow = $45a
.else
eraseLow = $44a
.endif
eraseBoard:
    stx actor
    lda #9
    .ifdef TD3
    bne eraseTile
eraseCookie:
    lda actor
    jsr address
    ldy #15
    lda (ptr),y
    and #15
    .endif
eraseTile:
    ldx eraseCount
    pha
    lsr
    lsr
    ora #$20
    sta eraseHigh,x
    lda actor
    and #16
    lsr
    lsr
    ora eraseHigh,x
    sta eraseHigh,x
    pla
    ror
    ror
    ror
    and #$c0
    sta eraseLow,x
    lda actor
    and #15
    asl
    ora eraseLow,x
    sta eraseLow,x
    inc eraseCount
    rts

flushErasures:
    ldx eraseCount
    beq flushed
    set $2000,4
    lda #0
wipeTile:
    dex
    ldy eraseHigh,x
    sty $2006
    ldy eraseLow,x
    sty $2006
    sta $2007
    sta $2007
    ldy eraseHigh,x
    sty $2006
    ldy eraseLow,x
    iny
    sty $2006
    sta $2007
    sta $2007
    cpx #0
    bne wipeTile
flushed:
    rts
