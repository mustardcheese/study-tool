# S02 - Pipelining Review: solutions

Numeric answers checked with a script: A4, A6, B1, B2, B3, C1

> Problems: `problems/P02-pipelining.md`. Lesson: `lessons/L02-pipelining.md`. Slide references are to Lecture 02, unless a different lecture is named.

## Part A

**A1.** IF, ID, EX, MEM, WB. [s5]

- IF (instruction fetch): PC, instruction memory, the adder for PC + 1.
- ID (instruction decode): register file (read), sign extend.
- EX (execute): ALU, the adder for the branch target, the BEQ decision.
- MEM (memory): data memory.
- WB (write back): the last MUX. The result goes back to the register file.

**A2.** **False.** The latency of one instruction becomes longer: 5 cycles × 1.2 ns = 6.0 ns, not 4.1 ns, in the slide example. Each stage gets the time of the longest stage, and each latch adds latency. Pipelining improves the throughput. [s12]

**A3.** (a) The most time-consuming instruction: the sum of all stage times. [s3, s12] (b) The longest stage. [s12]

**A4.** 1-stage cycle time = 2 + 3 + 1 + 2 = **8 ns**. Pipeline cycle time = **3 ns**. Pipeline latency = 4 × 3 = **12 ns**. Speedup = 8 / 3 = **2.67**.

**A5.** Two of these:

- The stages are not balanced. The longest stage sets the cycle time, so the shorter stages waste time. [s12]
- The latch at the end of each stage adds latency. [s12, s14]
- Dependences (control and data) make instructions wait. [s15]

**A6.** (a) **3 cycles.** [s2] (b) **1.** [s3] (c) The first instruction completes at the end of cycle 5. Each later instruction completes one cycle later. 100 + 4 = **104 cycles**. (Derived from "one instruction per cycle after the initial warm-up period". [s14])

**A7.** [s15]

- Control dependence: the instruction to fetch next depends on the outcome of a branch. The processor knows the outcome only many stages after the fetch.
- Data dependence: an instruction needs a value that an earlier instruction makes. The value arrives in a late stage, and the instruction needs it in an earlier stage. The instruction must wait.

**A8.** A latch is a register between two stages. It stores the results of a stage at the end of the cycle, for the next stage. The 5-stage pipeline has **4** latches: IF/ID, ID/EX, EX/MEM, MEM/WB. [s5]

## Part B

### B1. Stage times

**A)**

1. Sum of the stage times = 0.8 + 0.5 + 1.0 + 1.4 + 0.3 = 4.0 ns.
2. Longest stage = MEM = 1.4 ns.
3. Pipeline latency = 5 × 1.4 = 7.0 ns.

| Design | Cycle time | Number of cycles for one instruction | Instruction latency |
|---|---|---|---|
| 1-stage | **4.0 ns** | **1** | **4.0 ns** |
| 5-stage | **1.4 ns** | **5** | **7.0 ns** |

**B)** Speedup = 4.0 / 1.4 = **2.86**. Explain: the stages are not balanced. The cycle time is the longest stage (1.4 ns), and all other stages are shorter. The ideal needs five equal stages of 4.0 / 5 = 0.8 ns. [s14]

**C)**

(i) MEM becomes 1.0 ns. The longest stage is now 1.0 ns (EX and MEM). New cycle time = **1.0 ns**. The throughput increases by a factor of 1.4 / 1.0 = **1.4**.

(ii) IF becomes 0.4 ns. The longest stage is still MEM. Cycle time = **1.4 ns**, no change. Explain: only the longest stage sets the cycle time. An improvement of a different stage does not help. [s12]

### B2. More stages and the latch delay

(Not in the slides: the slides say that a latch adds latency but give no number. The statement gives the model.)

**A)** Cycle time = 6.0 / N + 0.2. Speedup = 6.0 / cycle time. Latency = N × cycle time.

