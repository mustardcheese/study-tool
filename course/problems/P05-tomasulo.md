# P05 - Tomasulo's Algorithm: practice problems
> Solutions: `solutions/S05-tomasulo.md`. Rules: `01-CONVENTIONS.md`, section 4 (T1 to T11).
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

In all timing tables, "Execute" is the cycle in which execution **begins**. An instruction that loses the CDB waits one cycle and tries again.

## Part A: quick checks (about 1-2 minutes each)

A1. Name the three steps of Tomasulo's algorithm, in order. Which step renames the destination register?

A2. What do the fields Vj, Vk, Qj and Qk of a reservation station (RS) hold?

A3. True or false, with a reason: "An RS becomes free when its instruction begins to execute."

A4. An instruction in RS A2 broadcasts a result for register R3. The RAT entry of R3 is A3. What happens to the register file, to the RAT, and to an RS that holds the tag A2?

A5. A MUL (latency 6) begins to execute in cycle 9. The CDB is free. In which cycle does it write its result? The multiplier is not pipelined. What is the first cycle in which a different MUL can begin?

A6. An ADD issues in cycle 7. The producers of its two operands write in cycles 5 and 7. The adder is free. What is the first cycle in which the ADD can begin to execute?

A7. True or false, with a reason: "A MUL waits for a free multiplier RS. The next instruction is an ADD, and an adder RS is free. The ADD can issue before the MUL."

A8. The adder has 2 RS. Two ADD instructions issue in cycles 3 and 4. They write in cycles 9 and 6. A third ADD is decoded in cycle 4. In which cycle does it issue?

A9. Two ready instructions want the same unit. Which one does the usual heuristic select? Does a different selection give a wrong result?

A10. What two items does the CDB carry in a broadcast? Who reads them?

## Part B: exam-style problems

### B1. [12 points, 10 minutes] Timing table, lecture format

A single-issue processor uses Tomasulo's algorithm (no ROB). The first instruction issues in cycle 1.

- Latencies: load 2 cycles, ADD and SUB 2 cycles, MUL 4 cycles, DIV 8 cycles.
- Reservation stations: 2 load buffers, 2 for the adder (ADD and SUB), 2 for the multiplier/divider (MUL and DIV).
- One adder and one multiplier/divider. They are not pipelined. The load unit can start one load in each cycle.
- One CDB. If two instructions want the CDB in the same cycle, the older instruction (program order) has priority.
- The base registers (R1) are ready. F0 is ready.

Fill in the table.

| | Instruction | Issue | Execute | Write Result |
|---|---|---|---|---|
| I1 | L.D F2, 0(R1) | | | |
| I2 | MUL.D F4, F2, F0 | | | |
| I3 | L.D F6, 8(R1) | | | |
| I4 | SUB.D F8, F6, F2 | | | |
| I5 | DIV.D F10, F4, F6 | | | |
| I6 | ADD.D F6, F8, F2 | | | |
| I7 | ADD.D F2, F6, F0 | | | |

For each instruction that issues late, or that writes later than Execute + latency, give the reason.

### B2. [15 points, 12 minutes] Timing table, midterm format

A single-issue processor uses Tomasulo's algorithm (no ROB).

- One adder for ADD and SUB: latency 2, **not pipelined**, 2 reservation stations.
- One multiplier: latency 4, **pipelined** (it can start one new MUL in each cycle), 2 reservation stations.
- One CDB. MUL has priority over ADD and SUB. Between two instructions of the same class, the older one has priority.

Fill in the table.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result |
|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | | | |
| I2 | MUL R4,R2,R2 | 2 | 3 | | | |
| I3 | ADD R5,R2,R3 | 3 | 4 | | | |
| I4 | ADD R6,R1,R5 | 4 | 5 | | | |
| I5 | SUB R2,R4,R5 | 5 | 6 | | | |
| I6 | MUL R3,R6,R2 | 6 | 7 | | | |
| I7 | ADD R1,R5,R3 | 7 | 8 | | | |

