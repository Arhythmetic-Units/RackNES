# Orbit 16

Load [Orbit16.nes](Orbit16.nes) in RackNES or on an NTSC NES flash cartridge.
It starts playing immediately. This mapper 0 cartridge uses 16 KiB of PRG ROM
and 8 KiB of CHR ROM. It needs no samples or external clock.

The sixteen columns are sixteenth notes. Each lit square marks a pitch in
the current scale. The gold column tracks playback. Pulse 1 plays the grid,
and Pulse 2 answers three steps later, an octave higher. Triangle bass
cycles through four bars underneath. Noise supplies the drum part.

In FLOW mode the synth rerolls one step each bar. Quarter-note positions
always play. Density reveals or hides the other notes. Reset repeats the
initial sequence. The timing of a new pattern request changes the result.

## Controller 1

| Button | Action |
| --- | --- |
| Up / Down | Select tempo, scale, pulse shape or density |
| Left / Right | Cycle through the selected setting |
| A | Generate a fresh pattern, even while locked |
| B | Toggle FLOW and LOCK to let the pattern evolve or keep it |
| Select | Mute or restore drums |
| Start | Pause or resume on the next step |

Tap Left or Right to change tempo by one BPM or hold to scroll. The tempo
ranges from 40 to 240 BPM at normal NTSC speed. The four scales are
C minor pentatonic, C major pentatonic, C Dorian and C Lydian. Pulse sets
the lead duty cycle to 1/8, 1/4 or 1/2. PWM narrows it as each note decays.

In RackNES, try patching a slow gate into A and a second gate into B.
Leave each gate high and low for at least one video frame each. Route
Pulse 2 through a delay and take the remaining voices from Mix.

## CV Genie

Right-click RackNES and choose **Load bundled ROM > Orbit 16**.
Both Genies detect Orbit 16. Click each row to assign a control on the left or
a signal on the right. The two columns below suggest one patch. Rows can be
assigned freely.

| Input Genie | Control | Output Genie |
| --- | --- | --- |
| Tempo (BPM) | 0-10 V sets 40-240 BPM, rounded to whole BPM | Lead Pitch |
| Scale | Minor pentatonic, major pentatonic, Dorian, Lydian | Lead Gate |
| Pulse Shape | 1/8, 1/4, 1/2, PWM | Echo Pitch |
| Density | Low, mid, high, full | Echo Gate |
| Pattern Lock | High freezes mutation | Bass Pitch |
| Drum Mute | High silences noise | Bass Gate |
| Pause | High stops playback | Drum Gate |
| New Pattern | Rising edge rerolls all 16 steps | Step Clock |

For the four-position controls, use 0, 3.33, 6.67 and 10 V. Gates go high at
2 V. New Pattern rearms at 0.1 V or below. Commands within a video frame
can merge. Disconnect a continuous input to return control to the pad.
The last value stays in memory until you change it.

Pitches hold through rests at 1 V/octave with C4 at 0 V. Patch a pitch to
an oscillator and its gate to an envelope. Leave Trigger on byte change off.
Each note onset, drum hit and sixteenth-note step sends a 10 V gate for
about one video frame, including repeated notes. RackNES clock changes
scale playback speed and NES tuning. Pitch CV follows the nominal notes.
The bundled cartridge path follows the plugin when a patch moves.

## Rebuild

From the repository root with Python 3.8 or newer and cc65 tools
(`ca65` and `ld65`) on PATH, run the following command.

```shell
python3 demos/orbit-16/build.py
```

[build.py](build.py) generates the graphics and tuning tables, then assembles
[main.s](main.s) using [cartridge.cfg](cartridge.cfg).
When changing the image, update the headerless CRC in `src/GameMaps.hpp`,
`tests/cv_genie.cpp` and `docs/game-maps.md` together.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
