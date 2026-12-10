# P04 - Dependences and ILP: practice problems
> Solutions: `solutions/S04-ilp.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

Rules for all problems (lesson L04, sections 2.3, 2.5 and 2.8):

- In `ADD R1, R2, R3` the first register is the destination. `SW` and branches write no register.
- "B has a RAW dependence on A" means: A is before B, A writes a register, B reads it, and no instruction between A and B writes that register.
- List only direct dependences. RAW and WAW: from B to the **last** earlier writer of the register. WAR: from B to each earlier reader of the value that B overwrites.
- Single-cycle model: each instruction executes in one cycle. All instructions are already fetched and decoded, and all are in the window.
  - RAW: B executes in a later cycle than A.
  - WAR and WAW: B cannot execute in an earlier cycle than A. For WAR the same cycle is permitted.
  - In-order: an instruction cannot execute in an earlier cycle than an instruction that is before it.
  - Out-of-order: the processor starts as many ready instructions as the issue width permits. If too many are ready, the oldest go first.
- Renaming on paper: go through the code in program order. Change each source to its current name. Then give the destination a new name: P1 for the first instruction that writes a register, P2 for the second, and so on.
- ILP = number of instructions / number of instructions on the longest RAW path.

## Part A: quick checks (about 1-2 minutes each)

A1. What does "correct execution" mean for a processor that executes many instructions at the same time? Give one example of instructions that the processor can squash.

A2. Define "scalar", "vector" and "superscalar" processor. Which one is a 5-stage pipelined processor that fetches one instruction in each cycle?

A3. The decode stage of the original Pentium checks two types of condition before it lets two instructions execute at the same time. Name them and give an example of each.

A4. Name the type of dependence that B has on A in each case. (a) A: `R5 = R1 + R2`, B: `R1 = R3 * R4`. (b) A: `R5 = R1 + R2`, B: `R5 = R3 * R4`. (c) A: `R5 = R1 + R2`, B: `R6 = R5 * R4`.

A5. R1 = 4, R2 = 6, R3 = 2. A: `R1 = R2 + R3`. B: `R1 = R2 - R3`. Which type of dependence does B have on A? What is the correct final value of R1? What is the final value of R1 if the processor executes B first and then A?

A6. True or false, with a reason: "Each dependence between two instructions causes a hazard."

A7. Which types of dependence are "false" dependences? What is their other name? Which hardware method removes them?

A8. A code sequence has 15 instructions. Its longest RAW path has 6 instructions. What is its ILP? What is the minimum number of cycles in the single-cycle model if the issue width has no limit?

A9. A processor is "4-issue with a 128-entry window". Explain the two numbers.

A10. `SW R1, 0(R2)` is followed by `LW R3, 0(R4)`. Does the load have a RAW dependence on the store? Why are memory dependences harder for the processor than register dependences?

## Part B: exam-style problems

### B1. [15 points, 12 minutes] Find the dependences

```
I1: ADD R3, R1, R2
I2: SUB R1, R3, R4
I3: MUL R5, R3, R1
I4: ADD R3, R6, R7
I5: SUB R2, R5, R3
I6: MUL R5, R1, R2
```

A) [6 points] List all RAW dependences. Write each one as "Iy on Ix (register)".

B) [4 points] List all WAR dependences.

C) [2 points] List all WAW dependences.

D) [3 points] Which instructions are on the longest RAW path? What is the ILP of this code?

### B2. [15 points, 12 minutes] Register renaming

```
I1: MUL R2, R3, R4
I2: ADD R5, R2, R6
I3: SUB R2, R7, R8
I4: ADD R6, R2, R5
I5: MUL R5, R3, R3
I6: SUB R7, R5, R6
```

A) [8 points] Rename the registers with the procedure in the rules above (new names P1, P2, ...). Fill the table.

| | Original | Renamed |
|---|---|---|
| I1 | `MUL R2, R3, R4` | |
| I2 | `ADD R5, R2, R6` | |
| I3 | `SUB R2, R7, R8` | |
| I4 | `ADD R6, R2, R5` | |
| I5 | `MUL R5, R3, R3` | |
| I6 | `SUB R7, R5, R6` | |

B) [2 points] After I6, which name holds the newest value of R2, of R5, of R6 and of R7?

C) [3 points] The original code has 4 WAR dependences and 2 WAW dependences. List them. How many of them stay after renaming?

D) [2 points] What is the ILP of the code?

### B3. [15 points, 12 minutes] ILP and issue width

```
I1:  LW   R1, 0(R20)
I2:  LW   R2, 4(R20)
I3:  LW   R3, 8(R20)
I4:  ADD  R4, R1, R2
I5:  MUL  R5, R3, R3
I6:  SUB  R6, R4, R5
I7:  ADDI R7, R1, 1
I8:  XOR  R8, R2, R3
I9:  AND  R9, R7, R8
I10: OR   R10, R6, R9
```

No instruction before this code writes R20.

A) [4 points] Arrange the instructions in levels by their RAW dependences. Level 1 holds the instructions that depend on no other instruction of the code.

B) [3 points] What is the length of the longest RAW path? What is the ILP?

C) [6 points] The code executes on an out-of-order processor (single-cycle model). Give the cycle of each instruction for an issue width of 2, of 3 and of 4.

| | I1 | I2 | I3 | I4 | I5 | I6 | I7 | I8 | I9 | I10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 2-issue | | | | | | | | | | |
| 3-issue | | | | | | | | | | |
| 4-issue | | | | | | | | | | |

D) [2 points] Give the IPC of each of the three processors. Which one gets the full ILP? Explain.

### B4. [20 points, 15 minutes] In-order and out-of-order

```
I1: ADD R1, R2, R3
I2: MUL R4, R1, R5
I3: SUB R6, R4, R7
I4: ADD R1, R8, R9
I5: XOR R4, R1, R2
I6: SUB R7, R8, R5
I7: ADD R3, R4, R7
```

For each part, give the cycle in which each instruction executes, and the reason for each instruction that does not execute in cycle 1.

A) [6 points] A 2-issue **in-order** processor with no renaming.

B) [6 points] A 2-issue **out-of-order** processor with no renaming.

C) [5 points] A 2-issue **out-of-order** processor **with renaming**.

D) [3 points] What is the ILP of the code? What is the IPC of each of the three processors? What is the smallest issue width with which the processor of part C gets an IPC that is equal to the ILP?

### B5. [10 points, 8 minutes] ILP in a loop

```
loop: LW   R2, 0(R1)       ; (1)
      ADD  R3, R3, R2      ; (2)  sum = sum + a[i]
      ADDI R1, R1, 4       ; (3)
      BNE  R1, R4, loop    ; (4)
