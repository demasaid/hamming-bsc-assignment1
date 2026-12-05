# Sending Packets over a Noisy Channel

This project simulates packet transmission over a Binary Symmetric Channel (BSC) and compares uncoded transmission with Hamming codes.

## Methods

Each packet contains 256 data bits. The simulation compares:

- Uncoded transmission: sends the 256 raw bits.
- Hamming(7,4): encodes each 4-bit block into 7 bits.
- Hamming(15,11): encodes each 11-bit block into 15 bits. Since 256 is not divisible by 11, the simulation pads the packet with 8 zeros, then compares the first 256 decoded bits with the original packet.

For each bit, the BSC flips it independently with probability `p`.

## Project files

- `hamming74.py`: Hamming(7,4) encoder, syndrome decoder, and tests.
- `hamming1511.py`: Hamming(15,11) encoder, decoder, and bonus tests.
- `experiment.py`: packet simulation and plot generation.
- `hamming_bsc_plot.png`: generated comparison plot.

## Requirements and running

Install the required libraries:

```bash
py -m pip install -r requirements.txt
```

Run the Hamming(7,4) tests:

```bash
py hamming74.py
```

Run the Hamming(15,11) tests:

```bash
py hamming1511.py
```

Run the simulation and generate the plot:

```bash
py experiment.py
```

## Results

The markers show simulated packet recovery percentages. The lines show theoretical probabilities.

![Packet recovery comparison](hamming_bsc_plot.png)

## Questions

### 1. Curve shapes and coding overhead

Both packet-recovery probabilities decrease as `p` increases. Without coding, a packet fails if any of its 256 bits flips. Hamming(7,4) can correct one flipped bit in each 7-bit block, so its recovery curve decreases later. It also fails when a block contains multiple errors.

Hamming(7,4) sends 448 bits for 256 data bits, which is 75% more. Packet reliability alone favors coding across the plotted range. To account for transmission cost, compare useful payload per transmitted bit: uncoded transmission gives `P_uncoded`, while Hamming(7,4) gives `(4/7) * P_coded`. Under this measure, coding becomes more efficient at approximately `p = 2.2 × 10^-3`. This threshold assumes that transmission cost is proportional to the number of transmitted bits and that retransmissions are not counted.

### 2. Two errors in one block

The decoder cannot identify that two errors occurred. It interprets the syndrome as a single error location and may flip a third bit.

For example, `0000000` encodes data `0000`. If bits 1 and 2 flip, the receiver gets `1100000`. The syndrome indicates position 3, so the decoder flips bit 3 and obtains `1110000`. The decoded data is `1000`, which is incorrect.

### 3. Longer packets

For `k = 1024`, the uncoded packet-recovery probability is:

`P_uncoded = (1 - p)^1024`

There are 256 Hamming(7,4) blocks, so:

`P_coded = [(1 - p)^7 + 7p(1 - p)^6]^256`

Both curves decrease sooner because more bits or blocks must be recovered correctly for the entire packet to count as successful.

### Bonus: Hamming(15,11)

At `p = 10^-3`, Hamming(15,11) has a recovery percentage close to Hamming(7,4) and sends fewer bits in this implementation: 360 bits per 256-bit packet after padding, compared with 448 bits for Hamming(7,4). I would choose Hamming(15,11) if transmission efficiency is the priority.

At `p = 10^-2`, Hamming(7,4) has a noticeably higher recovery percentage in the plot. I would choose it if packet reliability is the priority, accepting its higher transmission cost.

## AI use - sure I understood how the Hamming code, BSC, and simulation work ,

I used ChatGPT to help me understand Hamming codes , develop and review the implementation, and troubleshoot the simulation. I ran the Hamming(7,4) tests and the simulation locally and reviewed the generated plot.

## References

- [Hamming(7,4)](https://en.wikipedia.org/wiki/Hamming(7,4))
- [Hamming codes](https://en.wikipedia.org/wiki/Hamming_code)
- [Binary symmetric channel](https://en.wikipedia.org/wiki/Binary_symmetric_channel)
- [3Blue1Brown: But what are Hamming codes?](https://www.youtube.com/watch?v=X8jsijhllI)
