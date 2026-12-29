# Noise Department

Choose **Load bundled ROM > Noise Department** in RackNES, connect MIX
and click the screen. Press **O** to fire a laser. Tap **D** to switch to
Blast and hold **P** for a barrage. Try sending Pulse 1 through a delay
while leaving the noise on MIX.

The [cartridge](NoiseDepartment.nes) also runs as an NTSC mapper 0 ROM.
It starts silent and synthesizes effects directly on Pulse 1 and Noise.

## Controller 1

| Keyboard | Pad | Action |
| --- | --- | --- |
| W / S | Up / Down | Choose a row |
| A / D | Left / Right | Change the effect or move a slider |
| O | A | Fire once, restarting any current sound |
| P | B | Hold for a burst |
| Enter | Start | Toggle automatic bursts. The lamp beside the name lights up |
| Right Shift | Select | Roll and play a new sound on release |
| Right Shift + Enter | Select + Start | Toggle FLOW and automatic playback together |
| Right Shift + P | Select + B | Restore Laser and all sliders, stop repeats |

Cycle through Laser, Blast, Jump, Power Up, Engine, Steps, Thunder, Bubbles
and Robot. All edits affect the sound in progress. Pitch shifts the contour
by -8 to +7 semitones. Decay stretches it from 16 to 256 frames. Sweep
bends the tail down or up. Repeat sets the interval between shots from 32
to 2 frames. Mutation adds repeatable pitch jitter. At normal speed there
are about 60 frames per second.

## Generate Sounds

Hold Right Shift, tap Enter and release Right Shift. **FLOW** rolls a new
effect and five slider positions on each shot. Tap Enter to stop and keep
the last sound. Tap Right Shift alone during FLOW to roll once and repeat
that sound. Hold Right Shift and tap P to restore the defaults.

Try patching Repeat to a steady voltage and Effect to a slow sequencer.
FLOW varies the remaining controls while your cables hold the rhythm and
choose the sound. Resetting the cartridge restarts the same series of rolls.

## CV Genie

Try a clock on Fire and a slow triangle LFO on Effect. Send Envelope to a
filter cutoff and Hit to a second percussion voice.

| Input | Action | Output | Signal |
| --- | --- | --- | --- |
| Effect | 0-10 V selects Laser through Robot | Effect | Selected effect, 1.25 V per step |
| Pitch | Transpose | Active | Gate for the entire effect |
| Decay | Short to long | Hit | One-frame gate per shot |
| Sweep | Falling to rising | Pitch | Held pitch contour, 1 V/oct with C4 at 0 V |
| Repeat | Slow to fast | Pulse Level | Pulse volume |
| Mutation | Clean to unstable | Noise Level | Noise volume |
| Fire | Rising trigger | Envelope | Higher of the two volumes |
| Burst | Repeat while high | Auto | Start button latch state |

Sliders take 0-10 V in 16 steps. Connected rows override pad edits. Removing
a slider cable leaves its last value. Burst releases when unplugged and
the current shot finishes. Fire and Burst use a 2 V threshold. The ROM
reads controls once per frame. The three volume outputs span 0-10 V.
Pitch follows the noise contour even when the pulse is silent.

## Rebuild And Check

With Python 3 and cc65 on PATH, run from the repository root.

```shell
python3 demos/noise-department/build.py
make -C tests -j2
DYLD_LIBRARY_PATH=../.. LD_LIBRARY_PATH=../.. python3 demos/noise-department/check.py
```

The replay check uses the default Rack tree at `../..`. It verifies voice
activity and release for all nine effects.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
