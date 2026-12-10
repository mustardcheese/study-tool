# L06 - Dynamic Scheduling in Modern Processors (the Reorder Buffer)

> **Source:** Lecture 6 slides, "Dynamic Scheduling in Modern Processors". Slide references look like `[s12]`.
> **Exam weight: high.** Sample Midterm P5 (15 points): commit cycles, ROB size, exception timeline.
> **Rules for timing tables:** `01-CONVENTIONS.md`, section 4 (T1 to T11) and section 5 (R1 to R5).
> **Before this lesson:** L05 (Tomasulo's algorithm). **After this lesson:** L07 (exceptions and memory dependences).
> **Refresher lesson.** Go fast through section 2. Spend your time on section 3.

## 1. What you must be able to do

1. Explain the two problems of Tomasulo's algorithm that the reorder buffer solves.
2. Give the fields of a ROB entry and the actions of the four steps: Issue, Execute, Write Result, Commit.
3. Add a Commit column to a timing table.
4. Find the size of the ROB from a table. Decide if a late Issue comes from the RS or from the ROB.
5. Give the RAT and the ARF for a given cycle. Apply the rule for the RAT update at commit.
6. Rename two instructions in the same cycle (dual rename).
7. Explain unified reservation stations and the four things that a processor needs for more than 1 IPC.

## 2. The ideas, one step at a time

### 2.1 Two problems of Tomasulo's algorithm

**Problem 1: the RS does two jobs.** [s2]

- Job 1: scheduling. The RS holds the opcode and the operands, and it has associative logic that compares tags with the CDB. This makes an RS expensive. The instruction needs these parts only **before** it begins to execute.
- Job 2: renaming. The RS name is the temporary name of the result.

Because of job 2, the RS cannot be freed when the instruction begins to execute. The instruction needs its name to broadcast the result. The RS is freed only when the instruction completes. The solution is to separate register renaming from the RS.

**Problem 2: instructions complete out of order.** [s3]

Then exceptions are difficult to handle. Recovery from a branch misprediction is difficult also. Slide example:

| | Instruction | Is | Ex | Wr |
|---|---|---|---|---|
| 1 | DIV.D F10, F0, F6 | 1 | 2 | 42 |
| 2 | L.D F2, 45(R3) | 2 | 3 | 5 |
| 3 | MUL.D F0, F2, F4 | 3 | 6 | 16 |
| 4 | SUB.D F8, F2, F6 | 4 | 6 | 8 |

Assume that the DIV finds a divide-by-zero in cycle 41. Instructions 2, 3 and 4 wrote F2, F0 and F8 into the register file in cycles 5, 16 and 8. The program state is not the state "immediately before the DIV". Instruction 3 also changed F0, which is an operand of the DIV.

The rule: reorder only if the results are the same. With exceptions and mispredictions the results can be different. The fix: **finish instructions in program order.** [s3]

**Check 1.** In the slide example, which registers has the register file changed before cycle 41? Why is this a problem?

### 2.2 The reorder buffer and the new hardware [s4-s5]

The **ROB (reorder buffer)** is a queue with one entry for each issued instruction, in program order. It does two things: [s4]

- It separates architected registers from physical registers.
- It makes in-order completion ("commit") possible.

The **ARF (architected register file)** holds the official register values. The processor updates it only in program order. [s8]

Hardware [s5]:

| Part | Content |
|---|---|
| Instruction buffers | fetched instructions |
| RAT | for each register: "the value is in the ARF" or the name of a ROB entry |
| ARF | the committed register values |
| RS | op, Qj, Qk, Vj, Vk (and the tag of the destination ROB entry) |
| ROB | for each entry: **type**, **dest**, **value**, **fin** (finished bit). A "head" pointer shows the oldest entry |

A tag is now the name of a **ROB entry**, not of an RS.

**Check 2.** Name the four fields of a ROB entry. Which field tells Commit that the entry can go?

### 2.3 The four steps [s6-s9]

**Issue.** [s6]

1. Read the instruction from the buffer.
2. Check that the resources are available: an RS of the correct type **and** a ROB entry. If one is not available, stall Issue.
3. Read the RAT. Read the sources that are available. Update the RAT (the destination maps to the new ROB entry).
4. Write the instruction to the RS and to the ROB.

**Execute.** [s7] Same as before: wait for all operands, compete for the unit, execute.

**Write Result.** [s8]

1. Broadcast the result on the CDB. Dependent instructions capture it.
2. Write the result to your ROB entry. Do **not** write the ARF.
3. Set the finished bit in the ROB entry.
4. Free the reservation station.

**Commit** (new). [s9] When an instruction is the oldest in the ROB (the head points to it) and its finished bit is set:

1. If the instruction produces a register value: write it to the ARF.
2. If it is a store: write to memory.
3. Move the ROB head to the next instruction.

The slide asks: "What about load?" The slide gives no answer. L07 slide 19 does: a load puts the loaded value in its ROB entry, because its destination is a register. Thus a load commits like each other instruction with a register destination. It reads memory in Execute, not at Commit.

Commit is what the outside world sees, and it is all in order. [s9]

**Check 3.** Which step frees the RS? Which step frees the ROB entry?

### 2.4 Commit illustrated [s10]

The slide shows a ROB with the instructions A to K. Many have a check mark (finished). Commit goes from the head, in order: A, B, C, D, E. The outside world "sees" A executed, B executed, C executed, D executed, E executed.

> Instructions execute out of program order, but the outside world still "believes" it is in order.

A finished instruction cannot commit if an older instruction is not finished.

**Check 4.** The ROB holds, from the head: A (finished), B (not finished), C (finished). One instruction commits in each cycle. What commits in the next two cycles?

### 2.5 Renaming with the ROB, and the RAT update [s11-s12]

The ROB entry is the temporary name. It is freed at commit. The RS is not the name, so the slide says: "Now we can free reservation stations sooner". [s11] In the timing tables of this course, the RS is freed at Write Result (rule R5).

Slide example [s11]. Program and ROB:

```
ROB1: R1 = R2 + R3
ROB2: R3 = R5 - R6
ROB3: R1 = R1 * R7      (operand R1 = ROB1)
ROB4: R1 = R4 + R8
ROB5: R2 = R9 + R3      (not issued yet)
```

RAT: R1 → ROB4, R2 → R2 (ARF), R3 → ROB2.

- If `R2 = R9 + R3` issues now, its R3 comes from ROB2.
- If `R3 = R5 - R6` commits first, the RAT entry of R3 must go back to the ARF. Then `R2 = R9 + R3` reads R3 from the ARF.

**Careful with the RAT update** [s12]. At commit of an instruction that writes R3:

1. Update the ARF as usual.
2. Move the ROB head.
3. Check if the RAT entry of R3 points to **this** ROB entry.
4. If it does, change the RAT entry to "ARF". This instruction was the most recent writer.
5. If it does not, do not change the RAT. A newer instruction is the most recent writer of R3.

Slide picture: ROB17 writes R3 and commits. The RAT entry of R3 is ROB42. The ARF gets the value. The RAT stays at ROB42. Later ROB42 commits. Then the RAT entry of R3 becomes "ARF".

This is the same idea as the Write Result rule of L05 ("only if the RAT still contains your mapping"). The difference: the ARF is **always** updated at commit, because commits are in program order.

**Check 5.** `R1 = R2 + R3` in ROB1 commits. The RAT entry of R1 is ROB4. What changes in the ARF and in the RAT?

### 2.6 The detailed example and its timing [s13-s16]

Latencies: add 1 cycle, multiply 10, divide 40. Three adder RS, two multiply/divide RS, six ROB entries.

RS fields on this slide: Op, Dst-Tag, Tag1, Tag2, Val1, Val2. ROB fields: Type, Dest, Value, Finished. [s13]

The slide says: "Assume you can bypass and select in the same cycle." Meaning: an instruction captures an operand from the CDB and is selected for the unit in the cycle of the broadcast. It begins to execute in the next cycle. This is rule T6.

Start: ARF R1 = −23, R2 = 16, R3 = 45, R4 = 5, R5 = 3, R6 = 4, R7 = 1, R8 = 2. All RAT entries point to the ARF.

Cycle 1 [s14]: `DIV R2, R3, R4` issues. The RS holds DIV, the values 45 and 5, and the destination tag ROB1. ROB1 has dest R2. The RAT entry of R2 becomes ROB1.

| | Inst | Operands | Is | Exec | Wr | Commit | Why |
|---|---|---|---|---|---|---|---|
| 1 | DIV | R2, R3, R4 | 1 | 2 | 42 | 43 | 2 + 40 |
| 2 | MUL | R1, R5, R6 | 2 | 3 | 13 | 44 | done in 13, but it waits for the DIV to commit |
| 3 | ADD | R3, R7, R8 | 3 | 4 | 5 | 45 | done in 5, commits 40 cycles later |
| 4 | MUL | R1, R1, R3 | 14 | 15 | 25 | 46 | no multiply/divide RS until instruction 2 writes in 13 |
| 5 | SUB | R4, R1, R5 | 15 | 26 | 27 | 47 | R1 from instruction 4 (W = 25) |
| 6 | ADD | R1, R4, R2 | 16 | 43 | 44 | 48 | R2 from the DIV (W = 42) |

Notes:

- Slide 15 shows 28 for the Write cycle of the SUB. Slide 16 shows 27. With an add latency of 1 cycle, 26 + 1 = **27** is the consistent value. Use 27.
- The MUL begins in cycle 3 while the DIV executes (2 to 41). Thus the slide treats the multiplier and the divider as two units that share the RS. (My reading. The slides do not say it. With one shared unit that is not pipelined, the MUL could not begin before cycle 42.)
- Final ARF at cycle 48 [s15]: R1 = 42, R2 = 9, R3 = 3, R4 = 33. Check: R2 = 45 / 5 = 9. R1 = 3 × 4 = 12. R3 = 1 + 2 = 3. R1 = 12 × 3 = 36. R4 = 36 − 3 = 33. R1 = 33 + 9 = 42.

**The ROB timing rules** (`01-CONVENTIONS.md`, section 5). All rules T1 to T11 stay.

| Rule | Short form |
|---|---|
| R1 | Issue needs a free ROB entry also. |
| R2 | Commit ≥ Write + 1. |
| R3 | Commit is in program order. One commit in each cycle. Thus Commit ≥ Commit of the previous instruction + 1. |
| R4 | The ROB entry is free in the Commit cycle C. A waiting instruction can issue **in cycle C**. |
| R5 | The RS is free in W + 1 (rule T4, no change). |

Commit of instruction i = max(Write of i + 1, Commit of i − 1 + 1).

Note the difference between R4 and T4: a ROB entry is available in the **same** cycle as the commit. An RS is available one cycle **after** the write.

**Check 6.** An instruction writes its result in cycle 13. The instruction before it commits in cycle 44. When does it commit? A second case: it writes in 30 and the instruction before it commits in 20. When does it commit?

### 2.7 Unified reservation stations [s17-s19]

With one RS group for each unit, a MUL must stall when the MUL RS are full, even if ADD RS are free. The correct number of RS for each unit depends on the instruction mix, and different programs have different mixes. [s17]

**Unified reservation stations** are one group that all instruction types share. Slide example: 3 adder RS + 2 multiplier RS become 5 unified RS. They can hold 5 adds, or 5 multiplies, or any combination. [s18]

The cost: arbitration and the execution paths are a little more complex. Each unit has an arbiter. The ready ADDs compete for the adder, and the ready MULs compete for the multiplier. For N functional units, the RS needs N read ports. [s19]

**Check 7.** A processor has 3 adder RS and 2 multiplier RS. Two MULs wait in the RS. A third MUL comes. Can it issue? Can it issue with 5 unified RS?

### 2.8 More than one instruction per cycle [s20-s25]

The processor of this lecture is out of order, but it is not superscalar. Its sustained throughput is 1 IPC at most. [s20]

To get more than 1 IPC, the processor must do four things for more than one instruction in each cycle: [s21]

| Need | What it takes |
|---|---|
| Fetch, decode and **issue** more than 1 | Check RS and ROB entries for two instructions. Issue 0, 1 or 2. Rename two instructions at one time (see below). [s22] |
| **Send** more than 1 to the functional units | Tomasulo can already do this: if an instruction is ready and its unit is free, it executes. [s21] |
| **Write back** more than 1 | More than one CDB. It works, and processors do it today. The cost: each RS entry must compare each source with each CDB. More area, logic and power. [s24] |
| **Commit** more than 1 | See below. The ROB needs more read ports. The ARF needs more write ports. [s25] |

**Dual rename** [s23]. RAT: R1 → ARF1, R2 → ROB17, R3 → ARF3, R4 → ROB6. The next two free ROB entries are ROB21 and ROB22 (ROB_tail and ROB_tail + 1).

- Pair 1: `R1 = R2 + R3` and `R4 = R2 - R4`. Read the present mappings for all operands. Result: ROB21 gets (ROB17, ARF3). ROB22 gets (ROB17, ROB6).
- Pair 2: `R1 = R2 + R3` and `R4 = R1 - R4`. If the second instruction reads the RAT, it gets ARF1 for R1. That is **wrong**. The first instruction of the pair writes R1. The correct result: ROB22 gets (**ROB21**, ROB6).

Thus the processor must check for RAW dependences **in the issue group**. The hardware compares the destination of the first instruction with each source of the second instruction. If they are equal, a multiplexer selects the new ROB entry of the first instruction and not the RAT output.

**Committing more than 1** [s25]. Rules for two commits in one cycle:

- Head not finished: nothing commits.
- Head finished, next not finished: only the head commits.
- Head and next finished: both commit.

**Check 8.** RAT as on the slide. The pair is `R3 = R2 + R4` and `R2 = R3 + R3`. The next free entries are ROB21 and ROB22. Give the source tags of each instruction and the RAT after the pair.

### 2.9 Terminology, register organisations, in order and out of order [s26-s28]

**Terminology is not consistent** [s26]. The textbook uses the Tomasulo terms. Other people use the same words for different steps.

| Step in this course (textbook) | Other names on the slide |
|---|---|
| Issue | Alloc (blue: Intel), Dispatch (orange: some academics) |
| Exec | Issue (orange: some academics), Dispatch (blue: Intel) |
| Commit | Complete, Retire, Graduate |

Danger: "issue" for some academics is this course's Execute. "Dispatch" is Issue for some people and Execute for Intel. On the exam, use the course terms.

**ROB, PRF, ARF** [s27]. The slide shows three organisations as pictures, with no text. (The descriptions below are my reading of the pictures.)

- **Case 1** (this lecture): the RAT entry of R3 points to the ARF or to a ROB entry (ROB10). The ROB entry holds the value until commit. Commit copies it to the ARF.
- **Case 2** (Pentium III): the values that are not committed are in a separate **PRF (physical register file)**. The ROB entry ROB10 points to a PRF entry (PR 10). A separate ARF holds the committed values.
- **Case 3** (NetBurst, Pentium 4): there is no separate ARF. All values are in the PRF. A front-end RAT gives the newest mapping (R3 → PR11). A retirement RAT gives the committed mapping (R3 → PR10). The ROB entry holds the PRF name (PR 10).

**In order and out of order** [s28]. The stages are fetch, decode, issue, exec, write, commit.

- fetch, decode, issue: **in order**.
- exec, write: **out of order**.
- commit: **in order**.

**Check 9.** An Intel document says that an instruction is "dispatched". Which step of this course is that? Which stages of the processor work in program order?

## 3. Worked examples (exam style)

### Example A: the Commit column and the ROB size

The processor of L05 Example A gets a ROB. Adder latency 2, multiplier latency 3, no unit pipelined, 2 adder RS, 2 multiplier RS, ADD and SUB have CDB priority. The ROB is large (it is never full).

| | Instruction | Fetch | Decode | Issue | Execute | Write | Commit | Why |
|---|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 8 | 9 | 8 + 1 |
| I2 | ADD R4,R2,R3 | 2 | 3 | 4 | 5 | 7 | 10 | done in 7, waits for I1 |
| I3 | MUL R5,R4,R4 | 3 | 4 | 5 | 8 | 12 | 13 | 12 + 1 |
| I4 | ADD R6,R1,R4 | 4 | 5 | 6 | 9 | 11 | 14 | done in 11, waits for I3 |
| I5 | SUB R2,R4,R3 | 5 | 6 | 8 | 11 | 13 | 15 | waits for I4 |
| I6 | MUL R4,R6,R2 | 6 | 7 | 9 | 14 | 17 | 18 | 17 + 1 |
| I7 | ADD R1,R5,R4 | 7 | 8 | 12 | 18 | 20 | 21 | 20 + 1 |

Method for the Commit column: go from the top. Commit = the larger of (Write + 1) and (previous Commit + 1).

- I2: Write + 1 = 8, previous Commit + 1 = 10. Commit = 10.
- I4: Write + 1 = 12, previous Commit + 1 = 14. Commit = 14.

**ROB size question.** "If this processor had 8 RS for each unit, I1 to I4 would still issue as shown, but I5 would issue in cycle 9. What is the size of the ROB?"

1. With 8 RS, no RS is the limit. I5 is decoded in 6, so it could issue in 7.
2. It issues in 9. Thus it waited for a ROB entry in cycles 7 and 8.
3. In cycles 7 and 8 the ROB holds I1, I2, I3, I4. No instruction has committed.
4. I1 commits in cycle 9 and frees one entry. I5 issues in the same cycle (R4).
5. Thus the ROB has **4 entries**.

### Example B: RS and ROB together

Adder (ADD, SUB) latency 1, multiplier latency 4, no unit pipelined. 2 adder RS, 2 multiplier RS. **ROB with 4 entries.** ADD and SUB have CDB priority.

| | Instruction | Fetch | Decode | Issue | Execute | Write | Commit | Why |
|---|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 8 | 9 | |
| I2 | ADD R4,R2,R3 | 2 | 3 | 4 | 5 | 6 | 10 | waits for I1 to commit |
| I3 | MUL R5,R4,R2 | 3 | 4 | 5 | 8 | 12 | 13 | R4 comes in 6, multiplier busy 4-7 |
| I4 | ADD R6,R1,R5 | 4 | 5 | 6 | 13 | 14 | 15 | R5 from I3 (W = 12) |
| I5 | SUB R2,R4,R3 | 5 | 6 | **9** | 10 | 11 | 16 | **ROB full** until I1 commits in 9 |
| I6 | ADD R3,R6,R2 | 6 | 7 | **12** | 15 | 16 | 17 | **no adder RS** until I5 writes in 11 |

How to decide the reason for a late Issue: find the first cycle with a free RS and the first cycle with a free ROB entry. The Issue is in the **later** of the two.

- **I5** can issue in 7. RS: I2 wrote in 6, so one adder RS is free from 7. ROB: I1 to I4 fill the 4 entries. I1 commits in 9, and the entry is free in 9 (R4). Later of 7 and 9 = **9**. The ROB is the limit.
- **I6** can issue in 10. ROB: I2 commits in 10, and the entry is free in 10. RS: I4 (writes in 14) and I5 (writes in 11) hold the two adder RS. One is free from 11 + 1 = 12 (T4). Later of 10 and 12 = **12**. The RS is the limit.

Check with the simulator: with a large ROB, I5 issues in 7 and I6 in 10. With 8 RS of each type and the 4-entry ROB, I5 issues in 9 and I6 in 10.

### Example C: RAT and ARF during the slide example

Use the table of section 2.6. ROB entries are ROB1 to ROB6, in program order.

| End of cycle | Event | RAT entries that point to the ROB | ARF R1 | ARF R2 | ARF R3 | ARF R4 |
|---|---|---|---|---|---|---|
| 16 | all six are issued | R1 → ROB6, R2 → ROB1, R3 → ROB3, R4 → ROB5 | −23 | 16 | 45 | 5 |
| 43 | DIV commits | R1 → ROB6, R3 → ROB3, R4 → ROB5 | −23 | 9 | 45 | 5 |
| 44 | MUL (ROB2) commits | no change | 12 | 9 | 45 | 5 |
| 45 | ADD (ROB3) commits | R1 → ROB6, R4 → ROB5 | 12 | 9 | 3 | 5 |
| 46 | MUL (ROB4) commits | no change | 36 | 9 | 3 | 5 |
| 47 | SUB (ROB5) commits | R1 → ROB6 | 36 | 9 | 3 | 33 |
| 48 | ADD (ROB6) commits | none | 42 | 9 | 3 | 33 |

Points to see:

- R1 has three writers (ROB2, ROB4, ROB6). The RAT entry of R1 is ROB6 from cycle 16. When ROB2 and ROB4 commit, the ARF gets 12 and then 36, but the RAT does **not** change. Only the commit of ROB6 sets the RAT entry back to the ARF.
- The ADD in ROB3 finished in cycle 5. The ARF shows its result only in cycle 45.
- The ARF passes through each value in program order: R1 = −23, 12, 36, 42.

### Example D: dual rename

RAT: R1 → ROB8, R2 → ARF2, R3 → ROB5. Next free entries: ROB9 and ROB10. Pair: `R2 = R1 + R3` and `R3 = R2 + R2`.

1. First instruction: sources from the RAT: (ROB8, ROB5). Destination ROB9.
2. Second instruction: compare each source with the destination of the first (R2). Both sources are R2. Thus both are **ROB9**, not ARF2. Destination ROB10.
3. RAT after the pair: R1 → ROB8, R2 → ROB9, R3 → ROB10.

## 4. Common mistakes

- You commit an instruction in the cycle of its Write Result. Correct: one cycle later or more (R2).
- You commit a finished instruction before an older one. Commit is in program order, one in each cycle (R3).
- You let the next instruction issue one cycle after a commit. Correct: in the **same** cycle as the commit (R4). For an RS it is one cycle after the write (T4).
- You keep the RS until commit. The RS is freed at Write Result (R5).
- You count only waiting instructions in the ROB. Each issued instruction that has not committed holds an entry, also a finished one.
- You change the RAT at each commit. Change it only if it still points to the committing ROB entry.
- You do not update the ARF when the RAT points to a newer entry. The ARF is always updated at commit.
- In a dual rename, you read both instructions from the old RAT. Check if the second one reads the destination of the first.
- You use "issue" or "dispatch" with a meaning from a different source. Use the course terms.

## 5. Summary sheet

```
Issue   : needs RS + ROB entry. RAT[dest] = new ROB entry. Sources: ARF value, ROB value, or ROB tag.
Execute : as in Tomasulo.
Write   : CDB broadcast, value -> ROB entry, set finished bit, free the RS. ARF does not change.
Commit  : head of ROB and finished -> ARF (or memory for a store). Move head.
          RAT[dest] = ARF only if RAT[dest] is still this ROB entry.

Commit(i) = max( Write(i) + 1 , Commit(i-1) + 1 )
ROB entry free IN the commit cycle C  -> waiting instruction issues in C
RS free one cycle AFTER the write W   -> waiting instruction issues in W + 1
Late Issue = later of (first cycle with free RS, first cycle with free ROB entry)
ROB size   = number of issued, not committed instructions in the cycle before a late Issue (RS not the limit)

> 1 IPC needs: wide fetch/decode/issue (dual rename: check RAW in the group), > 1 to the units,
               > 1 CDB (each RS compares each source with each CDB), > 1 commit (ports on ROB and ARF)
Order: fetch, decode, issue = in order | exec, write = out of order | commit = in order
```

## 6. Answers to the checks

1. F2 (cycle 5), F8 (cycle 8) and F0 (cycle 16). These instructions come after the DIV in program order. The state must look as if they did not execute. Also F0, an operand of the DIV, has a new value.
2. Type, dest, value, finished bit. The finished bit ("fin").
3. Write Result frees the RS. Commit frees the ROB entry.
4. Next cycle: A commits. The cycle after that: nothing commits, because B is not finished. C waits for B.
5. The ARF gets the new value of R1. The RAT does not change, because it points to ROB4 and not to ROB1.
6. First case: max(13 + 1, 44 + 1) = 45. Second case: max(30 + 1, 20 + 1) = 31.
7. With 3 + 2 RS: no. Both multiplier RS are busy, so Issue stalls. With 5 unified RS: yes, three RS are free.
8. First instruction: sources (ROB17, ROB6), destination ROB21. Second instruction: both sources are R3, which the first instruction writes. Sources (ROB21, ROB21), destination ROB22. RAT after: R1 → ARF1, R2 → ROB22, R3 → ROB21, R4 → ROB6.
9. Intel's "dispatch" is this course's Execute (send the instruction to the unit). Fetch, decode, issue and commit work in program order.

## 7. Notes for the tutor

- The learner did this for the midterm. Ask checks 1 to 5 fast. If they are correct, go to 2.6.
- Spend most time on: the Commit rule and the difference between R4 and T4 (2.6), Example A (ROB size), Example B (RS or ROB?), Example C (RAT update at commit).
- The exam statement for the ROB size is always of the form "with many RS, instruction X would issue in cycle Y". Make the learner list the instructions in the ROB in cycle Y − 1.
- Sections 2.7 to 2.9 are for short conceptual questions. Do not spend more than 10 minutes on them.
- The exception timeline (Sample Midterm P5C) is in L07. Do not teach it here.
- Slide ambiguities: the 27 or 28 for the SUB (use 27), the unanswered "What about load?" (answer from L07 s19), and the separate MUL and DIV units. The three cases of slide 27 are pictures without text.
- All tables in section 3 come from the timing simulator of the course (`run()`).
- After the lesson, send the learner to `problems/P06-rob.md`.
