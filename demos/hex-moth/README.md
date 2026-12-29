# Hex Moth

Load [HexMoth.nes](HexMoth.nes) in RackNES. The ship flies and fires on its
own. The boss fight loops indefinitely, with decorative hearts and health bar.
There are no collisions, deaths, or menus. The display includes rapid motion,
glitch effects, and flashing details.

## Play With Gates

Use controller 1. Hold Left or Right to steer, then release to return to
autopilot. Hold A to replace pulse 1 with a laser sweep and change the beam
color. Hold B to repeat a 16-frame slice of the score and shake the screen.
The song clock keeps moving underneath. The slice follows the current
256-frame page of the score, so a long hold can change sound.

At the default clock, the 16 bars take about 25.6 seconds. Try a short gate
on B at the end of a bar. Patch pulse 1 through delay, send the noise through
a filter, and leave the triangle bass, pulse 2 and DMC kick in the mix.

## Rebuild

With Python 3.10 or newer and Pillow installed, run this from the repository
root to regenerate the cartridge beside the script. Tested with Pillow 13.0.0.

```shell
python3 demos/hex-moth/build.py
```

The [generator](build.py) contains the original 6502 program, pixel art,
score and synthesized kick. It builds an NTSC iNES mapper 3 image with
32 KiB of program ROM and four 8 KiB graphics banks. The program, graphics,
music and cartridge are provided under [GPL-3.0-or-later](../../LICENSE).
Keep the corresponding source available with any distribution.
