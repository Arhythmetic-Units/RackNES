; Acid Arcade. SPDX-License-Identifier: GPL-3.0-or-later
.segment "HEADER"
.byte "NES",$1a,2,4,$30
.res 9,0
.segment "SONG"
.incbin "song"
.segment "SAMPLE"
.incbin "kick"
.segment "TILES"
.incbin "tiles"
.segment "VECTORS"
.word reset,reset,reset

.segment "ZEROPAGE"
voice: .res 24
pad: .res 2
prev: .res 2
edge: .res 2
duo: .res 1
state: .res 1
; 0 title, 1 live, 2 pause, 3 win, 4 loss
time: .res 1
page: .res 1
bank: .res 1
high: .res 3
oam: .res 1
sx: .res 1
sy: .res 1
color: .res 1
tmp: .res 1
fx: .res 1
; Round-local storage, cleared together.
round:
score: .res 2
pos: .res 2
speed: .res 2
invuln: .res 1
clock: .res 1
bx: .res 2
by: .res 2
dx: .res 1
dy: .res 1
timer: .res 1
target: .res 1
shotsX: .res 6
shotsY: .res 6
trailX: .res 8
trailY: .res 8
last:

.segment "CODE"
.macro set addr, value
    lda #value
    sta addr
.endmacro

.macro waitframe
.local loop
loop:
    bit $2002
    bpl loop
.endmacro

.macro point addr
    set $2006, >addr
    set $2006, <addr
.endmacro

reset:
    sei
    cld
    ldx #$ff
    txs
    inx
    stx $2000
    stx $2001
    stx $4010
    stx $4015
    set $4017,$40
    bit $2002
    waitframe
    lda #0
clear:
    sta 0,x
    inx
    bne clear
    waitframe
    set $4015,15
    set $4001,8
    set $4005,8
    set $4008,$ff
    set $400f,8
    set $4010,15
    set $4011,64
    set $4012,$e0
    set $4013,40
    jsr pointers
    jsr init
    jsr screen
loop:
    jsr controls
    jsr music
    lda state
    cmp #1
    bne render
    inc clock
    jsr update
.if GAME <> 0
    ; Record four afterimages at two-frame intervals.
    ldx #7
:
    lda trailX-1,x
    sta trailX,x
    lda trailY-1,x
    sta trailY,x
    dex
    bne :-
.if GAME = 1
    lda bx
    sta trailX
    lda by
    sta trailY
.else
    lda pos
    sta trailX
    lda pos+1
    sta trailY
.endif
.endif
render:
    ldx #0
    stx oam
    lda #$ff
hide:
    sta $200,x
    inx
    bne hide
    jsr draw
.if GAME <> 0
    ldx #7
tails:
    lda trailX,x
    beq noTail
.if GAME = 1
    sta sx
    lda trailY,x
    sta sy
.else
    sta sy
    lda #48
    sec
    sbc offsets,x
    sta sx
.endif
    txa
    lsr
    sta color
    lda #9
    jsr sprite
.if GAME = 2
    lda duo
    beq noTail
    lda trailY,x
    sta sy
    lda sx
    clc
    adc #16
    sta sx
    lda #9
    jsr sprite
.endif
noTail:
    dex
    dex
    bpl tails
.endif
    waitframe
    set $2003,0
    set $4014,2
    lda bank
    sta switch
    point $3f00
    lda time
    and #$e0
    tax
    ldy #16
colors:
    lda rainbow,x
    sta $2007
    inx
    dey
    bne colors
    ldx #0
sprites:
    lda ink,x
    sta $2007
    inx
    cpx #16
    bne sprites
    point $2045
    lda score
    jsr digits
    point $205c
    lda score+1
    jsr digits
    set $2000,8
    set $2005,0
    set $2005,0
    set $2001,$1e
    jmp loop

digits:
    ldx #'0'
    sec
:
    cmp #10
    bcc :+
    sbc #10
    inx
    bne :-
:
    stx $2007
    ora #'0'
    sta $2007
    rts

controls:
    set $4016,1
    set $4016,0
    ldx #8
:
    lda $4016
    lsr
    ror pad
    lda $4017
    lsr
    ror pad+1
    dex
    bne :-
    ldx #1
:
    lda prev,x
    eor #255
    and pad,x
    sta edge,x
    lda pad,x
    sta prev,x
    dex
    bpl :-
    lda state
    beq title
    cmp #3
    bcs result
    lda edge
    and #4
    beq :+
    lda #0
    sta state
    jsr init
    jmp screen
