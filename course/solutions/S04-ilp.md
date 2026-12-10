# S04 - Dependences and ILP: solutions
> Problems: `problems/P04-ilp.md`. Lesson: `lessons/L04-ilp.md`. Slide references are to Lecture 04.

Numeric answers checked with a script: A5, A8, B1, B2, B3, B4, B5, C1, C2. The script finds the dependences, renames, calculates the longest path and makes the cycle tables. It reproduces the cycle numbers of slides 13, 14, 15 and 33.

The sample exams have no problem of this type. The format of Part B follows the slide examples.

## Part A

**A1.** The processor state (registers, PC, memory) must be **the same as if the processor had executed the instructions one at a time**, as the ISA defines. The processor can squash instructions that are not part of the correct execution. Examples: instructions fetched after a taken branch, or instructions after a page fault. [s5]

**A2.** [s10]

- Scalar: executes one instruction at a time.
- Vector: executes one instruction at a time, but on vector data (`X[0:7] + Y[0:7]` is one instruction).
- Superscalar: can execute more than one unrelated instruction at the same time.

**The 5-stage pipelined processor is scalar.** Its maximum is 1 instruction for each cycle.

**A3.** [s11]

- **Data dependence.** Example: one instruction makes a value that the other needs, or both write the same register.
- **Resource conflict.** Example: the processor has one divider, so two divides cannot execute at the same time.

**A4.** Method: find the register that both instructions use. See which one reads and which one writes.

- (a) A reads R1, B writes R1: **WAR** (anti-dependence).
- (b) A writes R5, B writes R5: **WAW** (output dependence).
- (c) A writes R5, B reads R5: **RAW** (true dependence).

**A5.** A and B both write R1: **WAW**.

- Correct order: A gives R1 = 6 + 2 = 8. Then B gives R1 = 6 − 2 = 4. **Correct final value: 4.**
- B first, then A: B gives 4, then A gives 8. **Final value: 8 (wrong).**

Note: B does not read R1, so the value that B calculates is correct in both orders. Only the final content of R1 is wrong.

**A6.** **False.** A dependence is a property of the code. A hazard needs the code and the hardware: the two instructions must be so near to each other that the result can change on the given microarchitecture. Not all dependences cause hazards. [s22]

**A7.** **WAR and WAW.** Their other name is **name dependences**: they come from the reuse of a register name, not from a value that goes from one instruction to the other. **Register renaming** removes them. [s23, s28]

**A8.** ILP = 15 / 6 = **2.5**. The minimum number of cycles is the length of the longest path: **6 cycles**. Each instruction on the path needs a later cycle than the one before it.

**A9.** [s12, s33]

- 4-issue: the **issue width** is 4. The processor starts at most 4 instructions in each cycle.
- 128-entry window: the **window size** is 128. The processor looks at up to 128 instructions to find the ones that are ready.

**A10.** **It depends on the addresses.** If R2 and R4 hold the same value at run time, the load reads the location that the store wrote: a RAW dependence through memory. If the addresses are different, there is no dependence.

Register dependences use the register numbers, which are known at decode. Memory dependences use the addresses, which are not known until execute. [s17]

## Part B

### B1

Method (lesson section 2.5). For each instruction B:

1. Each source: the last earlier writer gives a RAW dependence.
2. The destination: the last earlier writer gives a WAW dependence.
3. The destination: each earlier reader after that writer gives a WAR dependence.

| B | Sources: last earlier writer (RAW) | Destination: last earlier writer (WAW) | Readers of the old value (WAR) |
|---|---|---|---|
| I1 `ADD R3, R1, R2` | R1, R2: none | R3: none | none |
| I2 `SUB R1, R3, R4` | R3: I1. R4: none | R1: none | I1 reads R1 |
| I3 `MUL R5, R3, R1` | R3: I1. R1: I2 | R5: none | none |
| I4 `ADD R3, R6, R7` | R6, R7: none | R3: I1 | I2 and I3 read R3 |
| I5 `SUB R2, R5, R3` | R5: I3. R3: I4 | R2: none | I1 reads R2 |
| I6 `MUL R5, R1, R2` | R1: I2. R2: I5 | R5: I3 | I5 reads R5 |

