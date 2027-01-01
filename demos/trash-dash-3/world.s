; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; R6 selects a triple of 128-column runs. R7 alternates score and logic.
banks:
    ldy stage
    lda realms,y
    sta realm
    lda courses,y
    sta course
    set $8000,6
    lda section
    cmp #6
    bcc streetBank
    bne :+
    jmp selectDen
:
    set $8001,33
    lda #$8a
    ; Keep street code aligned for frame-exact replays.
    nop
    nop
    nop
    bne storeBase
streetBank:
    lda levelBanks,y
    sta $8001
    lda offsets,y
storeBase:
    sta mapBase
    set $8000,0
    lda scenery,y
    sta $8001
    ora #2
    ldx #1
    stx $8000
    sta $8001
    jsr sharedSprites
    ; Replace the map markers with the street pickups.
    set $8000,2
    set $8001,6
    jsr dressBand
    ldy stage
    lda section
    cmp #7
    beq guardianBank
    lda realm
    ora #8
    sta $8001
    lda water,y
    beq :+
    set $8001,58
:
    rts
guardianBank:
    lda guardians,y
    cmp #$4c
    beq winged
    cmp #$4b
    beq grounded
    ldx realm
    lda styles,x
    sta bossKind
    lda duo
    bne teamPage
    txa
    clc
    adc #248
    sta $8001
    rts
winged:
    set bossKind,1
    ldx #9
    lda duo
    bne teamPage
    set $8001,34
    rts
grounded:
    set bossKind,0
    ldx #8
    lda duo
    bne teamPage
    set $8001,33
    rts
teamPage:
    lda teamPages,x
    sta $8001
    rts
teamPages: .incbin "teamPages"
; Select one page for both pads, even when they choose the same runner.
; The lower character index takes the first slot. Duplicate Zip Ties use
; the upper slot of the Crumbs / Zip Tie page.
runnerBase = $4bc
duets: .incbin "duets"
dressBand:
    lda crew
    asl
    asl
    ora crew+1
    tax
    set $8000,3
    lda duets,x
    sta $8001
    ldx #1
:
    txa
    eor #1
    tay
    lda crew,x
    cmp #3
    beq upperSlot
    cmp crew,y
    beq lowerSlot
    bcs upperSlot
lowerSlot:
    lda #68
    bne storeSlot
upperSlot:
    lda #96
storeSlot:
    sta runnerBase,x
    dex
    bpl :-
    set $8000,5
    rts
sharedSprites:
    set $8000,2
    set $8001,4
    set $8000,3
    set $8001,5
    set $8000,4
    set $8001,32
    set $8000,5
    set $8001,40
    rts
styles: .byte 1,0,2,0,1,2,0,1
guardians: .incbin "bosses"
levelBanks: .incbin "banks"
offsets: .incbin "offsets"
realms: .incbin "realms"
courses: .incbin "courses"
water: .incbin "water"
goals: .incbin "goals"
docks: .incbin "docks"
entrance: .incbin "entrance"

; Slide the 64-column RAM window without reloading the PPU. Preserve
; spent blocks and picked-up actors in the overlap ahead of the camera.
rollWindow:
    set cam,0
    inc section
    ldx #0
:
    lda $6c0,x
    sta $680,x
    lda #0
    sta $6c0,x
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
    lda mapBase
    sta map+1
    clc
    adc #8
    sta attrs+1
    lda section
    cmp #1
    bne :+
    inc attrs+1
    lda mapBase
    clc
    adc #4
    sta map+1
:
    rts

; A is the raccoon's left edge in local columns.
worldX = $4a0
route:
    sta worldX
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
    lda docks,y
    beq stay
    lda worldX
    sec
    sbc entrance,y
    clc
    adc #1
    cmp #3
    bcs stay
    lda py
    cmp #128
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
    cmp #46
    bcc stay
    lda guardians,y
    bne arena
    jmp clear
arena:
    lda #7
    sta checkpoint
    jmp start
