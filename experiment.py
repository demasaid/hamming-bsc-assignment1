import random

import numpy as np
import matplotlib.pyplot as plt

from hamming74 import encode, decode
from hamming1511 import encode_1511, decode_1511


PACKET_SIZE = 256
NUM_PACKETS = 10_000


def bsc(bits, p, rng):
    """Pass bits through a Binary Symmetric Channel."""
    if not 0 <= p <= 1:
        raise ValueError("p must be between 0 and 1.")

    received = []

    for bit in bits:
        if rng.random() < p:
            received.append("1" if bit == "0" else "0")
        else:
            received.append(bit)

    return "".join(received)


def simulate(p_values, num_packets=NUM_PACKETS, seed=42):
    """Simulate uncoded, Hamming(7,4), and Hamming(15,11) transmission."""
    rng = random.Random(seed)

    uncoded_percentages = []
    coded74_percentages = []
    coded1511_percentages = []

    for p in p_values:
        uncoded_successes = 0
        coded74_successes = 0
        coded1511_successes = 0

        for _ in range(num_packets):
            # Generate one random 256-bit packet.
            original = "".join(
                rng.choice("01") for _ in range(PACKET_SIZE)
            )

            # Uncoded transmission.
            uncoded_received = bsc(original, p, rng)
            if uncoded_received == original:
                uncoded_successes += 1

            # Hamming(7,4): encode every 4 data bits into 7 bits.
            encoded74 = "".join(
                encode(original[i:i + 4])
                for i in range(0, PACKET_SIZE, 4)
            )
            noisy74 = bsc(encoded74, p, rng)

            decoded74 = "".join(
                decode(noisy74[i:i + 7])
                for i in range(0, len(noisy74), 7)
            )
            if decoded74 == original:
                coded74_successes += 1

            # Hamming(15,11): pad to a multiple of 11 data bits.
            padding = (-len(original)) % 11
            padded_data = original + "0" * padding

            encoded1511 = "".join(
                encode_1511(padded_data[i:i + 11])
                for i in range(0, len(padded_data), 11)
            )
            noisy1511 = bsc(encoded1511, p, rng)

            decoded_padded = "".join(
                decode_1511(noisy1511[i:i + 15])
                for i in range(0, len(noisy1511), 15)
            )

            # Ignore padding; the original packet contains 256 bits.
            decoded1511 = decoded_padded[:PACKET_SIZE]
            if decoded1511 == original:
                coded1511_successes += 1

        uncoded_percentages.append(
            100 * uncoded_successes / num_packets
        )
        coded74_percentages.append(
            100 * coded74_successes / num_packets
        )
        coded1511_percentages.append(
            100 * coded1511_successes / num_packets
        )

    return (
        uncoded_percentages,
        coded74_percentages,
        coded1511_percentages,
    )


def hamming1511_partial_success_counts():
    """
    Count error patterns that leave the final block's 3 real data bits correct.
    The other 8 data bits in that block are padding.
    """
    counts = [0] * 16

    for mask in range(1 << 15):
        error_pattern = f"{mask:015b}"
        number_of_errors = mask.bit_count()

        # The transmitted reference block is all zeros.
        # Only the first 3 decoded data bits belong to the packet.
        if decode_1511(error_pattern)[:3] == "000":
            counts[number_of_errors] += 1

    return counts


# Fifteen simulation values from 10^-4 to 10^-1.
p_values = np.logspace(-4, -1, 15)

# Simulate 10,000 packets for each p and each method.
uncoded_sim, coded74_sim, coded1511_sim = simulate(p_values)

# Use many p values to draw smooth theoretical lines.
p_curve = np.logspace(-4, -1, 300)

# Uncoded theoretical packet recovery probability.
uncoded_theory = 100 * (1 - p_curve) ** PACKET_SIZE

# Hamming(7,4): probability that one 7-bit block has 0 or 1 errors.
block74_success = (
    (1 - p_curve) ** 7
    + 7 * p_curve * (1 - p_curve) ** 6
)

# There are 64 Hamming(7,4) blocks in a 256-bit packet.
coded74_theory = 100 * block74_success ** 64

# Hamming(15,11): probability that one full block has 0 or 1 errors.
block1511_success = (
    (1 - p_curve) ** 15
    + 15 * p_curve * (1 - p_curve) ** 14
)

# A 256-bit packet has 23 full 11-bit blocks and a final partial block.
partial_counts = hamming1511_partial_success_counts()
partial_block_success = np.zeros_like(p_curve)

for number_of_errors, count in enumerate(partial_counts):
    partial_block_success += (
        count
        * p_curve ** number_of_errors
        * (1 - p_curve) ** (15 - number_of_errors)
    )

# The first 23 blocks must be recovered fully; only 3 data bits matter
# in the final block because its remaining 8 data bits are padding.
coded1511_theory = (
    100
    * block1511_success ** 23
    * partial_block_success
)

# Plot all theoretical lines and simulation markers in one figure.
plt.figure(figsize=(10, 6))

plt.plot(
    p_curve,
    uncoded_theory,
    color="tab:blue",
    label="Uncoded — theory"
)
plt.scatter(
    p_values,
    uncoded_sim,
    color="tab:blue",
    marker="o",
    label="Uncoded — simulation"
)

plt.plot(
    p_curve,
    coded74_theory,
    color="tab:orange",
    label="Hamming(7,4) — theory"
)
plt.scatter(
    p_values,
    coded74_sim,
    color="tab:orange",
    marker="s",
    label="Hamming(7,4) — simulation"
)

plt.plot(
    p_curve,
    coded1511_theory,
    color="tab:green",
    label="Hamming(15,11) — theory"
)
plt.scatter(
    p_values,
    coded1511_sim,
    color="tab:green",
    marker="^",
    label="Hamming(15,11) — simulation"
)

plt.xscale("log")
plt.xlabel("Bit-flip probability p")
plt.ylabel("Recovered packets (%)")
plt.title("Packet Recovery: Uncoded vs. Hamming Codes")
plt.ylim(0, 100)
plt.grid(True, which="both", alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig("hamming_bsc_plot.png", dpi=200)
plt.show()