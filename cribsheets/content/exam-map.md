# CS 4290 exam map: every sample-exam problem, sorted into problem types

This file classifies all problems of the three instructor sample exams.
Each crib-sheet writer reads the part for one lecture (section 3, `L01` to `L16`).

## 0. How to read this file

**Sources and trust.**

| Label | Exam | File | Instructor key? |
|---|---|---|---|
| `MT` | Sample Midterm (dated September 23, 2023) | `SampleExams/Exams/SampleMidterm.pdf` (+ `.tex`) | Yes, handwritten: `SampleExams/Exam Solutions/SampleMidtermSolutions.pdf` |
| `F1` | Sample Final 1 (no date) | `SampleExams/Exams/SampleFinal1.pdf` | **No.** All F1 answers here are my own. I checked each one (scripts and hand traces). They are marked "(no instructor key)". |
| `F2` | Sample Final 2 (dated April 13, 2024) | `SampleExams/Exams/Sample_Final_2.pdf` (+ `.tex`) | Yes, typed: `SampleExams/Exam Solutions/Sample_Final_2_Solutions.pdf` |

The exam headers say "CS 6290". These are the sample exams given for CS 4290.

**Abbreviations.** RS = reservation station. CDB = common data bus. ROB = reorder buffer. RAT = register alias table. TLB = translation lookaside buffer. VA / PA = virtual / physical address. VPN = virtual page number. PIPT / VIPT / VIVT = physically indexed physically tagged / virtually indexed physically tagged / virtually indexed virtually tagged. MESI = Modified, Exclusive, Shared, Invalid. LRU = least recently used. VLIW = very long instruction word. RAID = redundant array of independent disks. MTTF / MTTR = mean time to failure / to repair. SC = sequential consistency.

**IDs.** `MT P3b` = Sample Midterm, Problem 3, part B. `F1 P1.4` = Sample Final 1, Problem 1, numbered question 4. `F1 P3.2` = Sample Final 1, Problem 3, the second access. `F1 P5f1` and `F1 P5f2` = the two parts that the F1 exam both labels "(F)".

**Type IDs.** `T05.1` = problem type 1 of lecture 5. The full entry of a type is under its primary lecture. Other lectures have a short pointer.

**Variation labels.** "from exam" = a sample exam or key shows it. "derived" = it comes from the AI practice exams (`course/exams/practice-*.md`) or from my own reasoning. Derived items are possible, not certain.

**Key values.** When an instructor key has an error, this file gives the key value **and** the verified value. Section 6 lists all of them. Do not change a Solve rule to agree with a key error.

**Notation.** $C$ = cache size, $B$ = block (line) size, $A$ = associativity, $S$ = number of sets, $L$ = latency, $E$ = execute-begin cycle, $W$ = write-result cycle, $T_{rot}$ = time of one rotation.

---

## 1. Exam format facts

| Fact | Sample Midterm (MT) | Sample Final 1 (F1) | Sample Final 2 (F2) |
|---|---|---|---|
| Problems | 6 | 5 | 6 |
| Points per problem | P1 10, P2 15, P3 15, P4 20, P5 15, P6 25 | 10 each | P1 10, P2 15, P3 20, P4 25, P5 15, P6 15 |
| Total points | 100 | 50 | 100 |
| Time limit | not stated | not stated | not stated |
| Calculator, notes, units rule | not stated | not stated | not stated |
| Lectures tested | L01, L03, L05, L06, L07, L09, L10 | L05, L10 (L09), L14, L15, L12 | L10, L08, L14, L15, L12 |
| Key | handwritten | none | typed |

**Styles.**

- **MT:** calculation (P1, P2). Trace with a count or a rate (P3). Reverse a given Tomasulo timing table: fill a blank and "Explain:" (P4). Fill a Commit column, find the ROB size, describe 5 cycles (P5). Short answer "Why?", fill an address-breakdown table, fill a 9-row trace table in hex (P6).
- **F1:** short answers about a reservation-station snapshot, with two true/false items (P1). Short cache answers (P2). Coherence: "Does this access result in a bus broadcast? (Yes or No)" plus fill the new row of both caches, 5 accesses at 1+1 point (P3). "Is it possible ...? If yes, show the execution interleaving. If no, explain why not." (P4). Disk and RAID numbers and yes/no with "Explain your answer" (P5).
- **F2:** fill-in sentence with bit numbers (P1a), short calculation (P1b, P2). Write a VLIW schedule in a blank table and give the cycle count (P3). Shortest access sequence in a table "Processor 0 or 1? / Load or Store? / Address?" and "The following state cannot happen. Explain why" (P4). Write a failing interleaving as `[Core: Line]` events (P5). "Answer: \_ microseconds. Show your work:" (P6).

**Stated rules.**

- MT P5a: "these five points are given on an all-or-nothing basis (you get all 5 points if and only if all 5 commit times are correct)". The header of the same part says **[3 points]**. The exam has this conflict.
- F2 P4: "The minimum number of accesses is fewer than five. Space for five is provided just in case you need it."
- F2 P5: "you do not have to use the entire page, short answers are better". It gives the event notation: `[C1: L1], [C2: L1], [C1: L2,L3,L4], ... [C1: Work]`.
- F2 P6: "Show your work" on b, c, d, e. Answers are in microseconds and sectors.
- F1 P1: "Do not make any assumptions about the execution latencies of particular instructions."
- F2 P1: "The bits of an address are numbered from 0 (least significant bit) to 31 (or 55 for physical address)."

---

## 2. Problem inventory

### 2.1 Sample Midterm

| ID | Pts | Lecture(s) | Task (one line) | Type |
|---|---|---|---|---|
| MT P1 | 10 | L01 | Overall speedup when 50% / 30% / 20% of time get 10× / 6× / 2× faster. | T01.1 |
| MT P2a | 5 | L01 | Run time on Techium 4: 50 G ALU (CPI 1), 10 G memory (CPI 3), 40 G other (CPI 2), 2 GHz. | T01.2 |
| MT P2b | 7 | L01 | Run time on Techium 5: memory −50%, ALU +10%, 3 GHz. | T01.2 |
| MT P2c | 3 | L01 | Speedup of Techium 5 over Techium 4. | T01.2 |
| MT P3a | 5 | L03 | 1-bit predictor: number of mispredictions in the 2nd occurrence of N,T,N,T,T,N,T,T. | T03.1 |
| MT P3b | 5 | L03 | 2-bit saturating counter: misprediction rate in the 2nd occurrence. | T03.1 |
| MT P3c | 5 | L03 | Local history, 1 history bit, two 2-bit counters, all start 0: misprediction rate in the 2nd occurrence. | T03.1 |
| MT P4a | 2 | L05 | From the timing table: latency of the multiplier. | T05.1 |
| MT P4b | 3 | L05 | Is the multiplier pipelined? | T05.1 |
| MT P4c | 4 | L05 | Number of adder reservation stations. | T05.1 |
| MT P4d | 3 | L05 | Cycle in which I6 begins to execute. | T05.1 |
| MT P4e | 4 | L05 (L04) | Which register is the hidden "??" source of I7. | T05.1 |
| MT P4f | 4 | L05 | CDB priority between ADD and MUL. | T05.1 |
| MT P5a | 3 (text says 5, all-or-nothing) | L06 | Commit cycles of I1 to I5. | T06.1 |
| MT P5b | 4 | L06 | With 8 RS of each type I6 issues in cycle 9: size of the ROB. | T06.1 |
| MT P5c | 8 | L07 (L06) | I4 has an overflow when it executes in cycle 11: what occurs in cycles 12 to 16. | T07.1 |
| MT P6a | 5 | L10 (L09) | Can TLB and cache access overlap (PIPT cache)? Why? | T10.2 |
| MT P6b | 5 | L10, L09 | Address breakdown for cache (tag/index/offset) and for TLB (page number/offset). | T10.1, T09.1 |
| MT P6c | 15 | L10, L09 | 9 accesses from empty: hex breakdown, cache hit?, TLB hit?. | T10.3, T09.1 |

### 2.2 Sample Final 1 (no instructor key)

