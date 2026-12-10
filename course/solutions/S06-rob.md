# S06 - Reorder Buffer: solutions

Numeric answers checked with a script: A4, A5, B1, B2, B3, B4, B5, C1, C2 (timing tables with `run()` of the course simulator. B4 with a rename script. B5 with a replay of the RAT and the ARF. C2 with a small commit script that reproduces the simulator for one commit in each cycle).

> Rules: `01-CONVENTIONS.md`, sections 4 and 5. W = Write Result cycle, C = Commit cycle.
> Commit(i) = max(Write(i) + 1, Commit(i − 1) + 1).

## Part A

**A1.** (1) The RS does two jobs: scheduling and the temporary name for renaming. Thus an expensive RS stays busy until the instruction completes. (2) Instructions complete out of order. Thus exceptions and branch mispredictions are difficult to handle. [L06 s2-s3]

**A2.** Type, dest (destination), value, finished bit. [L06 s5]

**A3.** **False.** Write Result puts the result on the CDB and into the ROB entry, and sets the finished bit. Only Commit writes the ARF, in program order. [L06 s8-s9]

**A4.** First case: max(20 + 1, 18 + 1) = **21**. Second case: max(12 + 1, 30 + 1) = **31**.

**A5.** ROB: cycle **15**, the same cycle as the commit (R4). RS: cycle **16**, one cycle after the write (T4).

**A6.** The ARF gets the new value of R5. The RAT does not change, because it points to ROB23, a newer writer of R5. [L06 s12]

**A7.** Advantage: an instruction stalls only if **all** RS are full. The RS can hold any combination of instruction types, so the processor does not depend on the instruction mix. Cost: arbitration and the execution paths are more complex. For N units, the RS needs N read ports. [L06 s17-s19]

**A8.** Fetch, decode and issue more than 1. Send more than 1 to the functional units. Write back more than 1 (more than one CDB). Commit more than 1. [L06 s20-s21]

**A9.** **One.** The head commits. The next entry is not finished, so it stops the commit. The third entry must wait, because commit is in order. [L06 s25]

**A10.** Fetch, decode, issue and commit. Exec and write are out of order. [L06 s28]

## Part B

### B1.

**A)**

| | Instruction | Write | Write + 1 | Previous Commit + 1 | Commit |
|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 9 | 10 | - | **10** |
| I2 | ADD R4,R2,R3 | 6 | 7 | 11 | **11** |
| I3 | ADD R5,R1,R4 | 11 | 12 | 12 | **12** |
| I4 | MUL R6,R4,R4 | 14 | 15 | 13 | **15** |
| I5 | SUB R2,R5,R3 | 13 | 14 | 16 | **16** |
| I6 | ADD R3,R6,R2 | 16 | 17 | 17 | **17** |
| I7 | MUL R1,R2,R2 | 19 | 20 | 18 | **20** |

**Commit cycles: 10, 11, 12, 15, 16, 17, 20.**

Points to see: I2 is finished in cycle 6 but commits in 11, after I1. I5 is finished in 13, before I4 (14), but commits after I4.

**B) 5 entries.**

1. With 8 RS, no RS is the limit. I6 is decoded in 7, so it could issue in 8.
2. It issues in 10. Thus it waited for a ROB entry in cycles 8 and 9.
3. In cycles 8 and 9, the ROB holds I1, I2, I3, I4, I5. No instruction has committed (I1 commits in 10).
4. I1 commits in 10 and frees one entry. I6 issues in the same cycle (R4).
5. Thus the ROB was full with 5 instructions.

**C) Cycle 11.** After I6 issues in 10, the ROB holds I2 to I6 (5 entries, full). I2 commits in 11 and frees one entry. I7 issues in 11. (Rule T1 gives the same cycle: one cycle after I6.)

**D) I5, in cycle 10.**

1. I1 to I4 issue in cycles 3, 4, 5, 6 and fill the 4 entries.
2. I5 could issue in 7. The ROB is full until I1 commits in cycle 10.
3. I5 issues in 10. (Then I6 issues in 11 when I2 commits, and I7 in 12 when I3 commits.)

