# S08 - Compiler ILP Techniques: solutions

> Problems: `problems/P08-compiler-ilp.md`. Slide references are to lecture 8. VLIW rules: `01-CONVENTIONS.md`, section 8.

Numeric answers checked with a script: A2, A4, A6, A7, A8, A10, B1, B2, B3, B4, B5, B6, C1, C2.

How the VLIW schedules were checked: a simulator executed each table in this file and each given loop of P08 on random vectors, with the rules of section 8, and compared the memory result with the original loop. A second, independent simulator gave the same results. An exhaustive search confirmed each "minimum rows" value: it found no schedule with one row fewer.

A different schedule with the same number of rows can also be correct. Check it with the three questions at the end of B1.

## Part A

**A1.** (1) Dependence chains: instructions on a chain cannot execute at the same time. (2) The limited window: the processor looks at only so many instructions at one time (ROB and RS limits). [s2]

**A2.** 6 values need **5 ADD instructions**. The chain height is **5**. The minimum height is log2(6) rounded up = **3**. Example: (R1+R2), (R3+R4), (R5+R6) at level 1. Then (R1+R2)+(R3+R4) at level 2. Then the last add at level 3. [s3]

**A3.** False. Floating-point addition is not associative, because each addition rounds its result. C defines left-to-right semantics for most arithmetic. The compiler can change the grouping only if the result stays the same. [s3]

**A4.** New offset = old offset − update amount = −8 − (−16) = 8. **`L.D F2,8(R5)`**. [s5]

**A5.** (1) Less loop overhead (fewer branches and pointer updates). (2) Better scheduling of the instructions (a larger block with no branches in it). (3) It removes small loops fully. [s11-s13]

**A6.** The load writes R4 at the end of row 3 + 5 − 1 = 7. The first row that can read the loaded value is **row 8**. The last row that reads the old R4 is **row 7**. [conventions, section 8]

**A7.** The `ADDI` writes R1 at the end of row 3 + 2 − 1 = 4.

- Store in row 4: it reads the old R1. **`8(R1)`**.
- Store in row 5: it reads the new R1 = old R1 + 12. Offset = 8 − 12. **`-4(R1)`**.

**A8.** Stage 1 works on iteration i. Stage 2 works on iteration i−1. Stage 3 works on iteration i−2. The loop starts with i = 2, so the body executes 100 − 2 = **98 times**. [s20]

**A9.** The speculative load does not raise the exception. It poisons its destination register. The check is at the place of the original load. If the program gets to the check and the register is poisoned, the check starts a re-load. The re-load is not speculative, so it raises the exception. [s24]

**A10.** The true sum is 40000. The largest signed 16-bit value is 32767. Saturation: **32767**. Wrap-around: 40000 − 65536 = **−25536**. [s27. The numbers are not in the slides.]

## Part B

### B1

**A) Answer: 160 cycles** (10 rows × 16 iterations).

Step 1: read the given loop. The chain of one element is LW (4) → ADD (2) → SW. There is one pointer (R1). Its update is −4. The `SW` is after the update, so its offset is 0 − (−4) = 4.

Step 2: four copies. Registers: R4/R5, R6/R7, R8/R9, R10/R11. With R1, R2, R3 that is 11 of 16 registers.

Step 3: lower bound. One LD/ST unit and 4 loads: one load starts in row 4 or later. Its `ADD` starts in row 4 + 4 = 8 or later. Its `SW` starts in row 8 + 2 = 10 or later. Rows ≥ 10.

Step 4: place the operations.

- Loads in rows 1, 2, 3, 4. The values are ready in rows 5, 6, 7, 8.
- `ADD` in rows 5, 6, 7, 8. The results are ready in rows 7, 8, 9, 10.
- `SW` in rows 7, 8, 9, 10. The `BNE` is in row 10.
- The new pointer update is `ADDI R1, R1, -16`. The arithmetic unit is free in rows 1 to 4. Put it in row 4.

Step 5: offsets. The elements of one new iteration are at 0, −4, −8, −12 from the old R1.

- The `ADDI` in row 4 writes at the end of row 5. All loads are in rows 1 to 4. They read the old R1: offsets 0, −4, −8, −12.
- All stores are in rows 7 to 10. They read the new R1 = old R1 − 16. Add 16 to each offset: 16, 12, 8, 4.