| ID | Pts | Lecture(s) | Task (one line) | Type |
|---|---|---|---|---|
| F1 P1.1 | 2 | L05 | From the RS snapshot: order in which the 3 instructions issued. | T05.2 |
| F1 P1.2 | 2 | L05 | What can we infer about X = number of instructions that execute now. | T05.2 |
| F1 P1.3 | 2 | L05 | Value and tag that MUL puts on the CDB. | T05.2 |
| F1 P1.4 | 2 | L05 | Value and tag that ADD puts on the CDB. | T05.2 |
| F1 P1.5 | 1 | L05 | T/F: one of the three was surely the last instruction issued. | T05.2 |
| F1 P1.6 | 1 | L05 | T/F: these possibly are not the last three instructions issued. | T05.2 |
| F1 P2a | 2 | L10 (L09) | 32 KB, 32-way, VIPT, 64-byte blocks, 4 KB pages: can translation overlap cache access? | T10.2 |
| F1 P2b | 2 | L10 | Number of tag comparisons for each access. | T10.1 |
| F1 P2c | 2 | L10 | Index for VA 0x00001234 (PA 0xFFFF1234). | T10.1 |
| F1 P2d | 2 | L10 | Tag for the same access. | T10.1 |
| F1 P2e | 2 | L10 | Main argument for a virtually-tagged cache. | T10.2 |
| F1 P3.1 | 1+1 | L14 | P0 SB 0xFFFFFCFF: bus broadcast? new row C in both caches. | T14.1 |
| F1 P3.2 | 1+1 | L14 | P1 SB 0xFFFFF5FF: bus broadcast? new row 5. | T14.1 |
| F1 P3.3 | 1+1 | L14 | P1 LB 0xFFFFF3FF: bus broadcast? new row 3. | T14.1 |
| F1 P3.4 | 1+1 | L14 | P0 "SB (load byte)" 0xFFFFFD00: bus broadcast? new row D. | T14.1 |
| F1 P3.5 | 1+1 | L14 | P0 "SB (load byte)" 0xFFFFF700: bus broadcast? new row 7. | T14.1 |
| F1 P4a | 2 | L15 (L13) | Sequential consistency: can P0 print "10 8 6"? | T15.1 |
| F1 P4b | 2 | L15 | Can P0 get stuck and print nothing? | T15.1 |
| F1 P4c | 2 | L15 | Can P0 print 3 as C? | T15.1 |
| F1 P4d | 2 | L15 | Can P0 print a C other than 3 or 6? | T15.1 |
| F1 P4e | 2 | L15 | Can P0 print a B other than 8? | T15.1 |
| F1 P5a | 1 | L12 | 6,000 RPM, 5 platters: number of heads. | T12.1 |
| F1 P5b | 2 | L12 | Worst-case time to read one sector. | T12.1 |
| F1 P5c | 2 | L12 | Best-case time to read the entire disk. | T12.2 |
| F1 P5d | 1 | L12 | RAID 0 of 2 disks: data capacity. | T12.3 |
| F1 P5e | 1 | L12 | RAID 0 of 2 disks: recover from one damaged sector? | T12.3 |
| F1 P5f1 | 1 | L12 | RAID 1: recover if one disk falls into a volcano? | T12.3 |
| F1 P5f2 | 1 | L12 | RAID 5 of 5 disks: data capacity. | T12.3 |
| F1 P5g | 1 | L12 | RAID 5 of 5 disks: can 2 damaged sectors make data unrecoverable? | T12.3 |

### 2.3 Sample Final 2

| ID | Pts | Lecture(s) | Task (one line) | Type |
|---|---|---|---|---|
| F2 P1a | 5 | L10 (L09) | 32 KB 8-way VIPT, 32-bit VA, 56-bit PA: fill the 3-step sentence (part, bits, which address, purpose). | T10.2 (uses T10.1) |
| F2 P1b | 5 | L10 | Metadata bits for each 32-byte block. | T10.4 |
| F2 P2a | 3 | L10 | Zero an array of 0x4000 bytes from PA 0x40fbfca8 (4 KB, 16-way, 16-byte lines): number of misses. | T10.5 |
| F2 P2b | 4 | L10 | First set with no empty line. | T10.5 |
| F2 P2c | 4 | L10 | Number of write-backs. | T10.5 |
| F2 P2d | 4 | L10 | Tag of the last line written back. | T10.5 |
| F2 P3 | 20 | L08 | VLIW: unroll 3 times, schedule, give the code and the total cycles. | T08.1 |
| F2 P4a | 3 | L14 | Shortest access sequence to P0 = S tag 1, P1 = S tag 1. | T14.2 |
| F2 P4b | 4 | L14 | Shortest sequence to P0 = I tag 1, P1 = M tag 1. | T14.2 |
| F2 P4c | 4 | L14 | Shortest sequence to P0 = I tag 1, P1 = E tag 1. | T14.2 |
| F2 P4d | 4 | L14 | Shortest sequence to P0 = S tag 1, P1 = S tag 2. | T14.2 |
| F2 P4e | 5 | L14 | "This state cannot happen. Explain why." (table not printed; from the key: P0 = S, P1 = I, same block). | T14.2 |
| F2 P4f | 5 | L14 | Same, second state (from the key: both caches I with the block). | T14.2 |
| F2 P5 | 15 | L15 | Sense-reversal barrier: show an interleaving that breaks Implementation 2. | T15.2 |
| F2 P6a | 2 | L12 | 12,000 RPM, 2 platters: number of heads. | T12.1 |
| F2 P6b | 3 | L12 | Worst-case time to read one sector. | T12.1 |
| F2 P6c | 3 | L12 | RAID 0 of 2 disks, full: best-case time to read all data. | T12.2 |
| F2 P6d | 3 | L12 | RAID 5 of 5 disks, full: best-case time to read all data. | T12.2 |
| F2 P6e | 4 | L12 | RAID 5 of 3 disks: maximum damaged sectors that still allow full recovery. | T12.3 |

---

## 3. Problem types, grouped by lecture

Count of types: L01 2, L02 0, L03 1, L04 0, L05 2, L06 1, L07 1, L08 1, L09 1, L10 5, L11 0, L12 3, L13 0, L14 2, L15 2, L16 0. Total 21.

---

### L01 Intro, Trends, Metrics

#### T01.1 Amdahl speedup with more than one improved part

- **Where:** MT P1.
- **Look for:** "spends X% of its time on ...", "N times as fast", "overall speedup". Find each fraction $F_i$ of the **old** time and each local speedup $S_i$. Check that the fractions add to 1 ("everything else" is a part too).
- **Solve:**
  1. List each part: $F_i$ (fraction of old time) and $S_i$ (its speedup). A part that does not change has $S_i = 1$.
  2. $T_{new}/T_{old} = \sum_i F_i / S_i$.
  3. $\text{Speedup} = 1 / \sum_i (F_i / S_i)$.
  4. One improved part only: $\text{Speedup} = 1 / ((1-F) + F/S)$.
- **Keep in mind / traps:**
  - $F$ is a fraction of **time**, not of instructions.
  - "Twice as fast" means $S = 2$, so time is divided by 2.
  - Do not add or average the speedups. $(10+6+2)/3 = 6$ is wrong.
  - The key accepts the Amdahl form or the $T_{new} = \dots \times T_{old}$ form. Both give the full answer.
- **Compact worked example (MT P1, key):** graphics 0.5 at 10×, physics 0.3 at 6×, rest 0.2 at 2×.
  $\text{Speedup} = 1 / (0.5/10 + 0.3/6 + 0.2/2) = 1 / (0.05 + 0.05 + 0.10) = 1/0.2 = \mathbf{5}$.
- **Likely variations:**
  - Reverse: find the $S_i$ that is necessary for a target overall speedup (derived).
  - Parallel program: $F$ = parallel fraction, $S$ = number of cores; maximum $= 1/(1-F)$ (derived, from practice final C P1).
  - Only one part improves (derived).

#### T01.2 Iron Law execution time with instruction classes

- **Where:** MT P2a, P2b, P2c.
- **Look for:** instruction counts (or mix) for each class, CPI for each class, clock frequency, and an ISA change that scales some class counts.
- **Solve:**
  1. Cycles $= \sum_i IC_i \times CPI_i$.
  2. Time $=$ cycles $/$ frequency (or $\times$ cycle time). $1\ \text{GHz} = 10^9$ cycles/s.
  3. For the new design, first apply the changes to each $IC_i$ ("reduces by 50%" means $\times 0.5$; "increases by 10%" means $\times 1.1$). Keep the CPIs that the statement says do not change.
  4. Speedup $= T_{old} / T_{new}$.
- **Keep in mind / traps:**
  - Change the counts, not the CPI, when the ISA changes the counts.
  - Use the frequency of each processor for its own time.
  - Give units (seconds) for times. Speedup has no unit.
- **Compact worked example (MT P2, key):**
  - a) $(50\cdot 1 + 10\cdot 3 + 40\cdot 2)\times 10^9 = 160\times 10^9$ cycles. $160\times10^9 / (2\times10^9) = \mathbf{80\ s}$.
  - b) ALU $55$ G, memory $5$ G, other $40$ G. $(55 + 15 + 80)\times10^9 = 150\times10^9$ cycles. $150\times10^9/(3\times10^9) = \mathbf{50\ s}$.
  - c) $80/50 = \mathbf{1.6}$.
- **Likely variations:**
  - Give the mix as percentages and ask for average CPI (derived).
  - Frequency and CPI change together; ask if the new design is better (derived, practice final C P1c: $1.2/2\ \text{GHz} = 0.6$ ns vs. $1.6/2.5\ \text{GHz} = 0.64$ ns per instruction, so speedup $0.9375$, worse).
  - Mean of ratios = geometric mean; mean of rates = harmonic mean (derived, from `01-CONVENTIONS.md` L01 notes).

---

### L02 Pipelining Review

No sample-exam problem. Problem types must come from slide examples.

---

### L03 Branch Prediction and Predication

#### T03.1 Branch predictor trace on a repeating pattern

