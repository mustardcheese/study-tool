# P06 - Reorder Buffer: practice problems
> Solutions: `solutions/S06-rob.md`. Rules: `01-CONVENTIONS.md`, section 4 (T1 to T11) and section 5 (R1 to R5).
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

In all timing tables, "Execute" is the cycle in which execution **begins**. One instruction commits in each cycle, unless the problem says something different.

## Part A: quick checks (about 1-2 minutes each)

A1. Give the two problems of Tomasulo's algorithm that the ROB solves.

A2. Name the four fields of a ROB entry.

A3. True or false, with a reason: "In a ROB processor, Write Result puts the result into the architected register file (ARF)."

A4. An instruction writes its result in cycle 20. The instruction before it commits in cycle 18. When does it commit? Second case: it writes in cycle 12 and the instruction before it commits in cycle 30. When does it commit?

A5. The ROB is full. The instruction at the head commits in cycle 15. In which cycle can a waiting instruction issue? Second case: all adder RS are full, and one ADD writes its result in cycle 15. In which cycle can a waiting ADD issue?

A6. The instruction in ROB17 writes R5. It commits. At that time the RAT entry of R5 is ROB23. What changes in the ARF? What changes in the RAT?

A7. Give one advantage and one cost of unified reservation stations.

A8. Name the four things that a processor must do for more than one instruction in each cycle to get more than 1 IPC.

A9. A processor can commit two instructions in each cycle. The head of the ROB is finished. The next entry is not finished. The third entry is finished. How many instructions commit in this cycle?

A10. Which of the stages fetch, decode, issue, exec, write, commit work in program order?

## Part B: exam-style problems

### B1. [15 points, 12 minutes] Commit cycles and the ROB size

A single-issue processor with a ROB has one adder (ADD and SUB, latency 1) and one multiplier (latency 5, not pipelined). There are 2 reservation stations for the adder and 2 for the multiplier. There is one CDB. ADD and SUB have priority over MUL.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 9 | |
| I2 | ADD R4,R2,R3 | 2 | 3 | 4 | 5 | 6 | |
| I3 | ADD R5,R1,R4 | 3 | 4 | 5 | 10 | 11 | |
| I4 | MUL R6,R4,R4 | 4 | 5 | 6 | 9 | 14 | |
| I5 | SUB R2,R5,R3 | 5 | 6 | 7 | 12 | 13 | |
| I6 | ADD R3,R6,R2 | 6 | 7 | 12 | 15 | 16 | |
| I7 | MUL R1,R2,R2 | 7 | 8 | 13 | 14 | 19 | |

A) [5 points] Write the cycle in which each instruction commits. These points are all-or-nothing: you get them only if all seven commit cycles are correct.

B) [4 points] If this processor had 8 reservation stations for the adder and 8 for the multiplier, instructions I1 through I5 would still issue as shown above, but I6 would issue in cycle 10. What is the size of the ROB? ______ entries. Explain:

C) [3 points] With the ROB of part B and 8 reservation stations for each unit, in which cycle does I7 issue? ______ . Explain:

D) [3 points] A different design has 8 reservation stations for each unit and a ROB with 4 entries. Which instruction is the first one that issues late? In which cycle does it issue? Explain:

### B2. [12 points, 10 minutes] A slow instruction at the head of the ROB

A single-issue processor with a ROB. The first instruction issues in cycle 1.

- Latencies: ADD and SUB 1 cycle, MUL 6 cycles, DIV 20 cycles.
- One adder (ADD and SUB), one multiplier, one divider. These are three separate units. No unit is pipelined.
- 8 reservation stations for each unit. They are never full.
- One CDB. The older instruction has priority.

| | Instruction | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|
| I1 | DIV R1,R2,R3 | 1 | 2 | 22 | |
| I2 | ADD R4,R5,R6 | 2 | 3 | 4 | |
| I3 | MUL R7,R4,R5 | 3 | 5 | 11 | |
| I4 | SUB R5,R1,R4 | 4 | 23 | 24 | |
| I5 | ADD R6,R4,R4 | 23 | 24 | 25 | |
| I6 | MUL R2,R6,R7 | 24 | 26 | 32 | |

A) [4 points] Fill in the Commit column.

B) [4 points] What is the size of the ROB? ______ entries. Explain:

C) [4 points] With a ROB that is never full, I5 issues in cycle 5 and I6 issues in cycle 6. Give the new Execute, Write Result and Commit cycles of I5 and I6. How many cycles earlier does the last instruction commit?

### B3. [15 points, 12 minutes] Reservation stations and ROB together

A single-issue processor with a ROB.

