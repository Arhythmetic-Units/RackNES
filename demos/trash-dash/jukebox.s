; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; The title player uses the same scores, bank pairs and APU driver as play.
jukebox = $48b
track = $48c
trackBanks: .incbin "stages"
trackSlots: .incbin "slots"
trackCount = *-trackSlots
.segment "MENU"
trackNames: .incbin "labels"
.assert *-trackNames = 24*trackCount, error, "Bad jukebox label table"
playerScreen: .incbin "player"

.segment "CODE"
menuBank:
    set $8000,7
    set $8001,61
    rts

openPlayer:
    set track,0
openAtTrack:
    set jukebox,1
    waitframe
    set $2001,0
    set $2000,0
    set $8000,0
    set $8001,60
    set $8000,1
    set $8001,62
    jsr menuBank
    point $2000
    ldx #0
.repeat 4,n
:
    lda playerScreen+256*n,x
    sta $2007
    inx
    bne :-
.endrepeat
    jmp playTrack

playerInput:
    lda press
    and #2
    beq :+
    set jukebox,0
    jmp titleScreen
:
    lda press
    bmi nextTrack
    and #64
    bne previousTrack
    lda press
    and #1
    bne replayTrack
    rts
previousTrack:
    lda track
    bne :+
    set track,trackCount
:
    dec track
    jmp updateName
nextTrack:
    inc track
    lda track
    cmp #trackCount
    bcc updateName
    set track,0
updateName:
    waitframe
    set $2000,0
playTrack:
    jsr menuBank
    point $22c4
    set ptr,<trackNames
    set ptr+1,>trackNames
    ldx track
    beq copyName
:
    lda ptr
    clc
    adc #24
    sta ptr
    bcc :+
    inc ptr+1
:
    dex
    bne :--
copyName:
    ldy #0
:
    lda (ptr),y
    sta $2007
    iny
    cpy #24
    bne :-
    ; Restore the nametable address before visible rendering.
    point $2000
    set $2000,$88
replayTrack:
    ldx track
    set $8000,6
    lda trackBanks,x
    sta $8001
    set $8000,7
    lda biome
    ora #32
    sta $8001
    jsr songSetup
    ldx track
    lda trackSlots,x
    jmp choose

playerSprites:
    set sy,139
    set sx,36
    set ink,0
    jsr runner
    set sx,204
    set sy,139
    set ink,65
    jsr runner
    jmp snackDance
