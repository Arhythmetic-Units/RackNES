"""Replay each Noise Department patch through the RackNES APU."""
from array import array
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[1] / 'tests/.build/racknes'


def check(folder):
    events = ['0 0 0']
    for i in range(9):
        start = 20 + i*60
        # Fire, advancing the effect at the same time after the first shot.
        events.extend([f'{start} {129 if i else 1} 0', f'{start+2} 0 0'])
    script = folder/'pad'
    script.write_text('\n'.join(events)+'\n')
    subprocess.run([RUNNER, '--replay', HERE/'NoiseDepartment.nes',
                    folder/'shots', '48000', '560', script], check=True)
    samples = array('h', (folder/'shots.s16le').read_bytes())
    if sys.byteorder != 'little':
        samples.byteswap()

    def peak(frame, length, channel):
        first = round(frame * 798.68)*5 + channel
        return max(map(abs, samples[first:first+round(length * 798.68)*5:5]))

    for i in range(9):
        start = 20 + i*60
        assert (peak(start+2, 20, 0) > 100) == (i != 6), i
        assert (peak(start+2, 20, 3) > 100) == (i not in (2, 3, 7)), i
        for channel in (0, 3):
            assert peak(start+50, 6, channel) < 10, (i, channel)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp))
