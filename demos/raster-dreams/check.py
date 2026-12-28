"""Check all score combinations in the assembled ROM. SPDX-License-Identifier: GPL-3.0-or-later"""
from pathlib import Path

import numpy as np

rom = Path(__file__).with_name('RasterDreams.nes').read_bytes()
prg = rom[16:16 + 512*1024]
table = np.frombuffer(prg, 'u1', 4096, 62*8192 + 4096).reshape(16, 256)
samples = np.frombuffer(prg, 'u1', 112*4096).reshape(112, 4096)
bits = np.unpackbits(samples[:, :4081], axis=1, bitorder='little')
dac = np.cumsum(bits.astype(int)*2 - 1, axis=1)
assert dac.min() >= -12 and dac.max() <= 115 and not dac[:, -1].any()
# Average away the ultrasonic carrier before comparing the seven rendered
# mixes to the sum of their constituent solos.
audio = dac[:, :32640].reshape(112, -1, 12).mean(axis=2)
assert (audio.std(axis=1) > .25).all()
solo = table[:, 1 << np.arange(8)]
assert ((solo != 255).sum(axis=0) == 6).all()
assert ((solo != 255).sum(axis=1) == 3).all()
for beat, row in enumerate(table):
    players = np.flatnonzero(solo[beat] != 255)
    assert set(row) == {255, *range(7*beat, 7*beat+7)}
    for mask, sample in enumerate(row):
        selected = [solo[beat, i] for i in players if mask & (1 << i)]
        if not selected:
            assert sample == 255
        else:
            assert sample < 112
            error = audio[sample] - audio[selected].sum(axis=0)
            assert np.sqrt(np.mean(error**2)) < .25
print('All 256 discovery sets match the eight solo parts over 16 beats.')