- **Where:** MT P3a (1-bit), P3b (2-bit counter), P3c (local history, 1 bit, two 2-bit counters).
- **Look for:** a repeating outcome pattern, the predictor type, the start state ("all 0"), and the phrase "in the second occurrence". Note if the question asks for a **count** or a **rate**.
- **Solve:**
  1. Write the pattern. Write a row "state before", a row "prediction", a row "correct?".
  2. Run the **first** occurrence only to train. Keep the end state.
  3. Run the **second** occurrence. Count the mispredictions there only.
  4. 1-bit: prediction = last outcome of this branch.
  5. 2-bit counter: states 0 to 3. 0 and 1 predict N. 2 and 3 predict T. T adds 1 (max 3). N subtracts 1 (min 0).
  6. Local history with $k$ bits: $2^k$ counters. The last $k$ outcomes select one counter. Predict with it. Update **only that counter**. Then shift the outcome into the history.
  7. Rate = mispredictions / 8 (or / pattern length).
- **Keep in mind / traps:**
  - Use the state at the end of occurrence 1, not the start state, for occurrence 2.
  - Do not update the counter that was not used.
  - A asked for a count (6). B and C asked for a rate. The key writes "3 mispreds" and "2 mispreds" for B and C. Write the rate also: $3/8 = 37.5\%$ and $2/8 = 25\%$.
  - The 2-bit end state does not depend on the start state here. The key says "even if it started out with 0".
- **Compact worked example (MT P3, key; I re-simulated it with a script):** pattern N T N T T N T T.
  - a) 1-bit: occurrence 1 ends with T. Predictions T N T N T T N T vs. outcomes N T N T T N T T. **6 mispredictions.**
  - b) 2-bit: occurrence 1 goes $0\to0\to1\to0\to1\to2\to1\to2\to3$. Occurrence 2 starts at 3. It always predicts T. Misses at the three N. **3/8 = 37.5%.**
  - c) Local, state (history, $c_0$, $c_1$): occurrence 1 ends at $(1, 3, 1)$. In occurrence 2, $c_0$ (after N) always predicts T and is always correct. $c_1$ (after T) sees N, N, T, N, T in a sequence it cannot learn. It misses outcomes 5 and 8. **2/8 = 25%.**
- **Likely variations:**
  - Different pattern; 2 history bits with 4 counters (derived).
  - Global history or a pattern with two branches (derived).
  - CPI effect: $CPI = CPI_{base} + f_{branch} \times \text{mispred rate} \times \text{penalty}$ (derived; check the L03 slides).
  - "Why is the local predictor better for this pattern?" (derived, practice midterm A P3).

---

### L04 ILP

No sample-exam problem has ILP as its main topic. Problem types must come from slide examples.
Pointer: dependence reasoning (RAW through a register) is used in T05.1 (MT P4e).

---

### L05 Tomasulo

#### T05.1 Tomasulo timing table: find the hidden parameters

- **Where:** MT P4a to P4f. (The same table is used again in MT P5, see T06.1.)
- **Look for:** a table with columns Fetch, Decode, Issue, Execute (cycle in which execution **begins**), Write Result. Some cells are "??". Questions: latency, pipelined?, number of RS, begin cycle, hidden register, CDB priority. Note: "single-issue", "one CDB, broadcast takes an entire cycle", "one adder and one multiplier, each with its own RS".
- **Solve (the rules; from `01-CONVENTIONS.md` section 4, all agree with the MT key):**
  1. Issue: one instruction per cycle, in program order. Issue $\ge$ Decode + 1. Issue needs a free RS of the correct type. If none is free, this instruction and all later ones wait.
  2. An RS stays busy until the Write Result cycle $W$ of its instruction. A waiting instruction can issue in $W+1$.
  3. Execute begins $\ge$ Issue + 1, and $\ge W_{producer} + 1$ for each source operand.
  4. A unit that is not pipelined is busy from $E$ to $E+L-1$. The next instruction can begin in $E+L$.
  5. Write Result $= E + L$ if the CDB is free. One broadcast per cycle. The loser waits one cycle. A delayed broadcast does not keep the unit busy.
  6. **Reverse questions:**
     - Latency $L = W - E$ for an instruction with no CDB conflict.
     - Not pipelined: a ready instruction waited until $E_{prev} + L$ of the previous instruction on the same unit.
     - Number of RS: find an issue that is later than Decode + 1. Count the instructions of that type that hold an RS in the cycle before that issue. Check that one fewer RS gives a contradiction.
     - Hidden source "??": it is the register whose producer broadcasts in cycle $E - 1$ of the consumer.
     - CDB priority: find two instructions that both want the same $E + L$ cycle. The one that writes in that cycle has priority.
- **Keep in mind / traps:**
  - "Execute" is the **begin** cycle, not the end cycle.
  - Adder latency here is 1 ($W = E + 1$).
  - A consumer can begin in $W_{producer} + 1$, not in $W_{producer}$.
  - The RS is free in $W + 1$ (issue in $W+1$). (With a ROB, an entry freed by commit in cycle $C$ can be used in cycle $C$. See T06.1. These two rules come from the keys.)
  - Explain each answer with cycle numbers. The key does this for each blank.
- **Compact worked example (MT P4, key).** Full table (I6 cells and the "??" found):

  | | Instr. | F | D | Is | Ex | WR | Why |
  |---|---|---|---|---|---|---|---|
  | I1 | MUL R1,R2,R2 | 1 | 2 | 3 | 4 | 8 | $4+4$ |
  | I2 | ADD R1,R1,R2 | 2 | 3 | 4 | 9 | 10 | waits I1 ($W=8$) |
  | I3 | MUL R2,R2,R3 | 3 | 4 | 5 | 8 | 13 | MUL busy 4–7; wants CDB 12, loses to I4 |
  | I4 | ADD R3,R1,R1 | 4 | 5 | 6 | 11 | 12 | waits I2 ($W=10$) |
  | I5 | MUL R1,R1,R1 | 5 | 6 | 7 | 12 | 16 | MUL busy 8–11 |
  | I6 | ADD R2,R3,R4 | 6 | 7 | 11 | **13** | **14** | no adder RS until I2 frees it (10); waits I4 ($W=12$) |
  | I7 | ADD R1,R5,**R1** | 7 | 8 | 13 | 17 | 18 | RS free after I4 (12); waits I5 ($W=16$) |

  - a) **4**: I1 executes 4, 5, 6, 7 and broadcasts in 8.
  - b) **No**: I3 has no dependence and could begin in 6. It begins in 8, when I1 leaves the multiplier.
  - c) **2**: I6 could issue in 8 but issues in 11. I2 and I4 held the two adder RS. I2 writes in 10.
  - d) **13**: I6 needs R3 from I4, broadcast in 12. The adder is free.
  - e) **R1**: I7 issues in 13 but begins in 17. Only I5 broadcasts in 16. I5 writes R1.
  - f) **ADD**: I3 (exec 8–11) and I4 (exec 11) both want the CDB in 12. I4 gets it. I3 writes in 13.
- **Likely variations:**
  - Forward version: fill the Issue/Execute/Write columns from given latencies and RS counts (derived, practice midterm A P4g, practice final B P1).
  - Ask for the adder latency too, or the **minimum** number of RS that agrees with the table (derived).
  - Combined with a ROB (Commit column): from exam (MT P5). See T06.1.

#### T05.2 Reservation-station snapshot reasoning

- **Where:** F1 P1.1 to P1.6.
- **Look for:** a table of RS with Busy, Op, $V_j$, $V_k$, $Q_j$, $Q_k$. "Any instruction can use any RS." "Do not make any assumptions about the execution latencies."
- **Solve:**
  1. Draw an arrow from each consumer to each RS in its $Q$ fields. A $Q$ field names a producer that issued **earlier** and has not broadcast yet.
  2. Issue order: producers first. Topological order of the arrows.
  3. Only an RS with both $V$ fields full (no $Q$) can execute now. Each RS with a $Q$ cannot execute.
  4. Value to broadcast: compute from $V$ values and the values of the producers. Tag = the name of the RS of the instruction.
  5. "Was the last issued instruction one of these?" If all RS stay busy from the issue of the youngest one until now, no later instruction could issue.
  6. "Could another instruction have issued between them?" Yes if an instruction could issue, complete, and free its RS while the older ones still wait (latencies unknown).
- **Keep in mind / traps:**
  - The tag on the CDB is the RS name (RS0, RS1, ...), not the destination register.
  - The order of the operands matters for SUB. $V_j$ is the first operand.
  - "Executing" includes only an instruction with all its operands.
- **Compact worked example (F1 P1, my answers, no instructor key):** RS0 = MUL, $Q_j$ = RS1, $Q_k$ = RS2. RS1 = ADD, $V_j = 3$, $Q_k$ = RS2. RS2 = SUB, $V_j = 10$, $V_k = 7$.
  - 1) **SUB, ADD, MUL.** ADD waits for RS2. MUL waits for RS1 and RS2.
  - 2) **X is 0 or 1** (at most 1). Only SUB has its operands. It executes now or it will begin soon.
  - 3) SUB $= 10-7 = 3$. ADD $= 3+3 = 6$. **MUL: value $6\times 3 = 18$, tag RS0.**
  - 4) **ADD: value 6, tag RS1.**
  - 5) **True.** All 3 RS have been busy since MUL issued (it still waits for RS1 and RS2). No later instruction could issue.
  - 6) **True.** Example: SUB issues; X issues into RS1, completes and frees RS1 while SUB still executes; then ADD and MUL issue. The last three issued are X, ADD, MUL.
- **Likely variations:**
  - Give a RAT (register alias table) too; ask what changes when a new instruction issues or when a result is broadcast (derived, practice final C P2).
  - Ask if the register file takes the value (only if the RAT still names this RS) (derived).