| Row | Branch unit | LD/ST unit | Arith. unit |
|---|---|---|---|
| 1 | | LW R4, 0(R1) | |
| 2 | | LW R6, -4(R1) | |
| 3 | | LW R8, -8(R1) | |
| 4 | | LW R10, -12(R1) | ADDI R1, R1, -16 |
| 5 | | | ADD R5, R4, R2 |
| 6 | | | ADD R7, R6, R2 |
| 7 | | SW R5, 16(R1) | ADD R9, R8, R2 |
| 8 | | SW R7, 12(R1) | ADD R11, R10, R2 |
| 9 | | SW R9, 8(R1) | |
| 10 | BNE R1, R3, Loop | SW R11, 4(R1) | |

Total = 10 rows × (64 / 4) iterations = **160 cycles**. The speedup is 448 / 160 = 2.8. The time for each element goes from 7 rows to 2.5 rows.

The `ADDI` can also be in row 1, 2 or 3. Then some loads read the new R1, and their offsets must be 16 larger. Example: with the `ADDI` in row 1 (it writes at the end of row 2), the loads in rows 3 and 4 become `LW R8, 8(R1)` and `LW R10, 4(R1)`.

Three questions to check a schedule:

1. Is each value ready when it is read? (row of the producer + its latency ≤ row of the consumer)
2. Does each load and each store read the old pointer or the new pointer? Is the offset correct for that case?
3. Does the `BNE` read the new pointer?

**B)** There is one LD/ST unit. It starts one load in each row. The fourth load cannot start before row 4. Its value is not ready before row 8. The sum is not ready before row 10. So one store cannot start before row 10. **Fewer than 10 rows are not possible.**

**C)** **No. The loop still needs 10 rows.** With two LD/ST units the loads can be in rows 1, 1, 2, 2. But there is only one arithmetic unit. No value is ready before row 5, so the first `ADD` is in row 5 or later. The four `ADD` operations need four different rows. Thus one `ADD` starts in row 8 or later, and its store starts in row 10 or later. Now the arithmetic unit is the limit. (With a second LD/ST unit **and** a second arithmetic unit, the minimum is 8 rows.)

### B2

**A) Answer: 180 cycles** (9 rows × 20 iterations).

The chain of one element is LW (2) → MUL (3) → ADD (3) → SW. Two copies. Registers: R4/R5/R6 and R7/R8/R9.

There are two units of each kind, and two copies. Thus the two copies can execute side by side, in the same rows as the original loop.

- The two loads are in row 1. The pointer updates are also in row 1 (amount 2 × 4 = 8). The loads read the old R0: offsets 0 and 4.
- `MUL` in row 1 + 2 = 3. `ADD` in row 3 + 3 = 6. `SW` in row 6 + 3 = 9.
- The stores read the new R1 = old R1 + 8. Offsets: 0 − 8 = −8 and 4 − 8 = −4.

| Row | Branch unit | LD/ST unit 1 | LD/ST unit 2 | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | LW R7, 4(R0) | ADDI R0, R0, 8 | ADDI R1, R1, 8 |
| 2 | | | | | |
| 3 | | | | MUL R5, R4, R4 | MUL R8, R7, R7 |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | ADD R6, R5, R3 | ADD R9, R8, R3 |
| 7 | | | | | |
| 8 | | | | | |
| 9 | BNE R1, R2, Loop | SW R6, -8(R1) | SW R9, -4(R1) | | |

Total = 9 rows × (40 / 2) iterations = **180 cycles**. The speedup is 360 / 180 = 2.

**B)** The chain of each element is load, multiply, add, store. The load starts in row 1 or later. The `MUL` starts in row 1 + 2 = 3 or later. The `ADD` starts in row 3 + 3 = 6 or later. The `SW` starts in row 6 + 3 = 9 or later. **Fewer than 9 rows are not possible.**

A third arithmetic unit does **not** help. No operation waits for a free unit. The limit is the latency of the chain. Six of the eight latency cycles of the chain are arithmetic latency.

**C) 10 rows. 100 cycles.**

- There are 4 loads and two LD/ST units. The loads are in rows 1, 1, 2, 2. So two elements start one row later.
- For these two elements: `MUL` in row 2 + 2 = 4, `ADD` in row 4 + 3 = 7, `SW` in row 7 + 3 = 10.
- Chain bound: one load starts in row 2 or later, so one store starts in row 10 or later. Rows ≥ 10.
- The arithmetic units have 8 operations and 2 pointer updates in 10 rows. Two operations in each row are sufficient.
- Total = 10 rows × (40 / 4) iterations = **100 cycles**. The time for each element goes from 9 rows to 4.5 rows (part A) to 2.5 rows.

