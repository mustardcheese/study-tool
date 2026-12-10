# S07 - Exceptions and Memory Dependences: solutions

Numeric answers checked with a script: A6, A10, B1, B2, B3, B4, B5, C1, C2 (the B1 and C1 table and its events for each cycle with `run()` of the course simulator. B2 with a commit-order script. B3 and C2 with an LSQ script. B4 with a rename and checkpoint script. B5 with a schedule script that also reproduces the 8/3 and 8/7 of lecture 7, slide 14).

> Rules: `01-CONVENTIONS.md`, sections 4 and 5. The exception timeline follows the Sample Midterm key (P5C).

## Part A

**A1.** (a) interrupt. (b) exception. (c) exception. (d) interrupt. Interrupts have external causes and are asynchronous to the program. Exceptions have internal causes and are synchronous. [L07 s4]

**A2.** Fetch: page fault on the instruction fetch (or misaligned access, memory-protection violation). Decode: undefined or illegal opcode. Execute: arithmetic exception. Memory: page fault for data (or misaligned access, memory-protection violation, memory error). [L07 s5]

**A3.** The state of the machine is as if the program executed in order up to the instruction that causes the exception. (1) All earlier instructions have executed. (2) No later instruction has changed the process state. [L07 s6]

**A4.** **False.** The processor notes the fault at execute and does not expose it. It raises the fault only if the instruction gets to commit. [L07 s8]

**A5.** X commits. Then Y is at the head, and the outside world sees the fault of Y. Z is flushed. The fault of Z is never seen. [L07 s9]

**A6.** The flush is in cycle 30. The fetch of the handler is in cycle **31**. The RS and the ROB are **empty**. [`01-CONVENTIONS.md` section 5]

**A7.** (1) Mark the wrong-path instructions in the ROB, so that they commit as NOPs. (2) Deallocate the wrong-path RAT checkpoints. (3) Recover the RAT from the checkpoint. (4) Start to fetch the correct instructions and continue normal renaming. [L07 s11]

**A8.** The store can be cancelled (wrong path, or a flush after an exception). A write to memory cannot be undone. A write at commit prevents wrong data in memory. [L07 s12]

**A9.** Memory disambiguation and store-to-load forwarding. **Memory disambiguation** is the yes/no question ("Are there earlier unexecuted stores to my address?"). Forwarding asks "which store?". [L07 s17]

**A10.** The load gets **9**, from the youngest earlier store with the same address. The value of a store stays in the value field of its LSQ entry. The value of a load goes to its ROB entry, because its destination is a register. [L07 s18-s19]

## Part B

### B1.

**A)** Method: read the normal events of each cycle from the table. I5 would commit in cycle 15. Change only cycles 15 and 16.

| Cycle | What happens |
|---|---|
| 10 | I1 commits. I2 begins to execute. I5 writes its result as usual: the result is the "overflow" mark, not a value. I6 issues. |
| 11 | I2 writes its result. I7 issues. Nothing special. |
| 12 | I2 commits. I3 writes its result. I6 begins to execute. Nothing special. |
| 13 | I3 commits. I7 begins to execute. It uses the bad result of I5 as R2. |
| 14 | I4 commits. I7 writes its result. |
| 15 | I5 is at the head of the ROB. The processor does **not** commit I5. It flushes I5 and all later instructions (I6, I7). |
| 16 | The processor fetches the first instruction of the exception handler. All RS and the ROB are empty. |

For full points: the mark in cycle 10, "as usual" in cycles 11 to 14, no commit of I5 and the flush of I5, I6, I7 in cycle 15, the fetch of the handler and the empty RS and ROB in cycle 16.

**B)** I1, I2, I3 and I4 committed. **R1 (I1), R4 (I2), R5 (I3) and R6 (I4) hold new values.** **R2 and R3 hold the old values**, because I5 (R2) and I6 (R3) did not commit. I7 also writes R1, but it was flushed. R1 holds the result of I1.

**C)** I6 is flushed. The multiplier drops it. Its result is never written to the CDB, to the ROB or to the ARF. In cycle 16 the ROB and the RS are empty.

**D)** I7 is the last instruction. It gets to the head of the ROB in its normal commit cycle, 18. I1 to I6 commit normally (cycles 10, 12, 13, 14, 15, 17). **Flush in cycle 18. Fetch of the handler in cycle 19. Only I7 is flushed.**

### B2.

**A)** Commit is in order. A completes in 20.

| | Completes | At the head of the ROB | What happens |
|---|---|---|---|
| A | 20 | 21 | commits |
| B | 21 | 22 | commits |
| C | 22 | 23 | commits |
| D | 6 | 24 | fault raised. D does not commit |