```

The loop runs N iterations. R1, R3 and R4 are ready before the loop. Assume register renaming (use only RAW dependences) and perfect branch prediction.

A) [4 points] List the RAW dependences in one iteration. List the RAW dependences from one iteration to the next.

B) [4 points] For N iterations, give the number of instructions and the length of the longest RAW path. Calculate the ILP for N = 4 and for N = 99.

C) [2 points] Which value does the ILP approach for a very large N? Explain it with the dependences of part A.

## Part C: challenge

### C1. The ISA changes the ILP

A program calculates `R7 = R10*R11 + R12*R13 + R14*R15 + R16*R17`. Three versions of the code:

```
Version 1                 Version 2                    Version 3
I1: MUL R1, R10, R11      I1: MUL R1, R10, R11         I1: MUL R1, R10, R11
I2: MUL R2, R12, R13      I2: FMA R2, R12, R13, R1     I2: MUL R2, R12, R13
I3: MUL R3, R14, R15      I3: FMA R3, R14, R15, R2     I3: MUL R3, R14, R15
I4: MUL R4, R16, R17      I4: FMA R7, R16, R17, R3     I4: MUL R4, R16, R17
I5: ADD R5, R1, R2                                     I5: ADD R5, R1, R2
I6: ADD R6, R5, R3                                     I6: ADD R6, R3, R4
I7: ADD R7, R6, R4                                     I7: ADD R7, R5, R6
```

`FMA Rd, Ra, Rb, Rc` is a fused multiply-add: Rd = Ra × Rb + Rc. Assume that each instruction, also FMA, executes in one cycle.

A) Calculate the ILP of each version.

B) For each version, give the minimum number of cycles in the single-cycle model with no limit on the issue width.

C) Give the number of cycles of each version on a 2-issue out-of-order processor.

D) Version 2 has the lowest ILP. Is it the slowest version? What does this show about ILP as a measure? Which statement of the lecture is this an example of?

### C2. Find the processor from the table

A single-cycle processor executes this code. The table gives the cycle in which each instruction executes.

| | Instruction | Cycle |
|---|---|---|
| I1 | `MUL R1, R2, R3` | 1 |
| I2 | `ADD R4, R1, R5` | 2 |
| I3 | `SUB R6, R7, R8` | 1 |
| I4 | `ADD R2, R6, R4` | 3 |
| I5 | `MUL R6, R9, R9` | 1 |
| I6 | `SUB R5, R6, R1` | 2 |
| I7 | `ADD R1, R7, R9` | 2 |
| I8 | `XOR R8, R1, R5` | 3 |

A) Is the processor in-order or out-of-order? Give the evidence.

B) Does the processor rename registers? Give the evidence.

C) What is the issue width of the processor? Give the evidence for "at least" and for "not more".

D) The same code executes on an out-of-order processor with the same issue width and **no** renaming. Give the cycle of each instruction and the total number of cycles.
