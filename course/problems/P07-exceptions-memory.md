# P07 - Exceptions and Memory Dependences: practice problems
> Solutions: `solutions/S07-exceptions-memory.md`. Rules: `01-CONVENTIONS.md`, section 4 (T1 to T11) and section 5 (R1 to R5, and the exception timeline).
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

In all timing tables, "Execute" is the cycle in which execution **begins**. One instruction commits in each cycle.

## Part A: quick checks (about 1-2 minutes each)

A1. For each event, say "interrupt" or "exception": (a) a key is pressed, (b) a page fault, (c) an arithmetic overflow, (d) the internal timer expires.

A2. Name one exception that each of these stages can cause: fetch, decode, execute, memory.

A3. What is a precise exception? Give the two conditions on the earlier and the later instructions.

A4. True or false, with a reason: "The processor raises a fault in the cycle in which the instruction detects it."

A5. The ROB holds, from the head: X (finished), Y (finished, with a fault mark), Z (finished, with a fault mark). What does the outside world see?

A6. An instruction with a fault mark is at the head of the ROB in cycle 30. In which cycle does the processor fetch the first instruction of the exception handler? What do the RS and the ROB hold at that time?

A7. Give the four steps of the recovery from a branch misprediction with RAT checkpoints.

A8. Why does a store write to memory only at commit?

A9. Name the two problems of memory instructions in an out-of-order processor. Which one is a yes/no question?

A10. LSQ, oldest first: S 0x10 = 7. S 0x10 = 9. L 0x10. The cache holds 0x10 = 3. What value does the load get? Where does the processor keep the value of a store before commit? Where does it put the value of a load?

## Part B: exam-style problems

### B1. [15 points, 12 minutes] Exception timeline

A single-issue processor with a ROB has one adder (ADD and SUB, latency 1) and one multiplier (latency 4, not pipelined). It has 3 reservation stations for the adder, 2 for the multiplier, and a ROB with 8 entries. ADD and SUB have priority on the CDB. The table shows the normal execution.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 9 | 10 |
| I2 | ADD R4,R1,R2 | 2 | 3 | 4 | 10 | 11 | 12 |
| I3 | MUL R5,R2,R2 | 3 | 4 | 5 | 8 | 12 | 13 |
| I4 | ADD R6,R2,R3 | 4 | 5 | 6 | 7 | 8 | 14 |
| I5 | SUB R2,R6,R3 | 5 | 6 | 7 | 9 | 10 | 15 |
| I6 | MUL R3,R4,R4 | 6 | 7 | 10 | 12 | 16 | 17 |
| I7 | ADD R1,R2,R5 | 7 | 8 | 11 | 13 | 14 | 18 |

A) [8 points] Suppose that, instead of completing normally, I5 detects an overflow exception when it executes (in cycle 9). What happens in the next 7 cycles?

Cycle 10:

Cycle 11:

Cycle 12:

Cycle 13:

Cycle 14:

Cycle 15:

Cycle 16:

B) [3 points] In cycle 16, which registers of the ARF hold a new value (a value that one of I1 to I7 produced)? Which registers hold the value from before I1?

C) [2 points] In cycle 15, I6 is in the multiplier. What happens to I6?

D) [2 points] A different case: I5 completes normally, and **I7** detects an overflow when it executes (in cycle 13). In which cycle does the processor flush? In which cycle does it fetch the handler? Which instructions are flushed?

### B2. [12 points, 10 minutes] What does the outside world see?

The ROB of a processor holds the instructions A to G, in program order (A is the oldest). The table shows the cycle in which each instruction completes (writes its result), and what it finds. An instruction commits one cycle after it completes, or later. One instruction commits in each cycle.

| | Instruction | Completes in cycle | Finds |
|---|---|---|---|
| A | LOAD R1 = 0[R2] | 20 | (cache miss, slow) |
| B | ADD R3 = R1 + R4 | 21 | |
| C | BEQ R3, target | 22 | |
| D | DIV R5 = R6 / R7 | 6 | divide by zero |
| E | STORE R5 -> 0[R8] | 8 | |
| F | LOAD R9 = 0[R6] | 5 | page fault |
| G | ADD R2 = R9 + R1 | 23 | |

A) [4 points] Assume that the branch C is predicted correctly. Which instructions commit, and in which cycles? Which fault does the outside world see, and in which cycle is it raised? In which cycle does the processor fetch the first instruction of the handler?

B) [2 points] F found its fault in cycle 5, before all other events. Why does the outside world not see the fault of F?

C) [2 points] E completes in cycle 8. Does the memory location 0[R8] change? Explain.

D) [4 points] Now assume that C is **mispredicted**. D, E, F and G are wrong-path instructions. The processor detects the misprediction when C completes. The processor can fetch from the correct path in the cycle after the recovery event. In which cycle does it fetch the first correct-path instruction, (i) if it waits for the branch to commit, (ii) if it uses RAT checkpoints? Which faults does the outside world see?

### B3. [12 points, 10 minutes] Load-store queue