For each cell that is later than the earliest possible cycle, give the reason in a few words.

### B3. [20 points, 15 minutes] Read a timing table

A single-issue processor uses Tomasulo's algorithm in its floating-point unit. The unit has one adder and one multiplier, each with its own set of reservation stations. There is only one CDB, and a broadcast takes a full cycle. The table shows, for each instruction, the cycle in which it is fetched, decoded, issued, begins to execute, and writes its result.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result |
|---|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 3 | 4 | 9 |
| I2 | ADD R4,R2,R3 | 2 | 3 | 4 | 5 | 7 |
| I3 | MUL R5,R2,R2 | 3 | 4 | 5 | 9 | 15 |
| I4 | MUL R6,R4,R1 | 4 | 5 | 10 | 14 | 19 |
| I5 | ADD R2,R1,R4 | 5 | 6 | 11 | 12 | 14 |
| I6 | ADD R3,R5,R2 | 6 | 7 | 12 | ?? | ?? |
| I7 | ADD R1,??,R3 | 7 | 8 | 13 | 20 | 22 |

A) [2 points] What is the latency of the adder? ______ . Explain:

B) [3 points] What is the latency of the multiplier? ______ . Explain:

C) [3 points] Is the multiplier pipelined (yes or no)? ______ . Explain:

D) [3 points] How many reservation stations are there for the multiplier? ______ . Explain:

E) [3 points] In which cycle does I6 begin to execute? ______ . Explain:

F) [3 points] Which register does "??" represent in I7? ______ . Explain:

G) [3 points] If the priority for the CDB depends on the type of instruction, between ADD and MUL the priority goes to ______ . Explain:

### B4. [20 points, 15 minutes] Read a timing table, second processor

A different single-issue Tomasulo processor has one adder (for ADD and SUB) and one multiplier, each with its own set of reservation stations. There is one CDB.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result |
|---|---|---|---|---|---|---|
| I1 | ADD R1,R2,R3 | 1 | 2 | 3 | 4 | 5 |
| I2 | MUL R4,R1,R2 | 2 | 3 | 4 | 6 | 10 |
| I3 | MUL R5,R1,R1 | 3 | 4 | 5 | 7 | 11 |
| I4 | SUB R6,R2,R3 | 4 | 5 | 6 | 7 | 8 |
| I5 | ADD R2,R6,R1 | 5 | 6 | 7 | 9 | 12 |
| I6 | ADD R3,R5,R2 | 6 | 7 | 9 | ?? | ?? |
| I7 | MUL R1,R6,?? | 7 | 8 | 10 | 15 | 19 |

A) [2 points] What is the latency of the adder? ______ . Explain:

B) [2 points] What is the latency of the multiplier? ______ . Explain:

C) [3 points] Is the multiplier pipelined (yes or no)? ______ . Explain. Explain also why I3 begins in cycle 7 and not in cycle 6.

D) [3 points] How many reservation stations are there for the adder? ______ . Explain:

E) [3 points] Between ADD/SUB and MUL, the priority for the CDB goes to ______ . Explain each cycle of the delay of I5.

F) [2 points] In which cycle does I6 begin to execute? ______ . Explain:

G) [3 points] Which register does "??" represent in I7? ______ . Explain:

H) [2 points] What is the smallest number of multiplier reservation stations that agrees with this table? ______ . Explain:

### B5. [10 points, 8 minutes] State of the reservation stations

A processor uses Tomasulo's algorithm (no ROB). It has a total of 5 reservation stations. Any instruction can use any reservation station. The processor is 1-wide. Do not make any assumptions about the execution latencies. The current state of the reservation stations is:

| Name | Busy? | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | ADD | | 16 | RS3 | |
| RS1 | Yes | DIV | | | RS0 | RS2 |
| RS2 | Yes | SUB | 20 | 12 | | |
| RS3 | Yes | MUL | 3 | | | RS2 |
| RS4 | No | | | | | |

