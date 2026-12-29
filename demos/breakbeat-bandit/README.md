# Breakbeat Bandit

Choose **Load bundled ROM > Breakbeat Bandit** in RackNES. Connect
**MIX** or patch **DMC** directly. The break starts at 164 BPM. The ROM
plays 16 original drum slices on one DMC voice. Each hit cuts off the last.
The sounds are synthesized at build time. There is no live audio input.

## Play The Break

Click the screen and use Player 1. The top pointer follows the last slice
on the waveform. The bottom pointer follows the two-bar sequence.

| NES | Rack key | Action |
| --- | --- | --- |
| Left / Right | A / D | Choose a slice from 00 to 15 |
| A | O | Play the selected slice immediately |
| B | P | Hold to repeat the last hit every three frames |
| Up / Down | W / S | Raise or lower DMC rate, wrapping at the ends |
| Select | Right Shift | Return to BASE or cycle the four fixed patterns |
| Select + Up | Right Shift + W | Generate a new break |
| Select + Down | Right Shift + S | Toggle FLOW and LOCK |
| Start | Enter | Stop the sequence or restart from step 00 |

Try tapping D twice for snare 02. Tap O, then hold P to roll it. The clock
keeps moving. Release P to rejoin on the next eighth note. Stop with Enter
to play isolated hits. Rate changes apply to the next hit. Reverse order
plays the slices from last to first, each facing forward.

## Generate A Break

Hold Right Shift to see the shortcuts. Tap S to enter FLOW. The kick
lands on beats one and three and the snare on two and four. Each bar
changes one of its four offbeats. Tap S again with Right Shift held to
LOCK the current two-bar pattern. Tap W with Right Shift held to replace
all eight offbeat choices without changing FLOW or LOCK. From BASE this
starts in LOCK. The timing of a reroll influences the next pattern.

Tap Right Shift alone to return to BASE. Mix selects the fixed pattern
you return to. Tap again to cycle the original break, two remixes and
reverse order. Chops and rolls work in all three modes.

For hands-free variation, patch gates to **Player 2 A** to reroll and
**Player 2 B** to switch FLOW and LOCK. Allow at least one video frame
high and one low. Try sending a divided clock to A every eight bars.
Clock Hold stops automatic changes until you trigger Advance or release
the hold. The active pattern and generator state travel with SAVE/LOAD.

Patches saved with the earlier bundled ROM reopen that version. Load
the current bundled example to use FLOW.

## CV Genie

| Input | Range or action | Output | Meaning |
| --- | --- | --- | --- |
| Tempo (BPM) | 80 to 220 | Step | Current eighth note, 0 to 15 |
| Sample Rate | DMC index 0 to 15 | Last Slice | Last hit, 0 to 15 |
| Mix | BASE pattern 0 to 3 | Step Clock | Each sequence step |
| Slice | Manual slice 0 to 15 | Loop Start | Step 0 |
| Chop | Trigger selected slice | Kick | Kick slice |
| Roll | Gate repeats last hit | Snare | Snare slice |
| Clock Hold | Gate freezes internal clock | Hat | Hat slice |
| Advance | Trigger one step and restart timing | Hit | Any slice |

The first four inputs round 0-10 V to the nearest setting. Gates and
triggers activate at 2 V. Return triggers to 0.1 V or less to rearm.
Step and Last Slice span 0-10 V. The other outputs pulse at 10 V for
one video frame. Events in one frame can merge. Chop takes priority
over Roll, then the sequence. Tempo assumes normal emulation speed.

For external sync, hold Clock Hold high and patch an eighth-note clock
to Advance. Feed Last Slice through an attenuator into Sample Rate to
repitch each following hit. Use Snare to open a send to a delay.

## Rebuild

Use Python 3.10 or later and cc65 with ca65 and ld65 on PATH. From the
repository root run the following commands.

```shell
python3 demos/breakbeat-bandit/build.py
make -C tests -j2
```

The builder generates the waveform, graphics and DPCM samples, then
assembles [BreakbeatBandit.nes](BreakbeatBandit.nes). It prints the
PRG and CHR checksum used by [CV Genie](../../docs/game-maps.md).

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
