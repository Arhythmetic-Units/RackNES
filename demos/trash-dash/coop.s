; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Working registers always belong to the current raccoon. The partner's
; private fields live 128 bytes higher in zero page. Terrain, loot, boss
; timers and the camera belong to the team and only advance once per tick.
.macro exchange field
    lda field
    ldx field+partner
    stx field
    sta field+partner
.endmacro
switchHero:
    .repeat 8,i
        exchange px+i
    .endrepeat
    exchange shield
    exchange immune
    exchange jumpbuf
    exchange shot
    exchange shotX
    exchange shotY
    exchange shotVY
    exchange spring
    exchange extraJump
    exchange dashed
    exchange dash
    exchange dashDir
    exchange waiting
    lda player
    eor #1
    sta player
    tax
    lda pad,x
    sta input
    lda press,x
    sta edge
    rts

teamStep:
    jsr tickClock
    inc anim
    lda rush
    beq :+
    dec rush
:
    set roomChanged,0
    jsr moveHero
    lda roomChanged
    bne doneTeam
    lda duo
    beq encounter
    jsr switchHero
    jsr moveHero
    lda roomChanged
    bne doneTeam
    jsr switchHero
encounter:
    lda section
    cmp #7
    bne doneTeam
    jsr bossStep
    lda duo
    beq doneTeam
    lda roomChanged
    bne doneTeam
    lda mode
    cmp #1
    bne doneTeam
    jsr switchHero
    jsr contact
    ; Either player's stomp can load the throne room. loadRoom
    ; already put both runners back in controller order.
    lda roomChanged
    bne doneTeam
    jmp switchHero
doneTeam:
    rts

moveHero:
    lda waiting
    bne :+
    jmp activeHero
:
    ; Rejoin on the next safe landing, never above an open pit.
    dec waiting
    bne doneTeam
    jsr inWater
    bcs rejoin
    lda ground+partner
    cmp #5
    beq rejoin
    inc waiting
    rts
rejoin:
    .repeat 8,i
        lda px+partner+i
        sta px+i
    .endrepeat
    ; Prefer a clear spot beside the partner. On narrow ledges, use
    ; their exact footing instead of spawning inside a wall or pit.
    lda px
    cmp #30
    bcc sameLedge
    sec
    sbc #24
    sta probeX
    lda py
    sta probeY
    jsr checkSpace
    bcs sameLedge
    lda py
    clc
    adc #15
    sta probeY
    jsr checkSpace
    bcs sameLedge
    inc probeY
    jsr solid
    bcc sameLedge
    lda probeX
    sta px
sameLedge:
    set immune,64
    set extraJump,0
    set dashed,0
    set spring,0
    set jumpbuf,0
    jsr homeSpark
    rts
checkSpace:
    jsr solid
    bcs occupied
    lda probeX
    clc
    adc #15
    sta probeX
    jsr solid
    php
    lda probeX
    sec
    sbc #15
    sta probeX
    plp
occupied:
    rts
activeHero:
    jsr powers
    jsr physics
    lda roomChanged
    ora waiting
    bne noFire
    lda section
    cmp #7
    beq noFire
    jmp fire
noFire:
    rts

; Keep the lead runner near the middle. A trailing player crossing the
; left edge gets a free ride back instead of being pushed through solids.
pan:
    lda duo
    beq panFine
    lda waiting+partner
    bne panFine
    lda px+partner
    bne behind
    set waiting+partner,12
    set dash+partner,0
    set shot+partner,0
    jmp panFine
behind:
    dec px+partner
panFine:
    inc fine
    rts

homeSpark:
    lda px
    sta sx
    lda py
    sta sy
    jmp sparkle

; A knockout costs a team life only if nobody is left standing.
die:
    ldx player
    inc evKO,x
    lda duo
    beq wipe
    lda waiting+partner
    bne wipe
    set waiting,80
    set shot,0
    set dash,0
    set shield,0
    set fx,97
    jmp homeSpark
wipe:
    set mode,3
    set timer,72
    set fx,169
    rts
