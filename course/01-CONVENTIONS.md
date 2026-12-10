# CS 4290 Exam Conventions

This file gives the rules that the exams of this course use.
Each rule comes from a lecture slide or from a sample exam.
The source is in brackets. Example: `[L05 s19]` is lecture 5, slide 19. `[MT P4]` is Sample Midterm, Problem 4. `[F1]` and `[F2]` are Sample Final 1 and Sample Final 2.

If a lesson and this file disagree, this file is correct.
If this file and an exam statement disagree, the exam statement is correct. Read each exam statement fully.

**For a tutor (LearnHarness):** use these rules for every timing table, address breakdown, coherence trace and disk calculation. Do not use rules from other textbooks.

---

## 1. Units

- For memory and caches, 1 KB = 1024 bytes, 1 MB = 1024 KB, 1 GB = 1024 MB.
- For clock rates, 1 GHz = 10^9 cycles per second. Cycle time = 1 / frequency. Example: 2 GHz gives 0.5 ns.
- For disks, calculate times in microseconds (µs). 1 s = 1,000,000 µs.
- Hex digit = 4 bits. Write addresses and tags in hex.
- Bit 0 is the least significant bit.

## 2. Performance equations [L01 s24-s35]

- **Iron Law:** CPU time = instruction count × CPI × clock cycle time.
- With instruction classes: CPU time = (sum of IC_i × CPI_i) × cycle time. [MT P2]
- **Speedup** = old time / new time. "X is n times faster than Y" means time_Y / time_X = n.
- **Amdahl's Law:** speedup = 1 / ((1 − F) + F / S). F is the fraction of the **old execution time** that the change improves. S is the speedup of that fraction.
- With more than one improved part: speedup = 1 / (sum of F_i / S_i). All F_i must add to 1. [MT P1]
- Parallel programs: F is the parallel fraction of the one-processor time and S = number of processors. Maximum speedup = 1 / (1 − F). [L13 s10]
- With remote accesses: CPI = CPI_base + remote request rate × remote request cost (in cycles). [L13 s10]
- Mean of speedups (ratios): geometric mean. Mean of rates such as IPC: harmonic mean. [L01 s31, s33]
- Pipeline: cycle time = delay of the longest stage (plus the latch delay, if the statement gives one). A branch that is resolved in stage B costs B − 1 cycles for each misprediction. [L02 s12-s14, L03 s2]
- Power: power is proportional to V³ and frequency is proportional to V. With k times the cores in the same total power, each core runs at f × (1 / k)^(1/3). [L16 s16]

## 3. Branch predictors [L03 s7-s17, MT P3]

- **1-bit predictor:** it predicts the last outcome of the branch.
- **2-bit counter (2bC):** states 0, 1, 2, 3. States 0 and 1 predict not-taken (N). States 2 and 3 predict taken (T). A taken outcome adds 1 (maximum 3). A not-taken outcome subtracts 1 (minimum 0).
- **Local history predictor with k history bits:** the branch has 2^k counters. The last k outcomes of this branch select one counter. That counter makes the prediction. After the outcome is known, update **that counter only**. Then shift the outcome into the history.
- "The second occurrence of the pattern" means: run the pattern one time to train the predictor. Keep the state. Count mispredictions only in the second run. [MT P3]
- If the statement does not give the start state, use state 0 (and history 0).

## 4. Tomasulo timing (no ROB) [L05 s19-s26, MT P4]

The exam tables have these columns: Fetch, Decode, Issue, Execute (the cycle in which execution **begins**), Write Result.