**A) RAW (7):** I2 on I1 (R3). I3 on I1 (R3). I3 on I2 (R1). I5 on I3 (R5). I5 on I4 (R3). I6 on I2 (R1). I6 on I5 (R2).

**B) WAR (5):** I2 on I1 (R1). I4 on I2 (R3). I4 on I3 (R3). I5 on I1 (R2). I6 on I5 (R5).

**C) WAW (2):** I4 on I1 (R3). I6 on I3 (R5).

Traps:

- I5 reads R3 from **I4**, not from I1. I4 is the last writer of R3 before I5.
- I2 has a RAW dependence and a WAR dependence on I1, through two different registers.

**D)** Level of each instruction (1 + the highest level of its RAW producers): I1 = 1, I2 = 2, I3 = 3, I4 = 1, I5 = 4, I6 = 5.

**The longest RAW path is I1, I2, I3, I5, I6: 5 instructions. ILP = 6 / 5 = 1.2.**

The code is almost one chain. Only I4 is independent.

### B2

**A)** Go through the code in order. Rename the sources first, then the destination.

| | Original | Sources | Destination | Renamed |
|---|---|---|---|---|
| I1 | `MUL R2, R3, R4` | R3, R4: no change | R2 → P1 | **`MUL P1, R3, R4`** |
| I2 | `ADD R5, R2, R6` | R2 → P1. R6: no change | R5 → P2 | **`ADD P2, P1, R6`** |
| I3 | `SUB R2, R7, R8` | R7, R8: no change | R2 → P3 | **`SUB P3, R7, R8`** |
| I4 | `ADD R6, R2, R5` | R2 → P3. R5 → P2 | R6 → P4 | **`ADD P4, P3, P2`** |
| I5 | `MUL R5, R3, R3` | R3: no change | R5 → P5 | **`MUL P5, R3, R3`** |
| I6 | `SUB R7, R5, R6` | R5 → P5. R6 → P4 | R7 → P6 | **`SUB P6, P5, P4`** |

Traps:

- I2 reads R6 before I4 writes it. The R6 of I2 keeps its ISA name.
- I3 reads R7 before I6 writes it. The R7 of I3 keeps its ISA name.
- I4 reads R2 from I3 (P3), not from I1 (P1).

**B)** **R2 is in P3. R5 is in P5. R6 is in P4. R7 is in P6.**

**C)** Original code:

- **WAR (4):** I3 on I2 (R2). I4 on I2 (R6). I5 on I4 (R5). I6 on I3 (R7).
- **WAW (2):** I3 on I1 (R2). I5 on I2 (R5).

**None of them stays after renaming.** Each name P1 to P6 is written one time only. The 5 RAW dependences stay: I2 on I1 (P1). I4 on I3 (P3). I4 on I2 (P2). I6 on I5 (P5). I6 on I4 (P4).

**D)** Levels: I1 = 1, I2 = 2, I3 = 1, I4 = 3, I5 = 1, I6 = 4. The longest RAW path is I1, I2, I4, I6: 4 instructions.

**ILP = 6 / 4 = 1.5.**

### B3

**A)** RAW dependences: I4 on I1 and I2. I5 on I3. I6 on I4 and I5. I7 on I1. I8 on I2 and I3. I9 on I7 and I8. I10 on I6 and I9. The code has no WAR and no WAW dependences: each register is written one time.

| Level | Instructions |
|---|---|
| 1 | I1, I2, I3 |
| 2 | I4, I5, I7, I8 |
| 3 | I6, I9 |
| 4 | I10 |

