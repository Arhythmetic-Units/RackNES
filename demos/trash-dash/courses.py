"""Trash Dash course notation. SPDX-License-Identifier: LicenseRef-RackNES-Cartridge

Each line is a four-screen stretch. Positions are in 16-pixel columns.
At column X: XgW gap, XrHW raised turf, XpYW timber at row Y, Xs spring,
XaHW overhead stone or reef extending H rows down across W columns,
Xf frog, Xv bat, Xk crayfish, Xu thorn bulb, Xj puffer, Xl ember,
Xb ladybug, Xw wasp, Xh hedgehog, XcY cookie, XtY bag, XmY burger,
XdY soda, XeY feather.
Rows, heights and widths use hexadecimal digits.
"""

# Each entry keeps the two stretches, den and exit together. The finish
# is relative to the checkpoint. The amber board is in the first stretch.
# In dens, timber adds a cookie and the floor has no pits or enemies.
# Name, scenery, finish, amber board (column, row), opening, finish run, den.
_CAMPAIGN = [
    # World 1
    ('Clover Run', 0, 30, (39, 9),
        '6cB 8mC 11cA 14r16 16c9 22b 25cA 32r24 34c8 38p94 39c7 43c7 45cA 47g2 48c9 51cA 54r14 56b',
        '6r14 7eB 11r24 13c9 16p85 17c7 19g2 20cA 24b',
        '7p94 14p83 21p74 30p94'),
    ('Quartz Mine', 1, 54, (35, 9),
        '4a46 8p95 10c7 14p73 15c5 17r24 23f 24a67 33p94 38cA 41g7 43pB3 44c9 49cA 49a44 53r14 56b',
        '5p83 7cA 9g9 9p54 11pB3 11c3 12c9 16pA3 16p54 17c8 18c3 21dC 23a57 25k 31r25 32p53 34c3 37g9 39p94 40t7 48b',
        '6r23 7cA 11p83 16p65 18c9 22cA 24p83 27cA 31r23 32c9 36cB'),
    ('Kite Hill', 0, 57, (32, 8),
        '6r14 8cA 13w 17r24 18mA 23g3 24c8 28r24 31p84 33c6 39p73 40c5 43b 47g3 48c9 54r24 56c9',
        '6r14 8p75 10c5 11r24 14p56 16r34 16c3 18e9 21g3 22c7 26p84 29c6 30p84 34w 36p84 38r25 41c9 44g4 46c8 51b',
        '5r14 7cA 11p93 16p74 21p57 24c3 27c3 32p85 36c6'),
    ('Honey Keep', 2, 60, (42, 8),
        '3a44 8r14 15w 17p73 18c5 19cA 21g3 22c9 25cA 25a54 27mC 32r25 40p84 44c6 47f 52g3 53c9 58r12',
        '5a54 8w 13p73 14r24 15c5 19g4 21c8 26r33 27c8 28e9 32p74 36p84 40k 42p53 43c3 45g4 46p84 52r24 55c8',
        '6s 9c7 12c5 15p66 19c4 23p93 27cB 30r25 32c8 36cA'),
    # World 2
    ('Moon Pines', 3, 61, (42, 6),
        '8s 10c7 13p74 15c5 19g3 20c6 24r24 26c9 35s 37c6 40e5 40p64 48v 54g3 55c9',
        '5p94 7c7 11s 12g5 14c6 18p73 19c5 22p64 24c4 26s 27g6 29c6 34r44 35d8 36c7 44f 46p83 48c6 50s 51g6 54c6 57r23',
        '6s 9c7 13p55 17c3 21c7 24pA5 28c8 31s 34c7 37p63'),
    ('Bubble Reef', 4, 61, (41, 8),
        '7cA 10r34 12c8 16v8 17c9 20a84 22cA 26mB 30r54 32c6 39p84 41c6 47a94 49cB 55r45 57c7',
        '7a75 9cA 14k 17r64 18c5 22p83 22r26 23t6 26cA 32a94 33cB 40r54 41c6 45v8 47r13 49a74 50c9 55r33 56c8',
        '5pA4 9cB 12p74 14cA 17r24 19c8 23p74 25cB 29pA4 33cB 36cA'),
    ('Star Trail', 3, 60, (24, 6),
        '7f 12r23 13dA 18s 20c7 23p64 26c4 32p83 33c6 38h 43s 44g6 46c6 51r34 52c8 58v',
        '7s 8g5 11c7 14p75 15r24 16c5 20w 22p83 24s 25g7 27c6 31p74 33t5 39p94 39p64 40c7 41c4 45f 47p55 49r24 50c3 54g3 55c8',
        '5s 9c6 13p53 18p84 21c6 25s 28c7 32p55 35c3'),
    ('Frost Hall', 5, 60, (36, 9),
        '8r23 9c8 14g4 16c9 22v 24a54 34p94 35e8 39c8 44s 45g6 48c6 53r34 55c8 58h',
        '5p94 7c7 10s 11g7 13pB4 14c6 16c9 19r34 25p74 26t5 31a44 33u 38s 39g7 41j 41pB3 42c6 47r44 49c7 54w',
        '6r24 7c9 12p75 15c5 19p94 21cB 24p94 27cB 31p75 34c5 38cA'),
    # World 3
    ('Cap Grove', 6, 59, (38, 6),
        '6s 7g5 10c6 14r34 15c8 21u 26r24 28mA 32s 33g5 36c6 37p64 40c4 47f 52s 53g5 56c7 59r23',
        '5p84 6c6 8r24 10c9 11p65 12s 13g6 13c4 15j 16c6 20r44 21e8 27s 28g6 31c6 35r33 39u 44s 45g8 46p63 47c4 49c6 54r34',
        '5s 8c7 12p65 16c4 19s 22c7 26p46 29c2 34p84 38c7'),
    ('Briar Path', 0, 61, (28, 8),
        '7dC 10r14 12c9 17h 22r24 23c9 27p84 29c6 33u 36p74 38c5 44r24 49g4 50c8 52j 58f',
        '6r23 11g4 13c8 17r34 22p74 24c5 26h 26p84 28c6 31p94 33t7 35p74 37r14 37c5 39u 42p65 43g4 44c4 45c9 48p74 50r24 55h',
        '5r14 6cB 10r24 12c9 15p74 20cB 22p94 25cB 28p74 33r24 34c9 38cB'),
    ('Root Cellar', 1, 60, (43, 7),
        '4a65 9mC 13g9 15pB3 16c9 20pA3 21c8 25a65 27k 34r34 35c8 38r43 42p74 44c5 49v7 54g4 56c9',
        '6a76 9cB 13p94 14c7 15f 18p64 19gC 20c4 21pB3 22c9 26p93 27e7 32r24 38a66 40k 45p54 46g8 49pA3 50c8 52j',
        '5p94 9cB 10p95 13cB 17r23 18c9 21p74 25p54 29p73 33p93 37cB'),
    ('Hive Tower', 2, 62, (32, 5),
        '6w 10r24 11c9 16r33 17d9 21p74 23c5 27p63 31p54 33c3 38a46 41f 46g4 48c9 52r24 57w',
        '6s 7g6 9c6 10pA3 12c8 14r44 15c7 20w 24p84 25c6 30p54 31t3 34u 34p74 36c5 39a56 40p83 42cA 47s 48g7 51j 52c6 56r34',
        '5r24 6c8 10p84 15p64 20p45 23c2 27p64 31p84 35r14 36cA'),
    # World 4
    ('Tide Pool', 4, 60, (25, 7),
        '7r45 9c7 14v7 18a94 20dB 24p74 26c5 31r65 33c5 40a85 42cA 47k 51r55 53c6 58v8',
        '6a95 8cB 14r54 16c6 18r23 21v8 26a94 28cB 34p83 35t6 37r23 40r75 42c4 45r13 48a85 50cA 53p74 54c5 55k',
        '6r24 7c9 11p76 14c5 15cB 19cC 22pA4 26cB 29p76 33c5 35cA'),
    ('Salt Mines', 1, 62, (19, 8),
        '5a55 7cA 12r24 13eA 17p85 20c6 24gB 26pA3 27c8 31p84 32c6 37a66 39k 46r24 51g5 53j 54c8 59r23',
        '6r34 7c8 10pB3 11gD 11c9 13pA3 14c8 18p83 19c6 23j 27a56 29mC 30p75 32c5 35v7 40gF 42pB3 43c9 48p94 49c7 50pA4 52c8 53j 56r24',
        '6p94 8cB 11p83 15p65 18c4 21p65 25c4 28p87 32c6 37cB'),
    ('Eel Bay', 4, 61, (41, 8),
        '6a85 8cA 13k 17r75 19c4 24p73 26c5 30a95 32mB 36v7 40p84 42c6 46r65 48c5 54a94 56cB 60k',
        '6r65 8c5 11r34 12c8 13v7 16a94 18cB 23r74 25c4 27r25 28c9 29v8 33a94 35tB 40r64 42c5 45r34 46p83 47c6 51a94 53cB 57k',
        '5s 9c6 13p55 17c3 21p84 24c6 27pA3 31r24 32c9 36cB'),
    ('Pearl Hall', 5, 62, (33, 8),
        '6r24 7c9 11g4 13j 14c8 18r34 19d9 25v7 28r24 32p84 34c6 39a56 41k 46s 47g7 50c6 55r34 57c8',
        '6a54 8u 11p55 12r34 13c8 14c3 17gB 19pA3 20c8 23p94 24p83 25e6 30p95 31v7 34c7 37s 38g7 40j 42c6 42pA4 46r44 51g5 53c8 57r23',
        '5p94 10p74 14cB 16p54 20cB 22p54 26cB 28p74 33p94 37cB'),
    # World 5
    ('Dusk Ridge', 3, 62, (23, 7),
        '6r24 7eA 11g4 13c8 16r34 17c8 22p74 24c5 27v7 31gA 33pA3 34c8 38p83 39c6 44w 48s 49g7 51c6 57r34',
        '7s 8g7 11c6 16r44 17c7 22v7 26p74 27t5 30gD 31pB4 32pA3 33c8 34c9 38p83 39c6 39pA4 41c8 44h 45pB3 48r34 53g5 55c8 58r23',
        '6r14 8cB 12r24 13c9 17s 20c6 24p45 28c2 31p74 36pA4'),
    ('Cloud Caps', 6, 62, (40, 6),
        '6s 7g8 10c6 15r44 16d8 21s 22g8 25j 26c6 30r34 34s 35gA 37c6 39p64 41c4 46r34 51u 56s 57g5 59c6',
        '6s 7gB 9c6 12p73 13c5 18r24 21p65 23s 23c4 24gA 27j 29p63 30e4 33p73 34c5 36v7 38p74 40c5 41s 42g7 45c6 45p93 49r44 54g4 56c8',
        '5s 9c6 13p54 18s 22c6 26p54 31s 34c7 37c5'),
    ('Bat Parade', 3, 61, (34, 8),
        '7v7 11r34 12c8 16g4 18c8 21r24 22mA 27v6 29r34 33p84 35c6 40p64 41c4 45v8 50g8 52pA4 53c8 60r13',
        '5p84 6r24 7c6 8dA 12v7 14p64 15c4 17s 18g7 21c6 25r44 27c7 32v6 36gE 38pB3 39c9 42pB4 43p93 44c7 48p73 49c5 54v7',
        '5pA4 10p83 14p64 19cB 21p47 25c2 26cB 29p64 34p83 38cB'),
    ('Moon Keep', 2, 62, (40, 6),
        '6a55 8dB 14g5 16c9 17j 21r34 23c8 27v7 30r24 35p84 36c6 39p64 41c4 46a55 48h 53g5 55c9 59r24',
        '7s 8g9 11c6 11pA5 13p73 14c5 15c8 19r34 24v7 28a45 30u 30p74 32c5 35r34 36e9 36p54 38c3 40gD 42pA3 43c8 47p83 48c6 51j 55v7',
        '5r24 7c9 11p74 15p54 19s 22c6 25c4 29p55 33c3 36p84'),
    # World 6
    ('Ore Shaft', 1, 62, (25, 7),
        '5a76 7mB 13k 18r34 20c8 24p74 26c5 30gE 32pB3 33c9 37p93 38c7 42p73 43c5 47a55 50u 55g5 57c9',
        '6a66 6p94 7c7 9k 14gC 16pA3 17c8 21p83 22t6 25j 28r34 32a65 35cB 39v7 43gC 45pB3 46c9 46p65 47c4 50p94 51c7 57r24',
        '5p94 10p65 14c4 17pA5 21c8 24p74 28p53 32p74 37cA'),
    ('Coal Run', 7, 62, (37, 8),
        '6r24 7dA 11g5 13l 14c8 17r24 22a56 25u 30r34 31c8 35p84 36c6 41gB 43pA3 44c8 47l 49p83 50c6 56w',
        '7s 8g8 11l 11pA4 12c6 13c8 17r34 22g5 24c8 25l 27p64 28c4 29r24 31eA 32p54 33c3 35a55 37h 39p73 43s 44gB 46l 48p73 49c5 55r34 57c8',
        '5s 8c7 11c5 14r24 15c9 19p83 23pA4 27cB 30s 34c6 37p64'),
    ('Gem Chasm', 1, 62, (36, 6),
        '6r34 7e9 11gF 13pA3 14c8 18p83 19c6 23p63 24c4 29r34 31s 35p64 37c4 40v7 44gE 46pB3 47c9 51p93 52c7 56j 59r24',
        '6r24 11gD 13p93 14c7 18p73 18p83 18c6 19c5 22j 26r34 31s 31pA3 32gC 32c8 35c6 37p64 38t4 41pB3 43c9 46r24 51g8 53pB3 54c9 57j',
        '5r24 6c9 10p74 15p54 20p35 24c8 26p54 31p74 36p94'),
    ('Brass Keep', 8, 62, (21, 7),
        '6a54 8mC 11s 12g7 14l 15c6 20p74 22c5 25r34 30g5 32l 33c8 36r24 41a65 43k 48gB 50pA3 51c8 54l 56p84 57c6',
        '6r34 7c8 11gE 11pB3 12c9 13pA3 14c8 17l 19p83 20e6 23l 27r24 32u 35p84 36c6 37s 38g8 41l 42c6 46r44 51g5 51pA4 53c8 54l 57r23',
        '5s 8c7 12p65 16c4 19p94 21cB 24p94 26cB 30s 33c7 37p64'),
    # World 7
    ('Ice Steps', 5, 62, (29, 7),
        '6r24 7dA 11r34 12c8 16g5 18c8 19j 22r34 23c8 28p74 30c5 35v7 39a55 41h 46s 47g8 50c6 51j 55r44 57c7',
        '5p75 6r24 7c5 11g5 13c8 13pA3 17r24 20g4 21pB3 22c8 25r34 26t9 30g5 30pA4 31c8 32j 33c8 36r24 41v7 45gB 47pA3 48c8 52p83 53c6 57r23',
        '5r14 6cB 10r24 11cA 15p84 20p64 25p44 30p74 35pA4'),
    ('Cold Tide', 4, 62, (36, 6),
        '6a95 8cB 13v7 17r75 19c4 24a94 26dB 30k 35p64 37c4 41r74 43c4 47v7 51a94 53cB 58r65 60c5',
        '6r64 8c5 10r24 11c9 12v7 16a94 18cB 20p82 21k 23c6 25r74 27c4 31a95 33tB 38v7 42r74 44c4 48a94 50cB 50p93 54k 57r63 58c5',
        '5p94 9cB 12p64 16cA 19p94 23cB 26r24 27c8 31p74 35p54'),
    ('Sky Garden', 6, 62, (37, 6),
        '6s 7g9 10c6 12p73 13e5 17r34 22u 27r24 31s 32gA 34j 36p64 38c4 43r34 47s 48g9 51c6 53p74 54c5 58r24',
        '7s 8gB 10j 13p73 14c5 16pA3 18c8 20r34 22u 26s 27g8 30t6 30pB4 32c9 35r44 40g5 40pA4 42c8 43c8 46r24 49s 50g8 53j 54c6 58r33',
        '6s 10c6 14p55 18c3 22s 25c7 28c5 31p46 35c2 38c7'),
    ('Snow Spire', 5, 62, (39, 6),
        '6r34 7d9 12g5 14c8 15j 18r24 23h 27r34 28c8 33p84 34c6 38p64 40c4 44v7 48s 49g8 52j 53c6 58r34',
        '5p85 6a55 6c6 8h 10p64 11c4 12s 13gA 16j 18p73 19c5 24r34 26e9 30v7 34gE 36pA3 37c8 39pB4 40c9 41p83 42c6 45pB3 46j 49r34 54g4 56c8',
        '5r24 6c9 10p74 15p44 19cB 21p74 24cB 26p44 31p74 35r24 36c9'),
    # World 8
    ('Spore Leap', 6, 61, (41, 6),
        '6r14 9s 10g6 13c6 18r34 19c8 23u 29mC 34s 36c7 39p64 42c4 45s 46g7 49c6 54r34',
        '5p84 6c6 9s 10g8 13c6 18r44 19c7 21s 23c5 26p63 27t4 30p84 31c6 34v 37p74 39c5 41s 42g7 45c6 46j 50r33 51p65 53c4 55u',
        '6s 9c7 13p55 16c3 20p84 24cB 26s 29c7 32c5 35p45'),
    ('Cinder Pit', 7, 62, (42, 7),
        '6r24 11g4 12l 13c9 17a34 18u 22p93 23c7 26a56 35r34 36e9 41p73 43c5 46wB 48g5 50c7 51l 55r34',
        '5p94 6c7 9s 10g7 13c6 18r34 19c8 22pA3 23g5 23c8 25c8 26l 30r24 31c9 35p83 36t6 39p74 41c5 42k 47s 48g7 51c6 56r34',
        '5pA5 9c8 12r24 13c8 17p74 22p54 27p75 31c5 34r24 35c9'),
    ('Ash Falls', 7, 62, (24, 7),
        '6r34 7d9 11gF 13pA3 14c8 17l 19p83 20c6 23p74 25c5 29a54 31u 36s 37g9 40l 41c6 46r44 47c7 51g5 53l 54c8 57r24',
        '6s 7gA 9l 11pA4 12p73 13c5 14c8 18r34 23g5 25c8 26l 29r24 29p75 31c5 34s 35gB 38l 39pA3 40p64 41t4 42c8 47r34 52g5 54l 55c8 58r33',
        '5s 8c7 12p45 16c2 18p74 23pA3 27r24 28c9 32s 35c7 38c5'),
    ('Ember Keep', 8, 62, (37, 9),
        '8s 9g7 12c6 17r34 18c8 22g5 24c8 25l 28r24 33mC 35p94 41c8 41a54 44u 45p53 46c3 48g5 50c5 56r33 57c8',
        '5p73 6c5 7r24 10p64 11c4 12gE 14pA4 15c8 19l 21p84 21pB5 22c6 23c9 28r24 31s 32g8 34p84 35t6 36c6 40r44 43s 44gB 44pA4 46l 48p73 49c5 53v8 55r33 56c7',
        '5s 9c6 13p54 17p35 21c6 24p54 28p74 32p94 36r23 37c9'),
]

STAGES = []
BIOMES = []
FINISH = []
DENS = []
BONUS = []
for name, theme, finish, board, opening, run, den in _CAMPAIGN:
    STAGES.append((name, [opening, run]))
    BIOMES.append(theme)
    FINISH.append(finish)
    DENS.append(board)
    BONUS.append(den)