When the latency of the chain is the limit, a larger unroll factor helps much: each added pair of elements costs only one more row.

One schedule with 10 rows (it uses all 16 registers):

| Row | Branch unit | LD/ST unit 1 | LD/ST unit 2 | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | LW R7, 4(R0) | | |
| 2 | | LW R10, 8(R0) | LW R13, 12(R0) | ADDI R0, R0, 16 | ADDI R1, R1, 16 |
| 3 | | | | MUL R5, R4, R4 | MUL R8, R7, R7 |
| 4 | | | | MUL R11, R10, R10 | MUL R14, R13, R13 |
| 5 | | | | | |
| 6 | | | | ADD R6, R5, R3 | ADD R9, R8, R3 |
| 7 | | | | ADD R12, R11, R3 | ADD R15, R14, R3 |
| 8 | | | | | |
| 9 | | SW R6, -16(R1) | SW R9, -12(R1) | | |
| 10 | BNE R1, R2, Loop | SW R12, -8(R1) | SW R15, -4(R1) | | |

### B3

**A) Answer: 240 cycles** (12 rows × 20 iterations).

The chain of one element is two LW (2) → ADD (1) → SW. Four copies. Registers: R4/R5/R6, R7/R8/R9, R10/R11/R12, R13/R14/R15. With R0, R1, R2 that is 15 of 16 registers.

Lower bound: one new iteration has 8 loads and 4 stores. That is 12 operations for one LD/ST unit. Rows ≥ 12.

Place the operations:

- Loads in rows 1 to 8, two for each element.
- Each `ADD` goes into the first row in which its second value is ready: (row of the second load) + 2. That is rows 4, 6, 8, 10.
- Stores in rows 9 to 12. Each sum is ready in time: rows 5, 7, 9, 11.
- `ADDI R0, R0, 16` is in row 7. It writes at the end of row 7. The last load from vector a is in row 7, so all loads from a read the old R0: offsets 0, 4, 8, 12.
- `ADDI R1, R1, 16` is in row 8. It writes at the end of row 8. All loads from b (rows 2, 4, 6, 8) read the old R1: offsets 0, 4, 8, 12. All stores (rows 9 to 12) read the new R1: offsets −16, −12, −8, −4.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | | |
| 2 | | LW R5, 0(R1) | | |
| 3 | | LW R7, 4(R0) | | |
| 4 | | LW R8, 4(R1) | ADD R6, R4, R5 | |
| 5 | | LW R10, 8(R0) | | |
| 6 | | LW R11, 8(R1) | ADD R9, R7, R8 | |
| 7 | | LW R13, 12(R0) | ADDI R0, R0, 16 | |
| 8 | | LW R14, 12(R1) | ADD R12, R10, R11 | ADDI R1, R1, 16 |
| 9 | | SW R6, -16(R1) | | |
| 10 | | SW R9, -12(R1) | ADD R15, R13, R14 | |
| 11 | | SW R12, -8(R1) | | |
| 12 | BNE R1, R2, Loop | SW R15, -4(R1) | | |

Total = 12 rows × (80 / 4) iterations = **240 cycles**. The speedup is 400 / 240 = 1.67. The time for each element goes from 5 rows to 3 rows.

Note: the loop reads b[i] and later writes b[i]. Each load of b[i] is before the store to b[i], as in the original loop. No load reads an element that a different iteration writes.

**B)** Each element needs three LD/ST operations: two loads and one store. Four elements need 12. There is one LD/ST unit, and it starts one operation in each row. **Fewer than 12 rows are not possible.** In the schedule above, the LD/ST unit is busy in each row.

**C)** Eight elements need 24 LD/ST operations. The minimum is **24 rows**. That is 3 rows for each element, **the same as in part A**. More unrolling does not help, because the LD/ST unit is already busy in each row.

The best hardware change is **a second LD/ST unit**. Then the loop of part A needs only 7 rows (8 loads in rows 1 to 4, the last `ADD` in row 6, the last `SW` in row 7). A third arithmetic unit does not change the 12 rows.

### B4