**B)** **The longest RAW path has 4 instructions** (example: I1, I4, I6, I10). **ILP = 10 / 4 = 2.5.**

**C)** Method for each cycle: list the instructions whose producers all executed in earlier cycles. Start the oldest ones, up to the issue width.

| | I1 | I2 | I3 | I4 | I5 | I6 | I7 | I8 | I9 | I10 | Cycles |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2-issue | 1 | 1 | 2 | 2 | 3 | 4 | 3 | 4 | 5 | 6 | **6** |
| 3-issue | 1 | 1 | 1 | 2 | 2 | 3 | 2 | 3 | 4 | 5 | **5** |
| 4-issue | 1 | 1 | 1 | 2 | 2 | 3 | 2 | 2 | 3 | 4 | **4** |

2-issue, cycle by cycle:

1. Ready: I1, I2, I3. Start I1, I2.
2. Ready: I3, I4, I7. Start the two oldest: I3, I4.
3. Ready: I5, I7, I8. (I6 waits for I5.) Start the two oldest: I5, I7.
4. Ready: I6, I8. Start I6, I8. (I9 waits for I8.)
5. Ready: I9. Start I9. (I10 waits for I9.)
6. Start I10.

3-issue, cycle by cycle:

1. Start I1, I2, I3.
2. Ready: I4, I5, I7, I8. Start the three oldest: I4, I5, I7.
3. Ready: I6, I8. Start both.
4. Ready: I9. Start I9. (I10 waits for I9.)
5. Start I10.

4-issue: each level of part A executes in one cycle.

**D)** IPC = 10 / cycles: **2-issue 1.67, 3-issue 2.0, 4-issue 2.5.**

**Only the 4-issue processor gets the full ILP (2.5).** Level 2 has four instructions. A processor with a smaller issue width cannot execute them in one cycle, so one path becomes longer. ILP is an upper limit for IPC. The IPC that a machine gets depends on the machine. [s37]

### B4

Dependences of the code (from the method of B1):

- RAW: I2 on I1 (R1). I3 on I2 (R4). I5 on I4 (R1). I7 on I5 (R4). I7 on I6 (R7).
- WAR: I4 on I2 (R1). I5 on I3 (R4). I6 on I3 (R7). I7 on I1 (R3).
- WAW: I4 on I1 (R1). I5 on I2 (R4).

**A) 2-issue in-order.**

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `ADD R1, R2, R3` | **1** | |
| I2 | `MUL R4, R1, R5` | **2** | RAW on I1 (R1) |
| I3 | `SUB R6, R4, R7` | **3** | RAW on I2 (R4). It cannot go with I2 |
| I4 | `ADD R1, R8, R9` | **3** | goes with I3. Its sources are ready, but in-order it cannot go before I3 |
| I5 | `XOR R4, R1, R2` | **4** | RAW on I4 (R1) |
| I6 | `SUB R7, R8, R5` | **4** | goes with I5 |
| I7 | `ADD R3, R4, R7` | **5** | RAW on I5 (R4) and on I6 (R7) |

**5 cycles.**

**B) 2-issue out-of-order, no renaming.**

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `ADD R1, R2, R3` | **1** | |
| I2 | `MUL R4, R1, R5` | **2** | RAW on I1 (R1) |
| I3 | `SUB R6, R4, R7` | **3** | RAW on I2 (R4) |
| I4 | `ADD R1, R8, R9` | **2** | sources ready in cycle 1. But it writes R1, and I2 must read the R1 of I1 (WAR on I2). It can execute in the cycle of I2 |
| I5 | `XOR R4, R1, R2` | **3** | RAW on I4 (R1). It writes R4 that I3 reads (WAR on I3). The same cycle as I3 is permitted |
| I6 | `SUB R7, R8, R5` | **4** | sources ready in cycle 1. But it writes R7, and I3 must read the old R7 (WAR on I3). Cycle 3 is the earliest, and cycle 3 is full with the older I3 and I5 |
| I7 | `ADD R3, R4, R7` | **5** | RAW on I6 (R7) |

