# RackNES

**An NES as if it were designed by Bob Moog.** A voltage-controlled Nintendo
Entertainment System emulator for VCV Rack 2, by **Arhythmetic Units**. Play
with your keyboard or gates, reshape game time with CV, and turn saved
moments into musical patterns. Add **CV Genie** to read and write game memory.

[![Latest GitHub Release][ReleaseBadge]][LatestRelease]
[![VCV Library: Rack 2][VCVBadge]][VCVLibrary]
[![Plugin License: GPL-3.0-or-later][LicenseBadge]](LICENSING.md)
[![DOI][zenodo-badge]][zenodo]

[zenodo-badge]: https://zenodo.org/badge/DOI/10.5281/zenodo.25516969.svg
[zenodo]: https://doi.org/10.5281/zenodo.25516969

**[Get it on VCV Library][VCVLibrary]** |
[RackNES manual (PDF)][RackNES] | [CV Genie manual (PDF)][CVGenie] |
[Changelog](CHANGELOG.md)

<p align="center">
  <img alt="CV Genie input expander"
       src="manual/CVGenie/img/Panel.png" width="16%">
  <img alt="RackNES between the two expanders"
       src="manual/RackNES/img/Panel.png" width="64%">
  <img alt="CV Genie output expander"
       src="manual/CVGenie/img/Output.png" width="16%">
</p>

## Get Started

1.  Add RackNES from the [VCV Library][VCVLibrary]. In VCV Rack 2.4 or
    newer, sign in, choose **Library > Update all**, then restart Rack.
2.  Add **RackNES** to your patch. Connect **MIX** to your audio output
    through a mixer or attenuator. Start at a low volume.
3.  The launcher starts silent. Click the screen, select **Orbit 16** with
    **W/S** and press **Enter** to hear a sequence.
4.  Turn the clock knob to change the speed. Press **SAVE** during a phrase,
    let it play on, then press **LOAD** to hear it again.

Use **WASD** to move, **O** for A, **P** for B, **Enter** for Start and
**Right Shift** for Select. Press **Esc** to release the keyboard.
Right-click **RackNES** to remap keys, enable two players or return to
the launcher.

## Bundled Cartridges

All ten cartridges run without an external ROM. Select a title below for
its controls and CV Genie assignments.

| Cartridge | What To Try |
| --- | --- |
| [Orbit 16](demos/orbit-16/README.md) | Play a sequence and send its melody to another synth. |
| [Pulse Bay](demos/pulse-bay/README.md) | Play the synth with your keyboard and record a loop. |
| [Bit Crusher](demos/bit-crusher/README.md) | Program five drum tracks. |
| [Breakbeat Bandit](demos/breakbeat-bandit/README.md) | Chop a drum break and trigger fills. |
| [Radio 1985](demos/radio-1985/README.md) | Sweep through six shortwave stations. |
| [Raster Dreams](demos/raster-dreams/README.md) | Follow sonar tones to build up the music. |
| [Chaos Cartridge](demos/chaos-cartridge/README.md) | Generate CV with eight different engines. |
| [Noise Department](demos/noise-department/README.md) | Shape NES sound effects. |
| [Trash Dash](demos/trash-dash/README.md) | Hunt for hidden dens across 32 courses. |
| [Trash Dash 3](demos/trash-dash-3/README.md) | Race through 99 streets or explore the 112-track jukebox. |

## Patch Ideas

-   **Split the voices.** Patch **NOI** through a delay for percussion.
    Connecting any of the five individual outputs removes that voice from
    **MIX**.
-   **Play alongside a sequencer.** Send gates to Player 1 **A** and steer
    with **WASD**. Leave **O** released so the gates control the jumps.
-   **Clock your patch.** Send **CLK** through a clock divider. The output
    follows the frame rate. Clock CV changes game speed without syncing to
    incoming pulses.

## CV Genie

Place **CV Genie (Input)** directly to the left of RackNES to write game
values and **CV Genie (Output)** directly to the right to read them.
Each expander has eight assignable rows. Both automatically recognize the
bundled cartridges and [100 other games](docs/game-maps.md). Check the
detected game before patching. Switching maps clears that expander's rows.

**Try Orbit 16.** Set an input row to **Tempo (BPM)** and send 4 V for
120 BPM at normal speed. On the output side, patch **Lead Pitch** to an
oscillator's V/oct input and **Lead Gate** to an envelope.

For an in-patch reference, search for **Panel Guide** in Rack's module
browser. Place the guides above or below the modules to keep the expanders
connected.

