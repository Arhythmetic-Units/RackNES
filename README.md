# RackNES

**An NES as if it were designed by Bob Moog.** A voltage-controlled Nintendo
Entertainment System emulator for VCV Rack 2, by **Arhythmetic Units**. Play
with your keyboard or gates, reshape game time with CV, and turn saved
moments into musical patterns. Add **CV Genie** to read and write game memory
or **Bit Bend** to glitch graphics and sound.

[![Latest GitHub Release][ReleaseBadge]][LatestRelease]
[![VCV Library: Rack 2][VCVBadge]][VCVLibrary]
[![Source License: GPL-3.0-or-later][LicenseBadge]](LICENSING.md)
[![DOI][zenodo-badge]][zenodo]

[zenodo-badge]: https://zenodo.org/badge/DOI/10.5281/zenodo.25516969.svg
[zenodo]: https://doi.org/10.5281/zenodo.25516969

**[Get it on VCV Library][VCVLibrary]** |
[RackNES manual (PDF)][RackNES] | [CV Genie manual (PDF)][CVGenie] |
[Changelog](CHANGELOG.md)

Read the [**RackNES research page**][research] or the [full report (PDF)][Whitepaper]
for the architecture and implementation details. [BibTeX citation](whitepaper/CITATION.bib).

## RackNES

The game supplies the music, sound effects, and visuals. Your patch controls
how it plays: slow down a sequence, revisit a sound, or send each NES voice
through its own effects chain.

<p align="center">
  <img alt="RackNES panel with the Arhythmetic Units demo on its NES display"
       src="manual/RackNES/img/Panel.png" height="380px">
</p>

### Features

-   **Control game time.** Change emulation speed with the clock knob and
    CV attenuverter. Use the frame-clock output to drive downstream modules.
-   **Play with keys and gates.** Click the screen to play either controller
    from your keyboard. Use gates to automate both players, reset the game,
    or hold execution with Hang.
-   **Revisit a moment.** SAVE captures one emulator snapshot; LOAD returns
    to it. Repeated triggers can retrace a phrase or sound effect while you
    change the controls around it.
-   **Exchange cartridge saves.** Import or export raw 8 KiB SRAM for reviewed
    battery-RAM layouts on mappers 0--3. Match the game and ROM revision;
    SRAM files are separate from SAVE/LOAD snapshots. See the manual for
    header and layout restrictions.
-   **Split the soundtrack.** Mix the two pulse voices, triangle, noise,
    and DMC sample channel, or patch their five individual outputs for
    separate processing. Audio follows Rack's host sample rate.
-   **Watch the game.** The built-in display uses an NES NTSC filter;
    light and dark panels follow Rack's **View > Use dark panels if available**
    setting.

[Explore the RackNES manual][RackNES]

## CV Genie

CV Genie connects Rack voltages and NES memory in both directions. The
original input expander was developed by [Lejandra Matos-Rodríguez][anlexmatos]
of **System Delexandra**. Both expanders support Orbit 16, Breakbeat Bandit,
Radio 1985 and 100 games, including
**Super Mario Bros.**, **The Legend of Zelda**, **Mega Man**, **Castlevania**,
**Contra**, **Metroid**, **Ninja Gaiden**, and **Tetris**. See the CV Genie
manual for the full list and [mapping sources](docs/game-maps.md) for exact
cartridges. Try the per-channel timers in **Super Mario Bros. 2**, **Super
Mario Bros. 3**, or **Mega Man 3**. Use Output Genie to hear a timer's rhythm
through a change trigger before experimenting with writes.

<p align="center">
  <img alt="CV Genie input expander"
       src="manual/CVGenie/img/Panel.png" height="380px">
  <img alt="RackNES between the two expanders"
       src="manual/RackNES/img/Panel.png" height="380px">
  <img alt="CV Genie output expander"
       src="manual/CVGenie/img/Output.png" height="380px">
</p>

-   **Write on the left.** Put **CV Genie (Input)** against RackNES's left
    edge. Use 0-10 V for continuous entries or rising triggers for toggles.
