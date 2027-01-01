; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; $8000 is resident until the menu returns to the fixed bank.
.segment "MENU"
home: .incbin "home"
nextRoad: .incbin "next"
starts: .incbin "starts"
ends: .incbin "ends"
req1: .incbin "req1"
req2: .incbin "req2"
nodeX: .incbin "x"
nodeY: .incbin "y"

intro:
    set jukebox,0
    set mode,0
    set player,0
    set menuSong,104
    set screen,8
    set crew+1,1
    jmp paintScreen

openMap:
    set mode,0
    set player,0
    set jukebox,0
    lda district
    sta screen
    tax
    asl
    ora restored,x
    sta menuSong
    jmp paintScreen

markClear:
    ldx stage
    lda clears,x
    beq firstClear
    lda goals,x
    cmp #1
    bne autoNext
    lda district
    cmp #7
    bne alreadyWon
    jmp parade
alreadyWon:
    jmp openMap
firstClear:
    inc clears,x
    lda goals,x
    cmp #2
    bne :+
    ldy district
    lda #1
    sta floats,y
    jmp openMap
:
    cmp #1
    beq districtWon
    lda docks,x
    beq autoNext
    ldy district
    sta dock,y
autoNext:
    lda nextRoad,x
    cmp #255
    beq :+
    sta stage
    jmp openMap
:
    ldy district
    ldx starts,y
findNext:
    lda clears,x
    bne nextNode
    jsr accessible
    bcc nextNode
    stx stage
    jmp openMap
nextNode:
    inx
    txa
    cmp ends,y
    bcc findNext
    jmp openMap
districtWon:
    inc evRescue
    ldx district
    inc restored,x
    cpx #7
    beq parade
    inx
    stx unlocked
    stx district
    lda home,x
    sta stage
    jmp openMap
parade:
    inc evWin
    set screen,11
    set menuSong,110
    ldx #7
:
    lda floats,x
    beq showEnd
    dex
    bpl :-
    inc screen
    inc menuSong
showEnd:
    set mode,0
    jmp paintScreen

; Preserve X and Y. Sentinel gates test district den and parade progress.
accessible:
    lda req1,x
    cmp #255
    beq yes
    cmp #250
    beq bonusGate
    cmp #251
    beq encoreGate
    cmp #240
    bcs denGate
    jsr clearedNode
    bcs yes
    lda req2,x
    cmp #255
    beq no
clearedNode:
    sty savedY
    tay
    lda clears,y
    ldy savedY
    cmp #1
    rts
denGate:
    lda dens,y
    cmp #1
    rts
bonusGate:
    lda clears
.repeat 5,i
    and clears+1+i
.endrepeat
    cmp #1
    rts
encoreGate:
    lda floats
.repeat 6,i
    and floats+1+i
.endrepeat
    cmp #1
    rts
yes:
    sec
    rts
no:
    clc
    rts
savedY = $4a1

menuInput:
    lda screen
    cmp #8
    bcc mapInput
    beq titleInput
    cmp #9
    beq lineup
    cmp #10
    bne :+
    jmp playerInput
:
    lda press
    and #9
    beq menuDone
    jmp openMap
titleInput:
    lda press
    and #2
    beq :+
    set track,0
    jmp openAtTrack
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
    beq menuDone
    ldx #0
    lda #0
:
    sta $700,x
    inx
    bne :-
    sta district
    sta stage
    sta unlocked
    sta denCount
    sta gems
    sta returnCrew
    sta muted
    sta shield
    sta shield+partner
    set lives,5
    jmp crewMenu
menuDone:
    rts
lineup:
    jmp chooseCrew

mapInput:
    lda press
    and #8
    beq :+
    set returnCrew,1
    jmp crewMenu
:
    ldy district
    ldx stage
    lda press
    and #1
    beq :+
    jsr accessible
    bcc menuDone
    inc launch
    rts
:
    lda press
    and #2
    beq worldButtons
    ldx starts,y
    lda #0
    sta temp
:
    lda clears,x
    beq :+
    lda docks,x
    ora temp
    sta temp
:
    inx
    txa
    cmp ends,y
    bcc :--
    lda temp
    cmp #3
    bne mapStay
    lda dock,y
    eor #3
    sta dock,y
    jmp paintScreen
worldButtons:
    lda press
    and #48
    beq moveNode
    and #16
    beq earlier
    cpy unlocked
    bcs mapStay
    iny
    bne newWorld
earlier:
    cpy #0
    beq mapStay
    dey
newWorld:
    sty district
    lda home,y
    sta stage
    jmp openMap
mapStay:
    rts
moveNode:
    lda press
    and #192
    beq mapStay
    bmi forward
    txa
    cmp starts,y
    bne :+
    ldx ends,y
:
    dex
    jmp commitNode
forward:
    inx
    txa
    cmp ends,y
    bcc commitNode
    ldx starts,y
commitNode:
    stx stage
    jmp paintScreen

crewMenu:
    set screen,9
    set readyCrew,0
    set readyCrew+1,0
    set menuSong,105
    jmp paintScreen
chooseCrew:
    lda press
    and #4
    beq :+
    lda rescueMode
    eor #1
    sta rescueMode
:
    ldx duo
chooseLoop:
    lda press,x
    and #2
    beq :+
    lda returnCrew
    beq backTitle
    jmp openMap
backTitle:
    jmp intro
:
    lda press,x
    and #1
    beq :+
    lda #1
    sta readyCrew,x
:
    lda press,x
    and #$f0
    beq crewNext
    and #$a0
    beq previousCrew
    inc crew,x
    jmp wrapCrew
previousCrew:
    dec crew,x
