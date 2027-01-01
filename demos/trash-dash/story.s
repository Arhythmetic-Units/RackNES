; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Story mode uses the ordinary input, audio and CV loop. R6 borrows a
; picture bank only during the upload, leaving the score pages intact.
storyRun = $66b
scene = $66c
pageTime = $66d

chooseRun:
    set storyRun,0
    lda cvStart
    bne quickRun
    lda press
    and #8
    beq quickRun
    inc storyRun
    set mode,7
    lda #0
    jmp showPage
quickRun:
    jmp newGame

chapter:
    lda storyRun
    bne :+
    jmp nextCourse
:
    set mode,7
    lda realm
    clc
    adc #3
    jmp showPage

storyInput:
    lda press
    and #8
    bne leavePage
    lda press
    and #1
    bne turnPage
    dec pageTime
    bne keepPage
turnPage:
    lda scene
    cmp #2
    bcs leavePage
    clc
    adc #1
    jmp showPage
leavePage:
    lda scene
    cmp #3
    bcc quickRun
    set mode,4  ; restoreForms carries both players through a clear.
    jmp nextCourse
keepPage:
    rts

; Win has already fired. Hold the score until Start, even after a skip.
lastDive:
    lda #12
    bne divePage
lastDiveInput:
    lda press
    and #8
    bne rescue
    lda press
    and #1
    bne :+
    dec pageTime
    bne keepPage
:
    lda scene
    cmp #13
    beq rescue
    lda #13
divePage:
    jsr showPage
    set pageTime,96
    rts
rescue:
    lda #10
    ldx denCount
    cpx #32
    bne showPage
    lda #11
showPage:
    sta scene
    set pageTime,210
    waitframe
    set $2001,0
    set $2000,0
    set $8000,0
    lda scene
    asl
    asl
    ora #128
    sta $8001
    ldx #1
    stx $8000
    ora #2
    sta $8001
    set $8000,6
    lda scene
    lsr
    lsr
    lsr
    clc
    adc #41
    sta $8001
    lda scene
    and #7
    asl
    asl
    ora #$80
    sta ptr+1
    set ptr,0
    point $2000
    ldy #0
    ldx #4
:
    lda (ptr),y
    sta $2007
    iny
    bne :-
    inc ptr+1
    dex
    bne :-
    lda stage
    ldx scene
    cpx #3
    bcc restoreMap
    cpx #12
    bcs restoreMap
    cpx #10
    bcs denTotal
    ; advance already incremented stage. Keep the outgoing clear cue.
    sec
    sbc #1
    jmp restoreMap
denTotal:
    point $2310  ; Two digits in the centered DENS 00/32 line.
    ldx #'0'
    lda denCount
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
    lda stage
restoreMap:
    sta $8001
    point $3f00
    ldx #0
:
    lda storyColors,x
    sta $2007
    inx
    cpx #16
    bne :-
    set $2000,$88
    rts
storyColors: .incbin "storyColors"

; Display background only. Never DMA the last room's sprites over a page.
storyDisplay:
    jsr cvPublish
    lda frameEdge
:
    cmp frameEdge
    beq :-
    bit $2002
    set $2005,0
    sta $2005
    set $2001,$0a
    jmp main
