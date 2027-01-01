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
    sta storyRun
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
    jmp chooseRun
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
    ; Prevent a demo burger, cookies or checkpoint leaking into play.
    jsr resetTitle
    set mode,0
    jmp chooseRun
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
    set sy,145
    set ink,3
    set sx,20
    lda #138
    jsr sprite
    set sx,228
    lda #138
    jsr sprite
    ldx duo
    lda menuX,x
    sta sx
    set ink,0
    set sy,166
    jsr runner
    lda duo
    beq snackDance
    set sx,216
    set sy,166
    set ink,65
    jsr runner
snackOffset = 0
furPalette = 2
smile = 41
stepA = 42
stepB = 43
snackLeap = 44
.include "snack.s"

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
menuX: .byte 24,156
