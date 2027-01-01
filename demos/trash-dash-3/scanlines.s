; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Plan the next DMA after collisions. Preserve input and collision order
; even when a different column gets first pick of the remaining slots.
.segment "AI"
crowdStart = $4b7
crowdSplit = $4b8
crowdEnd = $4b9
splitColumn = $4ba
hudEnd = $4bb
; Scratch only during this leaf pass. The 6502 stack grows down from
; $1ff. Leave 16 bytes. Draw and fitRange need four return bytes total,
; and the horizon IRQ uses four more including its accumulator save.
occupancy = $100
budgetSprites:
    lda #120                    ; bit 7 lights up at eight sprites
    ldx #15
:
    .repeat 15, i
        sta occupancy+16*i,x
    .endrepeat
    dex
    bpl :-
    ldy hudEnd
    lda crowdStart
    jsr fitRange
    ; Rotate the first street column, keeping each actor's rows together.
    ; Both runners precede the crowd, tails and bursts always come last.
    ldy crowdSplit
    lda crowdEnd
    jsr fitRange
    ldy crowdStart
    lda crowdSplit
    jsr fitRange
    ldy crowdEnd
    lda oam
    jsr fitRange
    ; HUD rows occupy Y=10..25 only. Suppress them if a runner or
    ; projectile crosses the counters. Never reserve slots over a face.
    ldy hudEnd
    beq hideDone
    .repeat 16, i
        lda occupancy+10+i
        cmp #120
        bne hideCounters
    .endrepeat
hideDone:
    rts
hideCounters:
    lda #255
:
    dey
    dey
    dey
    dey
    sta $200,y
    bne :-
    rts
fitRange:
    sta limit
nextEntry:
    cpy limit
    beq fitted
    lda $200,y
    cmp #239
    bcs advanceEntry
    cmp #233
    bcc :+
    lda #232                    ; conservative in the bottom overscan
:
    tax
    lda occupancy,x
    .repeat 7, i
        ora occupancy+1+i,x
    .endrepeat
    bmi crowded
    .repeat 8, i
        inc occupancy+i,x
    .endrepeat
advanceEntry:
    tya
    clc
    adc #4
    tay
    jmp nextEntry
crowded:
    lda #254                    ; distinguish culls from unused slots
    sta $200,y
    bne advanceEntry
fitted:
    rts
objectLow:
    .repeat 128, i
        .byte <(16*i+15)
    .endrepeat
objectPage:
    .repeat 128, i
        .byte >(16*i)
    .endrepeat
.segment "CODE"