---

### L06 ROB

#### T06.1 ROB commit cycles and ROB size from a timing table

- **Where:** MT P5a, P5b.
- **Look for:** the Tomasulo table of T05.1 plus a Commit column. "Size of the ROB?" with a changed issue cycle when there are many RS.
- **Solve:**
  1. Commit $C_i = \max(W_i + 1,\ C_{i-1} + 1)$. In program order, one per cycle.
  2. Issue also needs a free ROB entry. An entry is held from Issue to Commit.
  3. ROB size: find the instruction whose issue is late and has no RS reason. In the cycle in which it could first issue, count the instructions that issued and did not commit yet. That count = ROB size.
  4. Check: an entry freed by a commit in cycle $C$ is used by an issue in the same cycle $C$ (key, MT P5b).
- **Keep in mind / traps:**
  - Commit is at least one cycle after Write Result.
  - An instruction that writes early (I4, $W=12$) still waits for older ones (I3 commits 14, so I4 commits 15).
  - MT P5a is all-or-nothing in the text. One wrong value loses all points.
- **Compact worked example (MT P5, key):**
  - Write Result (from the T05.1 table): I1 8, I2 10, I3 13, I4 12, I5 16, I6 14, I7 18.
  - a) Commit: I1 **9**, I2 **11**, I3 **14**, I4 **15**, I5 **17** (and I6 18, I7 19, also in the key). I4 writes in 12 but waits for I3 (commit 14).
  - b) **5 entries.** With 8 RS, I6 could issue in 8. In cycle 8 the ROB holds I1 to I5 (no commit yet). I1 commits in 9, and I6 issues in 9.
- **Likely variations:**
  - Fill the Commit column of a new table (derived, practice midterm A P5a, practice final B P1).
  - ROB size from a different stall (derived).
  - Exceptions and flush: see T07.1 (from exam).

Pointer: MT P5c (exception with a ROB) is T07.1 under L07.

---

### L07 Exceptions (and memory disambiguation)

#### T07.1 Precise exception in a ROB processor, cycle by cycle

- **Where:** MT P5c.
- **Look for:** "instead of completing normally, Ix detects an ... exception when it executes (in cycle N). What happens in the next k cycles".
- **Solve:**
  1. The fault is a result. The instruction writes its result in its normal $W$ cycle, marked "exception", not a value.
  2. Until the faulting instruction is at the head of the ROB, all goes on as normal. Dependents can execute with the bad value.
  3. In its normal commit cycle, the processor does not commit it. It flushes this instruction and all younger instructions (ROB and RS).
  4. Next cycle: fetch the first instruction of the exception handler. ROB and RS are empty.
  5. Older instructions commit normally before that.
- **Keep in mind / traps:**
  - Do not act on the exception in the execute cycle. That is the main point of the question.
  - Give the cycle numbers from the commit column (T06.1).
  - The faulting instruction is flushed too. It does not commit.
- **Compact worked example (MT P5c, key):** I4 overflow in cycle 11. Normal commit of I4 = 15.
  - Cycle 12: I4 writes its result normally; the result is "overflow", not a value.
  - Cycle 13: same as with no overflow, but I6 begins to execute with "overflow" as its R3 operand.
  - Cycle 14: same as with no overflow (I3 commits).
  - Cycle 15: I4 tries to commit. The overflow is acted on now. I4 does not commit. Flush I4, I5, I6, I7.
  - Cycle 16: fetch the first instruction of the overflow handler. All RS and the ROB are empty.
- **Likely variations:**
  - Exception on a different instruction, or a branch misprediction (same flush at commit) (derived).
  - "Which instructions changed the architectural registers?" = those that committed before the flush (derived, practice midterm A P5c).
  - Memory disambiguation (load/store ordering) has no sample problem; it must come from slide examples.

---

### L08 Compiler ILP (VLIW, loop unrolling, scheduling)

#### T08.1 VLIW loop unrolling and scheduling

- **Where:** F2 P3.
- **Look for:** a VLIW table (columns = units, rows = cycles), unit latencies, "the processor does not check for dependences", "reads its source registers in the first cycle", "writes its result registers in the last cycle", an unroll factor, a loop count.
- **Solve:**
  1. From the statement: an operation with latency $L$ in row $r$ writes at the end of row $r+L-1$. The first row that can use the result is $r+L$. (F2: load in row $r$ → use in $r+6$; arithmetic → $r+2$.)
  2. Unroll $k$ times. Give each copy new registers. Change each pointer increment from $4$ to $4k$. Give each copy its offset ($0, 4, 8, \dots$).
  3. Put the loads first, one per row in the one LD/ST unit. Loads and stores share this unit.
  4. Put each ADD in the first row where its last load is ready. Put each store in the first row where its ADD is ready (ADD row + 2), and where the LD/ST unit is free.
  5. Pointer updates: an ADDI can be in the same row as the last load that reads the old pointer (reads occur in the first cycle). If the store pointer is increased early, use negative offsets in the stores.
  6. Put the branch in the last row. Its register must be updated by then.
  7. Total cycles $=$ rows per iteration $\times$ iterations after unrolling.
  8. Prove the minimum: the last load row + load latency + ADD latency = the last store row.
- **Keep in mind / traps:**
  - Two loads per element and one LD/ST unit: 6 loads take rows 1–6.
  - The store can be in the last row. It completes after the loop row (the original code also does this).
  - Offsets must agree with where the ADDI is. The key has two typing errors here (see the example).
  - The statement does not say that the units are pipelined. The key puts loads in sequential rows, so it treats the LD/ST unit as pipelined.
- **Compact worked example (F2 P3, key with its typing errors corrected):** original: 10 rows × 60 = 600 cycles. Unroll 3 → 20 iterations.

  | Row | Branch | LD/ST | Arith 1 |
  |---|---|---|---|
  | 1 | | LW R4, 0(R0) | ADDI R2, R2, 12 |
  | 2 | | LW R5, 0(R1) | |
  | 3 | | LW R7, 4(R0) | |
  | 4 | | LW R8, 4(R1) | |
  | 5 | | LW R10, 8(R0) | ADDI R0, R0, 12 |
  | 6 | | LW R11, 8(R1) | ADDI R1, R1, 12 |
  | 7 | | | |
  | 8 | | | ADD R6, R4, R5 |
  | 9 | | | |
  | 10 | | SW R6, -12(R2) | ADD R9, R7, R8 |
  | 11 | | | |
  | 12 | | SW R9, -8(R2) | ADD R12, R10, R11 |
  | 13 | | | |
  | 14 | BNE R2, R3, Loop | SW R12, -4(R2) | |

  Answer: $14 \times 20 =$ **280 cycles**. The key prints `LW R10, 8(R1)` in row 5 and `SW R6, 12(R2)` in row 10. The correct operands are `8(R0)` and `-12(R2)`. Arith unit 2 is not used.
- **Likely variations:**
  - Different latencies or unroll factor; a loop with a MUL or one array (derived, practice final A P3, practice midterm A P6).
  - Ask for the speedup over the original: $600/280 \approx 2.14$ (derived).
  - "Why can more arithmetic units not help?" Answer: the one LD/ST unit and the load latency set the minimum (derived).
  - Software pipelining (derived; check the L08 slides).

---

### L09 Virtual Memory

#### T09.1 TLB address breakdown and TLB hit trace

- **Where:** MT P6b (TLB table), MT P6c (TLB columns). The full trace type is T10.3 under L10.
- **Look for:** page size, TLB size and organization ("fully associative, 8-entry, LRU"), address width.
- **Solve:**
  1. Page offset bits $= \log_2(\text{page size})$. 4 KB → 12 bits (11 through 0).
  2. Virtual page number (VPN) = all upper bits (31 through 12). In hex, a 4 KB page gives VPN = the upper 5 hex digits, offset = the lower 3 hex digits.
  3. Trace: a TLB hit if the VPN is in the TLB. On a miss, insert the VPN (evict the LRU entry if the TLB is full).
- **Keep in mind / traps:**
  - The TLB uses page bits. The cache uses block bits. Do not mix them.
  - In MT P6c the trace gives only one address per access. Use it as the virtual and the physical address.
  - The TLB is large here (8 entries, only 2 pages used), so it never evicts.
- **Compact worked example (MT P6b/c, key for rows 1–7; rows 8–9 are my own, the key does not show them):** VPN = bits 31–12, page offset = bits 11–0. `LD 0x0000ABFD` → VPN `0000A`, offset `BFD`, miss. TLB hits for the 9 accesses: **N Y Y N Y Y Y Y Y** (misses only on the first touch of pages `0000A` and `0000B`).
- **Likely variations:**
  - TLB reach = entries × page size (derived, practice final B P3d).
  - Page-table size: flat = $2^{\text{VPN bits}} \times$ PTE size; two-level tables (derived, practice final B P3).
  - TLB with a small number of entries so that LRU evicts (derived).

Pointers: the overlap question "can TLB and cache access overlap?" (MT P6a, F1 P2a) is T10.2 under L10. The L10 slides hold PIPT/VIVT/VIPT.

---

### L10 Caches

#### T10.1 Cache address breakdown (tag, index, offset)

