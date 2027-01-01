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
    set storyPage,0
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
; Zero for the usual caption, otherwise the blocked street index plus one.
routeLock = $4bf
queuedRun = $66b
openMap:
    set queuedRun,0
    set routeLock,0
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
    ; A frame boundary can fall inside parade. Publish only the settled ending.
    set storyPage,6
    inc evWin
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
    lda storyPage
    beq :+
    jmp readStory
:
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
    jmp beginStory
menuDone:
    rts
lineup:
    jmp chooseCrew

; A tap during the walk belongs to this destination only. B cancels.
walkingMap:
    lda press
    and #3
    beq menuDone
    cmp #1
    beq :+
    lda #0
:
    sta queuedRun
    rts
mapInput:
    ldx stage
    lda mapX
    cmp nodeX,x
    bne walkingMap
    lda mapY
    cmp nodeY,x
    bne walkingMap
    lda queuedRun
    beq :+
    set queuedRun,0
    lda press
    bne :+
    inc launch
    rts
:
    lda press
    and #8
    beq :+
    set returnCrew,1
    jmp crewMenu
:
    ldy district
    ldx stage
    lda routeLock
    beq :+
    lda press
    and #3
    beq :+
    jmp openMap
:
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
    bcs takeRoad
    inx
    cpx routeLock
    beq mapStay
    stx routeLock
    jmp paintScreen
takeRoad:
    set routeLock,0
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
    set storyPage,0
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
    set $8001,91 ; The finale quartet cheers below the title.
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
    ldx storyPage
    beq :+
    jmp pictureBanks
:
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
screenOffset:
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
    ; Leave time for the road overlay before the next video frame.
.repeat 16
    lda (ptr),y
    sta $2007
    iny
.endrepeat
    bne :-
    inc ptr+1
    dex
    bne :-
    set $8001,57
    lda storyPage
    beq :+
    ldx #14*16
    jmp palette
:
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
    jsr markRoads
    lda routeLock
    beq :+
    jmp roadHint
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
    point $2342
    ldx stage
    lda clears,x
    beq :+
    ldx #0
    beq status
:
    ldx #11
status:
    ldy #11
:
    lda notices,x
    sta $2007
    inx
    dey
    bne :-
    ; The walker can cover a one-block road. Repeat every usable
    ; direction here with the exact same lookup as moveNode.
    set count,0
    ldy district
.repeat 4, direction
    ldx stage
    lda north+99*direction,x
    cmp #255
    beq :+
    tax
    jsr accessible
    bcc :+
    inc count
    lda #180+direction
    bne :++
:
    lda #' '
:
    sta $2007
.if direction < 3
    set $2007,' '
.endif
.endrepeat
    lda count
    bne showStars
    point $2342
    ldx #0
:
    lda noExits,x
    sta $2007
    inx
    cpx #18
    bne :-
showStars:
    ldx #0
:
    lda starLabel,x
    sta $2007
    inx
    cpx #7
    bne :-
    ldx stage
    lda notes,x
    tax
    lda totals,x
    sta $2007
    set $2007,'/'
    set $2007,'3'
painted:
    lda screen
    cmp #8
    bcs mapInk
    tax
    ldy home,x
    lda clears,y
    ora restored,x
    bne districtLit
    lda #13                 ; Unvisited streets share the same night ink.
    bne mapInk
districtLit:
    txa
mapInk:
    asl
    asl
    asl
    asl
    tax
    jmp palette
; Each district lists both endpoints and the PPU addresses of the
; intervening blocks. Check both ends so forks also work in reverse.
roads: .incbin "roads"
markRoads:
    lda district
    asl
    tax
    lda roads,x
    clc
    adc #<roads
    sta ptr
    lda roads+1,x
    adc #>roads
    sta ptr+1
    ldy #0
nextEdge:
    lda (ptr),y
    cmp #255
    bne :+
    rts