| Rule | Statement |
|---|---|
| T1 | One instruction issues in each cycle, in program order (single-issue processor). |
| T2 | Issue is one cycle after Decode or later. Decode is one cycle after Fetch. |
| T3 | Issue needs a free reservation station (RS) of the correct type. If none is free, the instruction and all later instructions wait. |
| T4 | An instruction keeps its RS until its Write Result cycle W. A waiting instruction can issue in cycle W + 1. |
| T5 | Execution begins one cycle after Issue or later. |
| T6 | Execution begins one cycle after the last necessary operand is broadcast, or later. If the producer writes its result in cycle W, the consumer can begin in W + 1. |
| T7 | Execution needs a free unit. A unit that is not pipelined does one instruction at a time. It is busy from cycle E to cycle E + L − 1 (E = begin cycle, L = latency). The next instruction can begin in E + L. |
| T8 | Write Result is in cycle E + L if the common data bus (CDB) is free. |
| T9 | There is one CDB. Only one instruction broadcasts in each cycle. If two want the same cycle, one waits one cycle. The exam gives the priority, or you find it from the table. |
| T10 | A delayed broadcast does not keep the unit busy. The unit is free after L cycles. |
| T11 | If two ready instructions want the same unit, the older one goes first, unless the exam says something different. [L05 s9] |

More points (the statement of a problem can change them):

- An instruction that issues in the Write Result cycle of its producer captures the value in that cycle. [L05 s17]
- An instruction can lose the CDB more than one time in sequence. Each loss delays it one cycle.
- ADD and SUB use the same unit and are one priority class. In one class the older instruction goes first.
- At Write Result, the register file and the RAT change only if the RAT still names this RS. [L05]
- If more than one instruction in the ROB has a fault, the first one in program order is handled.

**Reference table [MT P4].** Multiplier latency 4, not pipelined. Adder latency 1. Two adder RS. ADD has CDB priority over MUL.

| | Instruction | Fetch | Decode | Issue | Execute | Write | Why |
|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R2 | 1 | 2 | 3 | 4 | 8 | 4 + 4 = 8 |
| I2 | ADD R1,R1,R2 | 2 | 3 | 4 | 9 | 10 | waits for I1 (W = 8) |
| I3 | MUL R2,R2,R3 | 3 | 4 | 5 | 8 | 13 | multiplier busy 4-7. Wants CDB in 12, loses to I4 |
| I4 | ADD R3,R1,R1 | 4 | 5 | 6 | 11 | 12 | waits for I2 (W = 10) |
| I5 | MUL R1,R1,R1 | 5 | 6 | 7 | 12 | 16 | multiplier busy 8-11 |
| I6 | ADD R2,R3,R4 | 6 | 7 | 11 | 13 | 14 | no free adder RS until I2 writes in 10. Waits for I4 (W = 12) |
| I7 | ADD R1,R5,R1 | 7 | 8 | 13 | 17 | 18 | RS free after I4 writes in 12. Waits for I5 (W = 16) |

**How to reverse a table (the usual exam question):**

- Latency of a unit = Write − Execute, for an instruction that had no CDB conflict.
- A unit is not pipelined if a ready instruction waited until the previous instruction of that unit completed its L cycles.
- Number of RS = number of instructions of that type that hold an RS in the cycle before a delayed Issue.
- A hidden operand ("??") is the register whose producer wrote its result one cycle before the Execute cycle.
- CDB priority: find two instructions that both want cycle E + L. The one that writes in that cycle has priority.

## 5. Reorder buffer (ROB) timing [L06 s13-s16, MT P5]

All Tomasulo rules stay. Add these:

| Rule | Statement |
|---|---|
| R1 | Issue also needs a free ROB entry. |
| R2 | Commit is one cycle after Write Result or later. |
| R3 | Instructions commit in program order. One instruction commits in each cycle. |
| R4 | An instruction keeps its ROB entry until its Commit cycle C. A waiting instruction can issue **in cycle C** (the same cycle). [MT P5B] |
| R5 | The RS is still freed at Write Result (rule T4). |

Reference: for the table in section 4, the commit cycles are I1 = 9, I2 = 11, I3 = 14, I4 = 15, I5 = 17, I6 = 18, I7 = 19. [MT P5A]

**ROB size from a table [MT P5B]:** with many RS, I6 could issue in cycle 8. It issues in cycle 9. Thus the ROB was full in cycle 8 with I1 to I5. I1 commits in 9 and frees one entry. The ROB has 5 entries.

