# Crackme01 | Java reverse engineering

**Ashish Panda** · [Challenge by dark_prince](https://crackmes.one/crackme/5ab77f6433c5d40ad448caf8) · Kali Linux · JADX

## How Crackme01 checks a key

### The result

The Java application accepted 750212 for the name Ashish and country India. The success dialog in the Kali Linux screenshot reads "Successfully CrAcked".

### The challenge

In Readme.txt, dark_prince asks solvers to find a valid key and explain the solution. The challenge is listed as my_first_crackme_in_java on Crackmes.one at difficulty 1.0.

### Following the Done button

In JADX, the useful starting point is Main.doneActionPerformed(). The Swing layout code positions the fields. The button handler reads them and passes three values to Dark.StrM().

### What each class contributes

Main adds the values of letters in the name. PermutationGenerator rearranges the first five characters of the country. Dark combines both results and compares the decimal answer with the key field.

### Why the matrix matters

Dark computes nine matrix entries, but only one reaches the comparison. Tracing that entry back to its inputs reduces the entire matrix step to multiplication by 37.


```mermaid
flowchart TD
 A[Name] --> B[Letter sum]
 C[Country] --> D[Ordered permutations]
 B --> E[Weighted sum]
 D --> E
 E --> F[Multiply by 37]
 F --> G{Matches key text?}
 G -->|Yes| H[Success]
 G -->|No| I[Invalid Key]
```

## From inputs to numbers

### 01   Add the letters

Main checks each Java char with Character.isLetter(). For Ashish, the uppercase A contributes 65. Case matters, and digits or spaces contribute nothing.

 ```text
A     s     h     i     s     h
65 + 115 + 104 + 105 + 115 + 104 = 608
 ```

### 02   Follow the recursion

The generator chooses each character from left to right and repeats the process on the remaining string. India yields 120 arrangements. Dark uses zero-based list positions 3, 10 and 17, then takes the fourth character from each.

 ```text
Index    Arrangement    charAt(3)    Value
    3    Iniad              a           97
   10    Idani              n          110
   17    Iiadn              d          100
 ```

### 03   Separate the two variables named c2

The local c2 holds the shifted sum. The field this.c2 holds only its lowest eight bits. Keeping the two names distinct is essential for the XOR step.

 ```text
local c2    608 << 2       2432
this.c2    2432 & 255       128
this.c3    2432 ^ 128      2304
this.c4    2432 | 2304     2432
 ```

## Why the key is 750212

### 04   Combine the six values

Dark weights the three bitwise results by 2, 3 and 4 and the country values by 10, 11 and 12. The full result becomes y1. Its first two digits become y.

 ```text
d = 2(128) + 3(2304) + 4(2432)
  + 10(97) + 11(110) + 12(100)
  = 16896 + 3380 = 20276
 ```

### 05   Trace the only matrix entry used

The program places y = 20 in the first row of A. The final check uses only C[2][2], which depends on the third row of A and third column of B. The value 20 therefore has no effect on this result.

 ```text
C[2][2] = 3 x 3 + 4 x 5 + 4 x 2 = 37
y2      = 37 x 20276 = 750212
 ```

### 06   Verify the comparison

Dark compares the exact decimal string with the entered key. The screenshot shows Ashish, India and 750212 alongside the success dialog. This confirms one accepted combination.

### What I learned

Working backward from the final comparison showed which calculations mattered. It also revealed why changing the case of a letter can change the result while adding a space leaves the name sum unchanged.

## Verification in Kali Linux

### Observed result

The input fields and the success message are visible together. The folder behind the application contains Crackme01.jar and Readme.txt.

![Kali verification](success.png)
