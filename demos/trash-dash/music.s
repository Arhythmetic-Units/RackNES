; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Nine cue slots in the current MMC3 map bank, each with eight 128-byte
; columns. Score state follows the title variables, outside the map buffer.
cue = $487
leadDuty = $488
resumeCue = $489
resumeBeat = $48a
cueTempo = $8b00
cueDuty = $8b10
cuePages: .incbin "pages"

songSetup:
    set cue,255
    set fx,0
    rts

; Decide after loadRoom sets the mode. Freeze a paused cue in place.
selectCue:
    lda mode
    beq bookend
    cmp #7
    bne :+
    lda scene
    cmp #3
    bcc bookend
    bcs cleared
:
    cmp #6
    beq bookend
    cmp #5
    beq lost
    cmp #4
    beq cleared
    lda section
    cmp #7
    beq arenaMusic
    cmp #6
    beq denMusic
    lda rush
    bne trashMusic
    lda section
    beq mainMusic
    lda cueTempo+1
    beq mainMusic
    ; On a continuous run let the current bar finish at the flag.
    lda cue
    bne returnMusic
    lda beat
    and #15
    ora tick
    bne mainMusic
returnMusic:
    lda #1
    bne choose
mainMusic:
    lda #0
    beq choose
denMusic:
    lda #2
    bne choose
arenaMusic:
    lda bossHP
    cmp #1
    beq lastHit
    lda #3
    bne choose
lastHit:
    lda #4
    bne choose
trashMusic:
    lda #5
    bne choose
cleared:
    lda #6
    bne choose
lost:
    lda #7
    bne choose
bookend:
    lda #8
choose:
    cmp cue
    bne changeCue
    rts
changeCue:
    tay
    cpy #5
    bne :+
    lda cue
    sta resumeCue
    lda beat
    sta resumeBeat
:
    set beat,0
    set tick,0
    lda cue
    cmp #5
    bne :+
    cpy resumeCue
    bne :+
    lda resumeBeat
    and #$70
    sta beat
:
    inc evSong
    sty cue
    lda cueTempo,y
    sta tempo
    lda cueDuty,y
    sta leadDuty
    lda cuePages,y
    ldx #0
:
    sta songptr+1,x
    sta songptr+3,x
    pha
    lda #128
    sta songptr+2,x
    pla
    clc
    adc #1
    inx
    inx
    inx
    inx
    cpx #16
    bne :-
    rts

music:
    lda jukebox
    beq inGameScore
    lda cvHold
    bne pausedMusic
    ldy beat
    ldx tick
    lda cue
    cmp #6
    bne checkEnd
    cpy #16
    bcc soundTrack
    jmp quietBand
inGameScore:
    lda mode
    cmp #2
    beq pausedMusic
    cmp #3
    beq silent
    jsr selectCue
    ldy beat
    ldx tick
    lda muted
    ora cvMute
    bne silent
    lda cue
checkEnd:
    cmp #7
    bne :+
    cpy #64
    bcs silent
:
soundTrack:
    jsr band
    jmp effects
pausedMusic:
    jmp quietBand
silent:
    jsr quietBand
    jmp effects
quietBand:
    set $4000,$30
    set $400c,$30
    set $4008,$80
    set $4004,$30
    rts
effects:
    ldx fx
    beq clockMusic
    lda sounds+512,x
    beq release
    sta $4004
    lda sounds,x
    sta $4006
    lda sounds+256,x
    jsr highTwo
    inc fx
    jmp clockMusic
release:
    set fx,0
clockMusic:
    lda cue
    cmp #7
    bne :+
    lda beat
    cmp #64
    bcs holdEnd
:
    inc tick
    lda cvSpeed
    beq defaultSpeed
    cmp #6
    bcs defaultSpeed
    ; Five ordered settings, 10 to 6 frames per sixteenth.
    clc
    adc tick
    cmp #11
    jmp compareTick
defaultSpeed:
    lda tick
    cmp tempo
compareTick:
    bcc holdEnd
    set tick,0
    inc beat
    lda beat
    and #127
    sta beat
holdEnd:
    rts
band:
    cpx #0
    bne :+
    jsr cvClock
:
    lda (songptr),y
    sta $4002
    lda (songptr+2),y
    pha
    and #7
    ora #8
    cmp topOne
    beq :+
    sta topOne
    sta $4003
:
    pla
    lsr
    lsr
    lsr
    lsr
    beq attack
    tax
    lda sustain,x
    ldx tick
    jmp volume
attack:
    lda lead,x
volume:
    ora leadDuty
    sta $4000
    lda (songptr+4),y
    sta $4006
    lda (songptr+6),y
    bpl rest
    and #7
    ora #8
    jsr highTwo
    lda comp,x
    jmp harmony
rest:
    lda #0
harmony:
    ora #$70
    sta $4004
    lda (songptr+10),y
    bmi bassRest
    ora #8
    cmp topBass
    beq :+
    sta topBass
    sta $400b
:
    lda (songptr+8),y
    sta $400a
    set $4008,$ff
    jmp drums
bassRest:
    set $4008,$80
drums:
    lda (songptr+12),y
    sta $400e
    beq noDrum
    cmp #9
    beq snare
    lda hat,x
    jmp noDrum
snare:
    lda clap,x
noDrum:
    ora #$30
    sta $400c
    cpx #0
    bne :+
    lda (songptr+14),y
    beq :+
    inc evKick
    set $4015,15
    set $4015,31
:
    rts
highTwo:
    cmp topTwo
    beq :+
    sta topTwo
    sta $4007
:
    rts
lead: .byte 5,6,6,5,5,5,4,4,4,4
sustain: .byte 0,4,3,2,2,1,1,0
comp: .byte 3,3,3,2,2,1,1,0,0,0
clap: .byte 7,6,4,3,2,1,1,0,0,0
hat: .byte 3,2,1,0,0,0,0,0,0,0
sounds: .incbin "effects"