## ROM Compatibility

Drop an extracted `.nes` file onto RackNES or right-click and choose
**Load ROM**. Keep the file at its saved path so patches can find it.
RackNES supports mappers 0, 1, 2, 3, 4, 7 and 9 with
[board and format limits](manual/RackNES/sections/roms.tex).

**Opening an older patch?** Keep a copy and the matching plugin version.
Retired bundled cartridges restart at the title. Their progress and SAVE
snapshots cannot transfer. See the [changelog](CHANGELOG.md) for upgrade notes.

## Support And Development

-   [Troubleshooting and bug reports](SUPPORT.md)
-   [Building, testing and contributing](CONTRIBUTING.md)
-   [Building the manuals](manual/README.md)

## Citation

The [technical report][research] describes the RackNES 2.4.0 implementation.
[Read the PDF][Whitepaper] or download the [BibTeX entry](docs/whitepaper/CITATION.bib).
For software citations, identify the version or commit you used in the
[Zenodo software archive][zenodo].

<details>
<summary>BibTeX</summary>

```bibtex
@techreport{kauten2026racknes,
  author      = {Kauten, Christian and Matos-Rodr{\'i}guez, Lejandra},
  title       = {{RackNES}: A Voltage-Controlled {NES} Emulator as a Musical Instrument},
  institution = {Arhythmetic Units},
  year        = {2026},
  month       = dec,
  type        = {Technical report},
  note        = {Manuscript version 3, dated December 28, 2026; repository manuscript},
  url         = {https://arhythmetic-units.com/research/racknes/},
}
```

</details>

## Acknowledgments

RackNES builds on the work of these projects:

-   [SimpleNES][SimpleNES], by Amish Naidu and contributors: the emulator core.
-   [Nes_Snd_Emu][Nes_Snd_Emu] and [Blip_Buffer][Blip_Buffer], by Shay Green
    (blargg): NES audio emulation and band-limited sound synthesis.
-   [nes_ntsc][nes_ntsc], by Shay Green (blargg): the NTSC video filter.
-   [cpp-base64][cpp-base64], by René Nyffenegger: Base64 encoding and decoding.

The [technical report](docs/whitepaper/README.md) cites these sources and records
the emulator's nes-py lineage. See the [bundled notices](docs/licenses/THIRD-PARTY.txt)
for component licenses and attribution.

## Contributors

**CV Genie** was developed by [Lejandra Matos-Rodríguez][anlexmatos] of
**System Delexandra**, including the original Super Mario Bros. and The Legend
of Zelda memory maps. Contact: [system@delexandra.com](mailto:system@delexandra.com).

## License

The plugin and launcher use [GPL-3.0-or-later](LICENSE). Separate terms cover
the [original cartridges and music](docs/licenses/LicenseRef-RackNES-Cartridge.txt)
and [module graphics and branding](docs/licenses/CC-BY-NC-ND-4.0.txt).
See [LICENSING.md](LICENSING.md) for recording and reuse permissions.

[ReleaseBadge]: https://img.shields.io/github/v/release/Arhythmetic-Units/RackNES?label=GitHub%20release
[LatestRelease]: https://github.com/Arhythmetic-Units/RackNES/releases/latest
[VCVBadge]: https://img.shields.io/badge/VCV-Rack%202-0099dd
[VCVLibrary]: https://library.vcvrack.com/KautenjaDSP-RackNES
[LicenseBadge]: https://img.shields.io/badge/plugin%20license-GPL--3.0--or--later-blue
[RackNES]: https://github.com/Arhythmetic-Units/RackNES/releases/latest/download/RackNES.pdf
[CVGenie]: https://github.com/Arhythmetic-Units/RackNES/releases/latest/download/CVGenie.pdf
[research]: https://arhythmetic-units.com/research/racknes/
[Whitepaper]: https://github.com/Arhythmetic-Units/RackNES/releases/latest/download/RackNES-whitepaper.pdf
[anlexmatos]: https://github.com/anlexmatos
[SimpleNES]: https://github.com/amhndu/SimpleNES
[Nes_Snd_Emu]: https://www.slack.net/~ant/libs/audio.html#Nes_Snd_Emu
[Blip_Buffer]: https://www.slack.net/~ant/libs/audio.html#Blip_Buffer
[nes_ntsc]: https://slack.net/~ant/libs/ntsc.html#nes_ntsc
[cpp-base64]: https://github.com/ReneNyffenegger/cpp-base64
