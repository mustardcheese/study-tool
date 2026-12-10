# P08 - Compiler ILP Techniques: practice problems

> Solutions: `solutions/S08-compiler-ilp.md`. Rules: `01-CONVENTIONS.md`, section 8.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

**Rules for all VLIW problems in this file (B1, B2, B3, C1, C2).**

- Each row of a table is one VLIW instruction and one cycle. Each VLIW instruction says what each unit starts in that cycle.
- The processor does not check dependences and does not stall. The program must satisfy all dependences.
- Each operation reads its source registers in the first cycle of its execution. Each operation writes its result register in the last cycle of its execution. Until then, other operations read the old value of that register.
- All units are pipelined: each unit can start one new operation in each row.
- The branch is in the last row of the loop.
- All operations of one iteration must start in the rows of that iteration.
- The vectors do not overlap. Each element is a 32-bit integer (4 bytes).
- "Schedule" means: use the smallest number of rows that is possible.
- The answer tables have more rows than you need. Use only as many rows as you need.

## Part A: quick checks (about 1-2 minutes each)

A1. The hardware sees only limited ILP. Give the two causes from the lecture.

A2. The code calculates R7 = R1 + R2 + R3 + R4 + R5 + R6 from left to right. Give the number of ADD instructions, the height of the dependence chain, and the minimum height after tree height reduction.

A3. True or false, with a reason: "A C compiler can always apply tree height reduction to a sum of `double` values."

A4. The code has `L.D F2,-8(R5)` and then `ADDI R5,R5,#-16`. The compiler moves the `ADDI` above the `L.D`. Write the new `L.D`.

A5. Give the three benefits of loop unrolling.

A6. On a VLIW processor, the LD/ST unit has latency 5. `LW R4, 0(R0)` is in row 3. Which is the first row that can read the loaded value? Which is the last row that still reads the old R4?

A7. On a VLIW processor, the arithmetic unit has latency 2. `ADDI R1, R1, 12` is in row 3. A store must write to the address (old R1) + 8. Write the address operand of the store if the store is in row 4. Write it if the store is in row 5.

A8. A software-pipelined loop has three stages. The loop variable is i. Which logical iteration does each stage work on in one pass of the loop body? The original loop has 100 iterations. How many times does the body of the software-pipelined loop execute?

A9. A speculative (advanced) load gets an exception. What does the load do? Which instruction raises the exception later, and under which condition?

A10. Media extensions use saturation. Calculate the signed 16-bit sum 30000 + 10000 with saturation. Calculate it with normal wrap-around arithmetic.

## Part B: exam-style problems

### B1. [20 points, 20 minutes] VLIW: one LD/ST unit

We have a VLIW processor with 16 registers (R0 to R15) and these units:

1. A branch unit (for branch operations), with a one-cycle latency.
2. One load/store unit (LW and SW operations), with a four-cycle latency.
3. One arithmetic unit (for all other operations), with a two-cycle latency.

The loop adds the value in R2 to each element of a 64-element vector. The result goes back into the same element. R1 has the address of the last element (the element with the highest address). The loop goes down from the last element to the first element. R3 has the address that is 4 bytes below the first element.

| Row | Branch unit | LD/ST unit | Arith. unit |
|---|---|---|---|
| 1 | | LW R4, 0(R1) | ADDI R1, R1, -4 |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | ADD R5, R4, R2 |
| 6 | | | |
| 7 | BNE R1, R3, Loop | SW R5, 4(R1) | |

Row 1 has the label `Loop`. This code takes 7 cycles for each element. The total is 448 cycles.

A) [14 points] Unroll the loop so that four old iterations are one new iteration. Schedule the new loop. Write the code. How many cycles does the full loop take now?

Answer: ______ cycles.

| Row | Branch unit | LD/ST unit | Arith. unit |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | | | |
| 11 | | | |
| 12 | | | |
| 13 | | | |
| 14 | | | |

B) [3 points] Explain why a schedule with fewer rows is not possible.

C) [3 points] A designer adds a second LD/ST unit. The arithmetic unit stays as it is. Does the number of rows decrease? Explain.

### B2. [20 points, 20 minutes] VLIW: long arithmetic latency

We have a VLIW processor with 16 registers (R0 to R15) and these units:

1. A branch unit, with a one-cycle latency.
2. Two load/store units (LW and SW operations), with a two-cycle latency.
3. Two arithmetic units (for all other operations, also MUL), with a three-cycle latency.

The loop calculates y[i] = x[i] × x[i] + c for two 40-element vectors. R0 has the address of x. R1 has the address of y. R2 has the end address of y. R3 has the value c.