:
    lda edge
    and #8
    beq idle
    lda state
    eor #3
    sta state
    jmp screen
title:
    lda edge
    and #4
    beq result
    lda duo
    eor #1
    sta duo
    jsr init
    jmp screen
result:
    lda edge
    and #9
    beq back
    jsr init
    set state,1
    jmp screen
back:
    lda edge
    and #4
    beq idle
    set state,0
    jsr init
    jmp screen
idle:
    rts

init:
    lda #0
    ldx #(last-round-1)
:
    sta round,x
    dex
    bpl :-
.if GAME <> 1
    set score+1,3
.endif
    jmp setup

; Rewrite the scene only on transitions, with rendering off.
screen:
    waitframe
    set $2001,0
    point $2000
    ldx #0
.repeat 4, n
:
    lda field+256*n,x
    sta $2007
    inx
    bne :-
.endrepeat
    lda state
    cmp #1
    beq idle
    asl
    asl
    asl
    asl
    asl
    tax
    point $2240
    ldy #32
:
    lda banners,x
    sta $2007
    inx
    dey
    bne :-
    point $2260
    ldx #0
    lda state
    bne :+
    ldx #32
    lda duo
    beq :+
    ldx #64
:
    ldy #32
:
    lda prompts,x
    sta $2007
    inx
    dey
    bne :-
    rts

; Sprite at sx,sy with tile in A. Preserve the actor index X.
sprite:
    ; Keep the two lines of menu text clear of frozen projectiles.
    ldy state
    cpy #1
    beq :+
    ldy sy
    cpy #136
    bcc :+
    cpy #160
    bcs :+
    rts
:
    ldy oam
    sta $201,y
    lda sx
    sta $203,y
    lda sy
    sta $200,y
    lda color
    sta $202,y
    tya
    clc
    adc #4
    sta oam
    rts

pointup:
    inc score
    set fx,6
    rts
won:
    set state,3
    jmp screen
lost:
    set state,4
    jmp screen
damage:
    lda invuln
    bne idleDamage
    set invuln,60
    set fx,15
    dec score+1
    bne idleDamage
    jmp lost
idleDamage:
    rts

pointers:
.repeat 12, n
    lda page
    clc
    adc #($b0+6*n)
    sta voice+2*n+1
.endrepeat
    rts

music:
    ldy time
.macro play n, reg, cache
.local skip
    lda (voice+2*n),y
.ifnblank cache
    ora #8
    cmp high+cache
    beq skip
    sta high+cache
.endif
    sta reg
skip:
.endmacro
    play 0,$4000
    play 1,$4002
    play 2,$4003,0
    play 3,$4004
    play 4,$4006
    play 5,$4007,1
    play 6,$400a
    play 7,$400b,2
    play 8,$400c
    play 9,$400e
    lda (voice+20),y
    beq :+
    set $4015,15
    set $4015,31
:
    lda (voice+22),y
    sta bank
    lda fx
    beq :+
    dec fx
    asl
    asl
    asl
    ora #16
    sta $4006
    set $4004,$7a
    set $4007,8
    sta high+1
:
    inc time
    bne :++
    inc page
    lda page
    cmp #6
    bcc :+
    set page,0
:
    jsr pointers
:
    rts

.if GAME = 0
.include "moth.s"
.elseif GAME = 1
.include "rally.s"
.else
.include "dive.s"
.endif

offsets: .byte 0,6,0,11,0,16,0,21
switch: .byte $ff
ink: .byte 15,$11,$2c,$30,15,$14,$25,$30,15,$06,$28,$30,15,$09,$2b,$30
rainbow:
.repeat 8, p
.repeat 4, c
    .byte 15, 1+((c*3+p) .mod 12), $21+((c*3+p) .mod 12), $30
.endrepeat
    .res 16
.endrepeat
.macro line text
    .res (32-.strlen(text))/2,' '
    .byte text
    .res (33-.strlen(text))/2,' '
.endmacro
banners:
.if GAME = 0
    line "HIT GREEN ORB 48 TIMES"
.elseif GAME = 1
    line "FIRST TO SEVEN WINS"
.else
    line "FLY THROUGH 12 GATES"
.endif
    line " "
    line "PAUSED"
.if GAME = 1
    line "P1 WINS"
    line "P2 WINS"
.else
    line "STAGE CLEAR"
    line "GAME OVER"
.endif
prompts:
    line "START PLAY   SELECT MENU"
    line "1P   SELECT MODE   START GO"
    line "2P   SELECT MODE   START GO"
field: .incbin "map"
wave: .incbin "wave"
