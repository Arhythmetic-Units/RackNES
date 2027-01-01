; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Static cookies live in the nametable. Queue their original address once
; on collection or first attraction, even when both players share a room.
eraseCount = $448
eraseHigh = $449
eraseLow = $451
eraseCookie:
    lda actor
    jsr address
    ldy #15
    lda (ptr),y
    and #15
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

flushCookies:
    ldx eraseCount
    beq flushed
    set $2000,4
    lda #0
wipeCookie:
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
    bne wipeCookie
flushed:
    rts