| Row | Branch unit | LD/ST unit 1 | LD/ST unit 2 | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | | ADDI R0, R0, 4 | ADDI R1, R1, 4 |
| 2 | | | | | |
| 3 | | | | MUL R5, R4, R4 | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | ADD R6, R5, R3 | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | BNE R1, R2, Loop | SW R6, -4(R1) | | | |

Row 1 has the label `Loop`. This code takes 9 cycles for each element. The total is 360 cycles.

A) [12 points] Unroll the loop so that two old iterations are one new iteration. Schedule the new loop. Write the code. How many cycles does the full loop take now?

Answer: ______ cycles.

| Row | Branch unit | LD/ST unit 1 | LD/ST unit 2 | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |
| 9 | | | | | |
| 10 | | | | | |
| 11 | | | | | |
| 12 | | | | | |

B) [3 points] Explain why a schedule with fewer rows is not possible. Does a third arithmetic unit decrease the number of rows?

C) [5 points] Now unroll the original loop so that four old iterations are one new iteration (same processor). How many rows does the new loop need? How many cycles does the full loop take? Explain. A table is not necessary.

### B3. [20 points, 20 minutes] VLIW: short latencies

We have a VLIW processor with 16 registers (R0 to R15) and these units:

1. A branch unit, with a one-cycle latency.
2. One load/store unit (LW and SW operations), with a two-cycle latency.
3. Two arithmetic units (for all other operations), with a one-cycle latency.

The loop adds each element of vector a to the same element of vector b. The result goes into b: b[i] = a[i] + b[i]. Each vector has 80 elements. R0 has the address of a. R1 has the address of b. R2 has the end address of b.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 4 | |
| 2 | | LW R5, 0(R1) | ADDI R1, R1, 4 | |
| 3 | | | | |
| 4 | | | ADD R6, R4, R5 | |
| 5 | BNE R1, R2, Loop | SW R6, -4(R1) | | |

Row 1 has the label `Loop`. This code takes 5 cycles for each element. The total is 400 cycles.

A) [14 points] Unroll the loop so that four old iterations are one new iteration. Schedule the new loop. Write the code. How many cycles does the full loop take now?

Answer: ______ cycles.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | | | | |
| 10 | | | | |
| 11 | | | | |
| 12 | | | | |
| 13 | | | | |
| 14 | | | | |
| 15 | | | | |
| 16 | | | | |

B) [3 points] Explain why a schedule with fewer rows is not possible.

C) [3 points] We unroll so that eight old iterations are one new iteration. How many rows does the new loop need at minimum? Is the time for each element better than in part A? Which one change to the hardware helps most?

### B4. [12 points, 10 minutes] Dependence chains: tree height reduction and renaming

A) [4 points] This code calculates a sum of eight integers.

```
I1: ADD R10, R1, R2
I2: ADD R10, R10, R3
I3: ADD R10, R10, R4
I4: ADD R10, R10, R5
I5: ADD R10, R10, R6
I6: ADD R10, R10, R7
I7: ADD R10, R10, R8
```

Give the height of the dependence chain. Write new code with the minimum height. The result must be in R10. Registers R11 to R15 are free. Give the new height.

B) [2 points] Each ADD takes one cycle. How many cycles does the code of part A need before and after the change, if the processor has sufficient adders? How many cycles does the new code need at minimum if the processor has only two adders?

C) [2 points] The eight values are `double` values and the source language is C. Can the compiler make the change of part A? Explain.

D) [4 points] A processor issues two instructions in each cycle, in program order. Two instructions can issue in the same cycle only if the second does not use the result of the first. If it does, the second instruction waits for the next cycle, and all later instructions wait with it. All results are ready in the next cycle.

```
A: R3 = R1 + R2
B: R5 = R3 - R4
C: R3 = LOAD 0[R6]
D: R7 = R3 + R8
E: R8 = R1 - R4
F: R2 = R8 + R5
```

(i) How many cycles does this code need to issue?
(ii) Reorder the code so that it issues in three cycles. Rename registers where it is necessary. Registers R9 and R10 are free. Write the new code.
(iii) Which registers must later code read in place of R3 and R8?

### B5. [20 points, 18 minutes] Single-issue pipeline: stalls, scheduling, unrolling

A single-issue processor executes this loop. The loop calculates y[i] = x[i] × s. The elements are 8-byte `double` values. F2 has the value s. R1 has the address of x. R2 has the address of y. R3 has the end address of x.

```
Loop: L.D    F0,0(R1)
      MUL.D  F4,F0,F2
      S.D    F4,0(R2)
      ADDI   R2,R2,#8
      ADDI   R1,R1,#8
      BNE    R1,R3,Loop
```