- **Where:** MT P6b, F1 P2b, F1 P2c, F1 P2d; used in F2 P1a, F2 P2, F1 P3, F2 P4.
- **Look for:** cache size $C$, block size $B$, associativity $A$ ("direct-mapped" = 1, "fully associative" = 1 set), address widths (virtual and physical can differ).
- **Solve:**
  1. Lines $= C / B$. Sets $S = \text{lines} / A$.
  2. Offset bits $= \log_2 B$ (lowest bits). Index bits $= \log_2 S$ (next bits). Tag = all remaining upper bits.
  3. For a physically tagged cache, the tag uses the **physical** address width.
  4. Index of an address $= (\text{addr} \gg \text{offset bits}) \bmod S$. Tag $= \text{addr} \gg (\text{offset bits} + \text{index bits})$.
  5. Tag comparisons per access $= A$ (fully associative: number of lines).
- **Keep in mind / traps:**
  - "32-way" means 32 lines in each set, not 32 sets.
  - Each address bit is in exactly one of tag, index, offset. So in F1 P2d the tag is the PA shifted right by 10, **not** the physical page number `0xFFFF1`.
  - Write the bit ranges as "31 through 12", "11 through 8", "7 through 0".
- **Compact worked examples:**
  - MT P6b (key): 4 KB / 256 B = 16 lines, direct-mapped → 16 sets. **Tag 31–12, index 11–8, offset 7–0.**
  - F1 P2 (no instructor key): 32 KB / 64 B = 512 lines; 512 / 32 = 16 sets. Offset 5–0, index 9–6, tag 31–10 (22 bits). b) **32 comparisons.** c) `0x1234` $\gg 6 = $ `0x48`; `0x48` mod 16 = **8**. d) `0xFFFF1234` $\gg 10 =$ **`0x3FFFC4`**.
  - F2 P1 (key): 32 KB / 32 B = 1024 lines; 1024 / 8 = 128 sets. Offset 4–0, index 11–5, tag 55–12 (44 bits).
- **Likely variations:**
  - Give the VA and the PA and ask for index and tag (derived, practice final A P1c).
  - Minimum associativity that keeps a VIPT cache free of aliasing: $C / A \le$ page size (derived, practice final A P1d).

#### T10.2 PIPT / VIPT / VIVT: overlap, access order, virtual tags

- **Where:** MT P6a, F1 P2a, F1 P2e, F2 P1a.
- **Look for:** "physically indexed", "virtually indexed", "physically/virtually tagged", page size, "Can ... be overlapped? Why?", "different parts of the virtual and physical address are used at different times".
- **Solve:**
  1. Overlap is possible only if the index comes from the virtual address. PIPT → **No** (the TLB must give the physical address first).
  2. VIPT → **Yes**: read the set with the VA index while the TLB translates. Compare tags with the physical tag at the end.
  3. A VIPT cache has no aliasing problem if index + offset bits are inside the page offset: $C / A \le$ page size.
  4. VIPT access order (F2 key sentence): first the **index** from the **virtual** address selects the set; second the **tag** from the **physical** address finds the matching line; finally the **offset** selects the byte.
  5. Virtually tagged (VIVT): a hit needs no TLB access → lower hit time (and less energy). Cost: aliasing and flushes on context switch.
- **Keep in mind / traps:**
  - MT P6a: the key says No (physically indexed), and adds "But note that it could be virtually indexed if we wanted!" ($4\ \text{KB} / 1 = 4\ \text{KB} \le$ page size). Write the two points.
  - In F2 P1a the key uses "physical address" for the offset. The offset bits are the same in the VA and the PA.
  - F2 P1 does not give a page size. Do not invent one; the key does not need it.
- **Compact worked examples:**
  - MT P6a (key): **No.** The cache is physically indexed. (It could be virtually indexed, because $C/A = 4\ \text{KB}$ = page size.)
  - F1 P2a (no instructor key): **Yes.** It is virtually indexed, and index + offset (bits 9–0) are inside the 12-bit page offset.
  - F1 P2e (no instructor key): a hit does not need the TLB, so the hit is faster.
  - F2 P1a (key): "First, we use the **index** (bits **5** through **11**) from the **virtual** address to **find which set to look at**. Second, we use the **tag** (bits **12** through **55**) from the **physical** address to **check if any block in the set has a matching tag**. Finally, we use the **offset** (bits **0** through **4**) from the **physical** address to **get the right byte in the block**."
- **Likely variations:**
  - VIPT cache that is too large for the page (aliasing); fix with more ways or larger pages (derived).
  - VIVT problems: aliasing (synonyms), flush on context switch, process IDs (derived).

#### T10.3 Cache + TLB access trace (hit/miss table)

- **Where:** MT P6c.
- **Look for:** a list of LD/ST with hex addresses, "both start out empty", columns "Address breakdown" and "Hit?" for cache and TLB. Write policy (write-back, write-allocate).
- **Solve:**
  1. Do the breakdown (T10.1, T09.1) for each address. Write each part in hex.
  2. Keep a table: for each set, the tag(s) in it, the dirty bit, the LRU order.
  3. Hit if the set holds the tag. Else miss: put the block in (evict the LRU line of the set; write back if it is dirty).
  4. A store hit or a store miss (write-allocate) makes the line dirty.
  5. Do the TLB columns at the same time (T09.1).
- **Keep in mind / traps:**
  - Direct-mapped: one line per set. A different tag in the same set always evicts.
  - A load miss also allocates.
  - The key marks the reason of a miss: "(tag)" = conflict with a different tag, "(set C)" = empty set.
- **Compact worked example (MT P6c).** 16 sets, offset 8 bits.

  | Access | Tag | Idx | Off | Cache hit? | VPN | Pg off | TLB hit? |
  |---|---|---|---|---|---|---|---|
  | LD 0x0000ABFD | 0000A | B | FD | N | 0000A | BFD | N |
  | ST 0x0000ABFC | 0000A | B | FC | Y | 0000A | BFC | Y |
  | ST 0x0000AB7C | 0000A | B | 7C | Y | 0000A | B7C | Y |
  | LD 0x0000BBEC | 0000B | B | EC | N (tag) | 0000B | BEC | N |
  | LD 0x0000BCEC | 0000B | C | EC | N (set empty) | 0000B | CEC | Y |
  | LD 0x0000ACEC | 0000A | C | EC | N (tag) | 0000A | CEC | Y |
  | ST 0x0000BCEC | 0000B | C | EC | **key: Y; verified: N** | 0000B | CEC | Y |
  | LD 0x0000ACEC | 0000A | C | EC | N (no key) | 0000A | CEC | Y |
  | ST 0x0000BCEC | 0000B | C | EC | N (no key) | 0000B | CEC | Y |

  Row 7: the key writes "Y" with the note "tag B in set C still there". But row 6 (`LD 0x0000ACEC`, a miss) replaced the tag-B block in the one line of set C. With the direct-mapped rule, row 7 is a **miss**. A script gives the same result. The key table has only 7 rows, so rows 8 and 9 have no key. (Write-backs, not asked: 2, at row 4 and row 8.)
- **Likely variations:**
  - Set-associative cache with LRU; count write-backs (derived, practice final B P2).
  - Separate VA and PA through a page table (derived).

#### T10.4 Metadata bits for each cache line

- **Where:** F2 P1b.
- **Look for:** "extra bits (metadata)", write policy, replacement policy, associativity, physical address width.
- **Solve:**
  1. Valid: 1 bit.
  2. Dirty: 1 bit if write-back (0 if write-through).
  3. LRU: $\log_2 A$ bits per line (key convention).
  4. Tag: tag bits from T10.1.
  5. Per line = sum. Total = per line × number of lines.
- **Keep in mind / traps:**
  - Use the physical address width for the tag of a physically tagged cache (56 bits here).
  - The question asks "for each block". The key also gives the total. Write the two.
- **Compact worked example (F2 P1b, key):** V 1 + D 1 + LRU 3 + tag 44 = **49 bits per line**; $49 \times 1024 =$ **50,176 bits**.
- **Likely variations:**
  - Direct-mapped (no LRU bits), write-through (no dirty bit) (derived).
  - A coherent cache: state bits (2 for MESI) in place of valid and dirty (derived).

#### T10.5 Sequential array sweep: misses, first full set, write-backs, last tag

- **Where:** F2 P2a, P2b, P2c, P2d.
- **Look for:** an array start address, its length, element size, "from first to last", "without accessing any other memory locations", cache geometry, write-back + write-allocate, LRU.
- **Solve:**
  1. Geometry: offset and index bits (T10.1). Sets $S$, ways $A$, lines $= S \cdot A$.
  2. First block address = start rounded down to $B$. Last block = (start + length − 1) rounded down. Blocks $N = (\text{last} - \text{first})/B + 1$.
  3. Misses = $N$ (each block is new; the other elements in a block hit).
  4. Set of block $i$ (0-based) = (first index + $i$) mod $S$. Each set fills after $A$ blocks. The first set to fill is the set of the first block.
  5. All written blocks are dirty. Write-backs $= N - S\cdot A$ (if $N > S \cdot A$).
  6. Last write-back: the last miss (block $N$) evicts block number $N - S\cdot A$ (1-based) of the same set. Its address = first block $+ (N - S\cdot A - 1)\cdot B$. Tag = that address $\gg$ (offset + index bits).
