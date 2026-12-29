# Raster Dreams

Choose **Load bundled ROM > Raster Dreams** in RackNES. A white diamond
floats in a sea of moving contours. Somewhere beyond it, eight sleeping
creatures are calling. Wake them in any order. There is no time limit.

## Play By Ear

Connect MIX, click the display and wait for two soft tones. Each pair
points to the nearest sleeping creature across the edges of the map.

| Listen for | Low | Middle | High |
| --- | --- | --- | --- |
| First tone (pulse 1) | Left | X aligned | Right |
| Reply (pulse 2) | Down | Y aligned | Up |

The closer you get, the sooner the reply arrives. When you first load the
cartridge, both notes are high. Move up and right. Tap O to ask again.
If the first tone drops to the middle, release Right. If the second
drops to the middle, release Up. The map wraps in both directions.

When both axes line up, the ring around you brightens. Tap O to wake the
creature. It sings back and a gold diamond lights at the top of the
screen. Follow the small gold pointer if you lose the trail. After all
eight are awake, their complete arrangement keeps playing. You can keep
exploring or press Enter to put them back to sleep.

| Default key | Player 1 | Action |
| --- | --- | --- |
| W A S D | D-pad | Swim |
| P | Hold B | Move at quarter speed |
| O | Tap A | Send sonar or wake a creature |
| Right Shift | Select | Mute or restore audio |
| Enter | Start | Pause or resume, or restart after completion |

Player 2 can change the palette with Left/Right, adjust Depth with Up/Down
and Warp with A/B. Start clears the steering offsets. Triangle and noise
stay silent. Try sending the two pulse outputs through separate delays.

## Hear The World Wake Up

Listen to DMC alone for the score, or use MIX to keep the two navigation
tones. Before the first discovery, DMC plays low swells on arrival and
on sonar calls. The first creature starts a 16-second cycle. Later
discoveries join at their next entrance, within about three seconds.
A new discovery never rewinds the phrase.

| Creature | Part |
| --- | --- |
| Moth | Bowed fifths |
| Nautilus | Falling glass tones |
| Jellyfish | Pairs of droplets |
| Cathedral | Low organ |
| Orbital | Two slowly beating tones |
| Flower | Reverse chimes |
| Obelisk | Plucked bass |
| Eclipse | A distant answering voice |

Each creature has six entrances in the cycle. Up to three parts overlap
at a time. The build renders seven possible combinations per beat so the
single DMC voice can play the exact mix for the creatures you have found.
Rate affects the visual tide and CV clock. The score follows the NES
clock. Select mutes audio and pauses the score until the next unmute.

## CV Genie

Attach Input Genie on the left and Output Genie on the right. The original
eight assignments on each side retain their indices. The new game adds
four choices to the Output Genie menu. Assign up to eight at a time.

| Input | Effect |
| --- | --- |
| Scene | Eight pitch registers and clock subdivisions within the same world |
| Palette | Sixteen color sets |
| Rate | Animation and phase clock, reverse below 5 V, stopped at 5 V |
| X / Y | World coordinates with controller steering added, wrapping at the edges |
| Depth | Resting radius of the particle ring |
| Warp | Angular spacing of the particles |
| Impulse | Rising trigger at 2 V sends sonar or wakes a nearby creature |

| Output | Signal |
| --- | --- |
| Phase / Sine / Cosine | Ramp and quadrature waves, 0-10 V |
| Motion X / Motion Y | Your position after steering |
| Energy | Sonar envelope falling from 10 V over 31 video frames |
| Cycle | One frame on phase wrap |
| Event | One frame on Impulse or a subdivision of the phase clock |
| Awake Count | 1.25 V per creature |
| In Reach | High within nine coordinate units of a sleeper on both axes |
| Awakened | One-frame gate for each discovery |
| All Awake | High from the last discovery until restart |

Try two slow, unrelated 0-10 V LFOs on **X** and **Y**. Return **In Reach**
to **Impulse** to wake creatures automatically. Patch **Awakened** to an
external envelope and **Awake Count** to a filter cutoff.

Rate selects -8 to +8 phase units per video frame. A cycle is 256 units.
Scene selects 8, 4, 2, 8, 4, 2, 4 or 8 subdivisions respectively. Steering
and sonar remain available with Rate at 5 V.

## Rebuild

Use Python 3, NumPy (tested with 2.3.5) and cc65's ca65 and ld65 on PATH.
The bundled [ROM](RasterDreams.nes) runs without these tools. It uses
NTSC MMC3 with four-screen mirroring, 512 KiB PRG and 128 KiB CHR.

```shell
python3 demos/raster-dreams/build.py
python3 demos/raster-dreams/classic/build.py
python3 demos/raster-dreams/check.py
make -C tests -j2
```

The game uses `racknes://raster-dreams-score` (CRC-32 `5C3AC50C`).
The same build also reproduces the [earlier sonar game](RasterDreamsSonar.nes)
for patches using `racknes://raster-dreams-sonar` (CRC-32 `E1D03BE8`).
Older patches using `racknes://raster-dreams` resume the original
[visualizer](RasterDreamsClassic.nes) (CRC-32 `65258BA5`). Its four
discovery outputs stay low. The original visualizer can flash.

## License

The [RackNES cartridge license](../../docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers this cartridge, its source, artwork and music. You may sell your
own performances and recordings under its musical output terms. Earlier
[license grants](../../LICENSING.md#original-cartridges) remain valid.
