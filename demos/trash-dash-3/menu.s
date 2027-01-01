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

north: .incbin "moves"
south = north+99
west = south+99
east = west+99
flips: .incbin "flips"
atlasColors: .incbin "atlasColors"

intro:
    set jukebox,0
    set mode,0
    set player,0
    set menuSong,104
    set screen,8
    set crew+1,1
    jmp paintScreen

mapX = $4b3
mapY = $4b4
verticalFirst = $4b5
openMap:
    ldx stage
    lda nodeX,x
    sta mapX
    lda nodeY,x
    sta mapY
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
    ; Dead ends keep the cursor here so the player can backtrack.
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
    ldx stage
    lda mapX
    cmp nodeX,x
    bne menuDone
    lda mapY
    cmp nodeY,x
    bne menuDone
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
    and #4
    beq moveNode
    cpy unlocked
    bcc :+
    ldy #255
:
    iny
    sty district
    lda home,y
    sta stage
    jmp openMap
mapStay:
    rts
moveNode:
    lda press
    and #$f0
    beq mapStay
    bmi goEast
    cmp #64
    bcs goWest
    cmp #32
    bcs goSouth
    lda north,x
    jmp tryNode
goSouth:
    lda south,x
    jmp tryNode
goWest:
    lda west,x
    jmp tryNode
goEast:
    lda east,x
tryNode:
    cmp #255
    beq mapStay
    tax
    jsr accessible
    bcc mapStay
    lda press
    and #48
    sta verticalFirst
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
    lda screen
    cmp #8
    bcs :+
    jsr dressBand
    jmp screenBanks
:
    cmp #8
    bne :+
    set $8000,3
    set $8001,7
    jmp screenBanks
:
    cmp #9
    beq :+
    set $8000,3
    set $8001,91
    jmp screenBanks
:
    set $8000,3
    set $8001,19
    set $8000,2
    set $8001,23
screenBanks:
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
    point $205b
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
    ldx district
    lda restored,x
    bne homecoming
    ldy stage
    lda goals,y
    cmp #1
    beq boarding
    ldy home,x
    lda clears,y
    beq storyDone
    txa
    asl
    asl
    asl
    asl
    asl
    tax
    ; Preserve the frame at columns 1 and 30 on every map update.
    point $2302
    ldy #28
chaseLine:
    lda chase+2,x
    sta $2007
    inx
    dey
    bne chaseLine
    jmp storyDone
boarding:
    lda #<boardingLines
    ldy #>boardingLines
    jmp districtLine
homecoming:
    lda floats,x
    bne floatReady
    lda dens,x
    beq hintDen
    lda #<floatLines
    ldy #>floatLines
districtLine:
    sta ptr
    sty ptr+1
    point $2302
    lda #28
    jsr labelRow
    jmp storyDone
hintDen:
    ldx #0
    beq storyLine
floatReady:
    ldx #28
storyLine:
    point $2302
    ldy #28
homeLine:
    lda welcome,x
    sta $2007
    inx
    dey
    bne homeLine
storyDone:
    point $22e4
    set ptr,<$aa80
    set ptr+1,>$aa80
    ldx stage
    lda #24
    jsr labelRow
    point $2324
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
    point $2338
    ldx stage
    lda notes,x
    tax
    lda totals,x
    sta $2007
    set $2007,'/'
    set $2007,'3'
painted:
    ldx #0
    lda screen
    cmp #10
    bcs :+
    asl
    asl
    asl
    asl
    tax
:
    jmp palette
totals: .byte "01121223"
welcome:
.byte " PRESS DOWN ON A STAR BOARD "
.byte "   BAND HOME  FLOAT READY   "
boardingLines:
.byte "GET THE DRUMS OFF THAT SHIP "
.byte " TAKE BACK THE MARKET BELLS "
.byte "   HAUL THE HORNS ABOARD    "
.byte "FREE THE BASS FROM THE HOLD "
.byte "INTERCEPT THE FLUTE DELIVERY"
.byte "    THAW THE PIANO KEYS     "
.byte "    CUT THE REEDS LOOSE     "
.byte " RING THE GONG FOR DAYBREAK "
floatLines:
.byte "     FLOAT / BUTTON BOX     "
.byte "     FLOAT / CART STACK     "
.byte "    FLOAT / ONE BIG BITE    "
.byte "   FLOAT / DOUBLE VISION    "
.byte "      FLOAT / FORGERY       "
.byte "     FLOAT / UNDER ICE      "
.byte "     FLOAT / TEN BELLS      "
.byte "      FLOAT / FLY TIP       "
chase: .incbin "chase"
flipArt:
    ldx screen
    cpx #9
    bcs :+
    cpx #8
    bne streetClock
    lda beat
    and #2
    jmp artPhase
