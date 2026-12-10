# S05 - Tomasulo's Algorithm: solutions

Numeric answers checked with a script: A5, A6, A8, B1, B2, B3, B4, B5, B6, C1 (timing tables with `run()` of the course simulator. B3 and B4 also with a brute-force search over all latencies, RS counts, priorities and candidate registers. B6 with a replay of the RAT, the RF and the RS).

> Rules T1 to T11: `01-CONVENTIONS.md`, section 4. W = Write Result cycle, E = Execute (begin) cycle, L = latency.

## Part A

**A1.** Issue, Execute, Write Result. **Issue** renames the destination: it writes the name of the RS into the RAT. [L05 s5]

**A2.** Vj and Vk hold the **values** of the first and second operand, if they are available. Qj and Qk hold the **tags** (names of the RS) that will produce the operands, if they are not available. For each operand, one of V and Q has content. [L05 s13]

**A3.** **False.** The RS is freed at Write Result. The instruction needs its temporary name (the tag) until it broadcasts the result. [L05 s10, L06 s2]

**A4.** The register file does not change. The RAT does not change. The RAT holds A3, so a newer instruction is the last writer of R3. The RS that holds the tag A2 captures the value. A2 becomes free. [L05 s11]

**A5.** Write = 9 + 6 = **15**. The multiplier is busy in cycles 9 to 14. A different MUL can begin in cycle **15** (T7, T8).

**A6.** Execute ≥ Issue + 1 = 8. Execute ≥ 7 + 1 = 8. Execute ≥ 5 + 1 = 6. The answer is cycle **8** (T5, T6).

**A7.** **False.** Issue is in program order. If the MUL waits, all later instructions wait (T1, T3).

**A8.**

1. The third ADD can issue in cycle 5 (Decode + 1), if an RS is free.
2. In cycle 5 the two adder RS are busy.
3. The first one to write does so in cycle 6. Its RS is free from cycle 7 (T4).

Answer: cycle **7**.

**A9.** The oldest one. A different selection is also correct. It changes only the performance. [L05 s9]

**A10.** The result **value** and the **tag** (name of the RS that produced it). All reservation stations read them (to capture operands). The register file and the RAT also read them (to update, if the RAT still holds that tag). [L05 s10-s11]

## Part B

### B1.

| | Instruction | Issue | Execute | Write | Reason |
|---|---|---|---|---|---|
| I1 | L.D F2, 0(R1) | 1 | 2 | 4 | 2 + 2 |
| I2 | MUL.D F4, F2, F0 | 2 | 5 | 9 | F2 from I1 (W = 4). 5 + 4 |
| I3 | L.D F6, 8(R1) | 3 | 4 | 6 | 4 + 2 |
| I4 | SUB.D F8, F6, F2 | 4 | 7 | 10 | F6 from I3 (W = 6). Wants 9, loses the CDB to I2 |
| I5 | DIV.D F10, F4, F6 | 5 | 10 | 18 | F4 from I2 (W = 9). 10 + 8 |
| I6 | ADD.D F6, F8, F2 | 6 | 11 | 13 | F8 from I4 (W = 10). 11 + 2 |
| I7 | ADD.D F2, F6, F0 | 11 | 14 | 16 | no adder RS until I4 writes in 10. F6 from I6 (W = 13) |

Method:

1. I1 and I3 have no waits. Load: E + 2.
2. I2 waits for F2 (W = 4). It begins in 5 and wants 5 + 4 = 9.
3. I4 waits for F6 (W = 6). It begins in 7 and wants 7 + 2 = 9. I2 also wants 9. I2 is older and has priority. **I4 writes in 10** (T9).
4. I5 waits for F4 (W = 9). The multiplier/divider was busy with I2 in cycles 5 to 8. It is free in 10. I5 begins in 10. 10 + 8 = 18.
5. I6 waits for F8, which comes one cycle late (W = 10). It begins in 11. The adder is free (I4 used it in 7 and 8). 11 + 2 = 13.
6. I7 can issue in cycle 7 (one cycle after I6). I4 and I6 hold the two adder RS. I4 writes in 10. **I7 issues in 11** (T4). Its F6 comes from I6, the last earlier writer of F6 (not from I3). I6 writes in 13. I7 begins in 14. 14 + 2 = 16.

Late issue: I7 (no free adder RS). Late write: I4 (CDB conflict with I2).

### B2.