Vj is the first operand and Vk is the second operand (SUB computes Vj − Vk, DIV computes Vj / Vk).

1. [2 points] In which order were these four instructions issued?
2. [2 points] Let X be the number of instructions that are being executed now. What can you infer about X?
3. [1 point] When the SUB instruction broadcasts, which reservation stations capture the value, and in which field?
4. [2 points] When the MUL instruction broadcasts its result, what data value and what tag does it put on the CDB?
5. [1 point] When the DIV instruction broadcasts its result, what data value and what tag does it put on the CDB?
6. [1 point] True or False, with a reason: "We can say for sure that DIV is the last instruction that this processor issued."
7. [1 point] True or False, with a reason: "If RS4 did not exist (4 reservation stations, all busy as shown), we could say for sure that DIV is the last instruction that this processor issued."

### B6. [12 points, 10 minutes] RAT and register file contents

A single-issue processor uses Tomasulo's algorithm (no ROB).

- Adder (ADD and SUB): latency 1, reservation stations A1, A2, A3.
- Multiplier: latency 4, reservation stations M1, M2.
- An instruction takes the free reservation station with the lowest number in its group.
- In one cycle, the processor does Write Result before Issue. An instruction that issues in the cycle of a broadcast gets the value.
- Before cycle 1, the register file (RF) holds R1 = 4, R2 = 6, R3 = 2, R4 = 10, R5 = 1. All RAT entries say "RF".

The timing is given:

| | Instruction | Issue | Execute | Write Result |
|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 1 | 2 | 6 |
| I2 | ADD R4,R1,R3 | 2 | 7 | 8 |
| I3 | ADD R1,R2,R5 | 3 | 4 | 5 |
| I4 | SUB R5,R1,R3 | 4 | 6 | 7 |
| I5 | MUL R2,R4,R5 | 5 | 9 | 13 |

The first register after the opcode is the destination. `SUB R5,R1,R3` computes R5 = R1 − R3.

A) [2 points] Which reservation station does each instruction use?

B) [3 points] Fill in the state at the **end of cycle 4**.

| Register | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| RAT (RF or an RS name) | | | | | |
| RF value | | | | | |

C) [3 points] Fill in the same table for the **end of cycle 6**.

D) [2 points] Give the fields Op, Vj, Vk, Qj, Qk of A1 at the end of cycle 6.

E) [2 points] Give the RF values after cycle 13. Which result on the CDB never goes into the register file? Why?

## Part C: challenge

### C1. Four changes to one processor

Use the processor and the instruction sequence of B2. In the original processor, I7 writes its result in cycle 23.

For each change below (one change at a time), give the cycle in which I7 writes its result. Explain why the change helps or does not help.

(a) The adder has 3 reservation stations.

(b) The adder is pipelined.

(c) ADD and SUB have priority over MUL on the CDB.

(d) The multiplier is **not** pipelined.

### C2. Which states can exist?

Each table shows part of the reservation stations of a Tomasulo processor (no ROB). For each table, say if the state can exist. Give the reason.

(a)

| Name | Busy? | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | ADD | | 5 | RS1 | |
| RS1 | Yes | MUL | | 2 | RS0 | |

(b)

| Name | Busy? | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | ADD | 7 | | | RS2 |
| RS1 | Yes | SUB | 1 | 1 | | |
| RS2 | No | | | | | |

(c)

| Name | Busy? | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | MUL | | 4 | RS0 | |

(d)

| Name | Busy? | Op | Vj | Vk | Qj | Qk |
|---|---|---|---|---|---|---|
| RS0 | Yes | SUB | 8 | 3 | | |
| RS1 | Yes | ADD | | | RS0 | RS0 |
| RS2 | Yes | MUL | 2 | | | RS0 |