- One adder for ADD and SUB: latency 2, not pipelined, 2 reservation stations.
- One multiplier: latency 4, not pipelined, 2 reservation stations.
- The ROB has **4 entries**.
- One CDB. MUL has priority over ADD and SUB. Between two instructions of the same class, the older one has priority.

A) [11 points] Fill in the table.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|---|---|
| I1 | ADD R1,R2,R3 | 1 | 2 | | | | |
| I2 | MUL R4,R1,R1 | 2 | 3 | | | | |
| I3 | MUL R5,R2,R3 | 3 | 4 | | | | |
| I4 | ADD R6,R4,R5 | 4 | 5 | | | | |
| I5 | SUB R2,R1,R3 | 5 | 6 | | | | |
| I6 | ADD R3,R2,R6 | 6 | 7 | | | | |
| I7 | ADD R1,R5,R2 | 7 | 8 | | | | |

B) [4 points] Two instructions issue late. For each one, give the first cycle in which a reservation station is free for it, the first cycle in which a ROB entry is free for it, and the resource that is the limit.

### B4. [10 points, 8 minutes] Dual rename

A processor issues two instructions in each cycle. The RAT before the cycle is:

| Register | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| RAT | ROB12 | ARF2 | ROB9 | ARF4 | ROB14 |

The next two free ROB entries are ROB15 (for the first instruction of the pair) and ROB16 (for the second instruction).

Each pair below starts from **this** RAT. For each pair, give the tag of each source operand (a ROB entry or an ARF register).

| Pair | First instruction | Second instruction |
|---|---|---|
| (a) | R2 = R1 + R3 | R4 = R3 − R5 |
| (b) | R3 = R1 + R2 | R5 = R3 × R4 |
| (c) | R1 = R1 + R4 | R1 = R1 + R1 |
| (d) | R4 = R5 + R5 | R2 = R4 − R2 |

A) [6 points] Fill in:

| Pair | ROB15: source 1, source 2 | ROB16: source 1, source 2 |
|---|---|---|
| (a) | | |
| (b) | | |
| (c) | | |
| (d) | | |

B) [2 points] In which pairs must the hardware replace a RAT output with a new ROB entry? What does the hardware compare to find these cases?

C) [2 points] Give the RAT after pair (c). Give the RAT after pair (d).

### B5. [12 points, 10 minutes] RAT and ARF contents

A single-issue processor with a ROB. The first instruction issues in cycle 1.

- Adder (ADD and SUB): latency 1. Multiplier: latency 4. The reservation stations are never full.
- The ROB entries are ROB1, ROB2, ... The instructions get them in program order. The ROB is never full.
- In one cycle, the processor does Commit before Issue.
- Before cycle 1, the ARF holds R1 = 5, R2 = 3, R3 = 2, R4 = 9. All RAT entries say "ARF".

The first register after the opcode is the destination. `SUB R1,R4,R3` computes R1 = R4 − R3.

| | Instruction | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 6 | |
| I2 | ADD R2,R1,R4 | 2 | 7 | 8 | |
| I3 | SUB R1,R4,R3 | 3 | 4 | 5 | |
| I4 | ADD R4,R1,R2 | 4 | 9 | 10 | |
| I5 | MUL R1,R4,R3 | 5 | 11 | 15 | |

A) [2 points] Fill in the Commit column.

B) [6 points] Fill in the table. For the RAT, write "ARF" or the name of a ROB entry.

| End of cycle | RAT R1 | RAT R2 | RAT R4 | ARF R1 | ARF R2 | ARF R4 |
|---|---|---|---|---|---|---|
| 5 | | | | | | |
| 8 | | | | | | |
| 10 | | | | | | |
| 16 | | | | | | |

C) [2 points] Which commits change the RAT? Which commits do not change it? Why?

D) [2 points] I3 completes in cycle 5 with the result R1 = 7. Which value does the ARF hold for R1 at the end of cycle 8? Which instruction produced it? Why is it not 7?

## Part C: challenge

### C1. One upgrade or two?

Use the processor and the instruction sequence of B3. In the original processor, I7 commits in cycle 23.

Give the cycle in which I7 commits for each design. Explain the results.

(a) 3 adder reservation stations, ROB with 4 entries.

(b) 2 adder reservation stations, ROB with 6 entries.

(c) 3 adder reservation stations and a ROB with 6 entries.

### C2. Two commits in each cycle

Use the table of B1 (2 reservation stations for each unit, a ROB that is never full). The processor can now commit **two** instructions in each cycle, with the rules of lecture 6 (slide 25). The Issue, Execute and Write Result cycles do not change.

A) Give the new commit cycle of each instruction.

B) In which cycle does the last instruction commit? Compare with B1 and explain.
