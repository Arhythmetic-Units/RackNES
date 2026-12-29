"""Check Pulse Bay using the RackNES headless replay executable."""
from array import array
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[1] / 'tests/.build/racknes'


def replay(folder):
    # Isolated keys, loop with a rest, ensemble, clear, then automatic wrap.
    events = [(0, 0, 0)]
    for i, key in enumerate([64, 32, 16, 128, 2, 1]):
        events.extend([(60+i*48, key, 0), (96+i*48, 0, 0)])
    events.extend([
        (360, 72, 0), (361, 64, 0), (390, 0, 0),
        (420, 8, 0), (421, 0, 0), (480, 1, 68), (481, 1, 64),
        (510, 0, 8), (511, 0, 0), (540, 8, 0), (541, 0, 0),
        (600, 9, 0), (601, 1, 0), (630, 0, 0),
        (1170, 8, 0), (1171, 0, 0),
        (1180, 4, 0), (1181, 0, 0), (1190, 4, 0), (1191, 0, 0),
        (1200, 4, 0), (1201, 0, 0), (1210, 64, 0), (1260, 0, 0)])
    script = folder / 'input.txt'
    script.write_text(''.join(f'{t} {p} {q}\n' for t, p, q in events))
    subprocess.run([RUNNER, '--replay', HERE/'PulseBay.nes', folder/'out',
                    '48000', '1320', script], check=True)
    samples = array('h', (folder/'out.s16le').read_bytes())
    if sys.byteorder != 'little':
        samples.byteswap()
    return samples


def check(samples):
    def window(channel, frame, length):
        # NTSC video frames at 48 kHz, five interleaved channels.
        first = round(frame * 798.68) * 5 + channel
        return samples[first:first+round(length * 798.68)*5:5]

    def pitch(channel, frame, hz):
        data = window(channel, frame, 20)
        crossings = sum(a < 0 <= b for a, b in zip(data, data[1:]))
        actual = crossings * 48000 / len(data)
        assert abs(actual - hz) < 5, (channel, frame, actual, hz)

    def silent(channel, frame):
        assert max(map(abs, window(channel, frame, 5))) < 10, (channel, frame)

    for i, hz in enumerate([261.63, 293.66, 329.63, 392, 440, 523.25]):
        pitch(0, 66+i*48, hz)
        silent(0, 102+i*48)
    pitch(1, 425, 261.63)
    silent(1, 462)
    pitch(0, 485, 523.25)
    pitch(1, 485, 261.63)
    pitch(2, 485, 130.81)
    for frame in (481, 511):
        assert max(map(abs, window(3, frame, 5))) > 500
    for channel in range(5):
        silent(channel, 560)
    silent(1, 1100)
    pitch(1, 1117, 523.25)
    silent(1, 1155)
    assert max(map(abs, window(0, 1212, 4))) > 500
    silent(0, 1240)  # Pluck decays even while held.


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        check(replay(Path(tmp)))
    print('Pulse Bay audio checks passed.')
