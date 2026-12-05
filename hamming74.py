import unittest


def validate_bits(word, expected_length, name):
    """Check that word contains the expected number of 0s and 1s."""
    if (
        not isinstance(word, str)
        or len(word) != expected_length
        or any(bit not in "01" for bit in word)
    ):
        raise ValueError(
            f"{name} must be a string of {expected_length} bits (0 or 1)."
        )


def encode(data):
    """
    Encode 4 data bits into a 7-bit Hamming(7,4) codeword.

    Positions: [p1, p2, d1, p4, d2, d3, d4]
    """
    validate_bits(data, 4, "data")

    d1, d2, d3, d4 = (int(bit) for bit in data)

    # Choose parity bits so each checked group has even parity.
    p1 = d1 ^ d2 ^ d4  # Positions: 1, 3, 5, 7
    p2 = d1 ^ d3 ^ d4  # Positions: 2, 3, 6, 7
    p4 = d2 ^ d3 ^ d4  # Positions: 4, 5, 6, 7

    return "".join(map(str, (p1, p2, d1, p4, d2, d3, d4)))


def syndrome(received):
    """Return the error position indicated by the parity checks; 0 means none."""
    validate_bits(received, 7, "received")

    bits = [int(bit) for bit in received]

    s1 = bits[0] ^ bits[2] ^ bits[4] ^ bits[6]
    s2 = bits[1] ^ bits[2] ^ bits[5] ^ bits[6]
    s4 = bits[3] ^ bits[4] ^ bits[5] ^ bits[6]

    # Interpret the syndrome as the binary number s4 s2 s1.
    return s1 + 2 * s2 + 4 * s4


def decode(received):
    """Correct one single-bit error, then return the four data bits."""
    error_position = syndrome(received)
    corrected = list(received)

    if error_position != 0:
        index = error_position - 1  # Convert to Python's zero-based index.
        corrected[index] = "1" if corrected[index] == "0" else "0"

    # Data bits are at positions 3, 5, 6, and 7.
    return "".join(corrected[index] for index in (2, 4, 5, 6))


class Hamming74Tests(unittest.TestCase):

    def test_known_encoding_example(self):
        self.assertEqual(encode("1011"), "0110011")

    def test_all_16_data_words_without_error(self):
        for number in range(16):
            data = f"{number:04b}"

            with self.subTest(data=data):
                codeword = encode(data)
                self.assertEqual(syndrome(codeword), 0)
                self.assertEqual(decode(codeword), data)

    def test_every_single_bit_error_for_all_16_words(self):
        for number in range(16):
            data = f"{number:04b}"
            codeword = encode(data)

            for index in range(7):
                damaged = list(codeword)
                damaged[index] = "1" if damaged[index] == "0" else "0"
                damaged = "".join(damaged)

                with self.subTest(data=data, error_position=index + 1):
                    self.assertEqual(syndrome(damaged), index + 1)
                    self.assertEqual(decode(damaged), data)

    def test_two_errors_are_not_guaranteed_to_be_corrected(self):
        codeword = encode("0000")
        damaged = list(codeword)
        damaged[0] = "1"  # Flip position 1.
        damaged[1] = "1"  # Flip position 2.
        damaged = "".join(damaged)

        self.assertEqual(syndrome(damaged), 3)
        self.assertNotEqual(decode(damaged), "0000")

    def test_invalid_inputs_are_rejected(self):
        for bad_data in ("", "010", "0102"):
            with self.subTest(input=bad_data):
                with self.assertRaises(ValueError):
                    encode(bad_data)

        for bad_codeword in ("010101", "0101012"):
            with self.subTest(input=bad_codeword):
                with self.assertRaises(ValueError):
                    decode(bad_codeword)


if __name__ == "__main__":
    unittest.main(verbosity=2)