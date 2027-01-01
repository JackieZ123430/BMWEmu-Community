"""Original desktop BO03 gear-input adapter."""
GEARS = {
    'P': (0, 1, 0),
    'R': (0, 2, 0),
    'N': (0, 3, 0),
    'D': (0, 4, 0),
    'S': (0, 0, 1),
    **{f'M{number}': (number, 0, 2) for number in range(1, 9)},
}


def gear_input_block(gear):
    number, position, program = GEARS[gear]
    # Byte 0 marks a populated replay slot. Bytes 4 and 5 enable the gear
    # window, and bytes 8–11 are frame style, number, position and program.
    return bytes((1, 0, 0, 0, 0x0f, 0x40, 0, 0, 0, number, position, program, 0, 0, 0, 0))