| N | Cycle time | Speedup | Latency of one instruction |
|---|---|---|---|
| 3 | 2.0 + 0.2 = **2.2 ns** | 6.0 / 2.2 = **2.73** | 3 × 2.2 = **6.6 ns** |
| 5 | 1.2 + 0.2 = **1.4 ns** | 6.0 / 1.4 = **4.29** | 5 × 1.4 = **7.0 ns** |
| 10 | 0.6 + 0.2 = **0.8 ns** | 6.0 / 0.8 = **7.5** | 10 × 0.8 = **8.0 ns** |
| 30 | 0.2 + 0.2 = **0.4 ns** | 6.0 / 0.4 = **15** | 30 × 0.4 = **12.0 ns** |

**B)** When N is very large, 6.0 / N goes to 0 and the cycle time goes to 0.2 ns. Limit of the speedup = 6.0 / 0.2 = **30**.

**C)** **It increases.** Latency = N × (6.0 / N + 0.2) = 6.0 + 0.2 × N ns. Each added stage adds one latch delay. [s12]

**D)** It ignores the **CPI** (cycles per instruction, or instructions completed per cycle). Explain: with more stages, a branch decision and a load value are available more stages after the fetch. Each control dependence and each data dependence costs more cycles of waiting. The CPI increases with N. [s15]

### B3. Dependences in a deep pipeline

**A)**

1. The branch is in stage 18 in cycle 18. The outcome is ready at the end of cycle 18.
2. The fetch in cycle 19 is the first fetch that can use the outcome.
3. The fetches in **cycles 2 through 18** do not know the outcome. That is **17 instructions**.

This is the rule of Lecture 03, slide 2: decision in stage B gives B − 1 cycles. 18 − 1 = 17. (Slide 15 of this lecture says "32 cycles" for stage 32. It counts approximately.)

**B)**

1. Rule of slide 15: wait = stage in which the value arrives − stage in which it is necessary = 20 − 12 = **8 cycles**.
2. Check with cycle numbers. The LW is fetched in cycle 1 and is in stage 20 in cycle 20. The value is ready at the end of cycle 20.
3. The ADD is fetched in cycle 2. Without a wait it is in stage 12 in cycle 13.
4. The first cycle in which the ADD can use the value is cycle 21. 21 − 13 = 8 cycles.

**C)**

1. The ADD is now fetched in cycle 3. Without a wait it is in stage 12 in cycle 14.
2. The value is ready for cycle 21, as before.
3. Wait = 21 − 14 = **7 cycles**.

(Derived from the rule of slide 15. The slide shows only the case with no instruction between the two.)

**D)** Explain: in the cycles of A and B, the processor completes no useful instruction. The number of instructions completed per cycle is lower (the CPI is higher). CPU time = instruction count × CPI × cycle time. The short cycle time is multiplied by a larger CPI, so the time does not decrease as much as the cycle time does. [s15, Lecture 01 s24]

## Part C

### C1. Is the deeper pipeline faster?

(Not in the slides: this model. It uses "B − 1 cycles" from Lecture 03 slide 2 and the Iron Law from Lecture 01.)

**A)** CPI = 1 + (fraction of branches) × (B − 1).

| Processor | CPI | Time for each instruction |
|---|---|---|
| Short | 1 + 0.2 × 2 = **1.4** | 1.4 × 1.2 = **1.68 ns** |
| Deep | 1 + 0.2 × 8 = **2.6** | 2.6 × 0.5 = **1.30 ns** |

The instruction count is the same for the two. Speedup of Deep over Short = 1.68 / 1.30 = **1.29**.

The ratio of the clock frequencies is 1.2 / 0.5 = 2.4. Deep has a clock that is 2.4 times faster, but it is only 1.29 times faster. The higher CPI uses most of the benefit.

**B)**

1. Target time for each instruction on Deep = 1.68 / 2 = 0.84 ns.
2. Target CPI = 0.84 / 0.5 = 1.68.
3. Let m be the fraction of branches that the predictor does not predict correctly. CPI = 1 + 0.2 × 8 × m = 1 + 1.6 × m.
4. 1 + 1.6 × m = 1.68 gives m = 0.425.
5. The predictor must be correct for 1 − 0.425 = **57.5%** of the branches.

**C)** With m = 0, the CPI of Deep is 1.0. Time for each instruction = 0.5 ns. Speedup = 1.68 / 0.5 = **3.36**. This is larger than the clock ratio (2.4), because Short still loses 2 cycles on each branch.
