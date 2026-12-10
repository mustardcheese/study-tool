# L05 - Dynamic Instruction Scheduling (Tomasulo's Algorithm)

> **Source:** Lecture 5 slides, "Dynamic Instruction Scheduling (Tomasulo's Algorithm)". Slide references look like `[s12]`.
> **Exam weight: very high.** Sample Midterm P4 (20 points, timing table) and Sample Final 1 P1 (10 points, state of the reservation stations) are Tomasulo problems.
> **Rules for timing tables:** `01-CONVENTIONS.md`, section 4 (rules T1 to T11). This lesson uses them exactly.
> **Before this lesson:** L04 (dependences, register renaming, ILP). **After this lesson:** L06 (reorder buffer).
> **Refresher lesson.** You studied this for the midterm. Go fast through section 2. Spend your time on section 3.

## 1. What you must be able to do

1. Name each hardware part of a Tomasulo processor and give its function.
2. Give the actions of the three steps: Issue, Execute, Write Result.
3. Fill in the fields of a reservation station (Busy, Op, Vj, Vk, Qj, Qk) and the RAT for a given cycle.
4. Fill in a timing table (Issue, Execute, Write Result) with limits on reservation stations, units and the CDB.
5. Read a completed timing table and find the latency, the number of reservation stations, a hidden operand and the CDB priority.
6. Read a reservation station state and find the issue order, the number of instructions in execution, and the value and tag of a broadcast.

## 2. The ideas, one step at a time

### 2.1 Why dynamic scheduling

Branch prediction removes most control dependences. Register renaming removes the false dependences (WAR and WAW). Thus the processor can execute instructions out of program order to use the available ILP (instruction-level parallelism). [s2]

**Dynamic scheduling** means: the hardware selects, during execution, the order in which instructions execute.

**Tomasulo's algorithm** is the method that the IBM 360/91 used in the 1960s. It does two things: [s3]

- It tracks when operands become available. This obeys the true (RAW) data dependences.
- It renames registers. This removes the name dependences (WAR, WAW).

Almost all modern high-performance processors use a method that comes from Tomasulo's algorithm. [s3]

**Check 1.** Which of RAW, WAR and WAW does renaming remove? Which one must the processor still obey?

### 2.2 The hardware [s4]

| Part | Function |
|---|---|
| **Instruction buffer** (instruction queue) | Holds fetched instructions in program order. Issue takes the oldest one. |
| **Register file (RF)** | Holds the values of the registers. |
| **RAT** (register alias table, also "register status") | One entry for each register. It tells where the newest value of the register is: in the RF, or in a reservation station that will produce it. |
| **Reservation station (RS)** | Holds one issued instruction until it completes: its operation and its two operands. An operand is a value or the name of the RS that will produce the value. |
| **Functional unit** | Does the operation (adder, multiplier). Each unit has its own group of RS. |
| **CDB** (common data bus) | Carries one result and the name (tag) of the RS that produced it to all RS, to the RF and to the RAT. |

A **tag** is the name of a reservation station. It is the temporary name of a result that does not exist yet.

The slide picture [s4] has three RS for the adder (A1, A2, A3 with numbers 1, 2, 3) and two RS for the "FP-Cmplx" unit (C1, C2 with numbers 4, 5). In its RAT, the number 0 means "the value is in the register file". A different number is the number of the RS that will produce the value.

Slide state [s4]: A1 holds `F2 = F4 + F1` with the two values 0.7071 and π. The RAT is F1 = 0, F2 = 1, F3 = 0, F4 = 0.

**Check 2.** In that state, the RAT entry of F2 is 1. What does this tell an instruction that needs F2?

### 2.3 Step 1: Issue [s5-s6]

**Issue** puts the next instruction into a reservation station. The slide to-do list:

1. Get the next instruction from the instruction buffer.
2. Find a free RS of the correct type. If none is free, stall until one is free.
3. Read the operands that are in the register file.
4. For an operand that is not in the register file, record which RS will produce it (the tag from the RAT).
5. Update the RAT: the destination register now maps to this RS.

