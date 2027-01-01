"""Original one-bit percussion for the fixed DMC window. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge"""
from math import exp, pi, sin
from random import Random


def hit(kick, clap, strength=1):
    rng=Random(888)
    out=bytearray(641)
    level=64
    smooth=0
    for i in range(8*len(out)):
        t=i*54/1789773
        smooth=.56*smooth+.44*rng.uniform(-1,1)
        value=0
        if kick:
            phase=2*pi*(49*t+2.2*(1-exp(-80*t)))
            value+=exp(-18*t)*(41*sin(phase)+9*sin(phase*2))
            value+=18*exp(-290*t)*smooth
        if clap:
            value+=exp(-41*t)*18*sin(2*pi*192*t)
            for delay in (0,.009,.016):
                if t>=delay:
                    value+=smooth*38*exp(-34*(t-delay))
        target=64+strength*value*min(1,(8*len(out)-i)/320)
        if level<target:
            out[i//8]|=1<<(i%8)
            level+=2
        else:
            level-=2
    assert abs(level-64)<=2
    return bytes(out)


def kit():
    return b''.join(sample.ljust(768,b'\0') for sample in
                    [hit(True,False),hit(False,True),hit(True,True),hit(False,True,.38)])
