from hamming74 import validate_bits


PARITY_GROUPS = {
    1:  [1, 3, 5, 7, 9, 11, 13, 15],
    2:  [2, 3, 6, 7, 10, 11, 14, 15],
    4:  [4, 5, 6, 7, 12, 13, 14, 15],
    8:  [8, 9, 10, 11, 12, 13, 14, 15],
}

DATA_POSITIONS = [3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15]


def encode_1511(data):
    """Encode 11 data bits into a 15-bit Hamming(15,11) codeword."""
    validate_bits(data, 11, "data")

    # Index 0 is unused so list index matches Hamming position.
    code = [0] * 16

    # Place the 11 data bits in the non-parity positions.
    for position, bit in zip(DATA_POSITIONS, data):
        code[position] = int(bit)

    # Set each parity bit to make its group have even parity.
    for parity_position, group in PARITY_GROUPS.items():
        parity = 0

        for position in group:
            if position != parity_position:
                parity ^= code[position]

        code[parity_position] = parity

    return "".join(str(code[position]) for position in range(1, 16))

def decode_1511(received):
    """Correct one single-bit error and return the 11 data bits."""
    validate_bits(received, 15, "received")

    # Use list index 1 for Hamming position 1.
    bits = [0] + [int(bit) for bit in received]

    syndrome = 0

    # Check each parity group.
    for parity_position, group in PARITY_GROUPS.items():
        parity = 0

        for position in group:
            parity ^= bits[position]

        # A failed group contributes its parity position to the syndrome.
        if parity != 0:
            syndrome += parity_position

    # If the syndrome is nonzero, flip the indicated bit.
    if syndrome != 0:
        bits[syndrome] ^= 1

    # Return only the 11 data positions, in their original order.
    return "".join(str(bits[position]) for position in DATA_POSITIONS)


import unittest


class Hamming1511Tests(unittest.TestCase):

    def test_all_ones_example(self):
        self.assertEqual(
            encode_1511("11111111111"),
            "111111111111111"
        )

    def test_all_2048_data_words_without_error(self):
        for number in range(1 << 11):
            data = f"{number:011b}"

            with self.subTest(data=data):
                codeword = encode_1511(data)
                self.assertEqual(decode_1511(codeword), data)

    def test_every_single_bit_error_for_all_data_words(self):
        for number in range(1 << 11):
            data = f"{number:011b}"
            codeword = encode_1511(data)

            for index in range(15):
                damaged = list(codeword)
                damaged[index] = "1" if damaged[index] == "0" else "0"
                damaged = "".join(damaged)

                with self.subTest(data=data, error_position=index + 1):
                    self.assertEqual(decode_1511(damaged), data)

    def test_two_errors_are_not_guaranteed_to_be_corrected(self):
        codeword = encode_1511("00000000000")
        damaged = list(codeword)
        damaged[0] = "1"
        damaged[1] = "1"
        damaged = "".join(damaged)

        self.assertNotEqual(
            decode_1511(damaged),
            "00000000000"
        )

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            encode_1511("101")

        with self.assertRaises(ValueError):
            decode_1511("010101")


if __name__ == "__main__":
    unittest.main(verbosity=2)