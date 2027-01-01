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

Read the [**RackNES research page**][research] or the [full report (PDF)][Whitepaper]
for the architecture and implementation details. [BibTeX citation](docs/whitepaper/CITATION.bib).

## Coming In 2.5.0

Choose from ten bundled cartridges in the launcher. For a quick reference
in your patch, add the RackNES Panel Guide or CV Genie Panel Guide.

In [Trash Dash](demos/trash-dash/README.md), follow Princess Penny's cookie
trail through 32 courses. Claim the dumpsters and face King Hoot twice.
Press Start for the story or A for a quick run. At Game Over, press A on
controller one to retry the world or Start to return to the title.

In [Trash Dash 3](demos/trash-dash-3/README.md), chase Hoot’s flying trucks
across eight districts and bring the neighborhood home. The Midnight Pickup
has four runners and a 112-track jukebox. In either game, tap A to turn a
story page or Start to skip. You can also load either game as a standalone ROM.

Both [Trash Dash](demos/trash-dash/README.md#secrets-and-power-ups) games
now have cheeseburgers, soda, feathers and shared Trash Mode. Try the
[red sock and magnet](demos/trash-dash-3/README.md#power-ups) in Trash Dash 3.
Both games also have a [course timer and dive](demos/trash-dash/README.md#speedrunning).
Hold Down and tap B in midair to race back to the ground.
Patches using retired bundled versions of either game open at the
title screen. Keep the old plugin and an original patch copy to resume
a previous run or SAVE slot.

## New In 2.4.1

RackNES now ships only the current version of each of its nine cartridges.
If a patch uses a retired version, the current title starts from the
beginning. Keep the original patch and RackNES 2.4.0 to resume that session.
See the [upgrade notes](CHANGELOG.md#241-2026-12-28).

## New In 2.4.0

Start with **nine bundled cartridges**. No external ROM is required.
Click the launcher, choose **Orbit 16** with **W/S**, and press **Enter**
to hear a sequence through **MIX**. Add **CV Genie (Output)** on the right
to play a second voice with **Lead Pitch** and **Lead Gate**.

**Upgrading from 2.2.2?** Move **CV Genie (Input)** to the left of RackNES.
Its cables and assignments stay with it. Check the tempo of older patches.
At 48 kHz the default frame clock now averages 60.10 Hz, down from 61.25 Hz.
See the [release notes](CHANGELOG.md#240-2026-12-28) for details.

## RackNES

The game supplies the music, sound effects, and visuals. Your patch controls
how it plays: slow down a sequence, revisit a sound, or send each NES voice
through its own effects chain.

<p align="center">
  <img alt="RackNES panel with the Arhythmetic Units demo on its NES display"
       src="manual/RackNES/img/Panel.png" height="380px">
</p>

New RackNES modules use **48 HP**. The 384 by 360 display preserves the
NES frame proportions. Select **View > Use dark panels if available** for
the charcoal finish. Older patches keep their 38 HP footprint and 256 by
240 display.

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
of **System Delexandra**. Both expanders support Orbit 16, Pulse Bay,
Breakbeat Bandit, Radio 1985, Raster Dreams, Chaos Cartridge, Bit Crusher,
Noise Department, [Trash Dash](demos/trash-dash/README.md#cv-genie),
[Trash Dash 3](demos/trash-dash-3/README.md#cv-genie) and 100 other games, including
**Super Mario Bros.**, **The Legend of Zelda**, **Mega Man**, **Castlevania**,
**Contra**, **Metroid**, **Ninja Gaiden**, and **Tetris**. See the CV Genie
manual for the full list and [mapping sources](docs/game-maps.md) for exact
cartridges. Try the per-channel timers in **Super Mario Bros. 2**, **Super
Mario Bros. 3**, or **Mega Man 3**. Use Output Genie to hear a timer's rhythm
through a change trigger before experimenting with writes.

On the **Trash Dash** title screen, patch a 0–10 V sequencer to **Track**
to play the 45 jukebox tracks. Patch **Quarter Note** to a drum voice,
or play a course and use **Cookie** and **P1 Jump** to trigger percussion.

<p align="center">
  <img alt="CV Genie input expander"
       src="manual/CVGenie/img/Panel.png" width="16%">
  <img alt="RackNES between the two expanders"
       src="manual/RackNES/img/Panel.png" width="64%">
  <img alt="CV Genie output expander"
       src="manual/CVGenie/img/Output.png" width="16%">
</p>

-   **Write on the left.** Put **CV Genie (Input)** against RackNES's left
    edge. Use 0-10 V for continuous entries or rising triggers for toggles.
-   **Read on the right.** Put **CV Genie (Output)** against RackNES's right
    edge. Each of eight rows sends 0-10 V for a continuous value or a gate
    for a toggle. Bundled cartridges also offer pitch and event rows.
    Choose **Trigger on byte change** in a row menu for a
    1 ms pulse whenever its sampled value changes.
-   **Use both together.** Check the detected game on each expander,
    then assign named elements to rows. Try patching Player Coins
    through a change trigger to a drum while an LFO controls player position.

**Try Orbit 16.** Choose **Tempo (BPM)** on Input Genie and send 4 V for
120 BPM at normal speed. On Output Genie, patch **Lead Pitch** to a V/oct
input and **Lead Gate** to an envelope. All three pitches use 0 V for C4.
[See all eight inputs and outputs](demos/orbit-16/README.md#cv-genie).

**Try Pulse Bay.** Send 6 V to **Lead Note** and 5 V to **Lead Gate** for
G4. Trigger **Loop Advance** to record, then again to play. Patch **Loop
Pitch** and **Loop Gate** to an external voice.
[See all eight inputs and outputs](demos/pulse-bay/README.md#cv-genie).

**Try Bit Crusher.** Press Right Shift, then O for a fresh beat or P to
toggle FLOW. Patch **Press** to a bass envelope and **Bar** to
**Fill**. Turn **Chaos** up for variations and back to zero for the
original beat. [See the drum machine controls](demos/bit-crusher/README.md#cv-genie).

**Try Chaos Cartridge.** Patch **Pitch** to an oscillator and **Event A**
to an envelope. Switch from Lorenz to Automata with two taps of Right.
[Explore the eight engines and Genie assignments](demos/chaos-cartridge/README.md#cv-genie).

**Try Raster Dreams.** Follow pairs of sonar tones through a sea of sleeping
creatures. Each one adds a part to the music. Patch **In Reach** to **Impulse**
to wake them as you pass.
[Explore the controls and outputs](demos/raster-dreams/README.md#cv-genie).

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

The arrows at each seam are dim when disconnected, amber while waiting for
a ROM or a map, and green when both are present. Green does not verify that
the map matches the ROM.
Both expanders use named assignments without typed codes or raw addresses.

[Explore the CV Genie manual][CVGenie]

## Panel Guides

Search for **Panel Guide** in Rack's module browser. Each guide occupies
48 HP and stays dark in both Rack themes. Put it above or
below your patch so the Genies stay directly beside RackNES.

-   **RackNES Panel Guide** shows clock modulation, default keyboard controls,
    snapshot actions and which voices reach MIX.
-   **CV Genie Panel Guide** shows both expanders, their voltage ranges and
    an Orbit 16 patch for tempo, pattern changes, pitch and gate.

The controls and jacks on the guides are illustrations. Patch the instrument
and expanders directly.

## Get Started

1.  With VCV Rack 2.4 or newer installed, sign in to your VCV account and add the
    modules from the [VCV Library][VCVLibrary]. In Rack's **Library** menu,
    sign in, choose **Update all**, and restart after the download.
2.  Add **RackNES** from the module browser. Connect **MIX** to your audio
    output through a mixer or attenuator, starting at a low listening level.
    Leave the clock and channel controls at their defaults.
3.  New modules start in a silent launcher. Use **Up/Down** on either
    controller to browse and **A** or **Start** to launch. Panel buttons
    and CV gates both work. For keyboard control, click the screen and use
    **W/S** and **Enter**. Right-click for **Return to launcher** or
    **Load bundled ROM**. The menu groups cartridges by use and marks the
    loaded title with a checkmark. Choose
    [Orbit 16](demos/orbit-16/README.md) for an instant sequence,
    [Pulse Bay](demos/pulse-bay/README.md) to play a synth and record loops,
    [Bit Crusher](demos/bit-crusher/README.md) to program five drum tracks,
    [Breakbeat Bandit](demos/breakbeat-bandit/README.md) to chop drums,
    [Radio 1985](demos/radio-1985/README.md) to tune six shortwave stations,
    [Raster Dreams](demos/raster-dreams/README.md) to explore by ear,
    [Chaos Cartridge](demos/chaos-cartridge/README.md) for generative CV,
    [Noise Department](demos/noise-department/README.md) for sound effects,
    or [Trash Dash](demos/trash-dash/README.md) for a raccoon platformer.
    For your own cartridge, choose **Load ROM** or drop a `.nes` file onto
    the panel.
4.  Click the screen to play as Player 1. Use **WASD** to move,
    **O** for A, **P** for B, **Enter** for Start, and **Right Shift** for
    Select. A green border shows keyboard focus. Press **Esc** or click
    elsewhere to release it. In Pulse Bay, play **A S W D P O** from low to
    high. Tap **Enter** to record, again to loop, and again to clear.
    In Trash Dash, press **Enter** to start, **O** to jump and **P** to
    run. Release and tap **P** in midair to dash. At the title, press
    **P** for the jukebox and browse with **A** and **D**. For co-op, choose
    **Keyboard > Two players**, click the screen, press **Right Shift**
    for 2P and press **Enter**. Use **WASD + F/G** and **arrows + K/L**.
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
external ROM at its saved path when reopening a Rack patch. Bundled
cartridges still load if you move the plugin. RackNES bundles only the
latest version of each title. Patches that reference a retired bundled
version start the current cartridge from the beginning. Their game
progress and SAVE snapshots cannot transfer to the new program. Keep a
copy of the patch and the matching plugin version to resume that session.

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
work, architecture, and implementation. Its [standalone LaTeX source](docs/whitepaper/racknes.tex)
includes the bibliography and architecture diagram. [Download the latest-release
PDF][Whitepaper] or follow the [local build instructions](docs/whitepaper/README.md).

To cite the project and its implementation account, use the report entry below.
GitHub's **Cite this repository** button uses the preferred citation in
[CITATION.cff](CITATION.cff); [CITATION.bib](docs/whitepaper/CITATION.bib) provides the
same BibTeX entry.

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

The [Zenodo software archive][zenodo] links all releases under one DOI.

When referencing the software, link to this repository and identify the version
or commit used. The report documents the RackNES 2.4.0 code at revision
[`de906cc1a65ea7af09cd641e9340468e2977a71b`](https://github.com/Arhythmetic-Units/RackNES/tree/de906cc1a65ea7af09cd641e9340468e2977a71b).
It is currently a repository manuscript without an assigned DOI or conference
publication status.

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

The RackNES plugin and launcher use [GPL-3.0-or-later](LICENSE).

The [RackNES Cartridge License](docs/licenses/LicenseRef-RackNES-Cartridge.txt)
covers original games, instruments, cartridge artwork and music in `demos/`.
You can sell your own performances and recordings made with these instruments.
That permission excludes bundled compositions, recordings and sample packs.
Commercial reuse of the cartridges or their assets requires separate
permission. Earlier GPL grants remain valid.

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
