"""Trash Dash course notation. SPDX-License-Identifier: GPL-3.0-or-later

Each line is a four-screen stretch. Positions are in 16-pixel columns.
At column X: XgW gap, XrHW raised turf, XpYW timber at row Y, Xs spring,
Xf frog, Xv bat, Xk crayfish, Xu thorn bulb, Xj puffer,
Xb ladybug, Xw wasp, Xh hedgehog, XcY cookie, XtY bag, XmY mushroom.
A digit 0 in a width means ten columns. Hex digits allow longer spans.
"""
STAGES = [
    ('Clover Run', [
        '6cB 8mC 11cA 14r16 16c9 22b 25cA 32r24 38p94 43c7 45cA 47g2 48c9 51cA 54r14 56b',
        '6r14 11r24 14t8 19g2 20cA 24b']),
    ('Log Walk', [
        '8p95 10c7 17r24 23f 27mC 33p94 38cA 41g7 43pB3 44c9 49cA 53r14 56b',
        '7cA 9g9 11pB3 12c9 16pA3 17c8 25k 31r25 37g9 39p94 40t7 48b']),
    ('Honey Hill', [
        '8r14 15w 19cA 21g3 22c9 25cA 27mC 32r25 40p84 44c6 47f 52g3 58r12',
        '8w 14r24 19g4 26r33 27c8 32p74 33t5 40k 45g4 52r24 55c8']),
    ('Moon Pines', [
        '8s 13p74 15c5 19g3 24r24 29mC 35s 37c6 40p64 48v 54g3',
        '11s 12g5 18p73 19t5 26s 27g6 29c6 34r44 36c7 44f 50s 51g6 54c6 57r23']),
    ('Ice Shelf', [
        '8r14 14g3 15c9 20h 21c8 27mC 33r23 39p84 42c6 48v 54g4 56c9',
        '9r24 11h 16p83 17t6 24k 30g4 38h 39c8 44r24 49g4 51c8 55r34']),
    ('North Star', [
        '8r23 9c8 14g4 16c9 22v 28mC 34p94 39c8 44s 45g6 53r34 58h',
        '10s 11g7 14c6 19r34 25p74 26t5 33u 38s 39g7 41j 42c6 47r44 49c7 54w']),
    ('Spore Leap', [
        '6r14 9s 10g6 13c6 18r34 23u 29mC 34s 39p64 42c4 45s 46g7 49c6 54r34',
        '9s 10g8 13c6 18r44 21s 26p63 27t4 34v 41s 42g7 45c6 46j 50r33 55u']),
    ('Briar Bend', [
        '6r24 11g4 13c9 18u 22p93 23c7 28mC 35r34 41p73 46wB 48g5 50c7 55r34',
        '9s 10g7 13c6 18r34 23g5 25c8 26j 30r24 35p83 36t6 42k 47s 48g7 51c6 56r34']),
    ('Last Light', [
        '8s 9g7 12c6 17r34 22g5 24c8 25j 28r24 33mC 35p94 41c8 44u 48g5 56r33',
        '7r24 12gE 14pA4 15c8 19j 21p84 22c6 28r24 31s 32g8 35t6 40r44 43s 44gB 46j 48p73 49c5 53v8 55r33 56c7']),
]

# Finish column in the second stretch. Leave a flat run-out by the door.
FINISH = [30, 54, 60, 61, 61, 60, 61, 62, 62]

# Amber board in the first stretch.
DENS = [(39,9),(35,9),(42,8),(42,6),(41,8),(36,9),(41,6),(42,7),(37,9)]
# Each den offers a different optional line above a safe floor.
BONUS = [
    '7p94 14p83 21p74 30p94', '6r23 11p83 17p63 24p83 31r23',
    '6s 11p63 18p74 25p83 32p93', '7s 12p63 19s 24p64 31p83',
    '6r33 12p73 19p53 26p73 32r33', '6s 12p63 18p74 26s 31p63',
    '5s 10p63 16s 21p63 27s 32p63', '7p94 14p73 21p53 28p74 34p93',
    '6s 12p63 18p54 25p64 32p83'
]