### B2.

**A)**

| | Instruction | Write | Commit | Why |
|---|---|---|---|---|
| I1 | DIV R1,R2,R3 | 22 | **23** | 22 + 1 |
| I2 | ADD R4,R5,R6 | 4 | **24** | waits for I1 |
| I3 | MUL R7,R4,R5 | 11 | **25** | waits for I2 |
| I4 | SUB R5,R1,R4 | 24 | **26** | 24 + 1 = 25, but I3 commits in 25 |
| I5 | ADD R6,R4,R4 | 25 | **27** | |
| I6 | MUL R2,R6,R7 | 32 | **33** | 32 + 1 |

**B) 4 entries.**

1. The RS are never full. I5 could issue in cycle 5, one cycle after I4.
2. It issues in 23. Thus it waited for a ROB entry.
3. In cycles 5 to 22, the ROB holds I1, I2, I3, I4. The DIV at the head is not finished, so nothing commits.
4. I1 commits in 23. I5 issues in 23 (R4).

**C)**

1. I5 issues in 5. Its operand R4 comes from I2 (W = 4). It begins in 6. The adder is free. It writes in 7.
2. I6 issues in 6. R6 comes from I5 (W = 7). R7 comes from I3 (W = 11). It begins in 12. The multiplier is free (I3 used it in 5 to 10). It writes in 12 + 6 = 18.
3. Commit of I5: max(7 + 1, 26 + 1) = 27. Commit of I6: max(18 + 1, 27 + 1) = 28.

**I5: Execute 6, Write 7, Commit 27. I6: Execute 12, Write 18, Commit 28. The last commit is 33 − 28 = 5 cycles earlier.**

Point to see: the small ROB did not delay the commit of I5. It delayed I6, because I6 has a long latency and could not start early.

### B3.

**A)**

| | Instruction | Fetch | Decode | Issue | Execute | Write | Commit | Reason |
|---|---|---|---|---|---|---|---|---|
| I1 | ADD R1,R2,R3 | 1 | 2 | 3 | 4 | 6 | 7 | |
| I2 | MUL R4,R1,R1 | 2 | 3 | 4 | 10 | 14 | 15 | R1 comes in 6. Multiplier busy 6-9 with I3 |
| I3 | MUL R5,R2,R3 | 3 | 4 | 5 | 6 | 10 | 16 | waits for I2 to commit |
| I4 | ADD R6,R4,R5 | 4 | 5 | 6 | 15 | 17 | 18 | R4 from I2 (W = 14) |
| I5 | SUB R2,R1,R3 | 5 | 6 | 7 | 8 | 11 | 19 | wants 10, loses the CDB to I3 |
| I6 | ADD R3,R2,R6 | 6 | 7 | 15 | 18 | 20 | 21 | ROB full until I2 commits in 15 |
| I7 | ADD R1,R5,R2 | 7 | 8 | 18 | 20 | 22 | 23 | no adder RS until I4 writes in 17. Adder busy 18-19 |

Method:

1. **I1:** 3, 4, 4 + 2 = 6, commit 7.
2. **I3 before I2.** I2 waits for R1 (W = 6), so it is ready in 7. I3 has no dependence and begins in 6. The multiplier is busy in 6, 7, 8, 9. I2 begins in 10 and writes in 14. Rule T11 (older first) applies only to instructions that are ready in the same cycle.
3. **I3:** wants 6 + 4 = 10. **I5:** issues in 7, begins in 8, wants 8 + 2 = 10. MUL has priority. I3 writes in 10. I5 writes in 11.
4. **I5 issues in 7 with no delay.** In cycle 6 the ROB holds I1 to I4 (full). I1 commits in 7 and I5 issues in the same cycle (R4). One adder RS is free, because I1 wrote in 6.
5. **I4:** waits for R4 (W = 14). Begins in 15, writes in 17.
6. **I6:** see part B. Issues in 15. Waits for R6 (W = 17). Begins in 18, writes in 20.
7. **I7:** see part B. Issues in 18. Its operands are ready, so it could begin in 19. The adder is busy with I6 in 18 and 19. It begins in 20 and writes in 22.
8. **Commit:** 7, 15, 16, 18, 19, 21, 23 (each one is max(Write + 1, previous Commit + 1)).