| | Instruction | Fetch | Decode | Issue | Execute | Write | Reason |
|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 8 | 4 + 4 |
| I2 | MUL R4,R2,R2 | 2 | 3 | 4 | 5 | 9 | pipelined multiplier. 5 + 4 |
| I3 | ADD R5,R2,R3 | 3 | 4 | 5 | 6 | 10 | wants 8, loses to I1. Wants 9, loses to I2 |
| I4 | ADD R6,R1,R5 | 4 | 5 | 6 | 11 | 13 | R5 from I3 (W = 10) |
| I5 | SUB R2,R4,R5 | 5 | 6 | 11 | 13 | 15 | no adder RS until I3 writes in 10. Adder busy 11-12 |
| I6 | MUL R3,R6,R2 | 6 | 7 | 12 | 16 | 20 | R2 from I5 (W = 15) |
| I7 | ADD R1,R5,R3 | 7 | 8 | 14 | 21 | 23 | no adder RS until I4 writes in 13. R3 from I6 (W = 20) |

Method:

1. I1: 3, 4, 4 + 4 = 8.
2. I2: the multiplier is pipelined. I2 begins in 5 while I1 is in the unit. 5 + 4 = 9.
3. I3: begins in 6 and wants 6 + 2 = 8. I1 (MUL) wants 8 and has priority. I3 tries cycle 9. I2 (MUL) wants 9 and has priority. **I3 writes in 10.** It loses two times (T9).
4. I4: R1 comes in 8, R5 comes in 10. I4 begins in 11. 11 + 2 = 13.
5. I5: it can issue in 7. I3 and I4 hold the two adder RS. I3 writes in 10. **I5 issues in 11** (T4). Its operands R4 (W = 9) and R5 (W = 10) are ready. It can begin in 12. The adder is not pipelined and I4 uses it in 11 and 12. **I5 begins in 13** (T7). 13 + 2 = 15.
6. I6: issues in 12 (one cycle after I5). Both multiplier RS are free. It waits for R6 (W = 13) and R2 (W = 15). It begins in 16. 16 + 4 = 20.
7. I7: it can issue in 13. I4 and I5 hold the adder RS. I4 writes in 13. **I7 issues in 14.** It waits for R3 from I6 (W = 20). It begins in 21. 21 + 2 = 23.

### B3.

**A) 2.** I2 begins in 5 and writes in 7. 7 − 5 = 2. I5 agrees (14 − 12).

**B) 5.** I1 begins in 4 and writes in 9. 9 − 4 = 5. I4 agrees (19 − 14). I3 shows 15 − 9 = 6, but I3 lost one cycle on the CDB (see G). Use an instruction with no conflict.

**C) No.** I3 does not depend on an earlier instruction. It issues in 5, so it could begin in 6. It begins in 9. I1 uses the multiplier in cycles 4, 5, 6, 7, 8. Cycle 9 is the first free cycle. A pipelined multiplier would let I3 begin in 6.

**D) 2.** I4 is decoded in 5, so it could issue in 6. It issues in 10. In cycles 6 to 9, I1 and I3 hold multiplier RS. I1 writes in 9 and frees its RS. I4 issues in 9 + 1 = 10. Thus the two RS were full.

**E) Cycle 16.**

1. I6 needs R5 and R2.
2. R5 comes from I3, which writes in 15.
3. R2 comes from I5, which writes in 14.
4. The last operand comes in 15. I6 begins in 15 + 1 = 16.
5. The adder is free in 16 (I5 used it in 12 and 13).

I6 writes in 16 + 2 = 18.

**F) R6.**

1. I7 issues in 13 and begins in 20. It waited for an operand that came in cycle 19.
2. Its known operand R3 comes from I6, which writes in 18. That is not the reason for cycle 20.
3. I4 writes in 19. I4 writes R6.

**G) ADD.** I3 begins in 9 and the multiplier latency is 5, so I3 wants the CDB in cycle 14. I5 begins in 12 and the adder latency is 2, so I5 wants cycle 14 also. I5 (ADD) writes in 14. I3 (MUL) waits until 15.

Extra result: the adder has at least 3 RS. I5, I6 and I7 hold adder RS at the same time in cycles 13 and 14, and no ADD issues late. The table cannot give the exact number.

### B4.

**A) 1.** I1: 5 − 4 = 1. I4: 8 − 7 = 1. I5 shows 12 − 9 = 3, but I5 lost the CDB two times (see E).

**B) 4.** I2: 10 − 6 = 4. I3: 11 − 7 = 4. I7: 19 − 15 = 4.

**C) Yes.** I2 is in the multiplier in cycles 6, 7, 8, 9. I3 begins in cycle 7, while I2 is in the unit. This is possible only if the multiplier is pipelined.

