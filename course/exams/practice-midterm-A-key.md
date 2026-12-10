# Practice Midterm A: key

> Exam: `exams/practice-midterm-A.md`. Rules: `01-CONVENTIONS.md`.
> All numeric answers checked with a script (Tomasulo/ROB simulator, predictor simulator, VLIW simulator).

**How to grade.** Give yourself the points of a part only if the answer **and** the method are correct. Write each lost point in your error log with the cause (rule not known, rule known but applied wrongly, arithmetic, did not read the statement).

| Score | What to do |
|---|---|
| 85 or more | The first half is in good condition. Keep it warm with the first-half problems of the practice finals. |
| 65 to 84 | Repeat the lessons of the problems where you lost more than 30% of the points. Then do their Part B problems that you have not done. |
| below 65 | Do the lessons of lectures 5, 6 and 8 again with the tutor (Prompt 1, not Prompt 2). Then lectures 1 and 3. |

---

## Problem 1 [10 points]

**A)** Amdahl's Law with three parts. The fractions are fractions of the old time.

Speedup = 1 / (0.6 / 12 + 0.3 / 3 + 0.1 / 1) = 1 / (0.05 + 0.10 + 0.10) = 1 / 0.25 = **4**.

**B)** Speedup = 1 / (0 + 0.10 + 0.10) = **5**.

**C)** New time = 0.25 of the old time: matrix 0.05, memory copy 0.10, other 0.10. The memory copy code and the other code are now the largest parts (40% each). The matrix code is only 20%. Thus more work on the matrix code gives little (part B: from 4 to 5 for an infinite improvement). The designer must now improve the other parts. [L01, Amdahl's Law and diminishing returns]

## Problem 2 [15 points]

**A)** Cycles = 40 × 1 + 20 × 4 + 15 × 2 = 40 + 80 + 30 = 150 billion. Time = 150 × 10^9 / (3 × 10^9) = **50 s**. Average CPI = 150 / 75 = **2.0**.

**B)** Load / store = 20 × 0.75 = 15 billion. ALU = 40 × 1.125 = 45 billion. Branch = 15 billion.
Cycles = 45 × 1 + 15 × 4 + 15 × 1 = 45 + 60 + 15 = 120 billion. Time = 120 × 10^9 / (3.2 × 10^9) = **37.5 s**.

**C)** Speedup = 50 / 37.5 = **1.33**.

## Problem 3 [15 points]

Pattern: T T N T N N T N. Train on the first occurrence. Count in the second.

**A) 1-bit predictor: 6 mispredictions.** The last outcome of the first occurrence is N.

| Outcome | T | T | N | T | N | N | T | N |
|---|---|---|---|---|---|---|---|---|
| Prediction | N | T | T | N | T | N | N | T |
| Correct? | no | yes | no | no | no | yes | no | no |

**B) 2-bit counter: 6 mispredictions.** In the first occurrence the counter goes 0, 1, 2, 1, 2, 1, 0, 1, 0. It starts the second occurrence at 0.

| Outcome | T | T | N | T | N | N | T | N |
|---|---|---|---|---|---|---|---|---|
| Counter before | 0 | 1 | 2 | 1 | 2 | 1 | 0 | 1 |
| Prediction | N | N | T | N | T | N | N | N |
| Correct? | no | no | no | no | no | yes | no | yes |

**C) Local history: 2 mispredictions.** After the first occurrence: history = 0, counter for history 0 (c0) = 2, counter for history 1 (c1) = 0.

| Outcome | History | Counter used | Prediction | Correct? | Counter after |
|---|---|---|---|---|---|
| T | 0 | c0 = 2 | T | yes | c0 = 3 |
| T | 1 | c1 = 0 | N | **no** | c1 = 1 |
| N | 1 | c1 = 1 | N | yes | c1 = 0 |
| T | 0 | c0 = 3 | T | yes | c0 = 3 |
| N | 1 | c1 = 0 | N | yes | c1 = 0 |
| N | 0 | c0 = 3 | T | **no** | c0 = 2 |
| T | 0 | c0 = 2 | T | yes | c0 = 3 |
| N | 1 | c1 = 0 | N | yes | c1 = 0 |

Why it is better: in this pattern the outcome after an N is usually T (3 of 4 times), and the outcome after a T is usually N (3 of 4 times). The history bit selects a counter that learns each case. One counter alone sees T and N equally often and changes direction all the time.

## Problem 4 [20 points]

**A)** Multiplier latency = **4** (I1: begins in 4, writes in 8). Adder latency = **1** (I2: begins in 9, writes in 10).

**B) Not pipelined.** I3 depends on no earlier instruction (R1 is ready). It issues in 5 and could begin in 6. It begins in 8, the cycle after I1 leaves the multiplier (I1 uses it in 4, 5, 6, 7).

