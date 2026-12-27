# Roulette Simulator | Java reverse engineering

**Ashish Panda** · [Challenge by RodrigoTeixeira](https://crackmes.one/crackme/693c48822d267f28f69b8518) · Kali Linux · JADX · Python

## How Roulette Simulator generates outcomes

### The result

The original Java program reached a final signed balance of **-1,916,199,616** and printed `Congratulations, you solved the crackme!`. The solution combines recovery of a predictable 16-bit Xorshift state with signed 32-bit integer overflow.

### The challenge

The Crackmes.one listing is titled **Roullete Simulator**, by RodrigoTeixeira, difficulty **3.0**. It is a multiplatform Java class file. The simulator begins with 100 virtual money units. To complete the challenge, the balance must be negative; reaching exactly zero does not count.

The challenge allows code analysis, manual entry of inputs and use of runtime observations. It prohibits modifying/recompiling the target, manipulating the clock, extracting the seed from memory, or automating inputs. The calculations were performed offline; all inputs to the unchanged program were manually entered.

### Following the control flow

In JADX, the class `Main` contains the constructor, the `rand()` method and `main()`.

| Method | Role |
| --- | --- |
| `main(String[])` | Creates a new Main instance. |
| `Main()` | Initializes the seed, starts the balance at 100, validates bets and checks the result. |
| `rand()` | Advances a 16-bit Xorshift state and returns it. |

The constructor permits a positive integer bet no larger than the balance. One PRNG transition occurs per accepted bet, regardless of its size; rejected entries do not advance the generator. A result below 18 after taking the remainder modulo 37 adds the bet; otherwise it subtracts the bet.

```mermaid
flowchart TD
    A["Initialize seed and balance"] --> B["Validate manually entered bet"]
    B --> C["Advance Xorshift state"]
    C --> D{"state % 37 < 18?"}
    D -->|Yes| E["Add bet"]
    D -->|No| F["Subtract bet"]
    E --> G{"Signed balance > 0?"}
    F --> G
    G -->|Yes| B
    G -->|No| H{"Balance < 0?"}
    H -->|Yes| I["Congratulations"]
    H -->|No| J["Exit without success"]
```

## From bytecode to predicted outcomes

### 01 Decompile and execute the original class

The downloaded file was named `main.class`. Java is case-sensitive: the class declares the name `Main`. Running `java main` returned a wrong-name error. Renaming the file did not alter its bytecode.

```bash
cd ~/Downloads
mv main.class Main.class
jadx-gui "$(pwd)/Main.class"
java Main
```

If the file was already renamed, skip the `mv` command. JADX was used for static analysis, not patching.

### 02 Identify the limited seed space

```java
this.seed = ((int) System.nanoTime()) & 65535;
```

The bitmask `65535 = 0xFFFF` preserves the low 16 bits. Therefore there are only 65,536 possible initial seeds (0 to 65,535).

```java
private int rand() {
    this.seed ^= (this.seed << 7) & 65535;
    this.seed ^= this.seed >>> 9;
    this.seed ^= (this.seed << 8) & 65535;
    return this.seed;
}
```

Xorshift is deterministic: the same initial state produces the same sequence. The unsigned shift in Java is equivalent to Python's right shift for these nonnegative 16-bit values.

### 03 Recover the seed using observed results

I manually entered 1 repeatedly and recorded the balances. A change of +1 means a win (W); -1 means a loss (L).

| Round | Observed balance | Outcome | Matching initial seeds |
| ---: | ---: | --- | ---: |
| 0 | 100 | Starting balance | 65,536 |
| 1 | 99 | L | 33,649 |
| 2 | 100 | W | 16,321 |
| 3 | 99 | L | 8,351 |
| 4 | 100 | W | 4,083 |
| 10 | 100 | W | 54 |
| 16 | 98 | W | 1 |
| 82 | 72 | L | 1 |

For every candidate, the offline calculation advances the PRNG and discards candidates whose predicted outcome differs from the observed one. The first 16 outcomes already isolate the initial seed **63100**. The full 82-round record confirms the state **39215** at balance **72**.

### 04 Calculate the next manual input

The Python equivalent of the Java state update is:

```python
def rand(seed):
    seed ^= (seed << 7) & 65535
    seed ^= seed >> 9
    seed ^= (seed << 8) & 65535
    return seed
```

The state is advanced once to predict the next round. On a predicted win, the suggested input is the current balance; on a predicted loss, the minimum positive input (1). These amounts apply only to the educational simulator and its known state.

| Round | PRNG output | Remainder (mod 37) | Result | Bet | New balance |
| ---: | ---: | ---: | --- | ---: | ---: |
| 83 | 42664 | 3 | W | 72 | 144 |
| 84 | 9169 | 30 | L | 1 | 143 |
| 85 | 65332 | 27 | L | 1 | 142 |
| 86 | 25350 | 5 | W | 142 | 284 |

This is a deterministic calculation, not a guess or a password attack. Restarting the application creates a new seed and invalidates the previous predictions. During the actual run, several manually entered amounts differed from the suggested amounts; subsequent plans were recalculated using the actual balance and round count.

### 05 Explain the signed integer overflow

Java `int` is signed 32-bit, with a range of -2,147,483,648 to 2,147,483,647. The addition `i += iNextInt` does not check for overflow.

In the final accepted round, the balance and bet were both 1,189,383,840:

```text
1189383840 + 1189383840 = 2378767680
2378767680 - 4294967296 = -1916199616
```

The mathematical sum exceeds the maximum signed integer, so Java wraps it into a negative value. The loop terminates and the success condition `i < 0` evaluates to true.

### 06 Reproduce the offline calculation

The included solver was prepared from the decompiled logic and verified against the recorded balances. It does not interact with the Java process.

```bash
python3 solve.py --demo
```

This replays the 82 observed rounds, recovers the seed and state, and predicts the final 16 rounds from the actual round-129 checkpoint (balance 18,584,124). The computed final balance matches the screenshot.

For another fresh session, use `python3 solve.py` in a separate terminal and manually record the result of each bet of 1 until a single candidate remains. Manually enter the printed plan; stop and re-evaluate if any displayed balance differs. No third-party Python packages are required.

### What I learned

Decompilation revealed both a small deterministic internal state and unchecked signed arithmetic. The first weakness made the outputs predictable; the second created the negative balance required by the challenge. Runtime checks confirmed the analysis even when manual input amounts differed from the initial plan.

## Verification in Kali Linux

### Observed result

```text
Enter bet: 594691920
Money: 1189383840
Enter bet: 1189383840
Money: -1916199616
Congratulations, you solved the crackme!
```

![Kali Linux verification — original success screenshot](success.png)

[PDF report](Roulette-Simulator-Report.pdf) · [Plain-text writeup](Writeup.txt) · [Offline solver](solve.py)

### Educational use

This analysis is limited to the intentionally published Crackmes.one programming challenge using virtual units. The original class belongs to its author and is not redistributed. This is not a strategy for real-world roulette or gambling.