- **Keep in mind / traps:**
  - A start in the middle of a block adds one block: $0\text{x}4000 / 16 = 0\text{x}400$ blocks, plus 1 = $0\text{x}401 = 1025$.
  - "Set 10" in the key is decimal 10 = `0xA`.
  - "Pages are 1MB" does not change the answer. The array is in one page.
  - The key has typing errors in C and D (section 6). Its final values are correct.
- **Compact worked example (F2 P2, key; I checked with a script):** 4 KB, 16-way, 16-byte lines → 256 lines, 16 sets, offset 4, index 4, tag = addr $\gg 8$. First block `0x40fbfca0` (index `0xA`).
  - a) **1025 misses.**
  - b) **Set 10 (0xA).** It is the first set to get its 16th block (block 241).
  - c) $1025 - 256 =$ **769 write-backs.**
  - d) Last write-back = block 769: `0x40fbfca0` + $768 \times$ `0x10` = `0x40fbfca0` + `0x3000` = `0x40fc2ca0`. **Tag `0x40fc2c`.**
- **Likely variations:**
  - Read pass then write pass; count misses of each pass; 3 Cs; smallest cache with no misses in pass 2 (derived, practice final C P3).
  - Read-modify-write of each element: misses and hits (derived, practice final A P2).
  - Different start offset or element size (derived).

---

### L11 Memory (DRAM)

No sample-exam problem. Problem types must come from slide examples.

---

### L12 Storage (disks, RAID)

Common data: $T_{rot} = 60\ \text{s} / \text{RPM}$. $T_{sec} = T_{rot} / \text{sectors per track}$. $t_{move}$ = time to move one cylinder. Cylinders $C_{yl}$ = tracks per surface. Heads = surfaces = $2 \times$ platters. Work in microseconds (µs).

#### T12.1 Disk geometry and single-sector access time

- **Where:** F1 P5a, F1 P5b, F2 P6a, F2 P6b.
- **Look for:** RPM, platters, tracks per surface, sectors per track, bytes per sector, head move speed, "controller is very fast", "worst-case time to read a sector".
- **Solve:**
  1. Heads $= 2 \times$ platters.
  2. Worst case $= (C_{yl} - 1)\, t_{move} + T_{rot} + T_{sec}$ (full seek + full rotation + read the sector).
  3. Best case $= T_{sec}$.
  4. Average rotational latency $= T_{rot}/2$ (L12 slides).
- **Keep in mind / traps:**
  - Seek across $C_{yl} - 1$ moves (99,999), not $C_{yl}$.
  - The 128-bit error-detection code per sector does not change the times or the data capacity.
  - The F2 key writes "ms" but the numbers are µs.
- **Compact worked examples:**
  - F2 P6 (key): 12,000 RPM → $T_{rot} = 5{,}000$ µs, $T_{sec} = 5$ µs, $t_{move} = 10$ µs. a) **4 heads.** b) $999{,}990 + 5{,}000 + 5 =$ **1,004,995 µs**.
  - F1 P5 (no instructor key): 6,000 RPM → $T_{rot} = 10{,}000$ µs, $T_{sec} = 10$ µs, $t_{move} = 1$ µs. a) **10 heads.** b) $99{,}999 + 10{,}000 + 10 =$ **110,009 µs**.
- **Likely variations:**
  - Average access time with an average seek given (derived).
  - Average rotational latency alone (derived, practice final B P6b).

#### T12.2 Best-case time to read a full disk or a full RAID array

- **Where:** F1 P5c, F2 P6c, F2 P6d.
- **Look for:** "best-case time needed to read the entire disk" or "read all of the data stored in the array", "the array is full".
- **Solve (method of the F2 key):**
  1. All heads read at the same time. One rotation reads one full cylinder.
  2. One disk: $T = C_{yl} \cdot T_{rot} + (C_{yl} - 1)\, t_{move}$. No rotational wait (a full track can start at any sector).
  3. RAID 0 with $N$ disks: the disks work in parallel. $T$ = time for one disk.
  4. RAID 5 with $N$ disks, best case = one stripe unit is one full cylinder: each disk reads only its data cylinders, $\frac{N-1}{N} C_{yl}$. The heads still move across all cylinders: $T = \frac{N-1}{N} C_{yl}\, T_{rot} + (C_{yl}-1)\, t_{move}$.
  5. If only one head reads at a time, multiply the rotation term by the number of surfaces. The F2 key names this case: "or 1,600,000,000 read time [if] each [head] reads alone".
- **Keep in mind / traps:**
  - The F2 key uses parallel heads for its main answer. Say which model you use.
  - Do not add the seek of each cylinder change more than one time: total moves $= C_{yl} - 1$.
  - F2 P6c has no answer in the key.
- **Compact worked examples:**
  - F2 P6d (key): $80{,}000 \times 5{,}000 = 400{,}000{,}000$ µs + $999{,}990$ µs = **400,999,990 µs** (key prints "ms"). One head at a time: $1{,}600{,}999{,}990$ µs.
  - F2 P6c (no key answer; my answer): $100{,}000 \times 5{,}000 + 999{,}990 =$ **500,999,990 µs**. One head at a time: $2{,}000{,}999{,}990$ µs.
  - F1 P5c (no instructor key): $100{,}000 \times 10{,}000 + 99{,}999 =$ **1,000,099,999 µs** ($\approx 1000.1$ s). One head at a time: $10{,}000{,}099{,}999$ µs.
- **Likely variations:**
  - RAID 1 or RAID 6 full read (derived).
  - Different RAID 5 disk count (derived, practice final B P6d with 4 disks).

#### T12.3 RAID capacity and recoverability

- **Where:** F1 P5d, P5e, P5f1, P5f2, P5g; F2 P6e.
- **Look for:** RAID level, number of disks, "total data capacity", "can we recover", "maximum number of sectors that can be damaged".
- **Solve:**
  1. One disk capacity $=$ surfaces × tracks per surface × sectors per track × data bytes per sector.
  2. Data capacity: RAID 0 $= N$ disks; RAID 1 $= N/2$; RAID 4 and RAID 5 $= N-1$; RAID 6 $= N-2$.
  3. The sector error-detection code tells which sector is bad. Parity can then rebuild one lost block in each stripe.
  4. RAID 0: any damaged sector = data lost. RAID 1: survives the loss of one disk of a pair. RAID 5: survives one lost block per stripe; fails if two blocks of the **same stripe** are lost.
  5. Maximum damaged sectors that RAID 5 can recover = one per stripe = all sectors of one disk.
- **Keep in mind / traps:**
  - The error-detection code cannot correct. Without redundancy (RAID 0) the data is lost.
  - Use exact byte counts (decimal products). Do not mix GB and GiB without saying.
- **Compact worked examples:**
  - F1 P5 (no instructor key): one disk $= 10 \times 100{,}000 \times 1{,}000 \times 512 = 512{,}000{,}000{,}000$ bytes. d) RAID 0 of 2: **1,024,000,000,000 bytes**. e) **No**: no redundancy; detection only. f1) **Yes**: the mirror has a full copy. f2) RAID 5 of 5: **2,048,000,000,000 bytes**. g) **Yes**: two damaged sectors in the same stripe (same position on two disks).
  - F2 P6e (key): **400,000,000 sectors** = one entire disk $= 4 \times 100{,}000 \times 1{,}000$.
- **Likely variations:**
  - MTTF: one disk $1/P$; RAID 0 of $N$: $1/(1-(1-P)^N)$; RAID 1 pair: $1/P^2$; availability $= MTTF/(MTTF+MTTR)$ (derived, from L12 slides and practice final C P6).
  - Parity XOR: compute a parity byte, rebuild a lost block, small-write update (2 reads + 2 writes; $P_{new} = P_{old} \oplus D_{old} \oplus D_{new}$) (derived, practice final B P6f, C P6e).
  - RAID 4 vs RAID 5 for small writes (derived).

---

### L13 Multiprocessing (SMT etc.)

No sample-exam problem. Problem types must come from slide examples.
Note: F1 P4 has the title "Parallel Processing", but it tests sequential consistency. Its type is T15.1 under L15.

---

### L14 Coherence (MSI/MESI)

MESI rules used by both problems (agree with the F2 key and `01-CONVENTIONS.md` section 9):

| Access | State before (this cache) | Bus? | State after | Other cache with the same block |
|---|---|---|---|---|
| Load | M, E, S (hit) | No | same | no change |
| Load | I or other tag (miss) | Yes | E if no other cache has it; else S | M/E/S → S (M supplies data) |
| Store | M (hit) | No | M | — |
| Store | E (hit) | **No** | M | — |
| Store | S (hit) | Yes (invalidate) | M | → I |
| Store | I or other tag (miss) | Yes | M | → I |

An I line keeps its tag in the exam tables. Replacing a dirty (M) block also writes it back. A cache with a **different tag** in that row is not affected.

#### T14.1 MESI trace from a given state table

- **Where:** F1 P3.1 to P3.5.
- **Look for:** a table of both caches (state + tag for each row), a list of accesses (processor, LB/SB, address). Questions: "bus broadcast? (Yes or No)" and "new content of row X".
- **Solve:**
  1. Break the address: offset $= \log_2 B$, index $= \log_2(\text{rows})$, tag = rest (T10.1).
  2. Read the row in the two caches.
  3. Hit = state not I and same tag.
  4. Apply the MESI table. Then write state and tag for **both** caches.
  5. Keep the changed table for the next access.
