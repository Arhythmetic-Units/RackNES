; SPDX-License-Identifier: LicenseRef-RackNES-Cartridge
; Signed A times Y. Return the full result in lhs, high byte in A.
multiply:
    sta sign
    cmp #128
    bcc :+
    jsr negate
:
    sta rhs
    tya
    bpl :+
    eor sign
    sta sign
    tya
    jsr negate
:
    sta lhs
    lda #0
    ldy #8
:
    lsr lhs
    bcc addDone
    clc
    adc rhs
addDone:
    ror
    ror lhs+1
    dey
    bne :-
    sta rhs
    lda lhs+1
    sta lhs
    lda rhs
    bit sign
    bpl :+
    lda #0
    sec
    sbc lhs
    sta lhs
    lda #0
    sbc rhs
:
    sta lhs+1
    rts

; Add a signed Q8.8 increment with saturation at either end.
integrate:
    clc
    lda state,x
    adc lhs
    sta state,x
    lda vx,x
    adc lhs+1
    bcc noCarry
    bit lhs+1
    bmi store
    lda #255
    bne store
noCarry:
    bit lhs+1
    bpl store
    lda #0
store:
    sta vx,x
    rts

; Euler, dt=1/64. One unit is four counts, X and Y centered on 128.
; rho = 12..35.5, sigma = 6..13, beta = 2..3.75.
lorenz:
    lda form
    lsr
    lsr
    lsr
    lsr
    lsr
    clc
    adc #6
    asl
    asl
    tay
    lda old+1
    sec
    sbc old
    jsr multiply
    ldx #0
    jsr integrate
    lda amount
    lsr
    lsr
    clc
    adc #48
    sta temp
    lda amount
    lsr
    lsr
    lsr
    clc
    adc temp
    sec
    sbc old+2
    tay
    lda old
    eor #128
    jsr multiply
    lda old+1
    eor #128
    ldy #4
    jsr subtractTerm
    ldx #1
    jsr integrate
    lda old+1
    eor #128
    tay
    lda old
    eor #128
    jsr multiply
    lda link
    lsr
    lsr
    lsr
    lsr
    lsr
    clc
    adc #8
    tay
    lda old+2
    lsr
    sta temp
    tya
    asl
    tay
    lda temp
    jsr subtractTerm
    ldx #2
    jsr integrate
    lda vx
    sec
    sbc vy
    clc
    adc offset
    sta vw
    lda vx
    eor old
    bpl :+
    inc eventA
:
    lda old+2
    cmp offset
    bcs :+
    lda vz
    cmp offset
    bcc :+
    inc eventB
:
    rts
subtractTerm:
    pha
    lda lhs
    sta temp+2
    lda lhs+1
    sta temp+3
    pla
    jsr multiply
    sec
    lda temp+2
    sbc lhs
    sta lhs
    lda temp+3
    sbc lhs+1
    sta lhs+1
    rts

; Unsigned 16 x 16, high half in product+2..3.
wide:
    lda #0
    sta product+2
    sta product+3
    ldy #16
:
    lsr rhs+1
    ror rhs
    bcc shift
    clc
    lda product+2
    adc lhs
    sta product+2
    lda product+3
    adc lhs+1
    sta product+3
shift:
    ror product+3
    ror product+2
    ror product+1
    ror product
    dey
    bne :-
    rts

; Q0.16 x*(1-x) scaled by 2 + 2*amount/256. Y/Z/W are delays.
logistic:
    lda vz
    sta vw
    lda vy
    sta vz
    lda vx
    sta vy
    ora state
    bne :+
    lda #64
    sta vx
:
    lda state
    sta lhs
    lda vx
    sta lhs+1
    sec
    lda #0
    sbc lhs
    sta rhs
    lda #0
    sbc lhs+1
    sta rhs+1
    jsr wide
    lda product+2
    sta lhs
    lda product+3
    sta lhs+1
    lda #0
    sta rhs
    lda amount
    sta rhs+1
    jsr wide
    clc
    lda lhs
    adc product+2
    sta state
    lda lhs+1
    adc product+3
    asl state
    rol
    sta vx
    cmp offset
    bcc :+
    lda vy
    cmp offset
    bcs :+
    inc eventA
:
    lda vx
    cmp vy
    bcs :+
    inc eventB
:
    rts

; A circular row of 24 cells with eight evenly spaced probes.
automata:
    lda amount
    lsr
    lsr
    lsr
    lsr
    lsr
    tax
    lda rules,x
    sta temp
    lda cells+23
    asl
    ora cells
    sta temp+1
    lda cells
    sta cells+24
    ldx #0