Step 5 is the register renaming. The RS name is a temporary name for the destination. [s5]

Slide example [s6]: `F1 = F2 / F3` issues into C1 (number 4). F2 is not available (RAT says 1), so the RS holds the tag (1). F3 is in the RF, so the RS holds the value 2.718. The RAT entry of F1 becomes 4.

Issue is in program order. One instruction issues in each cycle.

**Check 3.** After that step, `F4 = F1 - F2` issues into A2 (number 2). What does A2 hold for the two operands? What changes in the RAT?

### 2.4 Step 2: Execute [s7-s9]

The slide to-do list for an instruction that waits in an RS:

1. Monitor the results on the CDB.
2. Capture each result whose tag is the same as the tag of a missing operand.
3. When all operands are available, the instruction is **ready**. It competes for the unit.

Slide example [s8]: A1 broadcasts tag (1) with the value 3.8487. Each RS that holds the tag (1) replaces it with 3.8487.

More than one instruction can be ready for the same unit. The usual heuristic is **oldest first**. Any selection is correct. The selection changes only the performance. The best selection is not possible in practice: it is an NP-complete problem, and the processor does not see the full dependence graph. [s9]

Loads and stores are different. They must execute in the correct order, because they can depend on each other through memory. [s7]

**Check 4.** Two ADD instructions are ready in the same cycle. The adder is free. Which one begins on an exam, if the statement gives no rule?

### 2.5 Step 3: Write Result [s10-s11]

The slide to-do list when the unit completes the operation:

1. Broadcast the result and the tag on the CDB. The waiting RS capture it.
2. Write the result to the register file.
3. Update the RAT: the register maps to the register file again.
4. Free the reservation station.

A store writes to memory in this step. [s10]

**The rule that the exam tests** [s11]:

> Update the RAT and the RF only if the RAT still contains your mapping.

Reason: a newer instruction can write the same register. Then the RAT holds the tag of the newer instruction. The old result must not go into the RF, and the RAT must not change. The waiting RS still capture the old result from the CDB, because they hold its tag.

Slide example [s11]. Program: `0: F2 = F4 + F1`, `1: F1 = F2 / F3`, `2: F4 = F1 - F2`, `3: F1 = F2 + F3`. The RAT entry of F1 is 3 (the RS of instruction 3).

- Instruction 0 (tag 1) writes: the RAT entry of F2 is 1. Thus the RF gets F2 = 3.8487 and the RAT entry of F2 becomes 0.
- Instruction 1 (tag 4) writes later: the RAT entry of F1 is 3, not 4. The RF and the RAT do not change. Only A2, which holds the tag (4), captures the value.
- Instruction 3 (tag 3) writes: the RAT entry of F1 is 3. The RF gets F1, and the RAT entry becomes 0.

Freeing the RS recycles the temporary name. A later instruction can find the value in the register file. [s10]

**Check 5.** RS number 4 broadcasts a result for F1. The RAT entry of F1 is 3. Give the effect on the RF, on the RAT, on RS 4, and on an RS that holds the tag (4).

### 2.6 Loads and stores [s12]

The reservation stations handle dependences through registers. Dependences are also possible through memory. The IBM 360 did not reorder loads and stores. L07 shows how a modern processor reorders them.

### 2.7 The detailed example [s13-s18]

Latencies: load 2 cycles, add 2, multiply 10, divide 40. RS: LD1, LD2 (load buffers), AD1, AD2, AD3 (adder), ML1, ML2 (multiplier and divider). R2 = 100, R3 = 200, F4 = 2.5.

The RS fields: [s13]

| Field | Content |
|---|---|
| Busy | Y if the RS holds an instruction |
| Op | the operation |
| Vj, Vk | the **values** of the first and the second operand, if available |
| Qj, Qk | the **tags** (RS names) that will produce the first and the second operand, if not available |
| A | address information of a load or store |

