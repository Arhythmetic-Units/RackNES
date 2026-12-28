"""Trash Dash course notation. SPDX-License-Identifier: GPL-3.0-or-later

Each line is a four-screen stretch. Positions are in 16-pixel columns.
At column X: XgW gap, XrHW raised turf, XpYW timber at row Y, Xs spring,
Xb beetle, Xw wasp, Xh hedgehog, XcY cookie, XtY bag, XmY mushroom.
A digit 0 in a width means ten columns. Hex digits allow longer spans.
"""
STAGES = [
    ('Clover Run', [
        '8cA 10cA 16b 25r15 27c9 38r13 41r24 47cA 54g2 55cA',
        '6r14 12b 17p94 18c7 24r24 29mC 34p93 40b 47g2 48cA 54r14',
        '9r12 11r23 14r33 16c7 22g2 30b 38p94 39c7 44r25 49g2 55b',
        '4r15 12g2 19r22 21r34 23c7 29b 35p94 39g3 40c9 48r13 56b',
        '8b 15r15 20g2 26p94 27c7 32r25 40g3 41t9 48b 55r14',
        '6r13 9r23 12r35 15c7 20g3 25b 31p93 37g3 38c9 44r13 47r23']),
    ('Log Walk', [
        '9p95 11c7 18r25 24p84 25c6 32b 39g5 40pB3 48r14 56b',
        '4p94 9r15 17g7 19pB3 20c9 26b 29mC 33p94 43g5 45pA3 55b',
        '10r24 16g9 17pA3 22p94 23c7 32g3 41r13 44r23 48p84 50c6 56b',
        '5g7 6pB4 8c9 17r24 24g9 26pA4 31p93 39b 45g7 47pB3 56r23',
        '9g9 11pB3 16pA3 17c8 24b 31r25 37gB 39p94 44pA3 45t8 53b',
        '6r23 11gA 13pA3 18p93 25r24 33gB 34pB3 39p93 40c7 48b']),
    ('Honey Hill', [
        '9r14 15w 23r24 26c9 31b 37g3 43r23 46r34 49c6 55w',
        '5b 12p94 17w 22g3 28mC 32r15 40p84 41c6 47b 52g3 58r12',
        '8r25 14g3 20w 28r34 31c6 37g4 44b 49r13 52r24 56w',
        '6p94 8c7 15g3 21r23 26w 33g7 35pA4 36c8 44r14 51b 56g3',
        '8w 14r24 19g4 26r33 32p74 33t5 39b 45g4 52r24 55c8',
        '5r13 8r24 14g4 20w 26r35 33g4 39b 44r23 47p83']),
    ('Moon Pines', [
        '10s 14p73 15c5 22b 30s 34p64 36c4 45r34 51g3 56b',
        '5s 10p74 12c5 18g3 23r24 29mC 35s 40p64 48b 54g3',
        '9s 10g5 12c6 17r34 25b 33s 34g5 39r44 42c6 52w',
        '5r14 8s 9g5 16r34 24p74 26c5 32w 38s 39g6 46r33 53b',
        '11s 12g5 18p73 19t5 26s 27g6 34r44 43b 50s 51g6 57r23',
        '6s 7g6 14r44 21w 27s 28g6 35p73 36c5 42r34 49b']),
    ('Ice Shelf', [
        '9h 15r14 22h 29p94 31c7 39g3 46r24 48h 55b',
        '5r14 12g3 19h 27mC 33r23 39p84 41c6 48w 54g4',
        '9h 16r24 21g4 27r34 29c7 36w 44g4 51r24 53h',
        '5g4 12r24 18h 23p94 31g4 38r34 40h 47s 48g6 56r24',
        '9r24 11h 16p83 17t6 24w 30g4 38h 44r24 49g4 55r34',
        '6p94 8c7 15h 20r34 26g4 33r24 35h 41g4 48w']),
    ('North Star', [
        '9r24 14g4 21p94 23c7 28w 36s 37g6 45r35 52b 57g3',
        '4g4 11r23 15g4 22w 28mC 34p94 44s 45g6 53r34 58h',
        '9gB 11pA3 16p94 17c7 23h 30s 31g7 39r44 46w 54g4',
        '6r24 11g5 19r34 24w 32gB 34p94 40p83 47h 53g4',
        '10s 11g7 19r34 25p74 26t5 33h 38s 39g7 47r44 54w',
        '5r24 10g5 17w 23r34 28g5 35r23 39s 40g6 47r34']),
    ('Spore Leap', [
        '9s 14p64 16c4 21s 26p73 32h 39s 40g6 47r34 50s 55p64',
        '4r14 7s 8g6 16r34 23h 29mC 34s 39p64 45s 46g7 54r34',
        '10s 11g7 18r24 21s 22g7 30r44 32c6 40w 48s 49g6 56p83',
        '6g4 14s 15g8 23r34 26s 27g7 35r24 41h 47s 48g7 56r34',
        '9s 10g8 18r44 21s 26p63 27t4 34w 41s 42g7 50r33 55h',
        '7s 8g7 16r24 19s 20g7 28r44 34w 39s 40g8 48r33']),
    ('Briar Bend', [
        '9r24 11h 16g4 23r33 28p74 30c5 36w 42g4 49r24 51h',
        '4r24 10g4 17h 22p93 28mC 35r34 41p73 48g5 55r34',
        '9g5 16r23 20h 26s 27g7 35r34 41w 47g9 49pA3 54p83',
        '5g5 13r34 19w 26gC 28pA3 34p83 41h 47r34 52g5 59b',
        '9s 10g7 18r34 23g5 30r24 35p83 36t6 42h 47s 48g7 56r34',
        '6r24 11g5 18h 24r33 28g5 36r24 38w 43g5 49r23']),
    ('Last Light', [
        '9g4 15r24 17h 21g5 29r33 34p73 40s 41g7 49r44 56w',
        '5s 6g7 14r34 19g5 26r24 31mC 35p94 43h 48g5 56r33',
        '10gC 12pA3 18p83 24h 30s 31g8 39r34 45g5 52r24 54w',
        '5r24 10g5 17r33 22g5 29h 35s 36g8 44r34 47s 48g7 56r34',
        '9s 10g7 18r34 23g5 30r24 35p83 36t6 42w 48s 49g8 57r33',
        '5g5 13r34 19h 25s 26g8 34r44 39g6 47r24'])
]

# One hidden den per course. Column is relative to the second stretch.
DENS = [(35,9),(35,9),(42,8),(42,6),(41,8),(36,9),(41,6),(42,7),(37,9)]
# Each den offers a different optional line above a safe floor.
BONUS = [
    '7p94 14p83 21p74 30p94', '6r23 11p83 17p63 24p83 31r23',
    '6s 11p63 18p74 25p83 32p93', '7s 12p63 19s 24p64 31p83',
    '6r33 12p73 19p53 26p73 32r33', '6s 12p63 18p74 26s 31p63',
    '5s 10p63 16s 21p63 27s 32p63', '7p94 14p73 21p53 28p74 34p93',
    '6s 12p63 18p54 25p64 32p83'
]
