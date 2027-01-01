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
# In dens, timber adds a cookie and the floor always provides a safe route.
# Name, scenery, finish, amber board (column, row), opening, finish run, den.
_CAMPAIGN = [
    # World 1
    ('Clover Run', 0, 30, (39, 9),
        '6cB 8mC 11cA 14r16 16c9 22b 25cA 32r24 34c8 38p94 39c7 43c7 45cA 47g2 48c9 51cA 54r14 56b',
        '6r14 7eB 11r24 13c9 17c7 19g2 20cA 24b',
        '7p94 14p83 21p74 30p94'),
    ('Quartz Mine', 1, 54, (35, 9),
        '4a46 8p95 10c7 14p73 15c5 17r24 23f 24a67 33p94 38cA 41g7 43pB3 44c9 49cA 49a44 53r14 56b',
        '7cA 9g9 11pB3 12c9 16pA3 17c8 21dC 23a57 25k 31r25 32p53 34c3 37g9 39p94 40t7 48b',
        '6r23 11p83 17p63 24p83 31r23'),
    ('Kite Hill', 0, 57, (32, 8),
        '6r14 8cA 13w 17r24 18mA 23g3 24c8 28r24 31p84 33c6 39p73 40c5 43b 47g3 48c9 54r24 56c9',
        '6r14 11r24 16r34 18e9 21g3 22c7 26p84 29c6 34w 38r25 41c9 44g4 46c8 51b',
        '6r14 12p94 18p74 24p54 31p83'),
    ('Honey Keep', 2, 60, (42, 8),
        '3a44 8r14 15w 17p73 18c5 19cA 21g3 22c9 25cA 25a54 27mC 32r25 40p84 44c6 47f 52g3 53c9 58r12',
        '5a54 8w 14r24 19g4 21c8 26r33 27c8 28e9 32p74 40k 42p53 43c3 45g4 52r24 55c8',
        '6s 11p63 18p74 25p83 32p93'),
    # World 2
    ('Moon Pines', 3, 61, (42, 6),
        '8s 10c7 13p74 15c5 19g3 20c6 24r24 26c9 35s 37c6 40e5 40p64 48v 54g3 55c9',
        '11s 12g5 14c6 18p73 19c5 26s 27g6 29c6 34r44 35d8 36c7 44f 50s 51g6 54c6 57r23',
        '7s 12p64 18p43 24p73 29s 34p64'),
    ('Bubble Reef', 4, 61, (41, 8),
        '7cA 10r34 12c8 16v8 17c9 20a84 22cA 26mB 30r54 32c6 39p84 41c6 47a94 49cB 55r45 57c7',
        '7a75 9cA 14k 17r64 18c5 22p83 23t6 32a94 33cB 40r54 41c6 45v8 49a74 50c9 55r33 56c8',
        '6r33 12p73 19p53 26p73 32r33'),
    ('Star Trail', 3, 60, (24, 6),
        '7f 12r23 13dA 18s 20c7 23p64 26c4 32p83 33c6 38h 43s 44g6 46c6 51r34 52c8 58v',
        '7s 8g5 11c7 15r24 20w 24s 25g7 27c6 31p74 33t5 39p94 40c7 45f 49r24 54g3 55c8',
        '5s 10p63 16p83 22pA3 28s 34p64'),
    ('Frost Hall', 5, 60, (36, 9),
        '8r23 9c8 14g4 16c9 22v 24a54 34p94 35e8 39c8 44s 45g6 48c6 53r34 55c8 58h',
        '10s 11g7 14c6 19r34 25p74 26t5 31a44 33u 38s 39g7 41j 42c6 47r44 49c7 54w',
        '6s 11p63 16p43 21p63 27s 32p63 37p83'),
    # World 3
    ('Cap Grove', 6, 59, (38, 6),
        '6s 7g5 10c6 14r34 15c8 21u 26r24 28mA 32s 33g5 36c6 37p64 40c4 47f 52s 53g5 56c7 59r23',
        '8r24 10c9 12s 13g6 15j 16c6 20r44 21e8 27s 28g6 31c6 35r33 39u 44s 45g8 49c6 54r34',
        '6s 11p63 17p73 23s 28p63 34p84'),
    ('Briar Path', 0, 61, (28, 8),
        '7dC 10r14 12c9 17h 22r24 23c9 27p84 29c6 33u 36p74 38c5 44r24 49g4 50c8 52j 58f',
        '6r23 11g4 13c8 17r34 22p74 24c5 26h 31p94 33t7 37r14 39u 43g4 45c9 50r24 55h',
        '6p94 12p73 19r34 25p73 32p94'),
    ('Root Cellar', 1, 60, (43, 7),
        '4a65 9mC 13g9 15pB3 16c9 20pA3 21c8 25a65 27k 34r34 35c8 38r43 42p74 44c5 49v7 54g4 56c9',
        '6a76 9cB 15f 19gC 21pB3 22c9 26p93 27e7 32r24 38a66 40k 46g8 49pA3 50c8 52j',
        '6r23 11p83 16p63 22p53 28p73 34p94'),
    ('Hive Tower', 2, 62, (32, 5),
        '6w 10r24 11c9 16r33 17d9 21p74 23c5 27p63 31p54 33c3 38a46 41f 46g4 48c9 52r24 57w',
        '6s 7g6 9c6 14r44 15c7 20w 24p84 25c6 30p54 31t3 34u 39a56 42cA 47s 48g7 51j 52c6 56r34',
        '6r34 12p73 18p53 24p43 30p63 36p83'),
    # World 4
    ('Tide Pool', 4, 60, (25, 7),
        '7r45 9c7 14v7 18a94 20dB 24p74 26c5 31r65 33c5 40a85 42cA 47k 51r55 53c6 58v8',
        '6a95 8cB 14r54 16c6 21v8 26a94 28cB 34p83 35t6 40r75 42c4 48a85 50cA 55k',
        '6r33 12p73 18p53 24p73 30r33 35p84'),
    ('Salt Mines', 1, 62, (19, 8),
        '5a55 7cA 12r24 13eA 17p85 20c6 24gB 26pA3 27c8 31p84 32c6 37a66 39k 46r24 51g5 53j 54c8 59r23',
        '6r34 7c8 11gD 13pA3 14c8 18p83 19c6 23j 27a56 29mC 35v7 40gF 42pB3 43c9 48p94 49c7 53j 56r24',
        '6p94 12p83 18p63 24p83 30pA3 36p83'),
    ('Eel Bay', 4, 61, (41, 8),
        '6a85 8cA 13k 17r75 19c4 24p73 26c5 30a95 32mB 36v7 40p84 42c6 46r65 48c5 54a94 56cB 60k',
        '6r65 8c5 13v7 16a94 18cB 23r74 25c4 29v8 33a94 35tB 40r64 42c5 46p83 47c6 51a94 53cB 57k',
        '5s 10p63 16p53 22p73 28r34 34p73'),
    ('Pearl Hall', 5, 62, (33, 8),
        '6r24 7c9 11g4 13j 14c8 18r34 19d9 25v7 28r24 32p84 34c6 39a56 41k 46s 47g7 50c6 55r34 57c8',
        '6a54 8u 12r34 13c8 17gB 19pA3 20c8 24p83 25e6 31v7 37s 38g7 40j 42c6 46r44 51g5 53c8 57r23',
        '6r24 12p83 18p63 24p43 30p63 36p93'),
    # World 5
    ('Dusk Ridge', 3, 62, (23, 7),
        '6r24 7eA 11g4 13c8 16r34 17c8 22p74 24c5 27v7 31gA 33pA3 34c8 38p83 39c6 44w 48s 49g7 51c6 57r34',
        '7s 8g7 11c6 16r44 17c7 22v7 26p74 27t5 30gD 32pA3 33c8 38p83 39c6 44h 48r34 53g5 55c8 58r23',
        '6r24 11r33 16p74 22p53 28p73 34pA4'),
    ('Cloud Caps', 6, 62, (40, 6),
        '6s 7g8 10c6 15r44 16d8 21s 22g8 25j 26c6 30r34 34s 35gA 37c6 39p64 41c4 46r34 51u 56s 57g5 59c6',
        '6s 7gB 9c6 12p73 13c5 18r24 23s 24gA 27j 29p63 30e4 36v7 41s 42g7 45c6 49r44 54g4 56c8',
        '5s 10p63 16s 21p64 27s 32p64'),
    ('Bat Parade', 3, 61, (34, 8),
        '7v7 11r34 12c8 16g4 18c8 21r24 22mA 27v6 29r34 33p84 35c6 40p64 41c4 45v8 50g8 52pA4 53c8 60r13',
        '6r24 8dA 12v7 17s 18g7 21c6 25r44 27c7 32v6 36gE 38pB3 39c9 43p93 44c7 48p73 49c5 54v7',
        '6p93 11p74 17p53 23p43 29p63 35p84'),
    ('Moon Keep', 2, 62, (40, 6),
        '6a55 8dB 14g5 16c9 17j 21r34 23c8 27v7 30r24 35p84 36c6 39p64 41c4 46a55 48h 53g5 55c9 59r24',
        '7s 8g9 11c6 13p73 14c5 19r34 24v7 28a45 30u 35r34 36e9 40gD 42pA3 43c8 47p83 48c6 51j 55v7',
        '6r34 12p73 18p43 24p63 30s 35p63'),
    # World 6
    ('Ore Shaft', 1, 62, (25, 7),
        '5a76 7mB 13k 18r34 20c8 24p74 26c5 30gE 32pB3 33c9 37p93 38c7 42p73 43c5 47a55 50u 55g5 57c9',
        '6a66 9k 14gC 16pA3 17c8 21p83 22t6 25j 28r34 32a65 35cB 39v7 43gC 45pB3 46c9 50p94 51c7 57r24',
        '6r24 12p83 18p53 24p73 30p93 36p73'),
    ('Coal Run', 7, 62, (37, 8),
        '6r24 7dA 11g5 13l 14c8 17r24 22a56 25u 30r34 31c8 35p84 36c6 41gB 43pA3 44c8 47l 49p83 50c6 56w',
        '7s 8g8 11l 12c6 17r34 22g5 24c8 25l 29r24 31eA 35a55 37h 43s 44gB 46l 48p73 49c5 55r34 57c8',
        '6s 11p63 17p83 23pA3 29r24 35p83'),
    ('Gem Chasm', 1, 62, (36, 6),
        '6r34 7e9 11gF 13pA3 14c8 18p83 19c6 23p63 24c4 29r34 31s 35p64 37c4 40v7 44gE 46pB3 47c9 51p93 52c7 56j 59r24',
        '6r24 11gD 13p93 14c7 18p73 19c5 22j 26r34 31s 32gC 35c6 37p64 38t4 46r24 51g8 53pB3 54c9 57j',
        '6r34 12p73 18p53 24p33 30p53 36p73'),
    ('Brass Keep', 8, 62, (21, 7),
        '6a54 8mC 11s 12g7 14l 15c6 20p74 22c5 25r34 30g5 32l 33c8 36r24 41a65 43k 48gB 50pA3 51c8 54l 56p84 57c6',
        '6r34 7c8 11gE 13pA3 14c8 17l 19p83 20e6 23l 27r24 32u 37s 38g8 41l 42c6 46r44 51g5 53c8 54l 57r23',
        '5s 10p63 16p43 22p63 28p83 34pA3'),
    # World 7
    ('Ice Steps', 5, 62, (29, 7),
        '6r24 7dA 11r34 12c8 16g5 18c8 19j 22r34 23c8 28p74 30c5 35v7 39a55 41h 46s 47g8 50c6 51j 55r44 57c7',
        '6r24 11g5 13c8 17r24 20g4 22c8 25r34 26t9 30g5 32j 33c8 36r24 41v7 45gB 47pA3 48c8 52p83 53c6 57r23',
        '6r14 11r24 16r34 21p73 26p53 31p43 36p63'),
    ('Cold Tide', 4, 62, (36, 6),
        '6a95 8cB 13v7 17r75 19c4 24a94 26dB 30k 35p64 37c4 41r74 43c4 47v7 51a94 53cB 58r65 60c5',
        '6r64 8c5 12v7 16a94 18cB 21k 25r74 27c4 31a95 33tB 38v7 42r74 44c4 48a94 50cB 54k 57r63 58c5',
        '6p93 12p63 18p43 24p63 30p93 36p63'),
    ('Sky Garden', 6, 62, (37, 6),
        '6s 7g9 10c6 12p73 13e5 17r34 22u 27r24 31s 32gA 34j 36p64 38c4 43r34 47s 48g9 51c6 53p74 54c5 58r24',
        '7s 8gB 10j 13p73 14c5 20r34 22u 26s 27g8 30t6 35r44 40g5 42c8 46r24 49s 50g8 53j 54c6 58r33',
        '6s 11p63 17p43 23s 28p63 34p73'),
    ('Snow Spire', 5, 62, (39, 6),
        '6r34 7d9 12g5 14c8 15j 18r24 23h 27r34 28c8 33p84 34c6 38p64 40c4 44v7 48s 49g8 52j 53c6 58r34',
        '6a55 8h 12s 13gA 16j 18p73 19c5 24r34 26e9 30v7 34gE 36pA3 37c8 41p83 42c6 46j 49r34 54g4 56c8',
        '6r34 12p73 18p53 24p33 30p63 36p93'),
    # World 8
    ('Spore Leap', 6, 61, (41, 6),
        '6r14 9s 10g6 13c6 18r34 19c8 23u 29mC 34s 36c7 39p64 42c4 45s 46g7 49c6 54r34',
        '9s 10g8 13c6 18r44 19c7 21s 23c5 26p63 27t4 34v 41s 42g7 45c6 46j 50r33 55u',
        '5s 10p63 15p43 20p63 25s 30p64 36p43'),
    ('Cinder Pit', 7, 62, (42, 7),
        '6r24 11g4 12l 13c9 17a34 18u 22p93 23c7 26a56 35r34 36e9 41p73 43c5 46wB 48g5 50c7 51l 55r34',
        '9s 10g7 13c6 18r34 19c8 23g5 25c8 26l 30r24 31c9 35p83 36t6 42k 47s 48g7 51c6 56r34',
        '7p94 14p73 21p53 28p74 34p93'),
    ('Ash Falls', 7, 62, (24, 7),
        '6r34 7d9 11gF 13pA3 14c8 17l 19p83 20c6 23p74 25c5 29a54 31u 36s 37g9 40l 41c6 46r44 47c7 51g5 53l 54c8 57r24',
        '6s 7gA 9l 12p73 13c5 18r34 23g5 25c8 26l 29r24 34s 35gB 38l 40p64 41t4 47r34 52g5 54l 55c8 58r33',
        '6s 11p63 17p43 23p63 29s 34p63'),
    ('Ember Keep', 8, 62, (37, 9),
        '8s 9g7 12c6 17r34 18c8 22g5 24c8 25l 28r24 33mC 35p94 41c8 41a54 44u 45p53 46c3 48g5 50c5 56r33 57c8',
        '7r24 12gE 14pA4 15c8 19l 21p84 22c6 28r24 31s 32g8 35t6 40r44 43s 44gB 46l 48p73 49c5 53v8 55r33 56c7',
        '6s 11p63 16p53 21p44 27p53 32p63 37p83'),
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