**Exception in a ROB processor [L07 s8-s9, MT P5C].** I4 finds an overflow when it executes in cycle 11:

- Cycle 12: I4 writes its result as usual. The result is the "overflow" mark, not a value.
- Cycles 13 and 14: all instructions continue as if nothing happened. I6 executes with the bad operand.
- Cycle 15: I4 gets to the head of the ROB. The processor does not commit I4. It flushes I4 and all later instructions (I5, I6, I7).
- Cycle 16: the processor fetches the first instruction of the exception handler. All RS and the ROB are empty.

Rule: a fault is a result. The processor acts on it only at commit. [L07 s8]

## 6. Cache address breakdown [L10 s8-s14, MT P6, F1 P2, F2 P1]

- Number of lines = cache size / block size.
- Number of sets = number of lines / associativity. Direct-mapped = 1 line per set. Fully associative = 1 set.
- Offset bits = log2(block size). They are the lowest bits.
- Index bits = log2(number of sets). They are immediately above the offset.
- Tag bits = all remaining upper bits of the address.
- Write the breakdown as: Tag (bits 31 through x), Index (bits x−1 through y), Offset (bits y−1 through 0).
- "N-way set-associative" means N lines in each set. It does not mean N sets. [L10 s9]
- Number of tag comparisons for each access = associativity. [F1 P2B]

**Trace conventions [MT P6C]:**

- The cache and the TLB start empty unless the statement gives a state.
- Write-allocate: a store miss brings the block into the cache.
- Write-back: a store makes the line dirty. The cache writes a dirty line to memory only when it replaces the line. Count one write-back for each replaced dirty line.
- A load miss brings the block in clean.
- LRU: on each access (hit or miss) the accessed line becomes the most recently used line.
- TLB breakdown: virtual page number (upper bits) and page offset (lower log2(page size) bits). One TLB entry holds one page.
- If a trace gives one address for each access and no page table, use that address for the TLB and for the cache (physical address = virtual address). [MT P6C]

**Metadata bits for each line [F2 P1B]:** valid (1) + dirty (1, for write-back) + LRU (log2(associativity) bits) + tag bits.

**PIPT, VIVT, VIPT [L10 s22-s25]:**

- PIPT (physically indexed, physically tagged): TLB first, then cache. They cannot overlap. [MT P6A]
- VIPT (virtually indexed, physically tagged): index with the virtual address while the TLB translates. Compare the tag with the physical address. They overlap. [F1 P2A]
- VIPT sequence [F2 P1A]: first, index bits from the **virtual** address select the set. Second, tag bits from the **physical** address find the matching line. Third, offset bits select the byte.
- No aliasing if all index and offset bits are inside the page offset: cache size / associativity ≤ page size.
- In a VIPT cache, the tag is all physical address bits above the offset and index bits. [F1 P2D, F2 P1A]

## 7. Performance of caches [L10 s26-s33]

- AMAT (average memory access time) = hit time + miss rate × miss penalty.
- Two levels: miss penalty of L1 = hit time of L2 + miss rate of L2 × miss penalty of L2. Use the **local** miss rate of L2 here.
- Local miss rate of L2 = L2 misses / L1 misses. Global miss rate of L2 = L2 misses / all memory references.

## 8. VLIW scheduling [L08, F2 P3]

- Each row of the table is one VLIW instruction = one cycle. Each column is one unit.
- The hardware does not check dependences. The schedule must be correct.
- An operation reads its source registers in its first cycle.
- An operation with latency L that starts in row r writes its result at the end of row r + L − 1. The first row that can read the result is row r + L.
- An operation in row r can read the **old** value of a register if the write occurs at the end of row r or later.
- Units are pipelined unless the statement says no: one new operation can start in each unit in each row.
- The branch is in the last row of the loop. The loop takes (rows per iteration) × (iterations) cycles.
- All operations of one iteration start in the rows of that iteration. A store must start in the last row or before it. It can complete after the last row. [F2 P3]
- The pointer update that the branch tests must be complete before the last row.
- After unrolling: change the pointer increments (for example 4 becomes 12) and change each offset to agree with the new position of the increment.