The table shows the LSQ of a processor. Entry 1 is the oldest. All addresses are computed. No entry has committed. The data cache holds:

| Address | 0x1000 | 0x1008 | 0x2000 | 0x2008 |
|---|---|---|---|---|
| Value | 7 | 20 | 99 | 5 |

A) [7 points] Fill in the value that each load gets. Give the source (the cache, or the number of a store).

| # | L/S | Address | Value | Source (loads only) |
|---|---|---|---|---|
| 1 | L | 0x1000 | | |
| 2 | S | 0x2000 | 11 | |
| 3 | L | 0x2000 | | |
| 4 | S | 0x1000 | 30 | |
| 5 | S | 0x2000 | 42 | |
| 6 | L | 0x1008 | | |
| 7 | L | 0x2000 | | |
| 8 | L | 0x1000 | | |
| 9 | S | 0x1008 | 8 | |
| 10 | L | 0x1008 | | |
| 11 | L | 0x2008 | | |

B) [2 points] Give the contents of the data cache after all 11 entries commit.

C) [3 points] A different situation: the address of store #5 is **not** computed yet. All other addresses are computed. Which loads can execute now? Which loads must wait? Explain with the rule from the lecture.

### B4. [15 points, 12 minutes] Recovery with RAT checkpoints

A processor with a ROB makes a RAT checkpoint at each branch. Before the first instruction, all RAT entries point to the ARF. The instructions get the ROB entries ROB1 to ROB9 in program order. No instruction has committed.

| ROB entry | Instruction |
|---|---|
| ROB1 | ADD R1,R2,R3 |
| ROB2 | BEQ R1, L1 |
| ROB3 | MUL R2,R1,R3 |
| ROB4 | SUB R3,R2,R1 |
| ROB5 | BNE R3, L2 |
| ROB6 | ADD R1,R3,R2 |
| ROB7 | ADD R4,R1,R1 |
| ROB8 | BEQ R4, L3 |
| ROB9 | SUB R2,R4,R3 |

The first register after the opcode is the destination. A branch reads one register and writes none.

A) [5 points] Give the contents of the three checkpoints (for R1, R2, R3, R4: "ARF" or a ROB entry). Give the RAT after ROB9 is issued.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Checkpoint C1 (branch in ROB2) | | | | |
| Checkpoint C2 (branch in ROB5) | | | | |
| Checkpoint C3 (branch in ROB8) | | | | |
| RAT after ROB9 | | | | |

B) [5 points] The processor finds that the branch in ROB5 was mispredicted. Describe the four steps of the recovery. For each step, name the ROB entries, the checkpoints and the RAT contents that it uses.

C) [2 points] The first instruction of the correct path is `ADD R4,R1,R2`. Give the tags of its two source operands.

D) [3 points] The misprediction is detected in cycle 20. The branch in ROB5 commits in cycle 31. Assume that the processor fetches the first correct-path instruction in the cycle after the recovery event. In which cycle is that fetch, (i) with "wait for the branch to commit", (ii) with checkpoints? Why can the processor not just fetch the correct path in cycle 21 without checkpoints?

### B5. [10 points, 8 minutes] Loads in program order

A processor executes these 10 instructions. Each instruction takes one cycle. An instruction can execute one cycle after the last of its producers. There is no limit on the number of instructions in one cycle. No two memory instructions use the same address.

| | Instruction | Uses the result of |
|---|---|---|
| A | LOAD | |
| B | LOAD | |
| C | ADD | A, B |
| D | STORE | C |
| E | LOAD | |
| F | ADD | E |
| G | LOAD | |
| H | MUL | G, F |
| I | STORE | H |
| J | LOAD | |

A) [3 points] The processor has no restriction on memory instructions. In which cycle does each instruction execute? What is the IPC?

B) [4 points] The processor executes memory instructions (loads and stores) in program order, at most one in each cycle. In which cycle does each instruction execute? What is the IPC?

C) [3 points] In part A, load E executes before store D. In a real program, the addresses are not known in advance. What goes wrong if D and E use the same address? Which structure solves this, and what are its two rules?

## Part C: challenge

### C1. Two faults

Use the table of B1. Now **two** instructions find faults: I4 detects an overflow when it executes (in cycle 7), and I3 detects an overflow when it executes (it begins in cycle 8).

A) Write what happens in each cycle from 8 to 14.

B) Which fault does the outside world see? I4 found its fault first. Why does this not matter?

C) Which registers of the ARF hold a new value when the handler starts?

### C2. A flush in the load-store queue

Use the LSQ of B3 (all addresses computed, loads have the values of B3 part A).

A) Entries 1 to 4 commit. Then the instruction of entry 5 is at the head of the ROB with a fault mark (a memory-protection violation). The processor flushes it and all later instructions. Give the contents of the data cache after the flush.

B) Load #7 got the value 42 from store #5 by forwarding. Store #5 never writes memory. Is this a problem? Explain.

C) A different case: entries 1 to 8 commit normally, and the instruction of entry 9 is flushed with all later instructions. Give the contents of the data cache.