**B)**

| Instruction | Could issue in | RS free from | ROB entry free in | Issue | Limit |
|---|---|---|---|---|---|
| I6 | 8 | 12 (I5 writes in 11) | 15 (I2 commits in 15) | 15 | **ROB** |
| I7 | 16 | 18 (I4 writes in 17) | 16 (I3 commits in 16) | 18 | **RS** |

For I6: from cycle 8, the ROB holds I2, I3, I4, I5. The head (I2) commits in 15.
For I7: in cycles 16 and 17, I4 and I6 hold the two adder RS.

### B4.

**A)**

| Pair | ROB15: source 1, source 2 | ROB16: source 1, source 2 |
|---|---|---|
| (a) | ROB12, ROB9 | ROB9, ROB14 |
| (b) | ROB12, ARF2 | **ROB15**, ARF4 |
| (c) | ROB12, ARF4 | **ROB15**, **ROB15** |
| (d) | ROB14, ROB14 | **ROB15**, ARF2 |

Method: the first instruction reads the RAT. For each source of the second instruction, check if it is the destination of the first instruction. If yes, the tag is ROB15. If no, read the RAT.

- (a): the first instruction writes R2. The second reads R3 and R5. No dependence in the pair.
- (b): the first writes R3. The second reads R3. Without the check, the second instruction would use ROB9, the old R3. That is wrong.
- (c): the first writes R1. The second reads R1 two times.
- (d): the first writes R4. The second reads R4. Its second source R2 is its own destination, but it reads the old R2 (ARF2).

**B)** Pairs **(b), (c) and (d)**. The hardware compares the destination register of the first instruction with each source register of the second instruction (two comparators). A match selects the new ROB entry and not the RAT output. [L06 s23]

**C)** After (c): both instructions write R1. The second one is the newest. **R1 → ROB16**, R2 → ARF2, R3 → ROB9, R4 → ARF4, R5 → ROB14.
After (d): R1 → ROB12, **R2 → ROB16**, R3 → ROB9, **R4 → ROB15**, R5 → ROB14.

### B5.

**A)** Commit = max(Write + 1, previous Commit + 1): I1: 7. I2: max(9, 8) = 9. I3: max(6, 10) = 10. I4: max(11, 11) = 11. I5: max(16, 12) = 16.

**Commit cycles: 7, 9, 10, 11, 16.**

Values: I1: R1 = 3 × 2 = 6. I2: R2 = 6 + 9 = 15. I3: R1 = 9 − 2 = 7. I4: R4 = 7 + 15 = 22. I5: R1 = 22 × 2 = 44.

**B)**

| End of cycle | RAT R1 | RAT R2 | RAT R4 | ARF R1 | ARF R2 | ARF R4 |
|---|---|---|---|---|---|---|
| 5 | ROB5 | ROB2 | ROB4 | 5 | 3 | 9 |
| 8 | ROB5 | ROB2 | ROB4 | 6 | 3 | 9 |
| 10 | ROB5 | ARF | ROB4 | 7 | 15 | 9 |
| 16 | ARF | ARF | ARF | 44 | 15 | 22 |

Method:

1. End of cycle 5: all five instructions are issued. The RAT holds the **newest** writer of each register: R1 → ROB5 (I5), R2 → ROB2 (I2), R4 → ROB4 (I4). Nothing has committed.
2. Cycle 7: I1 (ROB1) commits. ARF R1 = 6. The RAT entry of R1 is ROB5, not ROB1. No RAT change.
3. Cycle 9: I2 (ROB2) commits. ARF R2 = 15. The RAT entry of R2 is ROB2. It becomes ARF.
4. Cycle 10: I3 (ROB3) commits. ARF R1 = 7. The RAT entry of R1 is ROB5. No RAT change.
5. Cycle 11: I4 (ROB4) commits. ARF R4 = 22. The RAT entry of R4 becomes ARF.
6. Cycle 16: I5 (ROB5) commits. ARF R1 = 44. The RAT entry of R1 becomes ARF.

