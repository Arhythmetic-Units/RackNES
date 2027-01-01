; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Keep the underlying title or ending in screen for the music, map and
; Win event. Zero means the normal menu. Only P1 edges turn pages.
storyPage = $66a

beginStory:
    lda cvStart
    bne skipIntro
    lda press
    and #8
    beq skipIntro
    set storyPage,1
    jmp paintScreen
skipIntro:
    jmp crewMenu

readStory:
    lda press
    and #8
    bne closeStory
    lda press
    and #1
    beq holdStory
    ldx screen
    lda storyPage
    cpx #8
    bne endingPage
    cmp #5
    beq closeStory
    bne nextPage
endingPage:
    ; First Light ends at the recovered bin. After Rain continues to
    ; Penny's feast and the sock toss before the four runners take a bow.
    cmp #9
    beq closeStory
    cpx #11
    bne nextPage
    cmp #7
    beq closeStory
nextPage:
    inc storyPage
    jmp paintScreen
closeStory:
    set storyPage,0
    lda screen
    cmp #8
    beq skipIntro
    jmp paintScreen
holdStory:
    rts

; Each illustration replaces half a redundant ship animation pair.
; R6 stays on the menu while R7 reads a nametable from bank 60 or 61.
pictureBanks:
    dex
    lda picturePages,x
    sta $8001
    ora #2
    ldy #1
    sty $8000
    sta $8001
    set $8000,7
    txa
    lsr
    lsr
    lsr
    clc
    adc #60
    sta $8001
    txa
    jmp screenOffset
picturePages: .incbin "picturePages"