**C) 2 multiplier RS.** I5 is decoded in 6 and could issue in 7. It issues in 9. It waited for an RS. In cycles 7 and 8, I1 and I3 hold multiplier RS. I1 writes in 8 and frees its RS. I5 can use it in 9.

**D) Minimum 2 adder RS.** In cycle 10, I2 still holds an adder RS (it writes in 10) and I6 issues into an adder RS. Thus there are 2 or more. The table does not show a wait for an adder RS: I6 issues in 10 because I5 issued in 9 (one issue in each cycle, in order). Thus we cannot give the exact number.

**E) MUL has priority.** I4 begins in 7 and wants the CDB in 8. I1 also wants the CDB in 8. I1 (MUL) writes in 8. I4 (ADD) is delayed to 9.

**F) "??" is R3.** I6 issues in 10 and could begin in 11. It begins in 13. Thus it waited for a result that was broadcast in 12. Only I3 writes in 12. I3 writes R3.

**G) Issue 13, Execute 18, Write Result 22.**

- Issue: I7 needs a multiplier RS. I3 and I5 hold the two RS. I3 writes in 12. I7 issues in 13.
- Execute: I7 needs R4 (from I6, written in 14) and R2 (from I5, written in 17). It begins in 18. The multiplier is free from 17.
- Write: 18 + 4 = 22. No other instruction wants the CDB.

## Problem 5 [15 points]

**A)** Commit is one cycle after Write Result or later, in order, one in each cycle.

| | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|---|---|---|---|---|---|---|---|
| Write Result | 8 | 10 | 12 | 9 | 17 | 14 | 22 |
| Commit | **9** | **11** | **13** | **14** | **18** | **19** | **23** |

I4 wrote in 9 but must wait for I3. I6 wrote in 14 but must wait for I5.

**B) 4 entries.** With 8 RS, no instruction waits for an RS. I5 could issue in 7 (in Problem 4 it waited for an RS, but that reason is gone). It issues in 9. Thus the ROB was full in cycles 7 and 8 with I1, I2, I3, I4. I1 commits in 9 and frees one entry, and I5 uses it in the same cycle (rule R4). Check: I6 needs the entry of I2 (commit in 11). I7 needs the entry of I3 (commit in 13). The table agrees.

**C)**

- Cycle 12: I3 writes its result as usual. The result is "overflow", not a value.
- Cycle 13: I3 is at the head of the ROB (I2 committed in 11) and tries to commit. The processor now acts on the overflow. I3 does not commit. The processor flushes I3, I4, I5, I6 and I7. (I5 and I6 began to execute in this cycle with the bad R3. They are flushed.)
- Cycle 14: the processor fetches the first instruction of the overflow handler. All RS and the ROB are empty.

Only **I1 and I2** have changed the architectural registers (R2 and R5). I4 wrote its result in cycle 9, but it did not commit. R4 still has its old value.

## Problem 6 [25 points]

**A) 6 rows. 6 × 80 = 480 cycles.**

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 4 | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | ADD R4, R4, R5 | |
| 5 | | | | |
| 6 | BNE R0, R1, Loop | SW R4, -4(R0) | | |

- The load starts in row 1. Its value is ready in row 1 + 3 = 4.
- The ADD starts in row 4. Its result is ready in row 4 + 2 = 6.
- The SW starts in row 6. It uses the new R0, so the offset is −4.
- The ADDI is in row 1 with the LW. The LW reads the old R0 in its first cycle.

**B) 9 rows. 9 × 20 = 180 cycles.**

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | | |
| 2 | | LW R6, 4(R0) | | |
| 3 | | LW R7, 8(R0) | | |
| 4 | | LW R8, 12(R0) | ADD R4, R4, R5 | ADDI R0, R0, 16 |
| 5 | | | ADD R6, R6, R5 | |
| 6 | | SW R4, -16(R0) | ADD R7, R7, R5 | |
| 7 | | SW R6, -12(R0) | ADD R8, R8, R5 | |
| 8 | | SW R7, -8(R0) | | |
| 9 | BNE R0, R1, Loop | SW R8, -4(R0) | | |

Other correct schedules exist. Check yours with these rules:

- Each load value is used in row (load row + 3) or later.
- Each ADD result is stored in row (ADD row + 2) or later.
- The ADDI of R0 is in the row of the last operation that uses the old R0, or later. Each operation after (ADDI row + 2) uses the new R0 with the offset decreased by 16.
- One LW or SW in each row.
- The BNE is in the last row and reads the new R0.

**C)** Speedup = 480 / 180 = **2.67**.

**D)** There is one load/store unit and there are four loads. The last load starts in row 4 or later. Its value is ready in row 7. The ADD result is ready in row 9. The last store is in row 9 or later. More arithmetic units do not change this chain. (A second load/store unit would.)
