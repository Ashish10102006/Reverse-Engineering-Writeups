# Trust Nobody | Java reverse engineering

**Ashish Panda** · Challenge by noverify · [Crackmes.one](https://crackmes.one/) · Kali Linux · JADX · javap · Python

## How Trust Nobody checks a key

### The result

The original Java application accepted the 16-character hexadecimal key `2e00d4b2f2370b7d` and printed `Welcome user bcc35187ae96dcad! You were successfully logged in!`. This confirms the solution in the unchanged application.

### The challenge

The challenge is listed as **noverify's crackme 4 - trust nobody**, difficulty **4.0**, quality **4.0**, Java, multiplatform, size 3.53 KB. The goal is to derive a valid hexadecimal login key, rather than modify the validation routine.

### Following the entry point

I opened `noverify's crackme 4.jar` in JADX. Three classes were relevant:

| Class | Role |
| --- | --- |
| `me.nov.crackme.CrackMe4` | Reverses the input and calls the validation routine. |
| `me.nov.crackme.AuthKey` | Attempts an enum lookup and handles a special expected decimal string. |
| `iava.lang.String` | Wraps a real Java string and implements CharSequence. The name begins with an **i**, not a **j**. |

JADX reveals two methods named main. Their types are different; the JVM launches the one accepting `java.lang.String[]` and it forwards to the custom-string version.

```mermaid
flowchart TD
    A["16-character hexadecimal key"] --> B["Reverse input characters"]
    B --> C["Parse reversed hex as BigInteger"]
    C --> D["Discard first XOR result"]
    D --> E["Wrap hex in iava.lang.String"]
    E --> F["XOR with 0xCAFEBABE"]
    F --> G["Convert result to decimal string"]
    G --> H{"AuthKey special comparison"}
    H -->|Matches| I["Successful login"]
    H -->|Does not match| J["Wrong credentials"]
```

## From decompiled source to actual bytecode

### 01 Inspect the JAR and disassemble

```bash
cd ~/Downloads
jadx-gui "$(pwd)/noverify's crackme 4.jar"
javap -p -c -s -classpath "noverify's crackme 4.jar" me.nov.crackme.CrackMe4 me.nov.crackme.AuthKey iava.lang.String
```

The `javap` options show private members, bytecode instructions and method descriptors. It was initially missing in the VM; installing a headless JDK provided the disassembler. The actual disassembly distinguishes the two entry points:

```text
main(java.lang.String[])  -> ([Ljava/lang/String;)V
main(iava.lang.String[])  -> ([Liava/lang/String;)V
```

### 02 Recognise the discarded XOR result

The entry point constructs a BigInteger from the reversed hexadecimal input. It also computes an XOR with the original value, but the result is not used.

```text
33: invokevirtual StringBuilder.reverse
44: dup_x1
45: swap
46: invokevirtual BigInteger.xor
49: pop
50: bipush 16
52: invokevirtual BigInteger.toString
```

BigInteger is immutable; its operations return new objects. At offset 49, `pop` discards the result of the first XOR, leaving the reversed BigInteger available for conversion back to hex at offset 52. The second XOR inside the validation method, by contrast, is stored and subsequently used.

### 03 Understand the custom String class

`iava.lang.String` stores an ordinary Java String. Its length, charAt and subSequence methods delegate to that wrapped value. It does not override toString. The validation method's actual bytecode invokes the `StringBuilder(CharSequence)` constructor at offset 51, which reads the wrapped characters correctly. This is why JADX's apparent string concatenation should not be taken as a literal reconstruction of the Java source.

The meaningful validation instructions are:

```text
73: ldc CAFEBABE
80: invokevirtual BigInteger.xor
83: astore_1
85: invokevirtual BigInteger.toString
88: invokestatic AuthKey.valueOf
```

The code converts the reversed hexadecimal string to a BigInteger, applies XOR with `CAFEBABE`, and passes the decimal representation to AuthKey.valueOf().

### 04 Find the real authentication target

The apparent enum names are hexadecimal-looking strings: `bcc35187ae96dcad`, `ce253ad70f6a98e8` and `d7b0732fe1b3ba5c`. They cannot match the ordinary decimal representation passed to the enum lookup. That lookup throws, and the catch path contains the actual comparison.

```text
11: ldc 15542048963542891100
14: invokevirtual java/lang/String.equals
17: ifeq 31
20: new AuthKey
24: ldc bcc35187ae96dcad
27: invokespecial AuthKey.<init>
30: areturn
```

The target decimal value is `15542048963542891100`, which is `d7b0732fe1b3ba5c` in hexadecimal. A match constructs an AuthKey named `bcc35187ae96dcad`. That returned user identifier is not the password.

## From target value to original key

### 05 Reverse the transformation

XOR is its own inverse. For any integer A and mask B, `(A ^ B) ^ B = A`. Reverse the order of operations used by the application:

| Operation | Result |
| --- | --- |
| Target in decimal | 15542048963542891100 |
| Target converted to hex | d7b0732fe1b3ba5c |
| Target XOR 0xCAFEBABE | d7b0732f2b4d00e2 |
| Reverse the hexadecimal characters | **2e00d4b2f2370b7d** |

The included Python solver calculates and verifies the result without running or patching the class:

```python
target = 15542048963542891100
mask = 0xCAFEBABE
key = format(target ^ mask, "x")[::-1]

assert len(key) == 16
assert int(key[::-1], 16) ^ mask == target
print(key)
```

```bash
python3 solve.py
```

```text
Recovered key: 2e00d4b2f2370b7d
Verified: True
```

### 06 Verify the original application

I passed the recovered key as a command-line argument to the original Java program:

```bash
java -cp "noverify's crackme 4.jar" me.nov.crackme.CrackMe4 2e00d4b2f2370b7d
```

```text
Welcome user bcc35187ae96dcad! You were successfully logged in!
Tell me if you liked it at twitter: @graxcoding
```

### What I learned

Decompiler output approximates source code; method descriptors, operand-stack instructions and exception paths reveal the real execution flow. Checking which operation results survive on the stack made it possible to ignore the distracting first XOR. The custom CharSequence class and unusual enum catch path illustrate why the challenge is called Trust Nobody.

## Verification in Kali Linux

### Observed result

The screenshot shows the disassembly of the custom String class and execution of the original JAR with the recovered key. The successful login confirms the analysis at runtime.

![Kali Linux verification](success.png)

[PDF report](Trust-Nobody-Report.pdf) · [Plain-text writeup](Writeup.txt) · [Offline solver](solve.py)

### Educational use

This analysis concerns an intentionally published Crackmes.one reverse engineering exercise. The original JAR remains the property of its author and is not redistributed here.