For each operand, exactly one of V and Q has content.

```
1. L.D   F6, 34(R2)
2. L.D   F2, 45(R3)
3. MUL.D F0, F2, F4
4. SUB.D F8, F2, F6
5. DIV.D F10, F0, F6
6. ADD.D F6, F8, F2
```

| Cycle | What happens | RS content | Register status (RAT) |
|---|---|---|---|
| 1 | I1 issues into LD1 | LD1: LD, 34, 100 | F6 = LD1 |
| 2 | I1 begins. I2 issues into LD2 | LD2: LD, 45, 200 | F2 = LD2, F6 = LD1 |
| 3 | I2 begins. I3 issues into ML1 | ML1: MUL, Vk = 2.5, Qj = LD2 | F0 = ML1, F2 = LD2, F6 = LD1 |
| 4 | I1 writes. I4 issues into AD1 | LD1 is free. AD1: SUB, Vk = 10.5, Qj = LD2 | F0 = ML1, F2 = LD2, F6 = F6 (in the RF), F8 = AD1 |

Points to see in cycle 4 [s17]:

- I1 writes F6 in cycle 4. The RAT entry of F6 was LD1, so the RF gets the value (10.5) and the RAT entry goes back to "F6".
- I4 issues in the same cycle and needs F6. It gets the **value** 10.5 (Vk), not the tag LD1. Thus a result that is broadcast in cycle W is available to an instruction that issues in cycle W.
- I4 gets the tag LD2 for F2, because I2 has not written yet.

**Check 6.** In cycle 3, why does ML1 have Qj = LD2 and Vk = 2.5?

### 2.8 The timing table and its rules [s19-s26]

On an exam you do not draw the RS. You track only the timing: "much faster to do by hand (for exams and such)". [s19]

The columns: **Is** (Issue), **Ex** (the cycle in which execution **begins**), **Wr** (Write Result). The midterm adds Fetch and Decode before Issue.

The rules, in short. The full text is in `01-CONVENTIONS.md`, section 4.

| Rule | Short form |
|---|---|
| T1 | One Issue in each cycle, in program order. |
| T2 | Issue ≥ Decode + 1. Decode = Fetch + 1. |
| T3 | Issue needs a free RS of the correct type. If none is free, this instruction and all later ones wait. |
| T4 | An RS is busy until its instruction writes in cycle W. A waiting instruction can issue in W + 1. |
| T5 | Execute ≥ Issue + 1. |
| T6 | Execute ≥ W + 1 for each producer of an operand (W = Write Result cycle of the producer). |
| T7 | Execute needs a free unit. A unit that is not pipelined is busy from E to E + L − 1. |
| T8 | Write Result = E + L, if the CDB is free. |
| T9 | One CDB. One broadcast in each cycle. The loser waits one cycle and tries again. |
| T10 | A delayed broadcast does not keep the unit busy. |
| T11 | If two ready instructions want the same unit, the older one goes first. |

**Procedure for each row of a forward table:**

1. Find the first cycle that T1 and T2 permit for Issue.
2. Count the instructions of the same RS group that are issued and have not written before this cycle. If the group is full, move Issue to W + 1 of the first one that writes (T3, T4).
3. For each source register, find the **last earlier** instruction that writes it. Note its Write cycle W.
4. Ready cycle = the maximum of Issue + 1 and each W + 1 (T5, T6).
5. Check the unit in the ready cycle. If it is busy, move Execute to the first free cycle (T7, T11).
6. Write = Execute + latency. Check that no other instruction writes in that cycle. If there is a conflict, apply the priority (T8, T9).
7. If a row changes, check again each later row that depends on it.

The slide timing example [s19-s26]:

