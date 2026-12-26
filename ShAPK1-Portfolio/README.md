# ShAPK1 | Java reverse engineering

**Ashish Panda** · [Challenge by destructeur](https://crackmes.one/crackme/5eea811d33c5d449d91ae870) · Kali Linux · JADX · Python

## How ShAPK1 checks a password

### The result

The original password was recovered as `Welcome_T0_4ndroid_World`. Re-encrypting it in Python reproduced the exact Base64 secret stored in the APK. The terminal output shows `Verified: True`.

### The challenge

ShAPK1 is a Java-based Android APK on Crackmes.one, with difficulty **2.0**. The goal is to understand its password validation logic and recover the input that satisfies the comparison.

### Following the Check button

I opened `ShAPK1.apk` in JADX and navigated to `com.example.shapk1.MainActivity`. The `onCreate()` method calls `check()`, which attaches a click listener to the Check button.

### What each method contributes

| Method | Role |
| --- | --- |
| `onCreate()` | Loads the interface and calls `check()`. |
| `check()` | Reads the entered password, invokes encryption, encodes the result and compares it with the stored secret. |
| `encrypt()` | XORs each input byte with a repeating key from the Android resources. |

### Why the XOR operation matters

The key is not a password to enter. It is a repeating byte sequence used to transform the input. XOR is reversible: applying the same key twice recovers the original byte. Base64 is an encoding, not encryption, so it can be decoded directly.

```mermaid
flowchart TD
    A["Password (UTF-8)"] --> B["XOR with repeating key"]
    B --> C["Base64 encode"]
    C --> D{"Matches stored secret?"}
    D -->|Yes| E["Password is correct"]
    D -->|No| F["Password is wrong"]
```

## From APK to password

### 01 Decompile and trace the code

```bash
jadx-gui /home/ashish/Downloads/ShAPK1.apk
```

The important statement inside `encrypt()` is:

```java
bArr2[i] = (byte) (bArr[i] ^ bytes[i % length]);
```

The byte at index `i` is XORed with the key byte at `i % length`. This repeats the key when the input is longer than the key. The `check()` method then uses `Arrays.equals()` to compare the Base64-encoded encrypted bytes with `R.string.secret`. Its Base64 flag `2` is Android's NO_WRAP option.

### 02 Extract the resource values

The calls to `getResources().getString(R.string.key)` and `getResources().getString(R.string.secret)` point to the APK's string resources. The terminal commands used to extract them were:

```bash
jadx -d ~/Downloads/ShAPK1_out ~/Downloads/ShAPK1.apk
grep -RnE 'name="(key|secret)"' ~/Downloads/ShAPK1_out/resources
```

The actual values are in `resources/res/values/strings.xml`; the entries in `public.xml` are resource IDs, not the string contents.

```text
key    = beginning
secret = NQALCgEDDDEzUjpTBwocBgcDPTIIGwIK
```

### 03 Reverse the transformation

The application applies XOR first and Base64 second. To recover the input, I reversed the order: decode Base64, then XOR the resulting bytes with the same repeating key.

```text
Ciphertext byte = Password byte XOR Key byte
Password byte   = Ciphertext byte XOR Key byte

First byte: 0x35 XOR 0x62 = 0x57 ('W')
```

The secret decodes to 24 bytes and the key contains 9 bytes.

### 04 Recover the password with Python

The solver reads the XML directly to avoid transcription errors.

```python
import base64
import xml.etree.ElementTree as ET
from pathlib import Path

path = Path.home() / "Downloads/ShAPK1_out/resources/res/values/strings.xml"
root = ET.parse(path).getroot()

key = root.find("string[@name='key']").text.encode()
secret = root.find("string[@name='secret']").text

data = base64.b64decode(secret)
password = ""

for i in range(len(data)):
    password += chr(data[i] ^ key[i % len(key)])

print("Password:", password)
```

Saved as `solve.py` and executed with:

```bash
python3 solve.py
```

```text
Password: Welcome_T0_4ndroid_World
```

### 05 Verify the comparison

The password was encrypted again with the same XOR operation and encoded using standard Base64 without line breaks. The result matched the stored secret exactly.

```bash
python3 -c 'from solve import *; print("Verified:", base64.b64encode(bytes(b ^ key[i % len(key)] for i, b in enumerate(password.encode()))).decode() == secret)'
```

```text
Password: Welcome_T0_4ndroid_World
Verified: True
```

### What I learned

Tracing the button listener identified the relevant validation logic without getting distracted by Android library classes. Reading the resource strings revealed the repeating key and expected ciphertext. Understanding XOR made it possible to recover the password without brute force. Re-encrypting the result validated the same comparison used by the application.

## Verification in Kali Linux

### Observed result

The screenshot records the JADX extraction, the resource search, execution of the Python solver and the successful re-encryption check. This confirms the password satisfies the decompiled comparison. The Android interface itself was not executed in an emulator.

![Kali Linux verification](success.png)

[PDF report](ShAPK1-Report.pdf) · [Plain-text writeup](Writeup.txt)

### Educational use

This analysis concerns an intentionally published Crackmes.one practice challenge. The original APK remains the property of its author and is not redistributed here.