**A)** The chain I1 → I2 → ... → I7 has **height 7**.

New code: a balanced tree. Four adds at level 1, two at level 2, one at level 3.

```
J1: ADD R11, R1, R2
J2: ADD R12, R3, R4
J3: ADD R13, R5, R6
J4: ADD R14, R7, R8
J5: ADD R11, R11, R12
J6: ADD R13, R13, R14
J7: ADD R10, R11, R13
```

The new **height is 3** = log2(8). The number of ADD instructions is still 7. [s3]

**B)** With sufficient adders: before, 7 cycles (one ADD after the other). After, **3 cycles** (one cycle for each level).

With two adders: 7 ADD operations at 2 in each cycle need at least 7 / 2 = 3.5, so **4 cycles**. A schedule with 4 cycles exists: cycle 1: J1, J2. Cycle 2: J3, J4. Cycle 3: J5, J6. Cycle 4: J7.

**C)** No. Floating-point addition is not associative. Each addition rounds, so a different grouping can give a different result. C defines left-to-right semantics for this sum. The compiler must keep the order. [s3] (Some compilers have an option that permits the change. That is not in the slides.)

**D)**

(i) **4 cycles.** Cycle 1: A (B uses the result of A, so B waits). Cycle 2: B and C. Cycle 3: D and E (D uses the result of C, so D cannot be in cycle 2). Cycle 4: F (F uses the result of E).

(ii) The data dependences are A → B, C → D, E → F and B → F. The independent pairs are (A, C), (B, E) and (D, F). The order A, C, B, E, D, F is wrong with the old registers:

- C writes R3 before B reads R3. B must read the result of A.
- E writes R8 before D reads R8. D must read the old R8.

Give C and E new destination registers:

```
A:  R3  = R1 + R2
C': R9  = LOAD 0[R6]
B:  R5  = R3 - R4
E': R10 = R1 - R4
D': R7  = R9 + R8
F': R2  = R10 + R5
```

Cycle 1: A and C'. Cycle 2: B and E'. Cycle 3: D' and F'. **3 cycles.** [s6]

(iii) The loaded value is now in **R9** (not R3). The value R1 − R4 is now in **R10** (not R8). Later code must read R9 and R10.

### B5

**A) 11 cycles** for each iteration: 6 instructions and 5 stalls.

```
Loop: L.D    F0,0(R1)
      stall
      MUL.D  F4,F0,F2
      stall
      stall
      stall
      S.D    F4,0(R2)
      ADDI   R2,R2,#8
      ADDI   R1,R1,#8
      stall
      BNE    R1,R3,Loop
```

**B) 8 cycles** for each iteration: 6 instructions and 2 stalls.

```
Loop: L.D    F0,0(R1)
      ADDI   R1,R1,#8
      MUL.D  F4,F0,F2
      ADDI   R2,R2,#8
      stall
      stall
      S.D    F4,-8(R2)
      BNE    R1,R3,Loop
```

- `ADDI R1` fills the cycle between `L.D` and `MUL.D`. The `L.D` is before it and reads the old R1, so its offset stays 0.
- `ADDI R2` fills one of the three cycles between `MUL.D` and `S.D`. No other instruction is free to fill the other two.
- The `S.D` is now after `ADDI R2`. New offset = 0 − 8 = **−8**.
- Five cycles are between `ADDI R1` and the `BNE`. No stall is necessary there.

Why 8 is the minimum: the `MUL.D` is in cycle 3 or later (cycle 1 + 1 + 1). The `S.D` is in cycle 7 or later (cycle 3 + 3 + 1). The `BNE` is after the `S.D`, in cycle 8 or later.

The two `ADDI` instructions can change places. The result is also 8 cycles.

**C) 9 cycles** for each new iteration: 9 instructions and no stall.

```
Loop: L.D    F0,0(R1)
      L.D    F6,8(R1)
      MUL.D  F4,F0,F2
      MUL.D  F8,F6,F2
      ADDI   R1,R1,#16
      ADDI   R2,R2,#16
      S.D    F4,-16(R2)
      S.D    F8,-8(R2)
      BNE    R1,R3,Loop
```

- Each `MUL.D` is 2 instructions after its `L.D`: one instruction is between them.
- Each `S.D` is 4 instructions after its `MUL.D`: three instructions are between them.
- The `BNE` is 4 instructions after `ADDI R1`.
- The loads are before `ADDI R1`: offsets 0 and 8. The stores are after `ADDI R2`: offsets 0 − 16 = −16 and 8 − 16 = −8.
- Nine instructions cannot take fewer than 9 cycles.

