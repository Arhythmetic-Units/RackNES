; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Thirty-two bins per scale. The Genie pitch always follows X, even muted.
note:
    lsr
    lsr
    lsr
    sta temp
    lda key
    asl
    asl
    asl
    asl
    asl
    ora temp
    tay
    lda notes,y
    clc
    adc tonic
    rts

sound:
    lda mode
    cmp #2
    bcc audible
    lda #0
    sta $4015
    sta level
    rts
audible:
    lda $4015
    and #16
    ora #15
    sta $4015
    lda changed
    bne :+
    jmp fade
:
    lda mode
    bne play
    lda active
    cmp #1
    beq play
    lda rate
    beq play
    lda steps
    and #7
    cmp #1
    beq play
    lda eventA
    ora eventB
    beq fade
play:
    lda #11
    sta level
    ldx #0
    stx voice
tone:
    ldy voice
    lda vx,y
    ldy mode
    bne lab
    jsr note
    sec
    sbc #36
    tay
    lda periods,y
    sta $4002,x
    lda periods+320,y
    jmp high
lab:
    tay
    lda periods+64,y
    sta $4002,x
    lda periods+384,y
high:
    ora #$f8
    sta $4003,x
    inc voice
    txa
    clc
    adc #4
    tax
    cpx #12
    bne tone
    lda #$ff
    sta $4008
    lda eventB
    beq :+
    lda #$14
    sta $400c
    lda vw
    and #15
    sta $400e
    lda #$28
    sta $400f
:
    lda eventA
    beq fade
    lda #15
    sta $4015
    lda #10
    sta $4010
    lda #$f0
    sta $4012
    lda #20
    sta $4013
    lda #31
    sta $4015
fade:
    lda level
    beq quiet
    dec level
    bne volume
quiet:
    lda #$80
    sta $4008
    sta $400b
volume:
    lda level
    ora #$70
    sta $4000
    lda level
    lsr
    ora #$b0
    sta $4004
    rts
notes: .incbin "notes"
periods: .incbin "periods"