-   **Read on the right.** Put **CV Genie (Output)** against RackNES's right
    edge. Each of eight rows sends 0-10 V for a continuous value or a gate
    for a toggle. Choose **Trigger on byte change** in a row menu for a
    1 ms pulse whenever its sampled value changes.
-   **Use both together.** Check the detected game on each expander,
    then assign named elements to rows. Try patching Player Coins
    through a change trigger to a drum while an LFO controls player position.

**Try Orbit 16.** Choose **Tempo (BPM)** on Input Genie and send 4 V for
120 BPM at normal speed. On Output Genie, patch **Lead Pitch** to a V/oct
input and **Lead Gate** to an envelope. All three pitches use 0 V for C4.
[See all eight inputs and outputs](demos/orbit-16/README.md#cv-genie).

**Try Radio 1985.** Each load varies the music and reception.
Sweep **Dial** with a slow 0-10 V LFO. Send **Station
Lock** to an envelope or use **Signal Strength** to open a filter.
[See all eight inputs and outputs](demos/radio-1985/README.md#cv-genie).

**Try Breakbeat Bandit.** Patch an eighth-note clock to **Advance** and
hold **Clock Hold** at 5 V. Send **Snare** to an envelope and try a gate
on **Roll** for a fill. Tap **Right Shift + S** to evolve the break,
again to lock it, or **Right Shift + W** to reroll.
[See all eight inputs and outputs](demos/breakbeat-bandit/README.md#cv-genie).

**Automatic game selection.** Both expanders select a map when you attach
them or load a [recognized cartridge](docs/game-maps.md#automatic-map-selection).
RackNES checks the ROM contents, so renaming the file has no effect.
If you see **No Game Selected**, click the top display to choose a compatible
map. You can override either expander independently. A patch remembers your
choice for that ROM. Switching maps clears all eight assignments on that
expander. Reloading the same ROM keeps them.

**Upgrading an older patch?** Move Input Genie from the right to the left
of RackNES. Its cables and assignments stay with the module.

The arrows at each seam are dim when disconnected, amber while waiting for
a ROM or a map, and green when both are present. Green does not verify that
the map matches the ROM.
Both expanders use named assignments without typed codes or raw addresses.

[Explore the CV Genie manual][CVGenie]

## Bit Bend

<img align="right" alt="Bit Bend circuit-bending expander"
     src="manual/RackNES/img/BitBend.png" height="280px">

Attach **Bit Bend** to either side of RackNES or the outside edge of
either Genie. Keep both Genies touching RackNES. Either order works
without a game map for Bit Bend.

The arrows beside Bit Bend point toward RackNES. Dim means disconnected,
amber means the link is waiting, and green means RackNES has a ROM and
is receiving Bit Bend commands. A Genie's outer arrows can be green while
its RackNES arrows stay amber until you select a map.

-   **Bit Bend | CV Genie (Input) | RackNES | CV Genie (Output)**
-   **CV Genie (Input) | RackNES | CV Genie (Output) | Bit Bend**

Try **Palette RAM** with Chance at 100% and Burst at 32. Turn on a few
bits and clock **Bend** to flip them across the palette. Patch a slower
division to **Restore** to revisit RackNES's SAVE. The first bend fills
an empty SAVE slot and preserves an existing one.

-   Target background, palette, sprite or CPU memory, or bend upcoming
    pulse, triangle and noise register writes. CPU changes can stall a game.
-   Switch the lower display between Composite, S-Video, RGB, Monochrome
    and Color bleed independently of memory changes.

<br clear="right">

## Get Started

1.  With VCV Rack 2.4 or newer installed, sign in to your VCV account and add the
    modules from the [VCV Library][VCVLibrary]. In Rack's **Library** menu,
    sign in, choose **Update all**, and restart after the download.
2.  Add **RackNES** from the module browser. Connect **MIX** to your audio
    output through a mixer or attenuator, starting at a low listening level.
    Leave the clock and channel controls at their defaults.
3.  Right-click RackNES and open **Load bundled example**. Choose
    [Orbit 16](demos/orbit-16/README.md) for an instant sequence,
    [Breakbeat Bandit](demos/breakbeat-bandit/README.md) to chop drums,
    [Radio 1985](demos/radio-1985/README.md) to tune six shortwave stations,
    or [Trash Dash](demos/trash-dash/README.md) for a raccoon platformer.
    For your own cartridge, choose **Load ROM** or drop a `.nes` file onto
    the panel.
4.  Click the screen to play as Player 1. Use **WASD** to move,
    **O** for A, **P** for B, **Enter** for Start, and **Right Shift** for
    Select. A green border shows keyboard focus. Press **Esc** or click
    elsewhere to release it.
    In Trash Dash, press **Enter** to start, **O** to jump and **P** to
    run. Release and tap **P** in midair to dash.
5.  Press **SAVE** at an interesting moment, let the game continue, then
    press **LOAD** to return to it.

Right-click RackNES and open **Keyboard** to choose Player 2 or remap a
button. Select the button, then press a letter, digit, arrow, Shift, Enter,
or Space. Reusing a key swaps the two assignments. The patch remembers your
choices. To switch a saved layout to WASD and O/P, choose **Restore defaults**.
This also selects Player 1. Panel buttons and gates still work while you play.

This README describes the current checkout. VCV Library builds and the
latest-release PDF manuals can lag behind it; see the [changelog](CHANGELOG.md)
for unreleased changes and the [manual guide](manual/README.md) for matching
local documentation.

### ROM Compatibility

RackNES supports iNES ROMs using cartridge mapper IDs **0 (NROM)**,
**1 (MMC1)**, **2 (UNROM)**, **3 (CNROM)**, **4 (MMC3 / TxROM)**,
**7 (AxROM / AOROM)**,
and **9 (MMC2 / PxROM)**.
Mappers 4, 7, and 9 accept validated standard layouts and a subset of NES 2.0;
see the [manual](manual/RackNES/sections/roms.tex)
for board and format limits. Mapper support does not ensure every game or
modified ROM works. RackNES rejects truncated images, trainers and extended
NES 2.0 ROM size encodings. Extract archives before loading and keep the
original ROM at its saved path when reopening a Rack patch.
CV Genie's curated game maps are separate from RackNES's broader ROM support.

### Try A First Patch

| Try This | Patch It Like This |
| --- | --- |
| Give percussion its own effects | Keep MIX connected and route NOI through a filter or delay. Connecting NOI removes that voice from MIX. |
| Play alongside a sequencer | Send a repeating gate to Player 1 A. Click the screen and steer with WASD. Leave O released so the gate can pulse A. |
| Repeat a game moment | Press SAVE, then send slow triggers to LOAD. Each trigger restores the one stored machine state. |
| Drive a sequencer from the game | Route CLK through a clock divider. Changing emulation speed changes the frame-clock output too. |
| Move a game element with CV | Load Super Mario Bros., attach CV Genie, check the game display, and assign Player Horizontal Screen Position to a row. Sweep a 0-10 V source slowly. |

The clock CV input changes execution speed; it does not synchronize to
incoming tempo pulses or provide calibrated pitch tracking. SAVE/LOAD
recalls machine state, so it does not produce sample-accurate audio loops.
The manuals explain timing, routing, and game-map behavior in detail.

## Support

See [SUPPORT.md](SUPPORT.md) for troubleshooting, questions, bug reports,
and feature requests. Include your Rack and plugin versions, operating
system, and steps to reproduce a problem; identify the ROM revision when
relevant.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for environment setup, architecture,
builds, regression checks, and pull request guidance. The
[C++](docs/style-guides/cpp.md) and [Markdown](docs/style-guides/markdown.md)
style guides cover coding and documentation conventions. Coding agents
should also follow [AGENTS.md](AGENTS.md).

## Building The Manuals

The [manual guide](manual/README.md) covers prerequisites, the shared LaTeX
build, PDF review, and release workflow. With Make, `latexmk`, `pdflatex`,
and the guide's TeX packages installed, run from the repository root:

```shell
make -C manual
```

The PDFs are written to `manual/RackNES/.build/manual.pdf` and
`manual/CVGenie/.build/manual.pdf`. Ordinary builds use committed screenshots
and need no Rack SDK or graphical session. The manuals cover the current
controls and limitations, including the supported CV Genie games. Assignment
details live in the module menus and hover help.

<details>
<summary><strong>Panel Figures And Production Captures</strong></summary>

Panel guides use LaTeX wireframes; covers and the images above share captures
of the production widgets. The [capture guide](tools/capture/README.md) explains
how to regenerate them with the original Arhythmetic Units demo ROM.
That silent title-card fixture supplies the branded display shown above.

</details>

## Citation

The technical report, [**RackNES: A Voltage-Controlled NES Emulator as a Musical
Instrument**][research], describes the project's foundations, related
work, architecture, and implementation. Its [standalone LaTeX source](whitepaper/racknes.tex)
includes the bibliography and architecture diagram. [Download the latest-release
PDF][Whitepaper] or follow the [local build instructions](whitepaper/README.md).

To cite the project and its implementation account, use the report entry below.
GitHub's **Cite this repository** button uses the preferred citation in
[CITATION.cff](CITATION.cff); [CITATION.bib](whitepaper/CITATION.bib) provides the
same BibTeX entry.

```bibtex
@techreport{kauten2026racknes,
  author      = {Kauten, Christian and Matos-Rodr{\'i}guez, Lejandra},
  title       = {{RackNES}: A Voltage-Controlled {NES} Emulator as a Musical Instrument},
  institution = {Arhythmetic Units},
  year        = {2026},
  month       = oct,
  type        = {Technical report},
  note        = {Manuscript version 2, dated October 14, 2026; repository manuscript},
  url         = {https://arhythmetic-units.com/research/racknes/},
}
```

The [Zenodo software archive][zenodo] links all releases under one DOI.

When referencing the software, link to this repository and identify the version
or commit used. The report documents RackNES 2.1.0 at source revision
[`e8c99bf86295318724ef62ad40a17ba6897be696`](https://github.com/Arhythmetic-Units/RackNES/tree/e8c99bf86295318724ef62ad40a17ba6897be696).
It is currently a repository manuscript without an assigned DOI or conference
publication status.

## Acknowledgments

RackNES builds on the work of these projects:

-   [SimpleNES][SimpleNES], by Amish Naidu and contributors: the emulator core.
-   [Nes_Snd_Emu][Nes_Snd_Emu] and [Blip_Buffer][Blip_Buffer], by Shay Green
    (blargg): NES audio emulation and band-limited sound synthesis.
-   [nes_ntsc][nes_ntsc], by Shay Green (blargg): the NTSC video filter.
-   [cpp-base64][cpp-base64], by René Nyffenegger: Base64 encoding and decoding.

The [technical report](whitepaper/README.md) cites these sources and records
the emulator's nes-py lineage. See the [bundled notices](docs/licenses/THIRD-PARTY.txt)
for component licenses and attribution.

## Contributors

**CV Genie** was developed by [Lejandra Matos-Rodríguez][anlexmatos] of
**System Delexandra**, including the original Super Mario Bros. and The Legend
of Zelda memory maps. Contact: [system@delexandra.com](mailto:system@delexandra.com).

## License

RackNES source code is licensed under [GPL-3.0-or-later](LICENSE).
The module graphics and branding in `res/` and `manual/` are separately licensed under
[CC BY-NC-ND 4.0](docs/licenses/CC-BY-NC-ND-4.0.txt). Bundled dependencies retain
their own license notices.

See [LICENSING.md](LICENSING.md) for the scope of each license and
[third-party notices](docs/licenses/THIRD-PARTY.txt) for bundled components.
The software license does not grant the same permissions for the artwork.

[ReleaseBadge]: https://img.shields.io/github/v/release/Arhythmetic-Units/RackNES?label=GitHub%20release
[LatestRelease]: https://github.com/Arhythmetic-Units/RackNES/releases/latest
[VCVBadge]: https://img.shields.io/badge/VCV-Rack%202-0099dd
[VCVLibrary]: https://library.vcvrack.com/KautenjaDSP-RackNES
[LicenseBadge]: https://img.shields.io/badge/source%20license-GPL--3.0--or--later-blue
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
