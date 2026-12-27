"""Offline solver for noverify's educational crackme 4 - trust nobody."""
TARGET = 15542048963542891100
MASK = 0xCAFEBABE

# Undo the XOR and then undo the entry-point string reversal.
reversed_hex = format(TARGET ^ MASK, "x")
key = reversed_hex[::-1]

# Reproduce the meaningful runtime transformation, not the discarded XOR.
assert len(key) == 16
actual_reversed = format(int(key[::-1], 16), "x")
assert len(actual_reversed) == 16
result = int(actual_reversed, 16) ^ MASK
assert result == TARGET

print("Target decimal:", TARGET)
print("Target hexadecimal:", format(TARGET, "x"))
print("After reversing XOR:", reversed_hex)
print("Recovered key:", key)
print("Verified:", result == TARGET)