**C)** The commits of **I2, I4 and I5** change the RAT. Each of them is the most recent writer of its register, so the RAT points to its ROB entry. The commits of **I1 and I3** do not change the RAT. The RAT entry of R1 points to ROB5 (I5), a newer writer. [L06 s12]

**D)** The ARF holds **R1 = 6**, the result of **I1** (committed in cycle 7). The result 7 of I3 is in the ROB entry ROB3 from cycle 5. I3 cannot commit before I2, and I2 commits in 9. Commit is in program order, so the ARF shows 7 only from cycle 10.

## Part C

### C1.

Original (2 adder RS, ROB 4): I6 issues in 15 (ROB limit), I7 issues in 18 (RS limit), I7 commits in 23.

**(a) 3 adder RS, ROB 4: I7 commits in cycle 23.**

| | Issue | Execute | Write | Commit |
|---|---|---|---|---|
| I6 | 15 | 19 | 21 | 22 |
| I7 | 16 | 17 | 19 | 23 |

I1 to I5 do not change. I6 still waits for the ROB (15). I7 issues in 16 (I3 commits in 16, and the third RS is free). I7 begins in 17 and uses the adder in 17 and 18. I6 gets R6 in cycle 17 and is ready in 18, but the adder is busy. I6 begins in 19, writes in 21 and commits in 22. I7 must commit after I6: cycle 23. No gain.

**(b) 2 adder RS, ROB 6: I7 commits in cycle 23.**

| | Issue | Execute | Write | Commit |
|---|---|---|---|---|
| I6 | 12 | 18 | 20 | 21 |
| I7 | 18 | 20 | 22 | 23 |

The ROB is not full. I6 issues in 12, when I5 frees an adder RS (W = 11). It still waits for R6 (W = 17) and begins in 18. I7 still waits for an adder RS until I4 writes in 17. It issues in 18, as before. No gain.

**(c) 3 adder RS and ROB 6: I7 commits in cycle 22.**

| | Issue | Execute | Write | Commit |
|---|---|---|---|---|
| I6 | 8 | 18 | 20 | 21 |
| I7 | 12 | 13 | 15 | 22 |

I6 issues in 8. I7 waits for an adder RS until I5 writes in 11 (I4, I5, I6 hold the three RS). It issues in 12, begins in 13 and writes in 15. I6 begins in 18, writes in 20 and commits in 21. I7 commits in 22.

Conclusion: each single upgrade removes one limit, but the other limit (or the adder) still holds the last two instructions. With both upgrades, the limit is the dependence chain I1 → I2 → I4 → I6. I6 cannot commit before 21, and I7 commits one cycle after I6.

### C2.

**A)** Go from the top. An instruction commits in the later of (Write + 1) and (the commit cycle of the previous instruction). It can share the cycle of the previous instruction only if fewer than two instructions already commit in that cycle.

| | Write | Commit, 1 in each cycle | Commit, 2 in each cycle | Why |
|---|---|---|---|---|
| I1 | 9 | 10 | **10** | |
| I2 | 6 | 11 | **10** | finished. Head and next both commit |
| I3 | 11 | 12 | **12** | 11 + 1 |
| I4 | 14 | 15 | **15** | 14 + 1 |
| I5 | 13 | 16 | **15** | finished. Commits with I4 |
| I6 | 16 | 17 | **17** | 16 + 1 |
| I7 | 19 | 20 | **20** | 19 + 1 |

**B)** The last instruction commits in cycle **20**, the same as in B1. Only I2 and I5 commit earlier. They are the instructions that finished early and waited for an older instruction. The last commit depends on the Write Result of I7 (19), not on the commit width. A wider commit helps when many finished instructions wait behind one slow instruction, or when the ROB is full.
