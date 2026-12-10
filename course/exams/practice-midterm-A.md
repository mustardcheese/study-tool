# Practice Midterm A (lectures 1 to 8)

> Key: `exams/practice-midterm-A-key.md`. Rules: `01-CONVENTIONS.md`.
> Time: 80 minutes. Closed book. Paper and pen. No calculator is necessary.
> Total: 100 points. Show your work. A correct number with no work gets partial credit only.
> This exam has the format of the instructor's Sample Midterm. All problems are new.

Use this exam as the check of the first half of the course. It is the first exam of Phase 3 (see `00-START-HERE.md`). Do it **before** you do the instructor's Sample Midterm.

---

## Problem 1. [10 points] Speedup

A program spends 60% of its execution time in matrix code, 30% in memory copy code and 10% in other code. A new processor makes the matrix code 12 times faster and the memory copy code 3 times faster. The other code does not change.

A) [6 points] What is the overall speedup?

Answer: ______. Show your work:

B) [2 points] The designers make the matrix code infinitely fast (it takes zero time). The memory copy code is still 3 times faster. What is the overall speedup now?

Answer: ______

C) [2 points] After the change of part A, which of the three parts takes the largest fraction of the **new** execution time? Explain in one sentence what this tells a designer.

---

## Problem 2. [15 points] Performance

A program executes these instructions on Processor A, which has a clock frequency of 3 GHz:

| Instruction class | Count | Cycles for each instruction (CPI) |
|---|---|---|
| ALU | 40 billion | 1 |
| Load / store | 20 billion | 4 |
| Branch | 15 billion | 2 |

A) [5 points] What is the execution time on Processor A? What is the average CPI?

Answer: ______ seconds, average CPI = ______

B) [7 points] A new compiler and Processor B change the program. The load / store count decreases by 25%. The ALU count increases by 12.5%. The branch count does not change. On Processor B the CPI of a branch is 1. The other CPI values do not change. Processor B has a clock frequency of 3.2 GHz. What is the execution time on Processor B?

Answer: ______ seconds

C) [3 points] What is the speedup of the new system over the old system?

Answer: ______

---

## Problem 3. [15 points] Branch prediction

One branch has this repeating pattern of outcomes (T = taken, N = not taken):

```
T T N T N N T N   T T N T N N T N   ...
```

All predictors start in state 0 (history 0). Count the mispredictions in the **second** occurrence of the 8-outcome pattern.

A) [4 points] 1-bit predictor. Number of mispredictions: ______

B) [5 points] One 2-bit counter. Number of mispredictions: ______

C) [6 points] Local history predictor with 1 bit of history and 2-bit counters. Number of mispredictions: ______

Explain in one sentence why the predictor of part C is better than the predictor of part B for this pattern.

---

## Problem 4. [20 points] Tomasulo's algorithm

A processor uses Tomasulo's algorithm (no ROB). It has one adder and one multiplier. It fetches, decodes and issues one instruction in each cycle. Only one result can be broadcast in each cycle. The table shows the execution of seven instructions. "Execute" is the cycle in which execution begins.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result |
|---|---|---|---|---|---|---|
| I1 | MUL R2, R4, R5 | 1 | 2 | 3 | 4 | 8 |
| I2 | ADD R5, R2, R1 | 2 | 3 | 4 | 9 | 10 |
| I3 | MUL R3, R1, R1 | 3 | 4 | 5 | 8 | 12 |
| I4 | ADD R4, R4, R1 | 4 | 5 | 6 | 7 | 9 |
| I5 | MUL R2, R4, R3 | 5 | 6 | 9 | 13 | 17 |
| I6 | ADD R4, R1, ?? | 6 | 7 | 10 | 13 | 14 |
| I7 | MUL R3, R4, R2 | 7 | 8 | ___ | ___ | ___ |

A) [2 points] What is the latency of the multiplier? ______ What is the latency of the adder? ______

B) [3 points] Is the multiplier pipelined? Which instruction shows this?

C) [3 points] How many reservation stations does the multiplier have? Explain.

D) [3 points] What is the minimum number of adder reservation stations that agrees with the table? Explain.

E) [3 points] Which type of instruction has priority on the common data bus? Which two instructions show this?

F) [3 points] Which register is "??" in I6? Explain.

G) [3 points] Complete the row of I7: Issue ______, Execute ______, Write Result ______.

---

## Problem 5. [15 points] Reorder buffer

Add a ROB to the processor of Problem 4. The Issue, Execute and Write Result cycles of Problem 4 do not change.

A) [5 points] Give the commit cycle of each instruction.

| | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|---|---|---|---|---|---|---|---|
| Commit | | | | | | | |

B) [4 points] We now give the processor 8 reservation stations of each type and a ROB with an unknown number of entries. Then I5 issues in cycle 9, I6 in cycle 11 and I7 in cycle 13. How many entries does the ROB have? Explain.

C) [6 points] Use the processor of part A (the timing of Problem 4). I3 detects an arithmetic overflow while it executes. Describe what happens in each of these cycles.

- Cycle 12:
- Cycle 13:
- Cycle 14:

After cycle 14, which of the seven instructions have changed the architectural registers?

---

## Problem 6. [25 points] Compiler optimizations for ILP

A VLIW processor executes one row of the table below in each cycle. It has one branch unit, one load/store unit and two arithmetic units. Latencies: LW and SW 3 cycles, ADD and ADDI 2 cycles, BNE 1 cycle. Each unit can start one new operation in each cycle. The processor does not check dependences.

The loop adds R5 to each element of an array of 80 words:

```
Loop: LW   R4, 0(R0)
      ADD  R4, R4, R5
      SW   R4, 0(R0)
      ADDI R0, R0, 4
      BNE  R0, R1, Loop
```

A) [8 points] Schedule one iteration of the loop in the minimum number of rows. You can change offsets and the order of operations. How many cycles does the full loop take?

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

Answer: ______ cycles

B) [12 points] Unroll the loop 4 times. Use registers R6, R7 and R8 for the new elements. Schedule the unrolled loop in the minimum number of rows. How many cycles does the full loop take now?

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

Answer: ______ cycles

C) [2 points] What is the speedup of part B over part A?

D) [3 points] Explain why the unrolled loop cannot use fewer rows than your answer, even with more arithmetic units.
