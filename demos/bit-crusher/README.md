# Bit Crusher

Choose **Load bundled ROM > Bit Crusher** on RackNES or open
[BitCrusher.nes](BitCrusher.nes) in an NTSC NES emulator. Connect MIX
at a low level. Foundry starts at 128 BPM. Each machine lights on a hit.
Patch an individual channel to remove it from MIX.

| Machine | Audio port | Sound |
| --- | --- | --- |
| Press | Triangle | Descending kick |
| Hammer | Pulse 1 | Swept snare body |
| Gear | Pulse 2 | Pitched metal hits |
| Steam | Noise | Hats and rattles |
| Scrap | DMC | Eight original synthesized samples |

## Program A Beat

Click the screen. Use controller 1 or these default single-player keys.

-   WASD moves the outlined cursor. O (A) toggles a hit, P (B) toggles its
    accent and Enter (Start) pauses the sequencer. Existing sounds ring out.
    Green marks a hit, white an accented hit and a horizontal dash the
    playback position. A muted row hides its hits.
-   Right Shift (Select) toggles editing. W/S chooses a setting and A/D
    changes its value. Hold to scroll. Exit editing to move the cursor.
-   TEMPO, SWING, KIT, PATTERN, TUNE, DECAY and CHAOS affect all tracks.
    LOCK, FLOW or STOP shows the selected pattern. The kit name is on the right.
    The 16 patterns come in eight pairs, each with a busier second bar.
    Pattern changes select the edit page immediately and play from the
    next bar. A kit change preserves the beat.
-   LENGTH (1-64) and MUTE (0/1) affect the selected track. Longer tracks
    read consecutive 16-step pages, wrapping from pattern 15 to 0. Try
    setting Gear to seven steps against the 16-step drums.
-   SOUND adds 0-7 to the kit index for one cell, wrapping at eight. REPEAT
    requests 1-4 strikes two video frames apart. The next step cancels
    unfinished repeats. CHANCE 1 plays every time and 2 gives a seeded
    half chance. These settings and accents survive toggling a hit off.
    Accents lengthen synthesized hits and boost pulse and noise levels.
-   Save your Rack patch to keep edits. Reloading the ROM starts fresh.

## Generate A Groove

Press Right Shift to enter editing. O (A) replaces the selected 16-step
page across all five tracks, including its accents and parameter locks.
Save a snapshot first to keep the old beat. P (B) switches between LOCK
and FLOW. Press Right Shift again to see the mode next to the page number.

FLOW flips one hit or rest per track on each downbeat. It preserves the
four kick positions, the two backbeats and the four offbeat hats. New
patterns start with these anchors accented. Other settings on each step
survive evolution. LOCK freezes the current variation. You can still
generate a new pattern while locked. Try a short Gear loop over a
changing four-on-the-floor groove.

## Perform With Controller 2

Hold A to repeat the last step of each track, B to randomize sounds,
Left to mirror steps inside each page, Right for rapid repeats, Up for
double speed, Down for half speed or Select for blackout. The transport
keeps moving. Start restarts the pattern and random seed. A controller
gate can play each trick while controller 1 edits.

## CV Genie

Attach Input Genie on the left and Output Genie on the right. Both detect
Bit Crusher automatically. Pick up to eight assignments per side. Input
ranges span 0-10 V. Connected CV takes priority over edits.

| Input | Range or action |
| --- | --- |
| Tempo (BPM) | 40-240 at normal speed, 4 V for 120 |
| Swing | 50-75 percent, 0 V for straight steps |
| Kit | 0-7, Foundry through Meltdown |
| Pattern | 0-15, quantized to the bar |
| Tune | 0-15, changes periods, noise color and DMC rate |
| Decay | 0-15, envelope duration and sample length |
| Chaos | 0-255, increasing probability of inverting each hit or rest |
| Fill | Rising edge adds four steps of rolls above the kick |
| Clock Hold | High stops internal steps |
| Advance | Rising edge plays one step, including while held |
| Restart | Rising edge plays step zero and resets the playback seed |
| New Pattern | Rising edge generates a fresh page |
| Toggle Flow | Rising edge switches between FLOW and LOCK |

Press, Hammer, Gear, Steam and Scrap send 10 V for one video frame per
strike. Accent marks steps with an accented hit. Step sends 0-10 V across
positions 0-15. Bar marks step zero and Step Clock marks every step.
Flow stays high during evolution. Pattern Change pulses on generation
and each FLOW edit. The original pre-FLOW version is retained for older
patches and lacks these four generator assignments.
Triggers are sampled once per video frame. Allow a low frame between
strikes for distinct gates. Chaos and fills leave the grid intact.

Try 5 V into Clock Hold and an external sixteenth-note pulse into Advance.
Send Press to a bass envelope and Bar to Fill for a roll after each downbeat.
Patch a slow attenuated LFO into Chaos and return it to 0 V for the written
groove.

## Rebuild

Use Python 3 and cc65 with ca65 and ld65 on PATH. No sample files or
graphics packages are required.

```shell
python3 demos/bit-crusher/build.py
make -C tests -j2
```

The [generator](build.py) writes a mapper 0 cartridge with 32 KiB PRG and
8 KiB CHR. Its [program](main.s) stores one track per RAM page at
`$0300-$07FF`. Update the catalog and regression CRC after ROM changes.
Retain the original binary and URI when shipping incompatible revisions
because patches resume at saved CPU addresses.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