:
    tax
    iny
    lda (ptr),y
    sta temp
    iny
    lda (ptr),y
    iny
    sty count
    clc
    adc count
    sta target
    ldy district
    jsr accessible
    bcc closeRoad
    ldx temp
    jsr accessible
    bcc closeRoad
    ldy target
    jmp nextEdge
closeRoad:
    ldy count
    lda #188
    sta temp
:
    ; Each plate starts on an even tile row, so +32 never carries.
    lda (ptr),y
    sta $2006
    sta count
    iny
    lda (ptr),y
    sta $2006
    clc
    adc #32
    ldx temp
    stx $2007
    inx
    stx $2007
    ldx count
    stx $2006
    sta $2006
    ldx temp
    inx
    inx
    stx $2007
    inx
    stx $2007
    set temp,184
    iny
    cpy target
    bcc :-
    jmp nextEdge

; Bank 59 contains 80 bytes per stop. The cursor stays on the open
; side of the barrier, so another direction still works immediately.
roadHint:
    set $8001,59
    ldx routeLock
    dex
    lda hintLow,x
    sta ptr
    lda hintHigh,x
    sta ptr+1
    point $22e4
    ldy #0
    ldx #24
    jsr hintRow
    point $2302
    ldx #28
    jsr hintRow
    point $2342
    ldx #28
    jsr hintRow
    point $2382
    ldx #0
:
    lda backLabel,x
    sta $2007
    inx
    cpx #28
    bne :-
    set $8001,57
    jmp painted
hintRow:
    lda (ptr),y
    sta $2007
    iny
    dex
    bne hintRow
    rts
hintLow:
.repeat 99, road
    .byte <($a000+80*road)
.endrepeat
hintHigh:
.repeat 99, road
    .byte >($a000+80*road)
.endrepeat
backLabel: .byte " B Back   or try another way"
totals: .byte "01121223"
welcome:
.byte " Hold Down on a star board  "
.byte "     Den safe  Flag up      "
boardingLines: .incbin "boarding"
floatLines:
.byte "     FLAG  / BUTTON BOX     "
.byte "     FLAG  / CART STACK     "
.byte "    FLAG  / ONE BIG BITE    "
.byte "   FLAG  / DOUBLE VISION    "
.byte "      FLAG  / FORGERY       "
.byte "     FLAG  / UNDER ICE      "
.byte "     FLAG  / TEN BELLS      "
.byte "      FLAG  / FLY TIP       "
chase: .incbin "chase"
flipArt:
    lda storyPage
    beq :+
    rts
:
    ldx screen
    cpx #9
    bcs :+
    cpx #8
    bne streetClock
    set $8000,2
    jsr snackFrame
    lda poses,x
    sta $8001
    ldx screen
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
.byte "Done  Open ","New   Open "
noExits: .byte "Win to unlock     "
starLabel: .byte " Stars "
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
    lda storyPage
    beq :+
    rts
:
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
    jsr snackDance
    ; Three friends bob in sequence along the stripe, below the tail.
    set target,2
cheer:
    ldx target
    lda cheerX,x
    sta sx
    lda cheerTiles,x
    sta pattern
    lda cheerInk,x
    sta ink
    lda pulse
    clc
    adc cheerPhase,x
    and #31
    lsr
    lsr
    tax
    lda cheerY,x
    sta sy
    ldx #2
    jsr rows
    dec target
    bpl cheer
    set sy,215
    set sx,94
    set ink,3
    lda duo
    eor #57
    jsr sprite
    set sx,158
    lda duo
    ora #56
    jmp sprite
cheerX: .byte 64,120,176
cheerTiles: .byte 76,88,100
cheerInk: .byte 1,2,67
cheerPhase: .byte 16,8,0
cheerY: .byte 170,170,168,166,165,166,168,170

snackOffset = 102
furPalette = 0
smile = 7
stepA = 63
stepB = 99
snackLeap = 115
.include "../trash-dash/snack.s"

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
.include "midnight.s"
.segment "CODE"