The time for each element goes from 11 cycles to 8 cycles to 4.5 cycles.

**D)** Use a remainder loop. [s14]

```
n1 = n - n%2;
for (i=0; i<n1; i+=2) {
    y[i]   = x[i]*s;
    y[i+1] = x[i+1]*s;
}
for (i=n1; i<n; i++)
    y[i] = x[i]*s;
```

**E)** n = 101 = 2 × 50 + 1.

- Unrolled loop: 50 iterations × 9 cycles = 450 cycles.
- Remainder loop: 1 iteration × 8 cycles = 8 cycles.
- Total = **458 cycles**.
- Original code: 101 × 11 = **1111 cycles**. The speedup is 1111 / 458 = 2.43.
- Loop branches: the original code executes its branch **101 times**. The new code executes a loop branch 50 + 1 = **51 times**.

### B6

**A)**

```
s2 = a[0] + b[0];               // start-up: stages 1 and 2 for iteration 0
a1 = a[1]; b1 = b[1];           // start-up: stage 1 for iteration 1
for (i=2; i<50; i++) {
    c[i-2] = s2 * k;            // stage 3 for iteration i-2
    s2 = a1 + b1;               // stage 2 for iteration i-1
    a1 = a[i]; b1 = b[i];       // stage 1 for iteration i
}
c[48] = s2 * k;                 // finish-up: stage 3 for iteration 48
c[49] = (a1 + b1) * k;          // finish-up: stages 2 and 3 for iteration 49
```

The pattern is that of slide 20. One thing is different: stage 3 has an array index. Stage 3 works on iteration i−2, so the store goes to `c[i-2]`, not to `c[i]`.

**B)**

| Stage | Logical iteration when i = 10 |
|---|---|
| 1 (loads) | 10 |
| 2 (add) | 9 |
| 3 (multiply and store) | 8 |

The loop body executes for i = 2 to 49: **48 times**.

**C)** Last stage first: stage 3, then stage 2, then stage 1. Each stage must read the value that the pass **before** produced. `c[i-2] = s2 * k` must read s2 before `s2 = a1 + b1` writes it. `s2 = a1 + b1` must read a1 and b1 before the loads write them. With the order 1, 2, 3, each stage uses the values of the same pass. Then all three stages work on iteration i, each stage waits for the stage before it, and the store to `c[i-2]` gets the value of iteration i. [s20]

**D)** Two of these: [s21]

- The code gets bigger (start-up code, finish-up code, a larger loop body).
- It uses more registers. They hold the temporary values and "play the role of pipeline latches".
- The exit condition must be known early: just after stage 1 of the last iteration.
- It works only for loops.

## Part C

### C1

**A) 9 rows. 108 cycles** (9 rows × 12 iterations).

Each `MUL` reads the R6 that the `MUL` before it wrote. A `MUL` has latency 3. So the three `MUL` operations of one new iteration are 3 rows apart, and the first `MUL` of the next iteration is 3 rows after the last one of this iteration.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 12 | |
| 2 | | LW R5, 4(R0) | | |
| 3 | | LW R7, 8(R0) | MUL R6, R6, R4 | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | MUL R6, R6, R5 | |
| 7 | | | | |
| 8 | | | | |
| 9 | BNE R0, R1, Loop | | MUL R6, R6, R7 | |

- `ADDI R0` is in row 1 and writes at the end of row 3. The loads in rows 1, 2 and 3 all read the old R0: offsets 0, 4, 8.
- The first load is ready in row 3. The first `MUL` is in row 3.
- The `MUL` in row 9 writes R6 at the end of row 2 of the next iteration. The `MUL` in row 3 of the next iteration reads the new R6. That is exactly in time.
- Total = 9 × (36 / 3) = **108 cycles**.

**B)** The time for each element goes from 4 rows to 3 rows only. The `MUL` chain through R6 is a loop-carried dependence. Each element adds one `MUL` to the chain, and each `MUL` must wait 3 rows for the `MUL` before it. One new iteration with U elements needs 3 × U rows. Thus the limit is **3 rows for each element** for each unroll factor. Unrolling removed only the loop overhead: in the original loop, the `BNE` waits for the `ADDI` (latency 3), which gives the fourth row. This is the problem of slide 16: "Muls also slow and critical". [s16]