wrapCrew:
    lda crew,x
    and #3
    sta crew,x
    lda #0
    sta readyCrew,x
crewNext:
    dex
    bpl chooseLoop
    lda press
    and #8
    beq stayCrew
    ; Start accepts the displayed choices even on a single keyboard.
    lda readyCrew
    ora readyCrew+1
    beq :+
    lda readyCrew
    beq stayCrew
    ldx duo
    lda readyCrew,x
    beq stayCrew
:
    lda returnCrew
    bne :+
    lda cvCourse
    beq :+
    cmp #100
    bcs :+
    tax
    dex
    stx stage
    lda realms,x
    sta district
    sta unlocked
    inc launch
    rts
:
    jmp openMap
stayCrew:
    rts

openAtTrack:
    set screen,10
    set jukebox,1
updateName:
    jsr songSetup
    jmp paintScreen
playerInput:
    lda press
    and #2
    beq :+
    jmp intro
:
    lda press
    and #1
    beq :+
    jmp songSetup
:
    lda press
    and #$f0
    beq stayCrew
    ldx #1
    and #48
    beq :+
    ldx #10
:
    lda press
    and #$90
    beq subtract
    txa
    clc
    adc track
    cmp #112
    bcc saveTrack
    sbc #112
    jmp saveTrack
subtract:
    stx temp
    lda track
    sec
    sbc temp
    bcs saveTrack
    adc #112
saveTrack:
    sta track
    jmp updateName

paintScreen:
    waitframe
    set $2001,0
    set $2000,0
    set pending,0
    jsr sharedSprites
    set $8000,0
    lda screen
    asl
    asl
    ora #64
    sta $8001
    ora #2
    ldx #1
    stx $8000
    sta $8001
    set $8000,7
    lda screen
    lsr
    lsr
    lsr
    clc
    adc #55
    sta $8001
    lda screen
    and #7
    asl
    asl
    ora #$a0
    sta ptr+1
    set ptr,0
    point $2000
    ldx #4
    ldy #0
:
    lda (ptr),y
    sta $2007
    iny
    bne :-
    inc ptr+1
    dex
    bne :-
    set $8001,57
    lda screen
    cmp #8
    bcc mapLabels
    cmp #10
    beq :+
    jmp painted
:
    point $2204
    lda #0
    sta ptr
    set ptr+1,$a0
    ldx track
    lda #24
    jsr labelRow
    point $224a
    set ptr,<$b3c8
    set ptr+1,>$b3c8
    ldx track
    lda #12
    jsr labelRow
    jmp painted
mapLabels:
    ; Left and right of the district name show den and float progress.
    ldx district
    lda dens,x
    beq :+
    point $2042
    set $2007,'D'
:
    lda floats,x
    beq :+
    point $205d
    set $2007,'F'
:
    point $2316
    lda district
    tax
    lda dock,x
    beq :+
    cmp #1
    beq highDock
    lda #'L'
    bne writeDock
highDock:
    lda #'H'
writeDock:
    sta $2007
:
    point $22c4
    set ptr,<$aa80
    set ptr+1,>$aa80
    ldx stage
    lda #24
    jsr labelRow
    point $22e4
    ldx stage
    ldy district
    jsr accessible
    bcc locked
    lda clears,x
    bne beaten
    ldx #0
    beq status
locked:
    ldx #24
    bne status
beaten:
    ldx #48
status:
    ldy #24
:
    lda notices,x
    sta $2007
    inx
    dey
    bne :-
painted:
    ldx #0
    jmp palette
notices:
.byte "       OPEN ROAD        ","      ROAD LOCKED       ","      STREET CLEAR      "
labelRow:
    sta count
    cpx #0
    beq writeLabel
:
    lda ptr
    clc
    adc count
    sta ptr
    bcc :+
    inc ptr+1
:
    dex
    bne :--
writeLabel:
    ldy #0
:
    lda (ptr),y
    sta $2007
    iny
    cpy count
    bne :-
    rts

titleSprites:
    lda screen
    cmp #8
    bcc mapSprites
    cmp #9
    bne :+
    jmp crewSprites
:
    set sy,143
    set sx,68
    set ink,0
    jsr runIcon
    set sy,143
    set sx,172
    set ink,65
    jsr runIcon
    lda screen
    cmp #8
    bne iconsDone
    set sy,194
    set ink,3
    set sx,140
    lda duo
    beq :+
    set sx,180
:
    lda #14
    jmp sprite
iconsDone:
    rts
mapSprites:
    ldy district
    ldx starts,y
:
    lda clears,x
    beq noMark
    lda nodeX,x
    sta sx
    lda nodeY,x
    clc
    adc #29
    sta sy
    set ink,3
    lda #29
    jsr sprite
noMark:
    inx
    ldy district
    txa
    cmp ends,y
    bcc :-
    ldx stage
    lda nodeX,x
    sta sx
    lda nodeY,x
    sec
    sbc #5
    sta sy
    lda crew
    sta ink
    jmp runIcon
crewSprites:
    lda rescueMode
    beq :+
    set sy,180
    set sx,194
    set ink,3
    lda #29
    jsr sprite
:
    ldx duo
:
    stx target
    lda crew,x
    sta ink
    asl
    asl
    asl
    asl
    asl
    clc
    adc #55
    sta sy
    lda iconX,x
    sta sx
    lda readyCrew,x
    beq :+
    lda #29
    jsr sprite
:
    jsr runIcon
    ldx target
    dex
    bpl :--
    rts
iconX: .byte 22,45
runIcon:
    lda pulse
    and #8
    beq :+
    set pattern,102
    bne :++
:
    set pattern,108
:
    ldx #3
    jmp rows
.segment "CODE"