cell:
    lda temp+1
    asl
    ora cells+1,x
    and #7
    sta temp+1
    tay
    lda masks,y
    and temp
    beq :+
    lda #1
:
    sta future,x
    inx
    cpx #24
    bne cell
    jsr random
    cmp link
    bcs :+
    jsr random
    and #15
    tax
    lda future+4,x
    eor #1
    sta future+4,x
:
    ldx #23
:
    lda future,x
    sta cells,x
    dex
    bpl :-
    lda form
    lsr
    lsr
    lsr
    lsr
    tax
    ldy #0
probe:
    lda cells,x
    sta heads,y
    lsr
    rol vx
    inx
    inx
    inx
    cpx #24
    bcc :+
    txa
    sbc #24
    tax
:
    iny
    cpy #8
    bne probe
    lda old
    sta vy
    lda old+1
    sta vz
    lda old+2
    sta vw
    lda heads
    sta eventA
    lda heads+4
    sta eventB
    rts
rules: .byte 30,90,110,150,184,22,54,126
masks: .byte 1,2,4,8,16,32,64,128

; Reflect at the chamber walls, losing speed according to restitution.
particles:
    ldx #7
    lda #0
:
    sta heads,x
    dex
    bpl :-
    lda offset
    eor #128
    ldy #8
    jsr multiply
    sta temp
    lda amount
    lsr
    lsr
    lsr
    lsr
    lsr
    lsr
    sta temp+1
    ldx #3
ball:
    clc
    lda dx,x
    adc temp
    jsr limit
    sta dx,x
    jsr move
    sta px,x
    lda lhs
    sta dx,x
    lda dy,x
    clc
    adc temp+1
    jsr limit
    sta dy,x
    ; Reuse move for the vertical axis using the next four slots.
    lda py,x
    sta px+4,x
    lda dy,x
    sta dx+4,x
    txa
    clc
    adc #4
    tax
    jsr move
    sta py-4,x
    lda heads,x
    beq :+
    lda lhs
    bpl :+
    cmp #240
    bcc :+
    ; A powered floor returns low-energy particles to the chamber.
    lda link
    lsr
    lsr
    lsr
    lsr
    clc
    adc #14
    jsr negate
    sta lhs
:
    lda lhs
    sta dy-4,x
    txa
    sec
    sbc #4
    tax
    lda py,x
    sta vx,x
    dex
    bpl ball
    rts
limit:
    bmi :+
    cmp #25
    bcc limited
    lda #24
    rts
:
    cmp #232
    bcs limited
    lda #232
limited:
    rts
move:
    lda dx,x
    sta lhs
    bmi left
    clc
    adc px,x
    bcc limited
    bcs bounce
left:
    clc
    adc px,x
    bcs limited
bounce:
    lda #1
    sta heads,x
    txa
    and #1
    tay
    lda #1
    sta eventA,y
    lda lhs
    jsr negate
    sta lhs
    lda form
    cmp #224
    bcs :+
    lda lhs
    bpl decay
    inc lhs
    jmp :+
decay:
    dec lhs
:
    lda lhs
    bne :+
    lda px,x
    asl
    lda #3
    bcc positive
    lda #253
positive:
    sta lhs
:
    lda px,x
    rts

; Independent random steps with attraction to the preceding walker.
walk:
    lda amount
    lsr
    lsr
    lsr
    clc
    adc #1
    sta temp
    ldx #3
walker:
    jsr random
    cmp form
    bcc :+
    jsr random
    cmp offset
    jmp direction
:
    txa
    clc
    adc #1
    and #3
    tay
    lda old,x
    cmp old,y
direction:
    bcs down
    lda vx,x
    clc
    adc temp
    bcc moved
    inc eventA
    jmp boundary
down:
    lda vx,x
    sec
    sbc temp
    bcs moved
    inc eventB
boundary:
    ldy link
    cpy #64
    bcc reflect
    cpy #128
    bcc moved
    cpy #192
    bcs center
    lda old,x
    asl
    lda #0
    sbc #0
    eor #255
    jmp moved
center:
    lda #128
    bne moved
reflect:
    eor #255
moved:
    sta vx,x
    dex
    bpl walker
    lda eventA
    beq :+
    lda #1
    sta eventA
:
    lda eventB
    beq :+
    lda #1
    sta eventB
:
    rts

; Read the selected tap before shifting. At zero mutation the selected
; low bits repeat exactly, including non-power-of-two lengths.
register:
    lda form
    lsr
    lsr
    lsr
    lsr
    lsr
    tax
    lda vx
    and lowTap,x
    sta temp
    lda vy
    and highTap,x
    ora temp
    beq :+
    inc eventA