**C) 5 rows. 60 cycles** (5 rows × 12 iterations), plus a small fixed time after the loop.

Each accumulator has its own chain. One chain has only one `MUL` in each new iteration.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 12 | |
| 2 | | LW R5, 4(R0) | | |
| 3 | | LW R7, 8(R0) | MUL R6, R6, R4 | |
| 4 | | | MUL R8, R8, R5 | |
| 5 | BNE R0, R1, Loop | | MUL R9, R9, R7 | |

- The loads are ready in rows 3, 4 and 5. Each `MUL` is in the row in which its load is ready.
- Each accumulator is written 3 rows after its `MUL` starts and is read again 5 rows after. That is sufficient.
- `ADDI R0` writes at the end of row 3. The `BNE` in row 5 reads the new R0.
- Why 4 rows are not possible: there is one LD/ST unit. The third load starts in row 3 or later. Its `MUL` starts in row 5 or later.
- Total = 5 × 12 = **60 cycles**. The time for each element is 1.67 rows.

After the loop, the code must wait until the last three `MUL` operations complete. Then it combines the accumulators with two more operations: `MUL R6, R6, R8` and `MUL R6, R6, R9`.

This is tree height reduction (slide 3) for the long chain of slide 16.

**D)** The change is permitted only if the operation is associative. Floating-point multiplication and addition are not associative, and C defines left-to-right semantics. Then the compiler must keep the one chain. [s3] Integer multiplication with wrap-around is associative, so the change is correct here. (This last fact is not in the slides.)

### C2

**A)**

| U | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Rows | 7 | 8 | 9 | 10 | 11 | 12 | 14 | 16 |
| Rows for each element | 7 | 4 | 3 | 2.5 | 2.2 | 2 | 2 | 2 |

**B)** Rows = the larger of (U + 6) and (2 × U).

- U + 6 is the chain bound. The last of the U loads starts in row U. Add the load latency 4 and the arithmetic latency 2. For small U (1 to 6), the **latencies of the chain** set the number of rows.
- 2 × U is the unit bound. Each element needs one load and one store, and there is one LD/ST unit. For large U (6 and more), the **LD/ST unit** sets the number of rows.

**C) U = 6.** The minimum for each element is 2 rows. U + 6 = 2 × U gives U = 6.

| Row | Branch unit | LD/ST unit | Arith. unit |
|---|---|---|---|
| 1 | | LW R4, 0(R1) | |
| 2 | | LW R5, -4(R1) | |
| 3 | | LW R6, -8(R1) | |
| 4 | | LW R7, -12(R1) | ADDI R1, R1, -24 |
| 5 | | LW R8, -16(R1) | ADD R4, R4, R2 |
| 6 | | LW R9, 4(R1) | ADD R5, R5, R2 |
| 7 | | SW R4, 24(R1) | ADD R6, R6, R2 |
| 8 | | SW R5, 20(R1) | ADD R7, R7, R2 |
| 9 | | SW R6, 16(R1) | ADD R8, R8, R2 |
| 10 | | SW R7, 12(R1) | ADD R9, R9, R2 |
| 11 | | SW R8, 8(R1) | |
| 12 | BNE R1, R3, Loop | SW R9, 4(R1) | |

Points to see:

- The LD/ST unit is busy in each row: 6 loads, then 6 stores.
- The arithmetic unit has the `ADD` operations in rows 5 to 10. The `ADDI` must be in a row from 1 to 4. A later row is too late for the `BNE`.
- The `ADDI` in row 4 writes at the end of row 5. The loads in rows 1 to 5 read the old R1: offsets 0 to −16. The load in row 6 reads the **new** R1. Its element is at −20 from the old R1. New offset = −20 − (−24) = **4**.
- All stores read the new R1: offsets 0 + 24, −4 + 24, ... = 24, 20, 16, 12, 8, 4.
- Each `ADD` writes its sum into the register of its loaded value. This schedule uses 9 registers: R1 to R9.

For a 48-element vector the loop takes 12 × 8 = 96 cycles.

**D)** Two of these:

- The code is larger (code bloat). [s14]
- More registers are necessary. The processor has only 16.
- A remainder loop is necessary if the number of elements is not a multiple of U, and it executes more old iterations when U is larger (up to U − 1). [s14]
