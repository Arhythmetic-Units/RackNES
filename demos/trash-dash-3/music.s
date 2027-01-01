; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Each bank has eight cues, each cue eight 128-step channel columns.
cue = $487
leadDuty = $488
songList: .incbin "songs"
tempos: .incbin "speed"
duties: .incbin "duty"
swings: .incbin "swing"

songSetup:
    set cue,255
    set fx,0
    rts

selectCue:
    lda mode
    bne :+
    lda menuSong
    ldx jukebox
    beq choose
    lda track
    jmp choose
:
    cmp #5
    bne :+
    lda #109
    bne choose
:
    cmp #4
    bne :+
    ldx stage
    lda goals,x
    cmp #1
    beq rescueSong
    lda #107
    bne choose
rescueSong:
    lda #108
    bne choose
:
    lda rush
    beq :+
    lda #106
    bne choose
:
    lda section
    cmp #6
    bcc streetSong
    beq denSong
    lda #80
    bne worldSong
denSong:
    lda #88
worldSong:
    clc
    adc realm
    bne choose
streetSong:
    ldx stage
    lda songList,x
choose:
    cmp cue
    beq sameSong
    tax
    sta cue
    inc evSong
    lda tempos,x
    sta baseTempo
    lda swings,x
    sta swing
    lda duties,x
    sta leadDuty
    set beat,0
    set tick,0
    txa
    and #7
    asl
    asl
    ora #$a0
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
sameSong:
    set $8000,7
    lda cue
    lsr
    lsr
    lsr
    clc
    adc #40
    sta $8001
    lda baseTempo
    cmp #5
    bne swingTime
    lda beat
    and #3
    cmp #3
    lda #5
    adc #0
    sta tempo
    rts
swingTime:
    lda beat
    and #1
    bne :+
    lda baseTempo
    clc
    adc swing
    sta tempo
    rts
:
    lda baseTempo
    sec
    sbc swing
    sta tempo
    rts

music:
    jsr selectCue
    ldy beat
    ldx tick
    lda jukebox
    beq :+
    lda cvHold
    bne pausedMusic
    beq soundTrack
:
    lda mode
    cmp #2
    beq pausedMusic
    lda muted
    ora cvMute
    bne silent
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
    beq noKick
    inc evKick
    lda (songptr+12),y
    cmp #9
    beq both
    lda #$c0
    bne startHit
both:
    lda #$d8
    bne startHit
noKick:
    lda (songptr+12),y
    cmp #6
    beq ghost
    cmp #9
    bne :+
    lda #$cc
    bne startHit
ghost:
    lda #$e4
startHit:
    sta $4012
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
lead: .byte 1,3,3,2,1,1,0,0,0,0
sustain: .byte 0,2,2,1,1,1,0,0
comp: .byte 1,2,2,2,1,1,1,0,0,0
clap: .byte 4,3,2,2,1,1,0,0,0,0
hat: .byte 2,1,1,0,0,0,0,0,0,0
sounds: .incbin "effects"