- **Keep in mind / traps:**
  - Store hit in E: no broadcast (silent E → M).
  - Store hit in S: a broadcast (invalidate) is necessary.
  - The other cache changes only if it has the **same tag**.
  - Do not "fix" the given table. Some given rows cannot occur from an all-I start (S with I for the same tag; S with S for different tags). Apply the rules to the table as it is.
  - F1 P3.4 and P3.5 say "SB (load byte)". Write which reading you use. The answers below give the two.
- **Compact worked example (F1 P3, no instructor key).** 16 blocks × 256 B: offset 8 bits, index bits 11–8, tag 20 bits (5 hex digits).

  | Access | Row before P0 / P1 | Bus? | Row after P0 / P1 |
  |---|---|---|---|
  | P0 SB `0xFFFFFCFF` | C: S FFFFF / I FFFFF | **Yes** | **M FFFFF / I FFFFF** |
  | P1 SB `0xFFFFF5FF` | 5: M FFFF0 / M FFFF1 | **Yes** (miss; write back FFFF1) | **M FFFF0 / M FFFFF** |
  | P1 LB `0xFFFFF3FF` | 3: S FFFFF / S FFFFF | **No** | **S FFFFF / S FFFFF** |
  | P0 SB `0xFFFFFD00` | D: E FFFFF / I FFFF1 | **No** (as store or as load) | store: **M FFFFF / I FFFF1**; load: E FFFFF / I FFFF1 |
  | P0 SB `0xFFFFF700` | 7: S FFFFF / S FFFFF | store: **Yes**; load: No | store: **M FFFFF / I FFFFF**; load: S FFFFF / S FFFFF |

- **Likely variations:**
  - Three processors; count write-backs (derived, practice final C P4).
  - MSI instead of MESI (no E: a load miss alone gives S; then a store needs a broadcast) (derived).

#### T14.2 MESI: shortest access sequence to a target state, and impossible states

- **Where:** F2 P4a to P4f.
- **Look for:** two small direct-mapped caches, start "tags of 0 and in I state", target tables, "shortest sequence", "cannot happen. Explain why".
- **Solve:**
  1. Address of (tag $t$, row $r$) $= (t \ll (\text{index bits} + \text{offset bits})) \mid (r \ll \text{offset bits})$. F2: offset 3 bits, index 1 bit → tag 1 row 0 = `0x10`, tag 2 row 0 = `0x20`.
  2. Work backward from the target:
     - S for two caches: the second cache loads while the first has the block valid.
     - M: a store by that cache.
     - E: a load while no other cache has the block valid. To change M into E, the cache must first lose the block (load another tag into the row), then load it again.
     - I **with tag $t$** (not 0): the cache had block $t$ and the other cache stored to it.
  3. Count accesses. Try to make one access do two jobs.
  4. Impossible states: show that the last event that makes one cache's state also changes the other cache's state.
- **Keep in mind / traps:**
  - I with tag 1 is different from the start state (I with tag 0). You need accesses to make it.
  - With two processors: S + I (same block) cannot occur. I + I (same block) cannot occur.
  - The key for part D gives a sequence that, by strict MESI, ends with P1 in **E**, not S (section 6).
- **Compact worked example (F2 P4, key; checked with a breadth-first search):**
  - a) **P0 L 0x10; P1 L 0x10.** (P0 gets E, then both S.) 2 accesses.
  - b) **P0 L 0x10; P1 S 0x10.** (P0 → I with tag 1, P1 → M.) 2 accesses.
  - c) **P0 L 0x10; P1 S 0x10; P1 L 0x20; P1 L 0x10.** (P1 loses the block, then reloads it alone → E.) 4 accesses. (Any other tag in row 0, for example `0x00`, works for the third access.)
  - d) Key: **P0 L 0x10; P1 L 0x10; P1 L 0x20.** Verified: this ends with P0 = S tag 1, P1 = **E** tag 2. The search finds no sequence that gives P1 = S tag 2. On the exam, write the key sequence and one sentence about E.
  - e) (State not printed in the exam; from the key: P0 = S, P1 = I, same block.) Key: "To have the block in I state in P1's cache, P0 must write it after P1 accessed the block for the last time. But then P0 would get it in M or E state. The only way to get S for P0 is if P1 has the block in a non-I state when P0 accessed it."
  - f) (From the key: both caches have the block in I.) Key: "If both have the block in the I state, some other core had to invalidate them, but there is no other core."
- **Likely variations:**
  - Other targets: P0 E tag 2 with P1 S tag 1; P0 E tag 1 with P1 I tag 1 (derived, practice final B P4).
  - Impossible pairs: E + S, M + S, M + M, E + E of the same block (derived).

---

### L15 Synchronization (locks, barriers, consistency)

#### T15.1 Sequential consistency: which outputs are possible

- **Where:** F1 P4a to P4e.
- **Look for:** two code fragments, "all variables are shared and initially zero", "sequential consistency", "Is it possible ...? If yes, show the interleaving. If no, explain why not."
- **Solve:**
  1. Number the statements of each processor. Keep each processor in program order. Interleave freely.
  2. Each line is one atomic step. An `if` test and its body are two steps. A `while` test is one step each time.
  3. "Possible": give one complete interleaving and the values it prints.
  4. "Not possible": find the facts that hold in every order (who can write the variable, and when). Show that the result needs an order that breaks program order.
  5. "Stuck forever": show the loop variable surely becomes non-zero, or give the order that keeps it zero.
- **Keep in mind / traps:**
  - The only writer of `C` before P0 leaves its loop is P1.
  - `printf` reads values late. Another processor can change `A` before the print.
  - Give the interleaving as a clear list of statements per processor.
- **Compact worked example (F1 P4, no instructor key; checked with an exhaustive script).** P0: `A=10; Atmp=A; B=Atmp-2; while(C==0); C=6; printf(A,B,C)`. P1: `Btmp=B; C=Btmp; if(C==0) C=3; A=3`. The only possible outputs are "10 8 6", "3 8 6", "3 1 6".
  - a) **Yes.** P0: `A=10, Atmp=A, B=8`. P1: `Btmp=8, C=8, if` false. P0: loop ends, `C=6`, prints "10 8 6". P1: `A=3`.
  - b) **No.** If $Btmp \ne 0$, `C=Btmp` makes C non-zero. If Btmp = 0, the `if` sees C = 0 (P0 is still in its loop) and does `C=3`.
  - c) **No.** All writes of P1 to C occur before P0 leaves the loop, so before `C=6`. P0 prints 6.
  - d) **No.** Same reason: C is always 6.
  - e) **Yes.** P0: `A=10`. P1: `Btmp=0, C=0, C=3, A=3`. P0: `Atmp=3, B=1`, loop ends, `C=6`, prints "3 1 6".
- **Likely variations:**
  - Other code; ask for a third value (derived, practice final C P5 part 1).
  - Relaxed consistency: which fence makes the result impossible (derived; check L15 slides).

#### T15.2 Barrier or lock bug: show a failing interleaving

- **Where:** F2 P5.
- **Look for:** two code versions of a barrier or lock, "Implementation 1 is correct, Implementation 2 does not", "Show a (sequentially consistent) execution order for two threads", the `[Core: Line]` notation, "Work".
- **Solve:**
  1. Find the difference between the two versions. Find the window it opens (here: `rel` is set before `cnt` is reset).
  2. Let the slow thread wait. Let the last thread open the release but stop inside the window.
  3. Let the released thread do Work, come back, and change the shared state (`cnt++`) inside the window.
  4. Let the other thread finish the window (reset `cnt = 0`), so one arrival is lost.
  5. Show that the two threads now wait forever (or that one leaves too early). Say it in one sentence.
- **Keep in mind / traps:**
  - Local variables (`locSens`) are private. All others are shared.
  - The key writes `[C1: L9]` for "at line 9, waiting". Say in words when a thread waits.
  - Exam typos: line 1 is `locSens =! locSense;` (Impl. 1) and `locSens != locSens;` (Impl. 2). Read the two as "toggle locSense".
  - The barrier of the L15 slides tests `count == total` **inside** the lock. The two exam versions test it **outside** the lock (line 5).
- **Compact worked example (F2 P5, key):** `[C1, L1] [C1, L2] [C1, L3] [C1, L4] [C1, L5] [C1, L9]` — C1 waits (cnt = 1). `[C2, L1] [C2, L2] [C2, L3] [C2, L4] [C2, L5] [C2, L6]` — C2 sets `rel`, does not reset cnt. `[C1, L9] [C1, Work] [C1, L1] [C1, L2] [C1, L3] [C1, L4]` — cnt = 3. `[C1, L5] [C1, L9]` — $3 \ne 2$, C1 waits for `rel`. `[C2, L7] [C2, Work] [C2, L1] [C2, L2] [C2, L3] [C2, L4] [C2, L5] [C2, L9]` — C2 resets cnt to 0, arrives again, cnt = 1. "Now both are waiting at L9 forever."
- **Likely variations:**
  - Counter increment outside the lock (lost update); fix with LL/SC (derived, practice final B P5).
  - Broken spin lock (`while(lock==1); lock=1;`): two cores in the critical section; name atomic instructions (test-and-set, LL/SC) (derived, practice final C P5 part 2).
  - The non-reusable simple barrier of the L15 slides (derived from slides).