I3 and I2 both get R1 in cycle 5 (I1 writes in 5). Both are ready in cycle 6. One unit accepts one new instruction in each cycle. The older instruction, I2, goes first (T11). I3 begins one cycle later, in 7.

**D) 2.** I6 is decoded in 7, so it could issue in 8. It issues in 9. In cycle 8, I4 and I5 hold adder RS. I4 writes in 8 and frees its RS. I6 issues in 8 + 1 = 9.

**E) MUL.**

1. I5 gets R6 in cycle 8 and begins in 9. The adder latency is 1. I5 wants the CDB in cycle 10.
2. I2 (MUL) wants cycle 10 also (6 + 4). I2 writes in 10. Thus MUL has priority.
3. I5 tries cycle 11. I3 (MUL) wants cycle 11 (7 + 4). I3 writes in 11.
4. I5 writes in 12.

**F) Cycle 13.** I6 needs R5 (from I3, W = 11) and R2 (from I5, W = 12). The last one comes in 12. I6 begins in 13. The adder is free. I6 writes in 13 + 1 = 14 (no other instruction wants cycle 14).

**G) R3.** I7 issues in 10 and begins in 15. It waited for an operand that came in cycle 14. Its known operand R6 came in cycle 8 (I4). I6 writes in 14, and I6 writes R3.

**H) 3.** I7 (MUL) issues in cycle 10. In cycle 10, I2 and I3 still hold multiplier RS: I2 writes in 10, and its RS is free only from cycle 11 (T4). I3 writes in 11. Thus I7 uses a third RS. No MUL issues late, so the table shows only "at least 3".

### B5.

1. **SUB, MUL, ADD, DIV.** An RS can hold only the tag of an instruction that issued earlier. MUL holds the tag RS2 (SUB). ADD holds the tag RS3 (MUL). DIV holds the tags RS0 (ADD) and RS2 (SUB).
2. **X ≤ 1 (X is 0 or 1).** Only SUB has both values. MUL, ADD and DIV wait for tags, so they are not in execution. SUB is in execution, or it waits for the unit or for the CDB.
3. SUB = 20 − 12 = 8, tag RS2. **RS3** captures 8 in **Vk**. **RS1** captures 8 in **Vk**. Their Qk fields become empty. RS2 becomes free.
4. MUL = 3 × 8 = **24**, tag **RS3**.
5. ADD = 24 + 16 = 40 (tag RS0). DIV = 40 / 8 = **5**, tag **RS1**.
6. **False.** RS4 is free. A later instruction could issue into RS4, execute with operands from the register file, write its result and free RS4. We cannot exclude this.
7. **True.** DIV is the last of the four. All four RS have been busy from the Issue of DIV until now. A later instruction had no RS, so it did not issue.

(Answers 2, 6 and 7 are derived by reasoning. The course has no instructor key for this problem type.)

### B6.

**A)** I1: **M1**. I2: **A1**. I3: **A2** (A1 is busy). I4: **A3**. I5: **M2** (M1 is busy until I1 writes in 6).

**B) End of cycle 4.** I1 to I4 are issued. No instruction has written.

| Register | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| RAT | A2 | RF | RF | A1 | A3 |
| RF value | 4 | 6 | 2 | 10 | 1 |

R1 was M1 after cycle 1. I3 issued in cycle 3 and replaced it with A2.

**C) End of cycle 6.**

1. Cycle 5: I3 (tag A2) writes R1 = 6 + 1 = 7. The RAT entry of R1 is A2. Thus the RF gets R1 = 7 and the RAT entry becomes RF. I5 issues into M2: the RAT entry of R2 becomes M2.
2. Cycle 6: I1 (tag M1) writes 6 × 2 = 12. The RAT entry of R1 is RF, not M1. **The RF and the RAT do not change.**

| Register | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| RAT | RF | M2 | RF | A1 | A3 |
| RF value | 7 | 6 | 2 | 10 | 1 |

**D)** A1 holds I2 (`ADD R4,R1,R3`). At Issue it had Qj = M1 and Vk = 2. In cycle 6 it captures 12 from the CDB. **Op = ADD, Vj = 12, Vk = 2, Qj and Qk empty.**

**E)**

1. I4 (cycle 7): R5 = 7 − 2 = 5. The RAT holds A3. The RF gets R5 = 5.
2. I2 (cycle 8): R4 = 12 + 2 = 14. The RAT holds A1. The RF gets R4 = 14.
3. I5 (cycle 13): R2 = 14 × 5 = 70. The RAT holds M2. The RF gets R2 = 70.