| | Instruction | Is | Ex | Wr | Why |
|---|---|---|---|---|---|
| 1 | L.D F6, 34(R2) | 1 | 2 | 4 | 2 + 2 |
| 2 | L.D F2, 45(R3) | 2 | 3 | 5 | 3 + 2 |
| 3 | MUL.D F0, F2, F4 | 3 | 6 | 16 | F2 comes in 5. 6 + 10 |
| 4 | SUB.D F8, F2, F6 | 4 | 6 | 8 | F2 comes in 5. 6 + 2 |
| 5 | DIV.D F10, F0, F6 | 5 | 17 | 57 | F0 comes in 16. 17 + 40 |
| 6 | ADD.D F6, F8, F2 | 6 | 9 | 11 | F8 comes in 8. 9 + 2 |

The slides first write "6?" for the DIV and "7?" for the ADD [s21]. Both are wrong on purpose: the instruction must wait for its operand (T6). The last slide adds: "For issue, don't forget to check RS availability!" [s26]

Note: the two loads overlap (they begin in cycles 2 and 3, and each takes 2 cycles). The slides do not say why this is possible. (Not in the slides: I assume that the load unit can start one load in each cycle.) On an exam, the statement tells you if a unit is pipelined.

**Check 7.** An ADD (latency 2) issues in cycle 5. The producers of its operands write in cycles 6 and 9. The adder is free and the CDB is free. Give its Execute and Write cycles.

### 2.9 The conflict example [s27-s28]

The slide says: "Careful: keep track of all the resources". Latencies: load 2, add 1, multiply 4, divide 40.

The slides stop after this state:

| | Instruction | Is | Ex | Wr |
|---|---|---|---|---|
| 1 | L.D F6, 34(R2) | 1 | 2 | 4? |
| 2 | ADD.D F2, F0, F10 | 2 | 3 | 4? |
| 3 | SUB.D F0, F6, F4 | 3 | | |

Both instructions want the CDB in cycle 4 (2 + 2 = 4 and 3 + 1 = 4). Only one can broadcast. The slides do not give the answer.

**Solution (derived, not in the slides).** Assumptions: 2 load buffers, 3 adder RS, 2 multiplier RS, as in the detailed example. One adder for ADD and SUB, not pipelined. The loser of a CDB conflict waits one cycle.

*Case 1: the older instruction has priority.*

| | Instruction | Is | Ex | Wr | Why |
|---|---|---|---|---|---|
| 1 | L.D F6, 34(R2) | 1 | 2 | 4 | wins the CDB in 4 |
| 2 | ADD.D F2, F0, F10 | 2 | 3 | 5 | wants 4, loses, writes in 5 |
| 3 | SUB.D F0, F6, F4 | 3 | 5 | 6 | F6 comes in 4 |
| 4 | MUL.D F8, F2, F6 | 4 | 6 | 10 | F2 comes in 5 |
| 5 | L.D F10, 28(R4) | 5 | 6 | 8 | 6 + 2 |
| 6 | ADD.D F6, F4, F12 | 6 | 7 | 9 | wants 8, loses to I5 (older), writes in 9 |

*Case 2: ADD and SUB have priority over loads.*

| | Instruction | Is | Ex | Wr | Why |
|---|---|---|---|---|---|
| 1 | L.D F6, 34(R2) | 1 | 2 | 5 | wants 4, loses, writes in 5 |
| 2 | ADD.D F2, F0, F10 | 2 | 3 | 4 | wins the CDB in 4 |
| 3 | SUB.D F0, F6, F4 | 3 | 6 | 7 | F6 comes in 5 |
| 4 | MUL.D F8, F2, F6 | 4 | 6 | 10 | F6 comes in 5 |
| 5 | L.D F10, 28(R4) | 5 | 6 | 9 | wants 8, loses to I6, writes in 9 |
| 6 | ADD.D F6, F4, F12 | 6 | 7 | 8 | SUB used the adder in 6. 7 + 1 = 8, wins |

Points to see:

