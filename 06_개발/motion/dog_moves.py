# our motions, same values as the .rob files
# one frame = (ms, [ID 1, 2, 3, 4, 5, 6, 7, 8])
STAND = [2096, 1621, 2170, 1611, 904, 1379, 830, 1389]
DOWN = [1900, 1850, 1900, 1850, 1100, 1150, 1100, 1150]   # built-in go_prone, U/D 50 less (11/20)
BOW = [1796, 1850, 2170, 1511, 1204, 1150, 830, 1489]
BOW_R = [1796, 1850, 2170, 1511, 1404, 1100, 830, 1489]
BOW_L = [1596, 1900, 2170, 1511, 1204, 1150, 830, 1489]
HIP_A = [2096, 1621, 2170, 1861, 904, 1379, 830, 1389]
HIP_B = [2096, 1621, 2170, 1611, 904, 1379, 830, 1139]
# paw up: copied from built-in handshake (read_all_servo), other side = 3000 - value
SHIFT_1 = [1968, 1458, 2037, 1458, 878, 1236, 786, 1240]
UP_1 = [900, 1000, 2032, 1452, 877, 1231, 784, 1231]
SHIFT_2 = [2122, 1764, 2214, 1760, 1032, 1542, 963, 1542]
UP_2 = [2123, 1769, 2216, 1769, 1950, 1850, 968, 1548]   # lower: this side tilted 15~16 deg

MOVES = {
"stand": [(1500, STAND)],   # slow stand up (looked like a sudden jump at 500 ms)
"down": [(500, STAND), (1000, DOWN)],
"playbow": [(500, STAND), (800, BOW)],
"stomp": [(300, BOW_R), (300, BOW), (300, BOW_L), (300, BOW)],
"paw_a": [(500, STAND), (500, SHIFT_1), (450, UP_1), (200, UP_1),
          (350, SHIFT_1), (350, STAND)],
"paw_b": [(500, SHIFT_2), (450, UP_2), (200, UP_2),
          (350, SHIFT_2), (400, STAND)],
"welcome": [(500, STAND),
            (250, HIP_A), (250, HIP_B),
            (250, HIP_A), (250, HIP_B),
            (250, HIP_A), (250, HIP_B),
            (300, STAND), (1000, DOWN)],
}
