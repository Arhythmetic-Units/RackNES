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
snackDance:
    ; The snack goes first in OAM so it passes in front of the smile.
    jsr snack
    ; Omit the empty left column and the space above the tail.
    ; Six face sprites plus two cookie sprites fill a scanline exactly.
    jsr snackFrame
    lda heights,x
    sta sy
    lda stride,x
    sta origin
    set ink,2
    ldx #0
snackRow:
    lda origin
    sta sx
snackTile:
    txa
    and #7
    beq skipTile
    cpx #24
    bcs drawTile
    cmp #2
    bcc skipTile
drawTile:
    txa
    jsr sprite
skipTile:
    lda sx
    clc
    adc #8
    sta sx
    inx
    txa
    and #7
    bne snackTile
    lda sy
    clc
    adc #8
    sta sy
    cpx #48
    bne snackRow
    rts

snack:
    jsr snackFrame
    lda heights,x
    clc
    adc #8
    sta sy
    lda pulse
    and #127
    cmp #80
    bcs happy
    sta temp
    lda #216
    sec
    sbc temp
    sta sx
    set ink,3
    lda temp
    cmp #64
    bcc whole
    ; The last morsel fits between the tail and the six body tiles.
    lda sy
    clc
    adc #13
    sta sy
    lda #136
    jmp sprite
whole:
    set pattern,218
    ldx #2
    jmp rows
happy:
    ; A little heart floats away after the bite.
    cmp #108
    bcs snackDone
    sec
    sbc #80
    lsr
    lsr
    sta temp
    lda #13
    sec
    sbc temp
    sta sy
    set sx,156
    set ink,1
    set pattern,48
    ldx #2
    jmp rows
snackDone:
    rts
snackFrame:
    lda pulse
    and #127
    lsr
    lsr
    tax
    rts
poses:
.byte 42,42,43,43,42,42,43,43,42,42,43,43,42,42,43,43
.byte 44,44,44,44,44,44,43,41,41,41,41,41,43,43,42,42
heights:
.byte 15,15,15,15,15,15,15,15,15,15,15,15,15,15,15,15
.byte 10,7,5,4,5,9,15,15,15,15,15,15,15,15,15,15
stride:
.byte 88,88,89,89,90,90,91,91,92,92,93,93,94,94,95,95
.byte 96,97,98,99,100,100,100,100,100,100,100,100,97,94,91,89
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
