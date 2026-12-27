# java_crackme_3 | Java reverse engineering

**Ashish Panda** · Challenge by warsaw · [Crackmes.one](https://crackmes.one/) · Kali Linux · JADX · javap · Python

## How java_crackme_3 checks a key

### The result

The original JAR accepted the hexadecimal key `7ee744cd877c8e528ee52d760025` and printed `Correct!` on 27 December 2026. A test input printed `Incorrect!`. Neither the class nor the JAR was modified.

### The challenge

| Property | Details |
| --- | --- |
| Challenge | java_crackme_3 by warsaw |
| Difficulty | 5.0 |
| Quality | 4.0 |
| Language | Java / JVM bytecode |
| Platform | Multiplatform |
| File | `crackme3.jar` |
| Entry point | `CON.main(java.lang.String[])` |
| Size | 2.58 KB (2,620 bytes) |

The objective is to recover an accepted command-line serial from a heavily obfuscated Java program. This write-up documents guided analysis, a Python reproduction of the mathematical solution, and my own successful verification in Kali Linux. The mathematical interpretation is informed by ReWolf's published write-up, credited below.

## From bytecode to the real validation algorithm

### 01 Identify the entry point and disassemble

```bash
cd ~/Downloads
javap -c -s -classpath crackme3.jar CON
```

JADX cannot reliably reconstruct the original control flow. The class includes unusually long field names containing deceptive disassembly text; those strings also cause the ordinary `javap` listing to become visually confusing. The embedded arithmetic-looking operations are not reliable evidence of the actual key check.

The original class begins at bytecode offset 0 with `aconst_null` and `athrow`, and contains 22 exception-table entries. Exceptions redirect execution deliberately. Other instructions, including `jsr`, `ret`, `monitorenter` and `monitorexit`, obscure the normal structure.

### 02 Reproduce the initial runtime failure

```bash
java -cp crackme3.jar CON test
```

Modern Java reported `ClassFormatError: Illegal field name`. The long field names prevent normal class loading. For this legacy challenge only, the JVM was launched with process-specific verification disabled in the isolated Kali Linux VM:

```bash
java -Xverify:none -jar crackme3.jar test
```

```text
Incorrect!
```

The flag is deprecated and may be unavailable on future JVMs; do not apply it globally or to untrusted applications outside the lab. This command does not change the JAR.

### 03 Trace the actual instructions

The supplied class was decoded and its raw bytecode was traced with a Python emulator during guided analysis. Selected locations in its sole main method are:

| Bytecode offset | Function |
| --- | --- |
| 181 | Calls the shared multi-word addition routine to create the constant array. |
| 586–619 | Converts input characters to numeric words using digit conversion, shift and XOR. |
| 678–703 | Accumulates products of constant and serial words. |
| 341–370 | Runs two floating-point modular checks and tests whether the sum is zero. |
| 222 | Success message, reached via the exception path when the check passes. |

The trace recovers the first 89 words of the constant array, starting with `217, 185, 176, 64, 64, 64, 110, 116`. These are stored in the independent solver as `C_WORDS`.

```mermaid
flowchart TD
    A["Hexadecimal serial"] --> B["Parse 16-bit words"]
    B --> C["Large integer multiplication using constant C"]
    C --> D["Add fixed message-derived integer D"]
    D --> E{"Both modular remainders zero?"}
    E -->|Yes| F["Correct!"]
    E -->|No| G["Incorrect!"]
```

### 04 Convert the obfuscated arithmetic to a mathematical model

A sequence of 16-bit words can represent one large integer. For example, the words `0x1234, 0x5678` represent the integer `0x56781234` when the first word is least significant.

The application combines the input integer **S** with a precomputed large integer **C**, then adds fixed values derived from its success and failure messages, the integer 5 and the character `I` (0x49). Call this additive constant **D**.

The final checksum uses two positive subnormal IEEE 754 double constants. Their integer significands are:

| Constant | Hexadecimal | Decimal |
| --- | --- | ---: |
| A | `0x0007FFFFFFFFFF7F` | 2251799813685119 |
| B | `0x0007FFFFFFFFFF75` | 2251799813685109 |

Working with the integer representation of these tiny doubles makes the modular check easier to interpret. The common power-of-two scaling does not affect divisibility by these odd moduli. The reduced success condition for the candidate is:

```text
(C × S + D) mod A = 0
(C × S + D) mod B = 0
```

The two moduli are coprime, so let `M = A × B`. The condition becomes:

```text
(C × S + D) mod M = 0
```

## From the checksum to the accepted key

### 05 Reverse using a modular inverse

Since `gcd(C, M) = 1`, C has a multiplicative inverse modulo M. The serial can be calculated directly:

```text
S = (-D × C⁻¹) mod M
```

A simple example: if `(3 × S + 2) mod 7 = 0`, then `3⁻¹ mod 7 = 5` because 3 × 5 = 15, which leaves remainder 1. Therefore `S = (-2 × 5) mod 7 = 4`; checking gives `(3 × 4 + 2) mod 7 = 0`.

The real calculation gives:

```text
S = 0x252d768ee58e52877c44cd7ee7
```

Encode the integer as four-digit hexadecimal words from the least significant end:

| Word order | Hexadecimal |
| --- | --- |
| 1 | 7ee7 |
| 2 | 44cd |
| 3 | 877c |
| 4 | 8e52 |
| 5 | 8ee5 |
| 6 | 2d76 |
| 7 | 0025 |

Concatenating those words produces the accepted input:

```text
7ee744cd877c8e528ee52d760025
```

The included Python solver implements the modular inverse using `pow(C, -1, M)`, reconstructs the integer, and verifies both modular conditions. It requires Python 3.8+ and no external packages.

```bash
python3 solve.py
```

```text
Recovered key: 7ee744cd877c8e528ee52d760025
Verified: True
```

### 06 Verify the original application

```bash
java -Xverify:none -jar crackme3.jar 7ee744cd877c8e528ee52d760025
```

```text
Correct!
```

The terminal also shows the OpenJDK deprecation warning for the legacy verification option. Both the unsuccessful test and the successful candidate are visible in the screenshot. Mathematical verification alone would not establish full runtime correctness, so the unchanged JAR was also tested.

### What I learned

- Obfuscated bytecode can use exceptions and unusual control-flow instructions rather than ordinary Java branches.
- Fake disassembly text is not a trustworthy representation of execution.
- Multi-word arithmetic can be reduced to ordinary integer operations.
- Modular inverses can solve equations that would otherwise appear to require brute force.
- An offline solution should still be verified using the original program.

## Verification in Kali Linux

![Kali Linux verification of the Level 5 challenge](success.png)

[PDF report](Java-Crackme3-Report.pdf) · [Plain-text writeup](Writeup.txt) · [Offline solver](solve.py)

### Reference and attribution

- ReWolf, [Solving warsaw’s Java Crackme 3](https://blog.rewolf.pl/blog/?p=856), 16 February 2014. Consulted for the modular arithmetic interpretation and algorithm reduction. The solver uses independently traced constants from the supplied class and an equivalent modular-inverse calculation; the final result was tested in the original JAR.
- [Crackmes.one](https://crackmes.one/), educational challenge platform.

This analysis was completed with AI-guided assistance. It concerns a deliberately published reverse engineering exercise. The original challenge JAR is not separately redistributed in this portfolio; ownership remains with its author.
