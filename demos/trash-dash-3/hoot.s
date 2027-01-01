; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; The Hootermatic uses three passes through the same ship checkpoint.
; loadRoom restores both runners and their shields. A lost life or solo
; retry resumes this phase. Boarding from the map starts with the cab.
.segment "AI"
shipPhase:
    lda switchPhase
    bne :+
    inc switchPhase
:
    set switchAge,0
    lda switchPhase
    cmp #1
    bne :+
    set bossY,48
    rts
:
    set goalsFlag,0
    lda switchPhase
    cmp #3
    beq deckInit
    ; Reveal the crowned owl after the cab splits. The co-op
    ; page is three tiles wide so the warnings still fit both faces.
    set $8000,5
    lda duo
    beq :+
    lda teamPages+9
    bne selectOwl
:
    lda #34
selectOwl:
    sta $8001
    set bossHP,2
    set bossPhase,2
    rts
deckInit:
    set bossHP,0
    rts

; The cab is armored. Return three loads with the gold counter.
; Its claw commits to the marked lane, even when the cab moves on.
cabAttack:
    set bossY,48
    jsr markLane
    lda hazardTile
    cmp #25
    bne :+
    set hazardTile,215
:
    jmp contact

; Break two seams first. The rest of the deck falls away from the
; left, one column per ten ticks after a short head start. Never erase
; the landing. Both players see and collide with the same missing tiles.
fallingDeck:
    lda switchAge
    bne :+
    ; The arena never scrolls or spawns street pickups. After the initial
    ; PPU upload, use its two cleared actor arrays as a writable copy of
    ; the 16 visible floor columns. Keep the ordinary solid probes intact.
    set map+1,3
    ldx #0
    lda #1
deckFloor:
    sta $30d,x
    sta $30e,x
    txa
    clc
    adc #16
    tax
    lda #1
    bcc deckFloor
    lda #0
:
    cmp #170
    bcs escapeContact
    inc switchAge
    cmp #4
    bcs peelDeck
    tax
    lda gaps,x
    jmp collapse
peelDeck:
    cmp #40
    bcc escapeContact
    sbc #40
    ldx #0
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    cmp #0
    bne escapeContact
    txa
collapse:
    sta actor
    asl
    asl
    asl
    asl
    tax
    lda $30d,x
    beq escapeContact
    lda #0
    sta $30d,x
    sta $30e,x
    lda #13
    jsr eraseTile
    lda #14
    jsr eraseTile
    set fx,49
escapeContact:
    lda waiting
    bne notHome
    lda px
    cmp #208
    bcc notHome
    lda py
    cmp #192
    bne notHome
    lda ground
    beq notHome
    jmp clear
notHome:
    rts
gaps: .byte 5,6,10,11

; A very square owl tumbles out as the runners sprint to the right.
drawEscape:
    set ink,3
    set sx,216
    set sy,156
    lda #219
    jsr sprite
    lda #219
    jsr nextSprite
    lda switchAge
    cmp #80
    bcs notHome
    asl
    clc
    adc #56
    sta sy
    set sx,108
    lda #220
    jsr sprite
    lda #221
    jsr nextSprite
    set sx,108
    lda sy
    clc
    adc #8
    sta sy
    lda #222
    jsr sprite
    lda #223
    jmp nextSprite

; R5 keeps the digits and replaces the street counter icons with a
; short action label for this phase. Select still shows the clock.
shipHUD:
    set sy,14
    set sx,108
    ldx #212
    lda switchPhase
    cmp #3
    bne :+
    ldx #216
:
    txa
    jsr sprite
    inx
    txa
    jsr nextSprite
    inx
    txa
    jsr nextSprite
    lda switchPhase
    cmp #1
    beq shipHP
    inx
    txa
    jsr nextSprite
    lda switchPhase
    cmp #3
    bne shipHP
    lda #219
    jmp nextSprite
shipHP:
    set sy,10
    set sx,144
    lda bossHP
    jmp digit
.segment "CODE"