- One lost cycle on the CDB moves each dependent instruction (I3 in case 2 begins in 6, not in 5).
- There is a **second** conflict in cycle 8 in both cases. Check the CDB for each row.
- The two priorities give different tables. This is why an exam gives the priority, or asks you to find it.

**Check 8.** A MUL (latency 4) begins in cycle 5. An ADD (latency 1) begins in cycle 8. ADD has priority on the CDB. Give the two Write cycles. Can a second MUL begin in cycle 9, if the multiplier is not pipelined?

## 3. Worked examples (exam style)

### Example A: fill in a table (forward)

A single-issue processor has one adder (ADD and SUB, latency 2) and one multiplier (latency 3). No unit is pipelined. There are 2 RS for the adder and 2 RS for the multiplier. There is one CDB. ADD and SUB have priority over MUL on the CDB.

| | Instruction | Fetch | Decode | Issue | Execute | Write | Why |
|---|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 8 | wants 4 + 3 = 7, loses the CDB to I2 |
| I2 | ADD R4,R2,R3 | 2 | 3 | 4 | 5 | 7 | 5 + 2 = 7, ADD has priority |
| I3 | MUL R5,R4,R4 | 3 | 4 | 5 | 8 | 12 | R4 from I2 (W = 7). Wants 11, loses to I4 |
| I4 | ADD R6,R1,R4 | 4 | 5 | 6 | 9 | 11 | R1 from I1 (W = 8). 9 + 2 = 11 |
| I5 | SUB R2,R4,R3 | 5 | 6 | 8 | 11 | 13 | no adder RS in 7. Adder busy 9-10 |
| I6 | MUL R4,R6,R2 | 6 | 7 | 9 | 14 | 17 | R2 from I5 (W = 13) |
| I7 | ADD R1,R5,R4 | 7 | 8 | 12 | 18 | 20 | no adder RS until I4 writes in 11. R4 from I6 (W = 17) |

Row by row:

- **I1, I2.** No waits. I1 wants cycle 7 and I2 wants cycle 7. ADD has priority (T9). I2 writes in 7. I1 writes in 8.
- **I3.** R4 comes from I2 in 7, so I3 is ready in 8. The multiplier was busy in 4, 5, 6 (T7, T10). It is free. I3 begins in 8 and wants 11.
- **I4.** R1 comes in 8 (I1 lost one cycle). I4 begins in 9 and wants 11. Conflict with I3. I4 writes in 11. I3 writes in 12.
- **I5.** It could issue in 7. In cycle 7, I2 and I4 hold the two adder RS (I2 writes in 7, and its RS is free from 8). I5 issues in 8 (T4). Its operand is ready, so it could begin in 9. The adder is busy with I4 in 9 and 10. I5 begins in 11.
- **I6.** It issues in 9, one cycle after I5 (T1). One multiplier RS is free, because I1 wrote in 8. It waits for R6 (11) and R2 (13). It begins in 14.
- **I7.** It could issue in 10. I4 and I5 hold the adder RS. I4 writes in 11. I7 issues in 12. Its R4 comes from **I6**, the last earlier writer of R4, not from I2. I6 writes in 17. I7 begins in 18.

### Example B: read a table (reverse)

A single-issue processor has one adder and one multiplier, each with its own RS. There is one CDB.

| | Instruction | Fetch | Decode | Issue | Execute | Write |
|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 7 |
| I2 | MUL R4,R2,R2 | 2 | 3 | 4 | 7 | 10 |
| I3 | ADD R5,R2,R3 | 3 | 4 | 5 | 6 | 8 |
| I4 | ADD R6,R4,R5 | 4 | 5 | 6 | 11 | 12 |
| I5 | ADD R2,R1,R3 | 5 | 6 | 9 | 10 | 11 |
| I6 | MUL R3,R6,R2 | 6 | 7 | 10 | 13 | 16 |
| I7 | ADD R1,R5,?? | 7 | 8 | 12 | 17 | 18 |

