# CV Genie First 100 Maps

Created: 2026-12-28
Status: COMPLETE

## Goal And Examples

Grow the ten shipped maps to 100 distinct NES games. Prefer controls that
change motion, sound, timing, or the rhythm of repeated actions. For example,
step the P Meter with a sequencer or modulate a countdown. A saved
Mario game 0, row assignment 6 must still write to $0086.

## Requirements And Acceptance

-   Keep game IDs 0--9 and every existing assignment in place. Append 90 games
    with named single-byte controls in $0001--$07FF. Preserve the eight rows,
    zero sentinel, patch format, and manual override behavior.
-   Document source, range rationale, target cartridge and mapper. Keep
    lookup bounded and all research offline at runtime.
-   Aim for at least 46 of the [NESplay Top 50][rank] by title. Report misses
    including unsupported titles. This is one site's play ranking, not a
    population estimate. Never substitute a different publisher's game.
-   Exercise every map through selection, CV endpoints, disconnect, and JSON
    round trips. Retain the legacy patch test. Check the generated manual.
-   Exclude ROMs, new mappers, arbitrary address entry, and packed or multi-byte
    writes. Source review does not qualify as gameplay verification.

### Automatic ROM Selection

-   Extend [automatic map selection](../../docs/game-maps.md#automatic-map-selection)
    to all 100 games on both Input and Output Genie. Each game must have at
    least one verified cartridge checksum. Keep all 12 existing matches.
    Count alternate revisions of a game once toward the 100-game goal.
-   Record each revision, source, CRC-32 and corresponding game ID. Compute
    CRC-32 once during ROM preparation over PRG followed by CHR ROM, excluding
    the header and trailing bytes. Renaming a file must not change the match.
    Reject ambiguous mappings of one checksum to different games.
-   Verify that attaching either Genie before or after loading a recognized
    ROM selects the correct map. Reloading the same ROM or matching the same
    map preserves rows. Changing maps clears assignments and input toggles.
    Switching to an unknown ROM shows **No Game Selected** and allows manual
    selection. A failed load leaves the running game and selections intact.
-   Preserve independent manual overrides for the same ROM across patch
    reloads using the optional `ROM CRC32` field. Honor an explicit selection
    from a legacy patch on first attachment. Ignore stale replies and reject
    queued reads and writes for a different cartridge.
-   Exercise every documented checksum against its expected game ID in the
    headless tests. Cover both expanders, unknown ROMs, overrides, patch
    recall and game changes. Update the cartridge reference and CV Genie
    manual with recognized revisions and manual fallback instructions.

## Validation

```shell
make -j4
make -C tests -j4
python3 tools/update_game_list.py --check
make -C manual/CVGenie
git diff --check
```

[rank]: https://nesplay.com/section/top50.html

## Completion On 2026-12-28

Implemented against 698eafe. The [source register][sources] identifies the
90 new cartridges, RAM evidence, range choices, and ranking. There are
456 assignments, including 294 new ones. Build the alphabetical menu on the
UI thread. Derive each count from its parameter array and use the same
catalog for Input and Output Genie. No runtime downloads or patch migration.

The live NESplay list placed Tecmo NBA Basketball at 48 in place of
Anticipation from an older cached list. The final catalog covers 46/50
titles (92%). R.B.I. Baseball and its third installment require mapper
206. Monopoly and Tengen Tetris lack a reviewed control in this catalog.

-   `make -j4` passed on macOS arm64 with the local Rack tree.
-   `make -C tests -j4` passed with ASan and UBSan, including both expanders,
    the existing debug patch, all 102 cartridge checksums, and PCM checks.
    Compared the 162 original parameter declarations to the base revision
    in order. All matched, including labels, ranges and trigger modes.
-   `python3 tools/update_game_list.py --check` and `git diff --check` passed.
    `make -C manual/CVGenie` built a 12-page PDF. Inspected rendered PDF
    pages 9 and 10 for the full list and patch examples.
-   Matched the 90 source paths against the pinned Libretro tree and checked
    target checksums against No-Intro and mapper IDs against Nestopia.
    No commercial ROMs, live Rack session, or listening checks were used.
    Experimental ranges inferred from fixed writes need in-game validation.
    No other platforms were tested.

[sources]: ../../docs/game-maps.md