**A, B and C commit in cycles 21, 22 and 23. The outside world sees the divide-by-zero of D. It is raised in cycle 24. The processor flushes D, E, F and G. It fetches the first instruction of the handler in cycle 25.**

**B)** A fault is treated like a result. It is noted at execute and exposed only at commit. F never gets to commit: D is older, and the fault of D flushes F in cycle 24. The order in the program decides, not the order in time. [L07 s8-s9]

**C)** **No.** A store writes to memory only at commit. E is flushed in cycle 24 and never commits. Its address and its value were only in the LSQ. (E also has the bad result of D as its value. That value never gets out.) [L07 s12, s19]

**D)**

(i) Wait for commit: C commits in cycle 23. The processor flushes D to G in 23. **It fetches the correct path in cycle 24.**

(ii) Checkpoints: C completes in cycle 22, and the misprediction is detected. The processor marks D to G and recovers the RAT in 22. **It fetches the correct path in cycle 23.**

**The outside world sees no fault.** D and F are wrong-path instructions. They never commit a result, so their faults are never exposed. [L07 s7]

(The gain here is only one cycle, because C completes late and commits immediately. The gain is large when the branch resolves early and must wait a long time for commit. See B4 part D.)

### B3.

**A)** For each load: find the earlier stores with the same address. Take the youngest. If there is none, read the cache.

| # | L/S | Address | Value | Source |
|---|---|---|---|---|
| 1 | L | 0x1000 | **7** | cache (no earlier store) |
| 2 | S | 0x2000 | 11 | |
| 3 | L | 0x2000 | **11** | store #2 |
| 4 | S | 0x1000 | 30 | |
| 5 | S | 0x2000 | 42 | |
| 6 | L | 0x1008 | **20** | cache (store #9 is later) |
| 7 | L | 0x2000 | **42** | store #5 (earlier stores: #2 and #5. Youngest: #5) |
| 8 | L | 0x1000 | **30** | store #4 |
| 9 | S | 0x1008 | 8 | |
| 10 | L | 0x1008 | **8** | store #9 |
| 11 | L | 0x2008 | **5** | cache (no store to 0x2008) |

**B)** The stores commit in order: #2, #4, #5, #9. The last store to each address gives the final value.

| Address | 0x1000 | 0x1008 | 0x2000 | 0x2008 |
|---|---|---|---|---|
| Value | **30** | **8** | **42** | **5** |

**C)** Rule: a load cannot execute until the addresses of **all earlier stores** are computed. [L07 s18]

- **Loads #1 and #3 can execute.** They are before store #5. Their earlier stores (none for #1, store #2 for #3) have addresses.
- **Loads #6, #7, #8, #10 and #11 must wait.** Store #5 is earlier than each of them. Its address could be equal to any of their addresses. The processor cannot know that it is 0x2000 before it computes the address.

### B4.

**A)** Rename in order. Each checkpoint is the RAT at the time of the branch.

| ROB entry | Instruction | Source tags | RAT change |
|---|---|---|---|
| ROB1 | ADD R1,R2,R3 | ARF, ARF | R1 → ROB1 |
| ROB2 | BEQ R1 | ROB1 | checkpoint C1 |
| ROB3 | MUL R2,R1,R3 | ROB1, ARF | R2 → ROB3 |
| ROB4 | SUB R3,R2,R1 | ROB3, ROB1 | R3 → ROB4 |
| ROB5 | BNE R3 | ROB4 | checkpoint C2 |
| ROB6 | ADD R1,R3,R2 | ROB4, ROB3 | R1 → ROB6 |
| ROB7 | ADD R4,R1,R1 | ROB6, ROB6 | R4 → ROB7 |
| ROB8 | BEQ R4 | ROB7 | checkpoint C3 |
| ROB9 | SUB R2,R4,R3 | ROB7, ROB4 | R2 → ROB9 |

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Checkpoint C1 (branch in ROB2) | ROB1 | ARF | ARF | ARF |
| Checkpoint C2 (branch in ROB5) | ROB1 | ROB3 | ROB4 | ARF |
| Checkpoint C3 (branch in ROB8) | ROB6 | ROB3 | ROB4 | ROB7 |
| RAT after ROB9 | ROB6 | ROB9 | ROB4 | ROB7 |

**B)** [L07 s11]

1. **Mark the wrong-path instructions: ROB6, ROB7, ROB8 and ROB9.** They commit as NOPs. ROB1 to ROB5 are older than the misprediction and are not touched.
2. **Deallocate checkpoint C3.** It belongs to the branch in ROB8, a wrong-path instruction. C1 stays: its branch (ROB2) is older.
3. **Recover the RAT from checkpoint C2:** R1 → ROB1, R2 → ROB3, R3 → ROB4, R4 → ARF.
4. **Start to fetch from the correct path** of the branch in ROB5, and continue normal renaming.

