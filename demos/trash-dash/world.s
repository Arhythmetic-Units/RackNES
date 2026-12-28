; MMC3: $8000..$9fff stores columns, $a000..$a7ff attributes,
; $a800..$abff the score. Engine and DMC remain in the fixed banks.
banks:
    ldx player
    ldy stage,x
    set $8000,6
    tya
    asl
    sta $8001
    pha
    set $8000,7
    pla
    ora #1
    sta $8001
    lda realms,y
    sta realm
    lda courses,y
    sta course
    lda scenery,y
    asl
    asl
    asl
    sta temp
    ldx #0
:
    stx $8000
    lda chrSlots,x
    clc
    adc temp
    sta $8001
    inx
    cpx #6
    bne :-
    set $8000,4
    set $8001,32
    set $8000,5
    lda realm
    clc
    adc #33
    sta $8001
    rts
chrSlots: .byte 0,2,4,5,6,7
realms: .byte 0,0,0,1,1,1,2,2,2
courses: .byte 0,1,2,0,1,2,0,1,2
entrance: .incbin "entrance"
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
    lda section
    cmp #2
    beq flag
    cmp #4
    bne mapWindow
flag:
    ldx player
    sta checkpoint,x
    lda lives,x
    sta startLives
    lda gems,x
    sta startCookies
    set fx,121
mapWindow:
    lda section
    ora #$a0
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
    cpx #1
    beq secret
    cpx #5
    beq exitGate
    cpx #6
    beq returnGate
stay:
    rts
secret:
    ldx player
    ldy stage,x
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
    lda input
    and #32
    beq stay
    set section,6
    jsr loadRoom
    set fx,73
    rts
returnGate:
    cmp #42
    bcc stay
    ldx player
    lda lives,x
    cmp #9
    bcs :+
    inc lives,x
:
    lda #2
    sta checkpoint,x
    jsr start
    set fx,145
    rts
exitGate:
    cmp #54
    bcc stay
    lda course
    cmp #2
    beq arena
    jmp clear
arena:
    ldx player
    lda #7
    sta checkpoint,x
    jmp start
