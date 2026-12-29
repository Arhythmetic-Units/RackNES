# Acid Arcade

Load any of these three standalone NTSC cartridges in RackNES. The music
starts on the title screen. Expect moving patterns, color cycling and
flashing details.

On controller 1, tap Select on the title screen to toggle 1P or 2P. Tap
Start to play, pause, resume or retry. Select during a round or at the
results screen returns to the title and clears that round. Both players
use the same gameplay controls on their respective controllers.

## Hex Moth DX

[HexMothDx.nes](HexMothDx.nes) is a co-op boss fight. Move with Left and
Right, hold A to fire, and hold B for precise movement. Lead the moving
green orb. Land 48 hits before the gold projectiles take all three shared
health points. The attacks get denser every 16 hits.

## Lava Rally

[LavaRally.nes](LavaRally.nes) is a paddle duel against the computer or a
second player. Move with Up and Down. Hold A to dash or B to slow down.
Return the ball near either end of the paddle for a steep angle. The
first player to seven points wins.

## Dream Dive

[DreamDive.nes](DreamDive.nes) is a one-button flight game. Hold A for
upward thrust and release to fall. Both pilots must fit through each
opening. You share three health points. The gates accelerate after six.
Finish twelve to win.

For a Rack patch, try separate rhythmic gates on the two A inputs in
Dream Dive. Change each gate's duty cycle to control altitude. In Hex Moth
DX, hold A high and use alternating gates for Left and Right. The controls
are sampled once per game frame, so short pulses may be missed.

## Rebuild

Use Python 3.10 or newer, Pillow, and the cc65 toolchain with both
`ca65` and `ld65` on PATH. Tested with Pillow 13.0.0 and cc65 V2.19.
Run from the repository root to rebuild the three ROMs in this directory.

```shell
python3 demos/acid-arcade/build.py
```

The [asset and music generator](build.py) reuses the original
[Hex Moth generator](../hex-moth/build.py) for the boss, tile encoding and
synthesized DMC kick. Each build assembles the [shared engine](main.s)
with one of [moth.s](moth.s), [rally.s](rally.s) or [dive.s](dive.s).
The [linker configuration](cartridge.cfg) lays out 32 KiB of program ROM
and four 8 KiB CHR banks for iNES mapper 3.

The game code, artwork, soundtracks and cartridges are provided under
[GPL-3.0-or-later](../../LICENSE). Keep the corresponding source available
with any distribution.