**5 cycles.** The out-of-order processor is not faster. I4 moves up by one cycle, but the false dependences keep I4 and I6 out of cycle 1.

**C) 2-issue out-of-order with renaming.** Only the RAW dependences stay.

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `ADD R1, R2, R3` | **1** | |
| I2 | `MUL R4, R1, R5` | **2** | RAW on I1 |
| I3 | `SUB R6, R4, R7` | **3** | RAW on I2 |
| I4 | `ADD R1, R8, R9` | **1** | no RAW dependence |
| I5 | `XOR R4, R1, R2` | **2** | RAW on I4 |
| I6 | `SUB R7, R8, R5` | **3** | no RAW dependence. It is ready in cycle 1, but I1 and I4 are older. In cycle 2, I2 and I5 are older |
| I7 | `ADD R3, R4, R7` | **4** | RAW on I6 (cycle 3) and on I5 |

**4 cycles.**

**D)** Levels by RAW: I1 = 1, I2 = 2, I3 = 3, I4 = 1, I5 = 2, I6 = 1, I7 = 3. The longest path has 3 instructions.

- **ILP = 7 / 3 = 2.33.**
- **IPC: (A) 7 / 5 = 1.4. (B) 7 / 5 = 1.4. (C) 7 / 4 = 1.75.**
- **Smallest issue width: 3.** A 2-issue processor has an IPC of 2 or less. With 3-issue and renaming the cycles are I1 = 1, I2 = 2, I3 = 3, I4 = 1, I5 = 2, I6 = 1, I7 = 3. That is 3 cycles, and IPC = 7 / 3 = ILP.

### B5

**A)** In one iteration:

- (2) on (1), through R2.
- (4) on (3), through R1.

From one iteration to the next:

- (1) on the previous (3), through R1.
- (3) on the previous (3), through R1.
- (2) on the previous (2), through R3.

Note: (1) reads R1 **before** (3) of the same iteration writes it. Thus (1) depends on (3) of the previous iteration.

**B)**

- **Number of instructions = 4N.**
- Two chains go through all iterations: (3) → (3) → ... (the pointer) and (2) → (2) → ... (the sum). One longest path: (1) of iteration 1, then (2) of each of the N iterations. That is 1 + N instructions. An other one: (3) of each of the N iterations, then (4) of the last iteration.
- **Longest path = N + 1.**
- **ILP = 4N / (N + 1).**
- **N = 4: 16 / 5 = 3.2. N = 99: 396 / 100 = 3.96.**

**C)** **The ILP approaches 4.** Each iteration adds 4 instructions. It adds only 1 instruction to the longest path, because each of the two chains between iterations has one instruction for each iteration ((3) for R1, (2) for R3).

(The method is the formula of slide 32, used on the loop as slides 34 and 35 show. The slides give no numeric result for a loop.)

## Part C

### C1

**A)** RAW levels:

| Version | Levels | Instructions | Longest path | ILP |
|---|---|---|---|---|
| 1 | I1 to I4 = 1, I5 = 2, I6 = 3, I7 = 4 | 7 | 4 | **7 / 4 = 1.75** |
| 2 | I1 = 1, I2 = 2, I3 = 3, I4 = 4 | 4 | 4 | **4 / 4 = 1.0** |
| 3 | I1 to I4 = 1, I5 = 2, I6 = 2, I7 = 3 | 7 | 3 | **7 / 3 = 2.33** |

**B)** The minimum number of cycles is the length of the longest path: **version 1: 4. Version 2: 4. Version 3: 3.**

**C)** 2-issue out-of-order:

| Version | Cycle of each instruction | Cycles |
|---|---|---|
| 1 | I1 = 1, I2 = 1, I3 = 2, I4 = 2, I5 = 3, I6 = 4, I7 = 5 | **5** |
| 2 | I1 = 1, I2 = 2, I3 = 3, I4 = 4 | **4** |
| 3 | I1 = 1, I2 = 1, I3 = 2, I4 = 2, I5 = 3, I6 = 3, I7 = 4 | **4** |

In version 1, I5 is ready in cycle 2, but I3 and I4 are older and take the two slots.

**D)** **No.** Version 2 has ILP = 1.0, the lowest. But it needs 4 cycles: the same as version 1 with no width limit, and one cycle less than version 1 on the 2-issue processor. It does the same work with 4 instructions in place of 7.

ILP is a ratio. It says how parallel the instructions are. It does not say how fast the program is. A change of the ISA (here the FMA instruction) changes the number of instructions and the form of the dependence graph. This is the statement of slide 37: ILP is an attribute of the program, it also depends on the ISA and the compiler, and SIMD or FMAC instructions can change the instruction count and the form of the dataflow graph.

Note: version 3 is version 1 with the additions in a different order. This is "tree height reduction" (L08).

(The one-cycle FMA is an assumption of this problem. Not in the slides.)

### C2

Dependences of the code:

- RAW: I2 on I1 (R1). I4 on I3 (R6). I4 on I2 (R4). I6 on I5 (R6). I6 on I1 (R1). I8 on I7 (R1). I8 on I6 (R5).
- WAR: I4 on I1 (R2). I5 on I4 (R6). I6 on I2 (R5). I7 on I2 (R1). I7 on I6 (R1). I8 on I3 (R8).
- WAW: I5 on I3 (R6). I7 on I1 (R1).

**A) Out-of-order.** I3 executes in cycle 1, before I2 (cycle 2). I5 executes in cycle 1, before I2 and I4. An in-order processor cannot execute an instruction in an earlier cycle than an instruction before it.

**B) Yes, it renames.** I5 writes R6 in cycle 1. I4 executes in cycle 3 and must read the R6 that I3 wrote. With no renaming, I4 would read the R6 of I5. I5 has a WAR dependence on I4, so with no renaming I5 cannot execute before I4. The table is correct only if I5 writes a different physical register.

**C) 3-issue.**

- At least 3: cycle 1 holds three instructions (I1, I3, I5). Cycle 2 also holds three (I2, I6, I7).
- Not more than 3: with renaming, I7 has no RAW dependence (no instruction of the code writes R7 or R9). It is ready in cycle 1. A processor with an issue width of 4 starts it in cycle 1 together with I1, I3 and I5. It starts in cycle 2, so the three older instructions took all the slots of cycle 1.

Check with the script: a 3-issue out-of-order processor with renaming gives exactly the table: 1, 2, 1, 3, 1, 2, 2, 3. A 4-issue processor gives 1, 2, 1, 3, 1, 2, 1, 3.

**D)** 3-issue out-of-order, no renaming:

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `MUL R1, R2, R3` | **1** | |
| I2 | `ADD R4, R1, R5` | **2** | RAW on I1 |
| I3 | `SUB R6, R7, R8` | **1** | independent |
| I4 | `ADD R2, R6, R4` | **3** | RAW on I2 (cycle 2) and on I3 |
| I5 | `MUL R6, R9, R9` | **3** | WAR on I4 (R6): not before I4. The same cycle is permitted |
| I6 | `SUB R5, R6, R1` | **4** | RAW on I5 (R6) |
| I7 | `ADD R1, R7, R9` | **4** | WAR on I6 (R1): not before I6. The same cycle is permitted |
| I8 | `XOR R8, R1, R5` | **5** | RAW on I7 (R1) and on I6 (R5) |

**5 cycles** (3 cycles with renaming). The cycles are 1, 2, 1, 3, 3, 4, 4, 5. The third slot is never used: the largest number of instructions in one cycle is 2.