---

### L16 Many-Core

No sample-exam problem. Problem types must come from slide examples.

---

## 4. Lectures with no sample-exam problem

- **L02 Pipelining Review:** problem types must come from slide examples.
- **L04 ILP:** problem types must come from slide examples. (Dependence reasoning appears only inside T05.1.)
- **L11 Memory (DRAM):** problem types must come from slide examples.
- **L13 Multiprocessing (SMT etc.):** problem types must come from slide examples. (F1 P4 has the title "Parallel Processing" but belongs to L15.)
- **L16 Many-Core:** problem types must come from slide examples.

Partly covered: **L07** has only the exception part (MT P5c). Memory disambiguation has no sample problem. **L09** has only the TLB breakdown and TLB hits (MT P6). Page tables have no sample problem.

---

## 5. Cross-lecture observations

**Topic coverage.**

| Topic | MT | F1 | F2 |
|---|---|---|---|
| Amdahl, Iron Law (L01) | P1, P2 | — | — |
| Branch prediction (L03) | P3 | — | — |
| Tomasulo (L05) | P4 (timing table) | P1 (RS snapshot) | — |
| ROB, exceptions (L06, L07) | P5 | — | — |
| VLIW, unrolling (L08) | — | — | P3 |
| TLB (L09) | P6 | (P2a, overlap only) | — |
| Caches (L10) | P6 | P2 | P1, P2 |
| Disks, RAID (L12) | — | P5 | P6 |
| MESI coherence (L14) | — | P3 | P4 |
| Consistency, barriers (L15) | — | P4 | P5 |

- **On both finals:** caches (L10), MESI coherence (L14), synchronization or consistency (L15), disks and RAID (L12). Each final has at least one problem from each of these four topics. On F2, caches (P1 + P2) and coherence (P4) each get 25 of 100 points.
- **On one final only:** Tomasulo (F1), VLIW unrolling (F2). The finals are cumulative: each final has one problem from the first half of the course.
- **Only on the midterm:** Amdahl/Iron Law, branch prediction, Tomasulo timing table, ROB, exceptions, TLB. These can return on a cumulative final.
- **Never:** L02, L04, L11, L13, L16.
- **Order of problems on the finals:** caches, then coherence, then synchronization, then storage last. The first-half problem is P1 (F1) or P3 (F2).
- **Same problem templates come back.** F1 P5 and F2 P6 have the same disk statement with new numbers (RPM, platters, head speed). F1 P3 and F2 P4 use the same two-processor direct-mapped MESI setup. MT P6 and F2 P1 both ask for the bit ranges of the address parts.

**How the instructor phrases and grades.**

- Most parts are a blank plus "Explain:". The keys give the value **and** one or two sentences with cycle numbers or bit numbers.
- MT P5a is all-or-nothing. Check each commit cycle two times.
- The keys accept a short method. MT P1: Amdahl form or $T_{new}$ form.
- "Show your work" for disk times: write each term (seek, rotation, transfer) with its value.
- The exams have typing errors. Examples: "SB (load byte)" (F1 P3), `locSens != locSens` (F2 P5), "[3 points]" vs. "five points" (MT P5a), I7 printed as "MUL" in the MT key's P5 table (the exam says ADD), "ms" for µs (F2 key). On the exam, write which reading you use.
- The keys also have errors (section 6). When your strict answer differs from the expected one, write the expected answer and one sentence about the difference.
- "Shortest sequence" questions say how many rows are spare. The note "fewer than five" is a hint about the length.
- Given state tables (F1 P3) can contain states that cannot occur from an all-I start. Do not argue with the table. Apply the rules.
- No time limit, calculator rule or units rule is printed on any sample exam. The numbers are made so that hand calculation is easy.

---

## 6. Disagreements

**A. Instructor key vs. verified answer (primary source has an error).**

| # | Where | Key says | Verified answer | Note |
|---|---|---|---|---|
| A1 | MT P6c, row 7 (`ST 0x0000BCEC`) | cache hit, "tag B in set C still there" | **miss** | Row 6 `LD 0x0000ACEC` replaced the tag-B block in the one line of set C (direct-mapped). Script agrees. Derived material agrees with me. Rows 8–9 have no key (my answer: miss, miss). |
| A2 | F2 P4d | sequence P0 L 0x10, P1 L 0x10, P1 L 0x20 gives P1 = S tag 2 | that sequence gives P1 = **E** tag 2; the target state cannot be reached with strict MESI | Breadth-first search agrees. The key itself uses the "E when alone" rule in P4c. Derived material agrees with me. |
| A3 | F2 P3, row 5 | `LW R10, 8(R1)` | `LW R10, 8(R0)` | Typing error. Derived agrees. |
| A4 | F2 P3, row 10 | `SW R6, 12(R2)` | `SW R6, -12(R2)` | R2 was already increased by 12. Derived agrees. |
| A5 | F2 P2c | "1025 − 250 = 769" | $1025 - 256 = 769$ | The result is correct. Derived agrees. |
| A6 | F2 P2d | "17th block ... when zeroing out 0x40fbfba0"; "0x40fbfca0 + 0x000 = 0x40fc0ca0" | `0x40fbfda0`; `0x40fbfca0 + 0x1000 = 0x40fc0ca0` | Typing errors. The final tag `0x40fc2c` is correct. Not in the derived material. |
| A7 | F2 P6b, P6d | "ms" | µs | The numbers are microseconds. Derived agrees. |
| A8 | F2 P6c | no answer | 500,999,990 µs (parallel heads) | My answer. Same as derived. |
| A9 | MT key, P5 table | I7 = "MUL R1,R5,??" | the exam prints "ADD R1,R5,??" | No effect on P5a/P5b answers. Not in the derived material. |
| A10 | F2 P5 statement | "Implementation 1 is correct" | Implementation 1 also has one rare failing order | Line 5 tests `cnt` outside the lock. Both threads see `cnt == tot`; one does L6–L7, leaves, comes back and does `cnt++`; then the other does L6 (`cnt = 0`); one arrival is lost; both wait forever. I checked this by hand; derived material says the same. On the exam give the expected answer (the bug of Implementation 2). |

**B. Exam statement problems (no key or no table).**

| # | Where | Problem |
|---|---|---|
| B1 | MT P5a | Header says [3 points]; text says "these five points ... all-or-nothing". |
| B2 | F1 P3.4, P3.5 | "SB (load byte)". Access 5 has a different answer for store and for load (section 3, T14.1). |
| B3 | F1 P5 | Two parts have the label (F). This file uses P5f1 and P5f2. |
| B4 | F2 P4e, P4f | The exam PDF does not print the two target tables. The states (P0 S / P1 I; both I, same block) are inferred from the key's explanations. |
| B5 | F2 P1 | No page size is given. The block size (32 bytes) appears only in part B. |
| B6 | F2 P5 | Line 1 typos: `locSens =! locSense;` and `locSens != locSens;`. |
| B7 | F1 P3 table | Some given rows cannot occur from an all-I start (row C: S / I same tag; row 2: S / S with different tags). The exam still expects the rules to be applied to the table. |

**C. Derived material vs. my verification.**

| # | Derived file, place | Derived says | Verified |
|---|---|---|---|
| C1 | `course/exams/sample-exam-solutions.md`, F1 P4 "Useful facts" | "Btmp is 0 (...) or 8 or 1" | Btmp is only **0 or 8**. Btmp = 1 needs `A=3` before P0's `Atmp=A`, but P1 does `Btmp=B` before `A=3`, so it reads B = 0. The printed B can be 1. All five answers (Yes, No, No, No, Yes) stay correct. |
| C2 | `sample-exam-solutions.md` F1 P5c, F2 P6c; `01-CONVENTIONS.md` section 12 | gives only the parallel-heads result | Correct as the key method, but the F2 key also names the one-head-at-a-time result. Alternatives: F1 P5c 10,000,099,999 µs; F2 P6c 2,000,999,990 µs; F2 P6d 1,600,999,990 µs. |
| C3 | `sample-exam-solutions.md` F2 P4e, P4f | states written as "From the key" | They are inferred from the key's explanations. The exam does not print them (B4). |
| C4 | `01-CONVENTIONS.md` section 8 | "Units are pipelined unless the statement says no" | F2 P3 does not say it. The key's schedule (loads in sequential rows) implies it. Treat it as an assumption. |

I found no other differences. The other numbers in `sample-exam-solutions.md` agree with my checks. In `01-CONVENTIONS.md`, I checked only the rules and numbers that the three sample exams use. I did not check its MTTF formulas or its RAID small-write rule.

**Not verified.**

- The lecture mapping uses keyword searches of the slide PDFs (L09 vs. L10 for overlap, L07 for exceptions, L15 for consistency). I did not read the full slide decks.
- MESI rules: the L14 slide text says S "must send an upgrade request to the bus" to write, and E is "the only cached copy" with the benefit "bandwidth reduction". This supports "store in E = no broadcast" (F1 P3.4). I did not check the other transitions on the slides (for example, if M supplies data on a read). They come from `01-CONVENTIONS.md`.
- The F2 P3 schedule was checked by hand, not with a script.
- The "Likely variations" marked "derived" are not from the instructor.

