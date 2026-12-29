; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Title and live attract mode. Keep physical controller history in old
; while feeding the same movement code the recorded Clover Run inputs.
idleLo = $480
idleHi = $481
demo = $482
demoIndex = $483
demoTime = $484
demoHeld = $485

resetTitle:
    lda #0
    sta demo
    sta idleLo
    sta idleHi
    rts

titleInput:
    lda jukebox
    beq :+
    jmp playerInput
:
    lda press
    and #2
    beq :+
    jmp openPlayer
:
    lda press
    and #4
    beq :+
    lda duo
    eor #1
    sta duo
:
    lda press
    and #9
    beq :+
    jmp newGame
:
    lda pad
    ora pad+1
    bne resetTitle
    inc idleLo
    bne :+
    inc idleHi
    lda idleHi
    cmp #2
    bcc :+
    set demo,1
    set demoTime,0
    set demoHeld,0
    set demoHeld+1,0
    ldx duo
    lda demoOffsets,x
    sta demoIndex
    jmp newGame
:
    rts

playDemo:
    lda press
    and #9
    beq :+
    ; Prevent a demo mushroom, cookies or checkpoint leaking into play.
    jsr resetTitle
    set mode,0
    jmp newGame
:
    lda press
    and #4
    beq :+
    lda duo
    eor #1
    sta duo
    jmp titleScreen
:
    lda press
    ora press+1
    bne endDemo
    lda mode
    cmp #1
    bne endDemo
    ldy demoIndex
    lda demoTime
    bne playback
    lda demoInputs,y
    beq endDemo
    sta demoTime
    tya
    clc
    adc #3
    sta demoIndex
playback:
    dec demoTime
    ldy demoIndex
    ldx #1
:
    lda demoInputs-1,y
    sta pad,x
    eor demoHeld,x
    and pad,x
    sta press,x
    lda pad,x
    sta demoHeld,x
    dey
    dex
    bpl :-
    lda pad
    sta input
    lda press
    sta edge
    jsr teamStep
    lda mode
    cmp #1
    bne endDemo
    rts
endDemo:
    jmp titleScreen

demoOffsets: .byte 0,duoInputs-demoInputs
demoInputs: .incbin "soloDemo"
duoInputs: .incbin "duoDemo"
.assert *-demoInputs < 256, error, "Demo index overflow"

; Both the menu and demo stay readable within eight sprites per scanline.
titleSprites:
    lda jukebox
    beq :+
    jmp playerSprites
:
    lda pulse
    lsr
    lsr
    lsr
    and #7
    tax
    lda bob,x
    clc
    adc #141
    sta sy
    set ink,3
    set sx,16
    jsr menuCookie
    set sx,224
    jsr menuCookie
    ldx duo
    lda menuX,x
    sta sx
    set ink,0
    set sy,166
    jsr runner
    lda duo
    beq twinkle
    set sx,216
    set sy,166
    set ink,65
    jsr runner
twinkle:
    set sy,41
    set ink,0
    set sx,102
    ldx #0
    lda pulse
    and #127
    cmp #120
    bcc :+
    inx
:
    txa
    jsr sprite
    set sx,146
    txa
    jsr sprite
    set ink,1
    set sy,53
    set sx,94
    lda #2
    jsr sprite
    set sx,154
    lda #2
    jsr sprite
    set ink,3
    lda pulse
    and #32
    beq :+
    set sx,44
    set sy,20
    lda #138
    jsr sprite
    set sx,230
    set sy,31
    lda #138
    jsr sprite
:
    rts
runner:
    lda pulse
    and #8
    beq :+
    set pattern,102
    bne runRows
:
    set pattern,108
runRows:
    ldx #3
    jmp rows
menuCookie:
    lda sy
    pha
    set pattern,218
    ldx #2
    jsr rows
    pla
    sta sy
    rts
bob: .byte 0,1,2,1,0,255,254,255
menuX: .byte 24,156