:
    lda amount
    cmp #255
    beq flip
    jsr random
    cmp amount
    bcs :+
flip:
    inc eventB
    lda eventA
    eor #1
    sta eventA
:
    lda eventA
    lsr
    rol vx
    rol vy
    rol vz
    rol vw
    rts
lowTap: .byte 4,8,16,64,128,0,0,0
highTap: .byte 0,0,0,0,0,2,8,128

; Two angular oscillators. Gravity acts on each arm, a torsion spring
; acts on the relative angle. Velocities are signed eighths of a turn unit.
pendulum:
    lda vx
    sec
    sbc vy
    tay
    lda link
    lsr
    lsr
    lsr
    lsr
    sta temp
    lda sine,y
    ldy temp
    jsr multiply
    sta temp+1
    ldx #1
arm:
    lda amount
    lsr
    lsr
    lsr
    lsr
    clc
    adc #2
    sta temp
    ldy vx,x
    lda sine,y
    ldy temp
    jsr multiply
    sta temp+2
    lda state+4,x
    sec
    sbc temp+2
    clc
    adc temp+1
    sta temp+3
    lda temp+1
    jsr negate
    sta temp+1
    lda steps
    and #31
    bne frictionCheck
    lda offset
    lsr
    lsr
    lsr
    lsr
    sta temp+6
    lda temp+3
    bmi pushBack
    clc
    adc temp+6
    jmp pushed
pushBack:
    sec
    sbc temp+6
pushed:
    sta temp+3
frictionCheck:
    lda form
    lsr
    lsr
    lsr
    lsr
    lsr
    tay
    lda steps
    and frictionMask,y
    bne :+
    lda temp+3
    beq :+
    bmi friction
    dec temp+3
    jmp :+
friction:
    inc temp+3
:
    lda temp+3
    jsr limit
    sta state+4,x
    ldy #32
    jsr multiply
    jsr integrateAngle
    dex
    bpl arm
    lda state+4
    asl
    asl
    eor #128
    sta vz
    lda state+5
    asl
    asl
    eor #128
    sta vw
    rts
frictionMask: .byte 255,127,63,31,15,7,3,1
integrateAngle:
    clc
    lda state,x
    adc lhs
    sta state,x
    lda vx,x
    adc lhs+1
    sta vx,x
    eor old,x
    bpl :+
    inc eventA,x
:
    rts

; Twelve agents steer towards the target and align with their neighbor.
; A short-range separation force prevents a stationary pile-up.
swarm:
    ldx #11
agent:
    txa
    tay
    dey
    bpl :+
    ldy #11
:
    sty temp+5
    .repeat 2,i
    .scope
    lda px+16*i,x
    sec
    sbc px+16*i,y
    bcs :+
    jsr negate
:
    cmp #16
    bcs attract
    lda px+16*i,x
    cmp px+16*i,y
    jmp steer
attract:
    jsr random
    cmp link
    bcs target
    lda dx+16*i,x
    eor #128
    sta temp
    lda dx+16*i,y
    eor #128
    cmp temp
    jmp steer
target:
    .if i = 0
    lda offset
    .else
    lda form
    .endif
    cmp px+16*i,x
steer:
    lda dx+16*i,x
    bcc minus
    clc
    adc #1
    jmp drift
minus:
    sec
    sbc #1
drift:
    jsr limit
    sta dx+16*i,x
    clc
    adc px+16*i,x
    sta px+16*i,x
    ldy temp+5
    .endscope
    .endrepeat
    dex
    bmi :+
    jmp agent
:
    ldx #11
    lda #0
    sta vx
    sta vy
    sta vz
    sta vw
centroid:
    .repeat 2,i
    ldy px+16*i,x
    lda twelfth,y
    clc
    adc vx+i
    sta vx+i
    .endrepeat
    dex
    bpl centroid
    ldx #11
spread:
    lda px,x
    sec
    sbc vx
    bcs :+
    jsr negate
:
    lsr
    lsr
    lsr
    lsr
    clc
    adc vz
    sta vz
    lda dx,x
    eor #128
    lsr
    lsr
    lsr
    lsr
    clc
    adc vw
    sta vw
    dex
    bpl spread
    lda amount
    lsr
    lsr
    cmp vz
    bcs :+
    inc eventB
:
    lda vx
    eor old
    bpl :+
    inc eventA
:
    rts
twelfth: .repeat 256,i
    .byte (i+6)/12
    .endrepeat
sine: .incbin "sine"