**C)** With the recovered RAT: R1 → **ROB1**, R2 → **ROB3**. Without the recovery, the instruction would get ROB6 and ROB9, the tags of wrong-path instructions.

(The instruction gets a new ROB entry after ROB9, because the marked entries stay in the ROB until they commit as NOPs. The slides do not show this detail. It is derived from step 1.)

**D)**

(i) Wait for commit: the branch commits in cycle 31. Fetch in cycle **32**.

(ii) Checkpoints: the recovery is in cycle 20. Fetch in cycle **21**. The correct path starts 11 cycles earlier.

Without checkpoints, the RAT in cycle 20 holds the wrong-path mappings: R1 → ROB6, R2 → ROB9, R4 → ROB7. Correct-path instructions would read operands from wrong-path instructions. The processor must first remove the wrong-path register changes. Without checkpoints, it can do this only when the branch is at the head of the ROB and all younger entries are flushed. [L07 s10]

(The fetch "in the next cycle" is an assumption of the problem. The slides give no cycle numbers for the recovery.)

### B5.

**A)** Each instruction executes one cycle after its last producer.

| Instruction | A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|---|
| Cycle | 1 | 1 | 2 | 3 | 1 | 2 | 1 | 3 | 4 | 1 |

4 cycles. **IPC = 10/4 = 2.5.**

**B)** Each memory instruction also waits for the previous memory instruction (A, B, D, E, G, I, J in this order).

| Instruction | A | B | C | D | E | F | G | H | I | J |
|---|---|---|---|---|---|---|---|---|---|---|
| Cycle | 1 | 2 | 3 | 4 | 5 | 6 | 6 | 7 | 8 | 9 |

Steps: A in 1. B in 2. C needs A and B: 3. D needs C: 4. E follows D: 5. F needs E: 6. G follows E: 6. H needs G and F: 7. I needs H and follows G: 8. J follows I: 9.

9 cycles. **IPC = 10/9 = 1.11.**

**C)** If D and E use the same address, E must get the value that D stores. In part A, E executes in cycle 1 and D in cycle 3. E reads a stale value from memory. The program gets a wrong result. [L07 s13, s15]

The load-store queue (LSQ) solves this. Its two rules: [L07 s18]

- Disambiguation: a load cannot execute until the addresses of all earlier stores are computed.
- Forwarding: the load searches the LSQ. If an earlier store has the same address, the load takes the value of the youngest such store. If not, it reads the cache.

With the LSQ, loads can execute out of order when it is safe. The processor does not need the strict order of part B.

## Part C

### C1.

**A)** I3 is older than I4. I3 writes in 12 and would commit in 13.

| Cycle | What happens |
|---|---|
| 8 | I3 begins to execute (it will find its fault). I4 writes its result: the fault mark. |
| 9 | I1 writes its result. I5 begins to execute with the bad result of I4 as R6. |
| 10 | I1 commits. I2 begins to execute. I5 writes its result. I6 issues. |
| 11 | I2 writes its result. I7 issues. |
| 12 | I2 commits. I3 writes its result: the fault mark. I6 begins to execute. |
| 13 | I3 is at the head of the ROB. The processor does not commit it. It flushes I3, I4, I5, I6 and I7. |
| 14 | The processor fetches the first instruction of the exception handler. All RS and the ROB are empty. |

**B)** The outside world sees the fault of **I3**. A fault is exposed at commit, and commit is in program order. I3 is before I4 in the program. The fault of I4 was noted in its ROB entry in cycle 8, but I4 is flushed in cycle 13 before it gets to the head. Its fault "never happened". [L07 s9]

**C)** Only I1 and I2 committed. **R1 (I1) and R4 (I2)** hold new values. R2, R3, R5 and R6 hold the old values.

### C2.

**A)** Entries 1 to 4 commit. The stores among them are #2 (0x2000 = 11) and #4 (0x1000 = 30). Entries 5 to 11 are flushed. Their stores (#5 and #9) never write.

| Address | 0x1000 | 0x1008 | 0x2000 | 0x2008 |
|---|---|---|---|---|
| Value | **30** | **20** | **11** | **5** |

**B)** No. Load #7 is later than store #5 in program order, so the flush removes load #7 also. The value 42 was only in the ROB entry of the load (and in instructions that used it, which are flushed also). Nothing of it got to the ARF or to memory. After the handler, the instructions execute again. [L07 s2, s8]

**C)** Entries 1 to 8 commit. The stores #2, #4 and #5 write. Store #9 is flushed.

| Address | 0x1000 | 0x1008 | 0x2000 | 0x2008 |
|---|---|---|---|---|
| Value | **30** | **20** | **42** | **5** |