**Latency of the multiplier.** I1: 7 − 4 = **3**. I2 and I6 agree (10 − 7, 16 − 13).

**Latency of the adder.** I4: 12 − 11 = **1**. I5 and I7 agree. I3 shows 8 − 6 = 2. I3 is the exception: something delayed its broadcast. Use the smallest value of Write − Execute.

**Is the multiplier pipelined?** I2 has no dependence on an earlier instruction. It issues in 4, so it could begin in 5. It begins in 7. That is the first cycle after I1 completes its 3 cycles (4, 5, 6). **Not pipelined.**

**Number of adder RS.** I5 could issue in 7 (Decode 6). It issues in 9. In cycles 7 and 8, I3 and I4 hold adder RS. I3 writes in 8, and I5 issues in 8 + 1 = 9. Thus the adder has **2** RS.

**Number of multiplier RS.** No MUL issues late. I1 and I2 hold RS at the same time. Thus there are **at least 2**. The table cannot tell more.

**CDB priority.** I3 begins in 6 and the adder latency is 1, so I3 wants cycle 7. I1 wants cycle 7 also (4 + 3). I1 writes in 7 and I3 waits until 8. **MUL has priority.**

**The hidden operand.** I7 issues in 12 and begins in 17. It waited for an operand that came in cycle 16. I6 writes in 16, and I6 writes R3. Thus "??" is **R3**.

A brute-force check of all latencies, RS counts and priorities confirms that these answers are the only ones that reproduce the table.

### Example C: read the state of the reservation stations

A Tomasulo processor (no ROB) has 3 RS. Each instruction can use each RS. The processor issues one instruction in each cycle. The latencies are not known.

| Name | Busy | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | SUB | 9 | 4 | | |
| RS1 | Yes | MUL | | 2 | RS0 | |
| RS2 | Yes | ADD | | | RS1 | RS0 |

- **Issue order.** An RS can hold only the tag of an instruction that issued earlier. MUL holds the tag RS0, so SUB issued before MUL. ADD holds the tag RS1, so MUL issued before ADD. Order: **SUB, MUL, ADD**.
- **How many execute now?** Only SUB has both values. MUL and ADD wait for tags. Thus **at most 1** instruction executes (0 or 1). It is 0 if SUB waits for the unit or for the CDB.
- **Broadcast of SUB.** Value 9 − 4 = 5, tag RS0.
- **Broadcast of MUL.** Its first operand is the SUB result. Value 5 × 2 = **10**, tag **RS1**.
- **Broadcast of ADD.** Value 10 + 5 = **15**, tag **RS2**.
- **Was one of these three the last instruction issued?** Yes. ADD was the last of the three. All three RS have been busy since then. A later instruction had no RS, so it did not issue.
- **Are these the last three instructions issued?** Not necessarily. A different instruction could issue after SUB, complete, and free its RS before MUL or ADD issued.

(The last two answers are my reasoning. No instructor key exists for this type of question.)

### Example D: RAT and register file, cycle by cycle

Use the slide program of section 2.5 with these numbers: add latency 1, FP-Cmplx latency 4. `1: F1 = F2 / F3` issues into C1 in cycle 1 and writes in cycle 6. `3: F1 = F2 + F3` issues into A3 in cycle 3 and writes in cycle 5. F2 and F3 are in the RF.

| End of cycle | RAT entry of F1 | F1 in the RF |
|---|---|---|
| 1 | C1 | old value |
| 3 | A3 | old value |
| 5 | RF | result of instruction 3 |
| 6 | RF | result of instruction 3 (no change) |

In cycle 6, C1 broadcasts. The RAT entry of F1 is not C1. The RF keeps the result of instruction 3. This is correct, because instruction 3 is the last writer of F1 in program order.

## 4. Common mistakes