## 9. MESI coherence [L14 s9-s27, F1 P3, F2 P4]

States of a block in one cache: **M** (modified: only copy, dirty), **E** (exclusive: only copy, clean), **S** (shared: clean, other caches can have it), **I** (invalid).

| Access by this cache | Its state before | Bus broadcast? | Its state after | Other caches with this block |
|---|---|---|---|---|
| Load | M, E or S (hit) | No | no change | no change |
| Load | I, or a different tag (miss) | Yes (read request) | S if another cache has the block. E if no other cache has it | M, E or S becomes S |
| Store | M (hit) | No | M | (none have it) |
| Store | E (hit) | **No** | M | (none have it) |
| Store | S (hit) | Yes (upgrade / invalidate) | M | become I |
| Store | I, or a different tag (miss) | Yes (read for ownership) | M | become I |

More rules:

- A line in state I keeps its tag. The exam tables show the tag of an invalid line. [F1 P3, F2 P4]
- A cache with the block in M supplies the data on a read request from another cache, and memory gets the new data. [L14 s11]
- If a miss replaces a block in M, the cache writes the old block back to memory. Other caches do not change.
- If a cache replaces a block in S or E, other caches do not change. A cache in S stays in S, although it is now the only one with the block.
- A cache can have a block in S only if another cache had the block (not in I) when one of the two loaded it.
- With two processors, these states are not possible for the same block: M + M, M + E, M + S, E + E, E + S.
- All caches start with all lines in state I unless the statement gives a state.
- "This state cannot occur" answers are for a system that starts with all lines in I. If the exam gives a state table, do not test it. Apply the rules to the table as it is. (The table of F1 P3 has S with I for the same tag.)
- A read-for-ownership request from another cache that finds the block in M here: this cache supplies the block and goes to I. [L14 s10]

## 10. Sequential consistency [L15 s17, F1 P4]

- Keep the statements of each processor in program order.
- Interleave the statements of different processors in any way.
- A result is possible if at least one interleaving gives it.
- To show "possible", write one interleaving. To show "not possible", show that each order that gives the result breaks the program order of one processor.
- `while(C==0);` waits. The processor cannot go to the next statement until a different processor makes `C` non-zero.
- Each code line is one step. An `if` line and the line below it are two steps. A different processor can change a variable between the two steps, and also between a `while` test that passes and the next line.

## 11. Barrier and lock traces [L15 s10-s12, F2 P5]

- Write an interleaving as a list of `[Core: Line]` events. Example: `[C1: L1] [C2: L1] [C1: L2,L3,L4]`.
- Use `Work` for the code between two barrier calls: `[C1: Work]`.
- The lessons write `[C1: L9 waits]` when C1 is at line 9 and cannot pass now. The instructor key writes `[C1: L9]` for the two cases. Say in words which one you mean.
- A local variable (for example `localSense`) is private to each thread. All other variables are shared.
- To show a bug, give an interleaving that ends with all threads waiting forever, or with one thread leaving the barrier too early.

## 12. Disk timing and RAID [L12, F1 P5, F2 P6]

Disk geometry:

- Surfaces = 2 × platters. One head for each surface.
- A cylinder = all tracks at the same head position (one track on each surface).
- Capacity = surfaces × tracks per surface × sectors per track × bytes per sector.
- Time for one rotation = 60 s / RPM. Example: 12,000 RPM gives 5,000 µs. 6,000 RPM gives 10,000 µs.
- Time to read one sector = rotation time / sectors per track.

Access time to read one sector = seek time + rotational latency + transfer time (+ controller time and queue time, if given).

- **Worst case:** seek across all tracks (tracks − 1 moves) + one full rotation + one sector time. [F2 P6B]
- **Best case:** seek 0 + rotation wait 0 + one sector time.
- **Average rotational latency:** half a rotation. [L12 s5]