streetClock:
    lda pulse
    and #16
artPhase:
    beq originalArt
    lda flips,x
    jmp switchArt
originalArt:
    txa
    asl
    asl
    ora #64
switchArt:
    ldx #0
    stx $8000
    sta $8001
    inx
    stx $8000
    ora #2
    sta $8001
:
    rts
notices:
.byte " OPEN ROAD   NOTES      "," LOCKED      NOTES      "," ROAD CLEAR  NOTES      "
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
    bcs :+
    jmp mapSprites
:
    cmp #9
    bne :+
    jmp crewSprites
:
    cmp #8
    beq playerMarker
    cmp #10
    bne finaleLineup
    ; Keep clear of the twelve-column style label in the jukebox.
    set sy,143
    set sx,48
    set ink,0
    ldx #0
    jsr bow
    set sy,143
    set sx,192
    set ink,65
    ldx #1
    jmp bow
finaleLineup:
    set target,3
:
    ldx target
    lda footlights,x
    sta sx
    set sy,143
    stx ink
    jsr bow
    dec target
    bpl :-
    rts
playerMarker:
    ; Seven eight-sprite rows. Bob the entire mask, then blink just
    ; one eye at the end of the phrase.
    lda beat
    and #2
    clc
    adc #110
    sta sy
    set pattern,64
    set count,7
maskRow:
    set sx,96
    ldx #0
maskColumn:
    lda maskInk,x
    sta ink
    lda maskOffset,x
    clc
    adc pattern
    cpx #4
    bcc :+
    ldy beat
    cpy #126
    bcc :+
    clc
    adc #28
:
    jsr sprite
    lda sx
    clc
    adc #8
    sta sx
    inx
    cpx #8
    bne maskColumn
    lda pattern
    clc
    adc #4
    sta pattern
    lda sy
    clc
    adc #8
    sta sy
    dec count
    bne maskRow
    set sy,215
    set sx,118
    set ink,3
    lda duo
    eor #121
    jsr sprite
    set sx,158
    lda duo
    ora #120
    jmp sprite
maskInk: .byte 3,0,0,0,64,64,64,67
maskOffset: .byte 0,1,2,3,3,2,1,0
mapSprites:
    ldy district
    ldx starts,y
:
    lda clears,x
    bne showCrown
    jsr accessible
    bcs noMark
    lda nodeX,x
    clc
    adc #11
    sta sx
    lda nodeY,x
    clc
    adc #26
    sta sy
    set ink,3
    lda #33
    jsr sprite
    jmp noMark
showCrown:
    lda nodeX,x
    sta sx
    lda nodeY,x
    clc
    adc #21
    sta sy
    set ink,3
    lda notes,x
    cmp #7
    beq showNote
    lda #29
    bne showMark
showNote:
    lda #34
showMark:
    jsr sprite
noMark:
    inx
    ldy district
    txa
    cmp ends,y
    bcc :-
    ldx stage
    ; Walk the visible road at four pixels per frame.
    lda verticalFirst
    beq walkHorizontal
    lda mapY
    cmp nodeY,x
    bne walkVertical
walkHorizontal:
    lda mapX
    cmp nodeX,x
    beq walkVertical
    bcc walkEast
    sbc #4
    jmp walkedX
walkEast:
    adc #4
walkedX:
    sta mapX
    jmp placeWalker
walkVertical:
    lda mapY
    cmp nodeY,x
    beq placeWalker
    bcc walkSouth
    sbc #4
    jmp walkedY
walkSouth:
    adc #4
walkedY:
    sta mapY
