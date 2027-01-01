; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; R6 holds the current map, pause text, palette, attributes and ending.
; R7 holds one of nine shared soundtracks. The engine stays in fixed PRG.
biome = $8a20
banks:
    ldy stage
    set $8000,6
    tya
    sta $8001
    set $8000,7
    lda biome
    ora #32
    sta $8001
    tya
    lsr
    lsr
    sta realm
    tya
    and #3
    sta course
    ldy biome
    set $8000,0
    lda $8a21  ; Scenery page, including district landmarks.
    sta $8001
    clc
    adc #2
    ldx section
    cpx #6
    bcs :+
    lda $8a22  ; Street goals share the landmarks above tile 31.
:
    ldx #1
    stx $8000
    sta $8001
    set $8000,2
    set $8001,4
    set $8000,3
    set $8001,5
    set $8000,4
    set $8001,32
    set $8000,5
    lda section
    cmp #7
    beq guardianBank
    lda animals,y
    bne selectBank
guardianBank:
    ; Compact co-op sprites replace pickup art in the arena.
    set $8000,3
    set $8001,6
    set $8000,5
    ldy realm
    lda guardianArt,y
selectBank:
    sta $8001
    rts

animals: .byte 40,40,40,40,58,40,40,59,59
guardianArt: .byte 33,34,64,65,66,67,68,35
entrance: .incbin "entrance"
finish: .incbin "finish"
denHeight: .incbin "height"

; Slide the 64-column RAM window without reloading the PPU. Preserve
; spent blocks and picked-up actors in the overlap ahead of the camera.
rollWindow:
    set cam,0
    inc section
    ldx #0
:
    lda $340,x
    sta $300,x
    lda $3c0,x
    sta $380,x
    lda $540,x
    sta $500,x
    lda $5c0,x
    sta $580,x
    lda #0
    sta $340,x
    sta $3c0,x
    sta $540,x
    sta $5c0,x
    inx
    cpx #64
    bne :-
mapWindow:
    lda section
    clc
    adc #$8c
    sta attrs+1
    lda section
    asl
    asl
    ora #$80
    sta map+1
    rts

; A is the raccoon's left edge in local columns.
route:
    ldx section
    cpx #0
    beq secret
    cpx #1
    beq exitGate
    cpx #6
    beq returnGate
stay:
    rts
secret:
    cmp #64
    bcc checkBoard
    ldx checkpoint
    bne stay
    set checkpoint,1
    lda lives
    sta startLives
    lda gems
    sta startCookies
    inc evFlag
    set fx,121
    rts
checkBoard:
    ldy stage
    sec
    sbc entrance,y
    clc
    adc #1
    cmp #3
    bcs stay
    lda py
    cmp denHeight,y
    bne stay
    lda ground
    beq stay
    inc onBoard
    lda input
    and #32
    beq stay
    inc evDen
    set section,6
    jsr loadRoom
    set fx,73
    rts
returnGate:
    cmp #42
    bcc stay
    lda lives
    cmp #9
    bcs :+
    inc lives
:
    lda #1
    sta checkpoint
    jsr finishDen
    set fx,145
    rts
exitGate:
    ldy stage
    cmp finish,y
    bcc stay
    lda course
    cmp #3
    beq arena
    jmp clear
arena:
    lda #7
    sta checkpoint
    jmp start

.include "goals.s"