Best-case time to read a full disk [F2 P6D]:

- All heads read at the same time. One rotation reads one full cylinder.
- Read time = cylinders × rotation time.
- Seek time = (cylinders − 1) × time to move one cylinder.
- No rotational wait is added.

RAID:

| Level | What it does | Data capacity with N disks | Survives |
|---|---|---|---|
| RAID 0 | striping, no redundancy | N disks | nothing. One damaged sector loses data |
| RAID 1 | mirroring | N / 2 disks | loss of one disk of each pair |
| RAID 4 | block parity on one parity disk | N − 1 disks | loss of one disk |
| RAID 5 | block parity, distributed on all disks | N − 1 disks | loss of one disk |
| RAID 6 | two check blocks (P and Q) | N − 2 disks | loss of two disks |

- The sector error-detection code tells the array **which** sector is bad. Parity then rebuilds it.
- RAID 5 fails if two blocks of the **same stripe** (parity group) are lost. Two damaged sectors at the same position on two different disks cannot be recovered. [F1 P5G]
- RAID 5 survives the loss of all sectors of one disk. [F2 P6E]
- Parity is the XOR of the data blocks of the stripe. A lost block = XOR of all other blocks of the stripe (data and parity).
- Small write in RAID 4 or RAID 5: 2 reads (old data, old parity) and 2 writes (new data, new parity). New parity = old parity XOR old data XOR new data. In RAID 4 the one parity disk is the bottleneck. [L12 s19-s21]
- Disks in an array work in parallel. The best-case time to read a full RAID 0 array is the time to read one disk.
- RAID 5 best-case full read: the array reads only data. With 5 disks, 4/5 of the cylinders on each disk hold data (best case: one stripe unit = one cylinder). The heads must still move across all cylinders. [F2 P6D]

MTTF (mean time to failure), with P = probability that one disk fails in one hour [L12 s16-s22]:

- One disk: MTTF = 1 / P.
- RAID 0 with N disks: MTTF = 1 / (1 − (1 − P)^N). The array fails if one or more disks fail.
- RAID 1 with two disks: MTTF = 1 / P^2 (if a failed disk is replaced in the same hour).
- RAID 5 with N disks: the array survives zero failures or exactly one failure. MTTF = 1 / (1 − [(1 − P)^N + N × P × (1 − P)^(N−1)]). [L12 s22]
- Availability = MTTF / (MTTF + MTTR). MTTR = mean time to repair.

## 13. Known errors in the instructor answer keys

Use the method of the key. Do not copy these values.

| Where | The key says | Correct value | Reason |
|---|---|---|---|
| F2 P2C | 1025 − 250 = 769 | 1025 − 256 = 769 | The cache has 256 lines. The result 769 is correct. |
| F2 P3 | `LW R10, 8(R1)` | `LW R10, 8(R0)` | The third element of the first vector is at 8(R0). |
| F2 P3 | `SW R6, 12(R2)` | `SW R6, -12(R2)` | R2 already increased by 12. |
| F2 P4D | P1 gets tag 2 in state S | P1 gets tag 2 in state E | P0 does not have the block of 0x20. With strict MESI rules the target state of 4D cannot occur. This is my analysis, not the instructor's. |
| F2 P5 | "Implementation 1 is correct" | Implementation 1 also has one rare failing order (my analysis) | Its test of `cnt` (line 5) is outside the lock. On the exam, give the expected answer: the bug of Implementation 2. See `exams/sample-exam-solutions.md`. |
| F2 P6 | times in "ms" | microseconds | The numbers are in µs. |
| F2 P6C | no answer | 500,999,990 µs (my answer) | See `exams/sample-exam-solutions.md`. |
| MT P6C, row 7 | `ST 0x0000BCEC` is a hit ("tag B in set C still there") | miss (my answer) | `LD 0x0000ACEC` replaced that block in line C of the direct-mapped cache. Ask a TA if this matters to you. |