- You let an instruction begin in the same cycle as its Issue, or in the same cycle as the broadcast of its operand. Correct: one cycle later (T5, T6).
- You take the operand from the first writer of a register. Correct: the **last earlier** writer in program order.
- You free the RS when execution begins. Correct: at Write Result (T4). The next instruction issues in W + 1.
- You forget that Issue is in order. If one instruction waits for an RS, all later instructions wait also, even if their RS type is free (T3).
- You keep a unit busy while its result waits for the CDB. Correct: the unit is free after L cycles (T10).
- You forget to check the CDB for each row. Two results in one cycle is not possible.
- You read the latency from an instruction that lost the CDB. Use an instruction without a conflict.
- You say "N RS" when the table shows only that N are in use and no instruction waited. Then the answer is "at least N".
- You write an old result into the RF when the RAT holds a newer tag.
- You fill in both V and Q for one operand. Exactly one of them has content.

## 5. Summary sheet

```
Issue     : next instr -> free RS (else stall). Read RF values or RAT tags. RAT[dest] = this RS.
Execute   : capture tags from the CDB. All operands there -> ready -> compete for the unit (oldest first).
Write     : broadcast value + tag. RF and RAT change ONLY IF RAT[dest] is still this RS. Free the RS.

Issue   >= Decode + 1, one per cycle, in order, needs a free RS (free in W + 1 of the old owner)
Execute >= Issue + 1,  >= W(producer) + 1,  unit free (busy E .. E+L-1 if not pipelined)
Write    = Execute + L, or later if the CDB is taken (the loser waits 1 cycle and tries again)

Reverse:  latency        = Write - Execute of an instruction with no CDB conflict
          not pipelined  = a ready instruction waited until the previous one completed L cycles
          RS count       = instructions of that type that hold an RS in the cycle before a late Issue
          hidden operand = register whose producer writes in (Execute - 1)
          CDB priority   = two want the same cycle; the one that writes in it has priority
RS state: a tag points to an OLDER instruction. Only an RS with two values can be in execution.
```

## 6. Answers to the checks

1. Renaming removes WAR and WAW (the false or name dependences). The processor must still obey RAW (true dependences).
2. The value of F2 in the register file is old. RS number 1 (A1) will produce the new value. The instruction records the tag (1) and waits for it on the CDB.
3. A2 holds the tag (4) for F1 and the tag (1) for F2. It holds no value. The RAT entry of F4 becomes 2. [s8]
4. The older one (rule T11, "oldest first" on slide 9).
5. The RF does not change. The RAT does not change. RS 4 becomes free. The RS that holds the tag (4) captures the value.
6. F2 is the destination of I2, which is in LD2 and has not written. Thus the first operand is a tag (Qj = LD2). F4 is in the register file with the value 2.5. Thus the second operand is a value (Vk).
7. Execute = max(5 + 1, 6 + 1, 9 + 1) = 10. Write = 10 + 2 = 12.
8. The MUL wants 5 + 4 = 9. The ADD wants 8 + 1 = 9. The ADD writes in 9. The MUL writes in 10. Yes, a second MUL can begin in 9: the multiplier was busy in 5, 6, 7, 8 only (T10).

## 7. Notes for the tutor

- The learner did this for the midterm. Ask checks 1 to 6 fast. If they are correct, go directly to 2.8.
- Spend most time on: the procedure of 2.8, Example A (forward) and Example B (reverse). Let the learner fill in each row before you show the "Why" column.
- Make the learner say the rule number (T3, T4, T7, T9) for each delayed cell. The exam asks "Explain:".
- Example C is the Sample Final 1 type. Make sure that the learner can give the reason "a tag points to an older instruction".
- The conflict example of 2.9 is not solved in the slides. The two tables are derived. Use them to show the effect of the priority.
- Do not teach the ROB or Commit here. They are in L06. Do not teach load and store ordering. It is in L07.
- All tables in this lesson come from the timing simulator of the course (`run()`), with the rules of `01-CONVENTIONS.md`.
- After the lesson, send the learner to `problems/P05-tomasulo.md`.