The pipeline needs these distances. A cycle between a producer and its consumer holds a different instruction or a stall.

| Producer → consumer | Cycles that must be between them |
|---|---|
| `L.D` → `MUL.D` that uses the loaded value | 1 |
| `MUL.D` → `S.D` that stores the result | 3 |
| `ADDI` → `BNE` that tests the result | 1 |

The branch has no delay slot: the `BNE` is the last instruction of the loop body.

A) [3 points] Write the loop with its stalls, in the given order. How many cycles does one iteration take?

B) [5 points] Reorder the instructions of one iteration so that the iteration takes the smallest number of cycles. Write the code with its stalls. Change offsets where it is necessary. How many cycles does one iteration take?

C) [6 points] Unroll the original loop so that two old iterations are one new iteration. Schedule the new loop. Registers F6 and F8 are free. Write the code. How many cycles does one new iteration take? Assume that the number of elements is even.

D) [3 points] The number of elements `n` is in a variable, and it can be odd. The C code of the loop is:

```
for (i=0; i<n; i++)
    y[i] = x[i]*s;
```

Write C code that is unrolled as in part C and that is correct for each n ≥ 0.

E) [3 points] n = 101. The unrolled loop uses the code of part C. The remainder loop uses the code of part B. Ignore the instructions between the two loops. How many cycles does the full work take? How many cycles does the original code of part A take? How many times does a loop branch execute in each of the two versions?

### B6. [15 points, 12 minutes] Software pipelining

```
for (i=0; i<50; i++)
    c[i] = (a[i] + b[i]) * k;
```

Use three software pipeline stages:

- Stage 1: load a[i] and b[i].
- Stage 2: add.
- Stage 3: multiply by k and store into c[i].

A) [8 points] Write the software-pipelined code in C: start-up code, loop, and finish-up code. Use the temporaries `a1`, `b1` (loaded values) and `s2` (the sum). Next to each line, write the stage and the logical iteration.

B) [3 points] The loop variable is i = 10. Which logical iteration does each stage work on in this pass? How many times does the loop body execute in total?

| Stage | Logical iteration when i = 10 |
|---|---|
| 1 (loads) | |
| 2 (add) | |
| 3 (multiply and store) | |

C) [2 points] In which order must the three stages be in the loop body? Explain.

D) [2 points] Give two problems of software pipelining.

## Part C: challenge

### C1. VLIW: a loop with one accumulator

We have a VLIW processor with 16 registers (R0 to R15) and these units:

1. A branch unit, with a one-cycle latency.
2. One load/store unit, with a two-cycle latency.
3. Two arithmetic units (for all other operations, also MUL), with a three-cycle latency.

The loop multiplies R6 by each element of a 36-element vector: R6 = R6 × x[0] × x[1] × ... × x[35]. The arithmetic is 32-bit integer arithmetic. An overflow wraps around. R0 has the address of x. R1 has the end address of x.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 4 | |
| 2 | | | | |
| 3 | | | MUL R6, R6, R4 | |
| 4 | BNE R0, R1, Loop | | | |

Row 1 has the label `Loop`. This code takes 4 cycles for each element. The total is 144 cycles. The last MUL completes after the loop.

A) Unroll the loop so that three old iterations are one new iteration. Keep one accumulator (R6) and keep the order of the multiplications. Schedule the new loop. Write the table. How many cycles does the full loop take?

B) Explain why the time for each element is almost the same as before. What is the limit of the rows for each element if the unroll factor becomes very large?

C) Now use the associativity of integer multiplication. Use three accumulators: R6, R8 and R9. R8 and R9 have the value 1 before the loop. Schedule the new loop (three old iterations in one new iteration). Write the table. How many cycles does the full loop take? Which operations are necessary after the loop?

D) In which case is the compiler not permitted to make the change of part C?

### C2. VLIW: the best unroll factor

Use the processor and the loop of problem B1. The vector now has a number of elements that is a multiple of the unroll factor U ("U old iterations are one new iteration").

A) Complete the table. "Rows" is the minimum number of rows of one new iteration.

| U | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Rows | 7 | | | | | | | |
| Rows for each element | 7 | | | | | | | |

B) Give a formula for the minimum number of rows as a function of U. Which unit or latency sets the number of rows for small U? Which sets it for large U?

C) Give the smallest U that gets to the minimum number of rows for each element. Write the schedule for this U. Write each sum into the register of its loaded value. How many registers does your schedule use?

D) Give two costs of a large unroll factor.
