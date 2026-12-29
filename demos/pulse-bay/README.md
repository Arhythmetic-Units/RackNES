# Pulse Bay

Right-click RackNES and choose **Load bundled ROM > Pulse Bay**.
Connect MIX and click the screen to play. The cartridge starts silent.
Hold a note to hear it and release it to stop. You can also load
[PulseBay.nes](PulseBay.nes) in an NTSC NES emulator.

## Play The Lead

Controller 1 plays a C major pentatonic scale. The newest key takes priority.
Hold one key and tap another to alternate between them.

| NES button | Default RackNES key | Note |
| --- | --- | --- |
| Left | A | C4 |
| Down | S | D4 |
| Up | W | E4 |
| Right | D | G4 |
| B | P | A4 |
| A | O | C5 |

Tap Select (Right Shift) to switch between Square, Reed, Pin and Pluck.
The first three sustain with different pulse widths. Pluck fades out while
held. Release and press again to retrigger it.

## Record A Loop

1.  Tap Start (Enter) to record. Press a note at the same time to start
    without a rest.
2.  Tap Start again on the next downbeat. The phrase repeats immediately,
    including rests and tone changes. Play a new lead over it.
3.  Tap Start once more to clear the loop and return to READY.

The strip shows the tape position. Each block represents 32 frames. At
512 frames (about 8.5 seconds at normal speed), playback starts automatically.
The loop lives in RAM and clears on reset. Changing the emulation clock
changes both pitch and playback speed.

## Add Bass And Drums

Controller 2 uses the same six buttons for triangle bass one octave lower.
Tap Select for a short hi-hat or Start for a snare. These parts stay live
during recording. In RackNES, patch gates into the second controller for
accompaniment. Hold gates for at least one video frame.

The lead uses pulse 1, the loop uses pulse 2, bass uses triangle and drums
use noise. Connecting an individual output removes it from the RackNES mix.

## CV Genie

Load the bundled Pulse Bay with Input Genie on the left and Output Genie
on the right. Both expanders select the map automatically. Assign the rows
in any order. For a first patch, send 6 V to Lead Note and 5 V to Lead Gate.
You should hear G4. Patch Lead Pitch to an oscillator and Lead Gate to its
envelope to double the sound.

| Input Genie | Control | Output Genie |
| --- | --- | --- |
| Lead Note | 0, 2, 4, 6, 8, 10 V select C4, D4, E4, G4, A4, C5 | Lead Pitch |
| Lead Gate | High plays the selected lead note | Lead Gate |
| Bass Note | Same steps, one octave down | Loop Pitch |
| Bass Gate | High plays the selected bass note | Loop Gate |
| Tone | 0, 3.33, 6.67, 10 V select Square, Reed, Pin, Pluck | Bass Pitch |
| Loop Advance | Trigger to record, play, then clear | Bass Gate |
| Hi-Hat | Trigger a short noise hit | Drum Gate |
| Snare | Trigger a longer hit, taking priority over the hat | Loop Start |

Note and tone inputs round to the nearest step. A gate at 2 V or higher
overrides that player's note buttons. Hold it for at least one video frame
(about 17 ms at normal speed). Release it to return to the pad. Disconnect
Tone to use Select. Trigger inputs fire at 2 V and rearm at 0.1 V or below.
Multiple triggers on one input within a frame can merge.

Pitch outputs hold the last note at 1 V/octave with C4 at 0 V. They report
the nominal note even when the emulation clock changes. Note gates send
10 V while sounding, including the decay of Pluck. Drum Gate and Loop Start
send 10 V for one frame per hit or playback cycle. Consecutive high frames
produce a continuous gate. Leave **Trigger on byte change** off for these
signals.

## Build And Check

The included ROM is a mapper 0 cartridge with 16 KiB PRG and 8 KiB CHR.
To rebuild from the repository root, use Python 3.9 or later with the
cc65 tools `ca65` and `ld65` on your path.

```shell
python3 demos/pulse-bay/build.py
```

For the optional audio checks, follow the [Rack SDK setup](../../CONTRIBUTING.md#configure-the-rack-sdk).
From the repository root on macOS with Rack two directories above it, run

```shell
make -C tests -j2
DYLD_LIBRARY_PATH=../.. python3 demos/pulse-bay/check.py
```

The replay checks tuning, rests, overlapping voices, percussion, loop
clearing, automatic wrap and pluck decay at 48 kHz.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