placeWalker:
    lda mapX
    sta sx
    lda mapY
    sec
    sbc #8
    cmp #24
    bcs :+
    lda #31
:
    sta sy
    lda crew
    sta ink
    lda runnerBase
    clc
    adc #8
    sta pattern
    ldx #2
    jsr rows
    lda pulse
    and #8
    lsr
    lsr
    clc
    adc runnerBase
    adc #16
    sta pattern
    ldx #1
    jsr rows
    ; Ducklings trail their parent in the harbor. At homecoming
    ; the flock sings. Freezer Pier has an extra road on this row.
    ldx district
    cpx #5
    beq flockDone
    lda pulse
    sta sx
    ldx #2
duck:
    lda sx
    and #16
    lsr
    lsr
    lsr
    clc
    adc #162
    sta sy
    set ink,3
    lda #32
    jsr sprite
    lda sx
    sec
    sbc #12
    sta sx
    dex
    bpl duck
    ldx district
    lda restored,x
    beq flockDone
    lda pulse
    clc
    adc #10
    sta sx
    set sy,159
    lda #34
    jmp sprite
flockDone:
    rts
crewSprites:
    set sx,96
    set sy,212
    set ink,3
    lda duo
    beq canStart
    lda readyCrew
    cmp readyCrew+1
    beq canStart
    lda readyCrew
    beq waitForOne
    set ink,2
    lda #32
    bne prompt
waitForOne:
    lda #16
    bne prompt
canStart:
    lda readyCrew
    beq prompt
    lda #48
prompt:
    ldx #8
    jsr drawBadge
    ; Six columns follow the music clock.

    ldx #5
meterLoop:
    lda meterX,x
    sta sx
    set sy,17
    set ink,3
    txa
    clc
    adc beat
    and #3
    asl
    ora #112
    sta pattern
    jsr sprite
    set sy,25
    lda pattern
    ora #1
    jsr sprite
    dex
    bpl meterLoop
    set sy,177
    set sx,192
    set ink,0
    lda rescueMode
    beq :+
    set ink,3
:
    lda rescueMode
    asl
    asl
    asl
    ora #96
    jsr badge
    ldx duo
flagLoop:
    stx target
    lda crew,x
    asl
    asl
    asl
    asl
    asl
    clc
    adc #59
    sta sy
    lda flagInk,x
    sta ink
    lda flagX,x
    sta sx
    lda readyCrew,x
    bne fixedFlag
    lda beat
    and #2
    beq fixedFlag
    lda flagNear,x
    sta sx
fixedFlag:
    lda readyCrew,x
    asl
    asl
    asl
    ora flagBase,x
    jsr badge
    ldx target
    dex
    bpl flagLoop
    ; Keep the bouncing icons above the two overlapping flags.
    ldx #3
traitIcon:
    stx ink
    txa
    clc
    adc beat
    and #2
    clc
    adc traitY,x
    sta sy
    set sx,184
    txa
    asl
    ora #120
    sta pattern
    jsr sprite
    set sx,192
    lda pattern
    ora #1
    jsr sprite
    dex
    bpl traitIcon
    ; A shooting star crosses the strip between the meters and cards.
    ; The side flags already fill all eight sprite slots on their rows.
    lda pulse
    cmp #88
    bcs starGone
    asl
    sta temp
    lda #210
    sec
    sbc temp
    sta sx
    lda pulse
    lsr
    lsr
    lsr
    lsr
    clc
    adc #35
    sta sy
    set ink,3
    lda #138
    jmp sprite
starGone:
    rts
traitY: .byte 49,81,113,145
meterX: .byte 12,20,28,220,228,236
flagInk: .byte 3,2
flagX: .byte 8,216
flagNear: .byte 10,214
flagBase: .byte 64,80
; Two badges can share a row without exceeding eight sprites.
badge:
    ldx #4
drawBadge:
    stx count
    sta pattern
    jsr badgeRow
    lda sy
    clc
    adc #8
    sta sy
badgeRow:
    lda sx
    sta temp
    ldx count
badgeTile:
    lda pattern
    jsr sprite
    inc pattern
    lda sx
    clc
    adc #8
    sta sx
    dex
    bne badgeTile
    lda temp
    sta sx
    rts
.segment "CODE"
