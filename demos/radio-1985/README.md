# Radio 1985

Choose **Load bundled ROM > Radio 1985** in RackNES and connect MIX.
Night Drive starts immediately. Click the screen to tune the receiver.
The [cartridge](Radio1985.nes) also runs as a standalone NTSC NROM game.

## Find A Station

| Dial | Station | Broadcast |
| --- | --- | --- |
| 016 | Night Drive | Syncopated lead, triangle bass and noise drums |
| 048 | Beacon | The letters R A C K in Morse on pulse 1 |
| 080 | Dub Harbor | Offbeat chords and echoes over bass |
| 112 | Data Error | A changing burst of scrambled pitches and percussion |
| 144 | Far Orbit | Two alien signals sweeping in opposite directions |
| 176 | Dawn | A rising and falling arpeggio |

RackNES seeds the radio on each fresh load. Every 16 steps the receiver
picks one of four arrangements. The Morse message stays intact. Reception
swells and fades, with short crackles as you move the dial and occasional
bursts even at the center. Hold freezes the music while interference keeps
changing. Rewind resets the beat and leaves the generator running. Saved
states resume the same stream. Standalone emulators with zeroed RAM start
from a fixed seed and tuning gestures change the stream.

All six share a 64-step loop. Tune away and back to catch a different part
of the broadcast. Watch the strip below the dial trace the lead pitch.
The station name disappears more than four ticks from center. Keep tuning
to hear the bass drop out and the pulse voices fade into static.

| Controller 1 | Default key | Action |
| --- | --- | --- |
| Left / Right | A / D | Fine tune, hold to sweep |
| Up / Down | W / S | Jump to the next or previous preset, wrapping at the ends |
| A | O | Toggle Hold to freeze the current step |
| B | P | Toggle squelch to silence unlocked signals |
| Select | Right Shift | Rewind all stations |
| Start | Enter | Toggle mute while time keeps passing |

## CV Genie

Try a slow 0-10 V triangle LFO on Dial. Patch Station Lock to an envelope
and Lead Pitch to an oscillator. For a different rhythm, unplug Dial and
trigger Next Station with a clock. Continuous inputs override the matching
buttons while patched. Disconnecting a continuous control leaves its last
value in memory.

| Input | Range or action | Output | Meaning |
| --- | --- | --- | --- |
| Dial | 0-191 | Dial | Current tuning |
| Frames per Step | 2-14, default 7 | Nearest Station | 0, 2, 4, 6, 8 or 10 V |
| Hiss | 0-7 extra noise, replaces drums above zero | Signal Strength | 10 V at center, 0 V between stations |
| Squelch | Gate | Station Lock | High within four ticks of center |
| Hold | Gate | Lead Pitch | Last pulse 1 note, 1 V/octave, C4 at 0 V |
| Mute | Gate | Lead Gate | High while pulse 1 sounds |
| Next Station | Rising trigger | Step Clock | One frame per step, stops on Hold |
| Rewind | Rising trigger | Noise Level | Noise channel volume including drums |

Inputs and outputs follow the table from top to bottom at `$60-$67` and
`$70-$77` respectively. Stepped inputs round across 0-10 V. Gate inputs
and triggers use 2 V. Lower triggers to 0.1 V or less to rearm. The ROM
polls once per frame, so triggers in the same frame can merge. Output
gates use 10 V. Pitch assumes normal clock speed.

## Rebuild

From the repository root with Python 3.10 or newer and cc65 tools
(ca65 and ld65) on PATH, run the following command.

```shell
python3 demos/radio-1985/build.py
```

The build generates the art and score locally. If the ROM changes, update
its payload CRC in the Genie catalog, documentation and tests.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
