"""Offline solver for warsaw's java_crackme_3 (Crackmes.one).
The 89 constant words were extracted from a trace of the supplied class.
Mathematical reduction informed by ReWolf's published analysis:
https://blog.rewolf.pl/blog/?p=856
Requires Python 3.8+; no third-party packages.
"""
from math import gcd

# First 89 words of the precomputed array used by the validator.
C_WORDS = [
    217, 185, 176, 64, 64, 64, 110, 116, 18, 194,
    230, 232, 222, 228, 202, 190, 96, 26, 20, 64,
    64, 64, 112, 116, 18, 210, 198, 222, 220, 230,
    232, 190, 96, 26, 20, 64, 64, 64, 114, 116,
    18, 194, 194, 216, 222, 194, 200, 26, 20, 64,
    64, 64, 98, 96, 116, 18, 210, 220, 236, 222,
    214, 202, 230, 232, 194, 232, 210, 198, 18, 70,
    100, 108, 118, 64, 94, 94, 154, 202, 232, 208,
    222, 200, 64, 212, 194, 236, 194, 94, 216,
]

# Integer significands of the two positive subnormal double constants.
A = 0x0007FFFFFFFFFF7F
B = 0x0007FFFFFFFFFF75


def pack_words(words):
    """Treat the first 16-bit word as the least significant word."""
    return sum(word << (16 * i) for i, word in enumerate(words))


def solve():
    c = pack_words(C_WORDS)
    d = pack_words(map(ord, "Incorrect!")) + pack_words(map(ord, "Correct!")) + 5 + 0x49
    modulus = A * B
    assert gcd(A, B) == 1
    assert gcd(c, modulus) == 1

    # c * serial + d == 0 (mod modulus)
    serial = (-d * pow(c, -1, modulus)) % modulus

    # Output 16-bit words in the application's expected order.
    count = max(1, (serial.bit_length() + 15) // 16)
    key = "".join(f"{(serial >> (16 * i)) & 0xffff:04x}" for i in range(count))
    reconstructed = pack_words(int(key[i:i + 4], 16) for i in range(0, len(key), 4))

    assert reconstructed == serial
    verified = (c * reconstructed + d) % A == 0 and (c * reconstructed + d) % B == 0
    assert verified
    return key, verified


if __name__ == "__main__":
    key, verified = solve()
    print("Recovered key:", key)
    print("Verified:", verified)