**R1 = 7, R2 = 70, R3 = 2, R4 = 14, R5 = 5.**

The result of I1 (the value 12) never goes into the register file. When I1 writes, the RAT does not hold M1, because I3 is a newer writer of R1. Only I2 uses the value 12. It captures it from the CDB.

## Part C

### C1.

Original table (B2): I3 writes in 10, I4 begins in 11, I5 begins in 13, I6 begins in 16, I7 begins in 21 and writes in 23. The chain I3 → I4 (adder) → I5 → I6 → I7 sets the time.

**(a) 3 adder RS: I7 writes in cycle 23. No gain.**

| | Issue | Execute | Write |
|---|---|---|---|
| I1 | 3 | 4 | 8 |
| I2 | 4 | 5 | 9 |
| I3 | 5 | 6 | 10 |
| I4 | 6 | 11 | 13 |
| I5 | 7 | 13 | 15 |
| I6 | 9 | 16 | 20 |
| I7 | 11 | 21 | 23 |

I5 issues earlier (7), but it still waits for R5 (W = 10) and then for the adder (I4 uses it in 11 and 12). I6 issues in 9, because I1 and I2 hold the multiplier RS in cycle 8. I7 issues in 11. The Execute cycles do not change. The RS were not the limit. The operands and the adder were.

**(b) Pipelined adder: I7 writes in cycle 22.**

| | Issue | Execute | Write |
|---|---|---|---|
| I1 | 3 | 4 | 8 |
| I2 | 4 | 5 | 9 |
| I3 | 5 | 6 | 10 |
| I4 | 6 | 11 | 13 |
| I5 | 11 | 12 | 14 |
| I6 | 12 | 15 | 19 |
| I7 | 14 | 20 | 22 |

I5 does not wait for the adder. It begins in 12 (one cycle after its Issue). Each later instruction of the chain is one cycle earlier.

**(c) ADD/SUB priority: I7 writes in cycle 22.**

| | Issue | Execute | Write |
|---|---|---|---|
| I1 | 3 | 4 | 9 |
| I2 | 4 | 5 | 10 |
| I3 | 5 | 6 | 8 |
| I4 | 6 | 10 | 12 |
| I5 | 9 | 12 | 14 |
| I6 | 10 | 15 | 19 |
| I7 | 13 | 20 | 22 |

I3 writes in 8. I1 moves to 9 and I2 moves to 10. I4 begins in 10 (R1 comes in 9). I5 issues in 9, waits for R4 (W = 10) and then for the adder (I4 uses it in 10 and 11). It begins in 12. The chain is one cycle earlier.

**(d) Multiplier not pipelined: I7 writes in cycle 23. No loss.**

| | Issue | Execute | Write |
|---|---|---|---|
| I1 | 3 | 4 | 8 |
| I2 | 4 | 8 | 12 |
| I3 | 5 | 6 | 9 |
| I4 | 6 | 10 | 13 |
| I5 | 10 | 13 | 15 |
| I6 | 11 | 16 | 20 |
| I7 | 14 | 21 | 23 |

I2 begins in 8 and writes in 12. I3 loses the CDB only one time (to I1) and writes in 9. I4 begins in 10 and wants 12, but loses the CDB to I2 and writes in 13. I5 waits for R4 (W = 12) and begins in 13. From I5, the table is the same as the original one.

Conclusion: a change helps only if it removes a wait on the critical chain of dependences.

### C2.

(Derived by reasoning from the Issue and Write Result rules of L05 s5 and s10-s11.)

**(a) Not possible.** A tag points to an instruction that issued earlier. RS0 has the tag RS1, so MUL issued before ADD. RS1 has the tag RS0, so ADD issued before MUL. Both cannot be true.

**(b) Not possible.** RS0 waits for the tag RS2, but RS2 is not busy. When the instruction in RS2 wrote its result, it broadcast its tag, and RS0 captured the value at that time. An RS cannot wait for a tag whose RS is free.

**(c) Not possible.** An instruction reads the RAT for its sources before it puts its own name into the RAT. At that time RS0 was free, so no RAT entry held the tag RS0 (see (b): a free RS has no pending tag).

**(d) Possible.** SUB issued first and has both values. ADD (for example `ADD Rx, Ry, Ry` where SUB writes Ry) and MUL issued later and wait for the SUB result. Many RS can wait for the same tag. One broadcast gives the value to all of them.
