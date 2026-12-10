# L02 - Pipelining Review

> **Source:** Lecture 02 slides, "Pipelining Review". Slide references look like `[s12]`.
> **Exam weight: low as a separate problem.** No sample exam has a pipelining problem. But the ideas (cycle time, latency, throughput, dependences) are the base for L03 to L08.
> **Rules for the equations:** `01-CONVENTIONS.md`, sections 1 and 2.
> **Before this lesson:** L01 (Iron Law, latency and throughput).
> **Status:** refresher. Most slides are datapath diagrams. This lesson describes them in words.

## 1. What you must be able to do

1. Compare three designs: many cycles per instruction, one long cycle per instruction, and a pipeline.
2. Name the five pipeline stages and say what a latch does.
3. Follow one instruction through the pipeline, cycle by cycle.
4. Calculate the cycle time, the instruction latency, the throughput and the speedup from a table of stage times.
5. Explain why pipelining makes latency worse and throughput better.
6. Explain why more stages cause problems: control dependences and data dependences.

## 2. The ideas, one step at a time

### 2.1 Design 1: many cycles for each instruction

The first slide shows a simple datapath. A **datapath** is the set of hardware units that hold and process the data of an instruction. [s2]

What the diagram shows:

- One shared bus connects all units.
- Registers PC, A, B, MAR (memory address register) and IR (instruction register) load a value from the bus. Each has a load signal: LdPC, LdA, LdB, LdMAR, LdIR.
- The ALU gets its inputs from A and B. The signal `func` selects the operation.
- The register file (Regs) has a data input (Din), a data output (Dout), a write signal (WrREG) and a register number (regno).
- The memory has an address input (Addr, from MAR), a data input (Din), a data output (Dout) and a write signal (WrMEM).
- Four drivers put a value on the bus: DrPC, DrALU, DrREG, DrMEM.

**Microcode** is a small program in the processor. For each instruction it sets the control signals, one step in each cycle. The slide says: "Simple datapath, write microcode for it". [s2]

The disadvantage: an instruction takes several cycles. This datapath needs 3 cycles even for a NOP. [s2]

(Not in the slides: the reason. Only one driver can put a value on the shared bus in each cycle. Each instruction must first be fetched: the PC goes to MAR, the memory word goes to IR, and the PC is incremented. Each of these steps uses the bus.)

In Iron Law terms: the cycle time is short, but the CPI is high.

**Check 1.** How many cycles does the datapath of slide 2 need for a NOP? Why is one cycle not possible?

### 2.2 Design 2: one cycle for each instruction

The second design has no shared bus. Each unit has its own wires. One instruction goes through all units in one clock cycle. [s3]

What the diagram shows, from left to right:

- The PC gives the address to the instruction memory (Instr Mem).
- An adder calculates PC + 1. A second adder calculates the branch target. A multiplexer (MUX) at the top selects the next PC.
- The register file (RF) reads the source registers. A sign-extend unit (SE) makes the immediate value.
- A MUX selects the second ALU input. The ALU calculates the result or the memory address.
- The data memory (Data Mem) has an address input (A) and a data input (D).
- A last MUX selects the ALU result or the memory data. A wire brings this value back to the RF, which writes it.

Result: the CPI is 1 for most instructions. [s3]

The disadvantage: the clock cycle time is long. It must be long enough to complete the most time-consuming instruction. [s3]

Slide 6 shows the same datapath with the title "Without pipeline – ADD takes 1 cycle". The ADD goes through instruction memory, RF and ALU, and the result goes back to the RF, all in one long cycle. [s6]

In Iron Law terms: the CPI is low, but the cycle time is long.

**Check 2.** Use the stage times of slide 12: fetch 1.0 ns, register read 0.6 ns, ALU 0.9 ns, data memory 1.2 ns, register write 0.4 ns. An ADD does not use the data memory. A load uses all five. What is the clock cycle time of the one-cycle design?

### 2.3 The oil transport analogy

How do you move oil? [s4]

- **Plan A:** move 1,000,000 gallons at a time. Buy a tanker ship. Fill it, sail for 30 days, empty it, go back. Repeat.
- **Plan B:** move 100 gallons at a time. Buy a speedboat. Take a barrel, sail for 2 days, unload, go back. Repeat.
- **Plan C:** the slide shows a picture of an oil pipeline.

The slide gives no text for Plan C. This explanation is derived. (Not in the slides.) In a pipeline, oil goes in at one end continuously, and oil comes out at the other end continuously. One gallon still needs a long time to go through. But the pipe holds many gallons at the same time, at different positions. Thus the throughput is high and does not depend on the length of the trip.

A processor pipeline does the same with instructions.

**Check 3.** In the oil pipeline, which quantity is good: the time for one gallon to go through, or the number of gallons that arrive each hour?

### 2.4 Design 3: the pipelined datapath

A **pipeline** divides the work of an instruction into **stages**. Each stage takes one clock cycle. Different instructions are in different stages at the same time.

A **latch** (pipeline register) is a register between two stages. At the end of each cycle, the latch stores the results of the stage before it. In the next cycle, the stage after it uses these stored values.

The slide shows the datapath of 2.2 with four latches. The latches divide it into five stages. [s5]

| Stage | Name | Units in the diagram |
|---|---|---|
| IF | instruction fetch | PC, instruction memory, the adder for PC + 1 |
| ID | instruction decode | register file (RF), sign extend (SE) |
| EX | execute | ALU and its input MUX, the adder for the branch target, the BEQ decision |
| MEM | memory | data memory |
| WB | write back | the last MUX. A wire brings the result back to the RF |

More details of the diagram: [s5]

- The four latches are between IF and ID, ID and EX, EX and MEM, MEM and WB.
- The MUX that selects the next PC gets the branch target from the EX stage. A box named BEQ in the EX stage controls this MUX. Thus the processor knows the outcome of a branch only when the branch is in EX, its third stage.
- The RF is used in two stages: ID reads it, and WB writes it.

**Check 4.** A pipeline has N stages. How many latches are between the stages? In which stage is the data memory?

### 2.5 One ADD goes through the pipeline

Slides 7 to 11 show one ADD instruction, one cycle on each slide. On each slide, a red latch shows where the values of the ADD are stored. [s7-s11]

| Cycle | The ADD is in | Red latch on the slide | What happens |
|---|---|---|---|
| 1 | IF | none | the instruction memory reads the instruction |
| 2 | ID | IF/ID | the RF reads the source registers |
| 3 | EX | ID/EX | the ALU adds |
| 4 | MEM | EX/MEM | the result goes through. An ADD does not use the data memory |
| 5 | WB | MEM/WB | the RF writes the result |

(The column "What happens" is derived from the diagram. The slides show only the red latch.)

The ADD now takes 5 cycles, not 1.

**Check 5.** An ADD is fetched in cycle 7. In which cycle does it write its result to the RF?

### 2.6 Is it faster? Latency

"Instruction takes 5 cycles now! Instruction latency longer now." [s12]

**Instruction latency** is the time from the start to the end of one instruction.

Two rules: [s12]

- The latch at the end of each stage adds latency.
- The **longest stage** sets the clock cycle time. All stages use the same clock.

Slide example: [s12]

| Stage | Time |
|---|---|
| IF | 1.0 ns |
| ID | 0.6 ns |
| EX | 0.9 ns |
| MEM | 1.2 ns |
| WB | 0.4 ns |

| Design | Cycle time | Number of cycles | Instruction latency |
|---|---|---|---|
| 1-stage | 4.1 ns (sum) | 1 | 4.1 ns |
| 5-stage | 1.2 ns (max) | 5 | 5 × 1.2 = 6.0 ns |

The latency of one instruction is worse: 6.0 ns, not 4.1 ns. Each stage gets 1.2 ns, also the stages that need less.

"But we are after instruction throughput, not latency!!!" [s12]

Note: the slide says that a latch adds latency, but the example numbers do not include a latch delay. If an exam gives a latch delay, add it to the cycle time. (Not in the slides: cycle time = longest stage + latch delay.)

**Check 6.** A design has four stages: 0.5 ns, 0.4 ns, 0.7 ns and 0.6 ns. Give the instruction latency of the 1-stage design and of the 4-stage pipeline.

### 2.7 Throughput and speedup

Slide 13 shows cycle 2 again. The ADD is in ID. (Derived, the slide has no text: the IF stage is now free. It fetches the next instruction in cycle 2. In each cycle a new instruction comes in.) [s13]

Thus the pipeline completes **one instruction per cycle**, after the initial warm-up period. The **warm-up period** is the first cycles, when the pipeline is not full yet. [s14]

**Instruction throughput** is the number of instructions completed per unit of time. [s14]

| Design | Cycle time | Instructions per cycle |
|---|---|---|
| 1-cycle | 4.1 ns (sum) | 1 |
| Pipeline | 1.2 ns (max) | 1 |

```
Speedup due to pipelining = cycle time of the 1-cycle design / cycle time of the pipeline
                          = sum of the stage times / longest stage time
                          = 4.1 / 1.2 = 3.42
```

"Note: ideally it would be 5". [s14]

Why it is not 5 (derived, not in the slides):

- The stages are not balanced. Only MEM uses the full 1.2 ns. If all five stages were 4.1 / 5 = 0.82 ns, the speedup would be 5.
- A latch delay makes the cycle longer.

In Iron Law terms: the pipeline keeps the CPI of 1 of Design 2 and gets a much shorter cycle time. The instruction count does not change.

**Check 7.** A pipeline has four stages: 2 ns, 3 ns, 1 ns and 2 ns. What is the speedup due to pipelining over the 1-cycle design?

### 2.8 How many stages?

The speedup is approximately equal to the number of stages. Idea: use very many stages. The Pentium 4 had more than 30. This gives a very high clock frequency. [s15]

The problem is **instruction dependences**. An instruction depends on an earlier instruction that is still in the pipeline. [s15]

**Control dependence.** The instruction to fetch next depends on the outcome of a branch.

- Slide example: a conditional branch is fetched. The comparison executes in stage 32. "What did we fetch for 32 cycles?" [s15]
- While the branch goes through the stages before its comparison, the processor does not know which instruction comes next. It must wait, or it fetches instructions that can be wrong.
- Lecture 03, slide 2, gives the count: if the branch decision is final in stage B, the processor does not know what to fetch for B − 1 cycles. For B = 32 this is 31 cycles. Slide 15 of this lecture says "32 cycles", which is approximately the same.
- In the 5-stage diagram, the BEQ decision is in EX (stage 3). The processor fetches 3 − 1 = 2 instructions before it knows the outcome. (Derived from the diagram.)

**Data dependence.** An instruction needs a value that an earlier instruction makes.

Slide example: [s15]

```
LW  R1,0(R2)    ; value from memory arrives in stage 40
ADD R2,R3,R1    ; but we need it in stage 25
```

The ADD is immediately after the LW. The ADD needs R1 in stage 25, but the LW has the value only in stage 40. The ADD must wait for 40 − 25 = **15 cycles**. [s15]

Conclusion: more stages give a shorter cycle time. But more stages also give more cycles of waiting for each dependence, so fewer instructions complete in each cycle. The CPI increases. The next lectures decrease these costs: branch prediction (L03) and out-of-order execution (L04 to L06).

This answers the question of Lecture 01, slide 6 ("Going from a 3-stage to 5-stage pipeline usually..."): the clock cycle time decreases, the number of instructions completed per cycle decreases, and the number of instructions in the program stays the same. (Derived. The slides do not give the answer.)

**Check 8.** In a deep pipeline, the branch comparison executes in stage 20. A load gets its value in stage 30, and the next instruction needs that value in stage 18. For how many cycles does the processor not know what to fetch after a branch? For how many cycles does the next instruction wait for the load?

## 3. Worked examples (exam style)

### Example A: the stage table

A processor has these stage times: IF 0.9 ns, ID 0.5 ns, EX 1.1 ns, MEM 1.5 ns, WB 0.5 ns.

1. 1-stage cycle time = sum = 0.9 + 0.5 + 1.1 + 1.5 + 0.5 = **4.5 ns**.
2. 5-stage cycle time = longest stage = **1.5 ns** (MEM).
3. Latency of one instruction: 1-stage = 4.5 ns. 5-stage = 5 × 1.5 = **7.5 ns**.
4. Throughput: 1-stage = 1 instruction per 4.5 ns. 5-stage = 1 instruction per 1.5 ns.
5. Speedup due to pipelining = 4.5 / 1.5 = **3.0**.

| Design | Cycle time | Number of cycles | Instruction latency | Instructions per cycle |
|---|---|---|---|---|
| 1-stage | 4.5 ns | 1 | 4.5 ns | 1 |
| 5-stage | 1.5 ns | 5 | 7.5 ns | 1 |

Points to see:

- The latency is worse (7.5 ns against 4.5 ns). The throughput is 3 times better.
- To make this pipeline faster, improve MEM first. An improvement of a different stage does not change the cycle time.

### Example B: the warm-up period

How long does the pipeline of Example A need for 1000 instructions? There are no dependences. (Not in the slides: the slides say only "after the initial warm-up period".)

1. The first instruction completes at the end of cycle 5.
2. After that, one instruction completes in each cycle. Instruction number N completes at the end of cycle N + 4.
3. 1000 instructions need 1004 cycles. Time = 1004 × 1.5 = **1506 ns**.
4. The 1-stage design needs 1000 × 4.5 = 4500 ns.
5. Speedup = 4500 / 1506 = **2.99**. For a long program the warm-up period is not important, and the speedup is 3.0.

### Example C: dependences in a deep pipeline

A pipeline has 14 stages. The branch comparison executes in stage 9. A load gets its value from memory in stage 12. An ADD needs its operands in stage 7.

- Control dependence: the processor does not know what to fetch for 9 − 1 = **8 cycles** after it fetches a branch.
- Data dependence: an ADD immediately after a load, which uses the load value, waits for 12 − 7 = **5 cycles**.
- Each of these cycles completes no instruction. The cycle time is short, but the number of instructions completed per cycle is lower than 1.

## 4. Common mistakes

- You say that pipelining makes one instruction faster. It makes the latency of one instruction longer. It improves the throughput.
- You use the sum of the stage times as the cycle time of the pipeline. The cycle time is the **longest** stage.
- You use the sum of the stage times as the latency of the pipeline. The latency is the number of stages × the cycle time.
- You say that a 5-stage pipeline gives a speedup of 5. That is the ideal. The real speedup is sum / max, and dependences make it lower.
- You say that the pipeline completes one instruction in each 5 cycles. After the warm-up period, it completes one instruction in each cycle.
- You improve a stage that is not the longest stage and expect a shorter cycle.
- You forget that more stages increase the cost of each branch and of each data dependence.

## 5. Summary sheet

```
1-cycle design:  cycle time = sum of the stage times      CPI = 1      latency = cycle time
pipeline:        cycle time = longest stage time (+ latch delay, if given)
                 latency of one instruction = number of stages × cycle time
                 throughput = 1 instruction per cycle (after the warm-up period)
speedup due to pipelining = sum of the stage times / longest stage time   (ideal = number of stages)
N instructions in a k-stage pipeline with no dependences = N + (k − 1) cycles

control dependence: branch decision in stage B  ->  B − 1 cycles with an unknown next instruction
data dependence:    value arrives in stage P, the next instruction needs it in stage Q  ->  wait P − Q cycles
```

| Design | Cycle time | CPI | Problem |
|---|---|---|---|
| Many cycles per instruction (microcode) | short | high (3 or more) | many cycles for each instruction |
| One cycle per instruction | long (slowest instruction) | 1 | long cycle |
| Pipeline | short (longest stage) | 1 if there are no dependences | dependences, latch delay |

Stages: IF, ID, EX, MEM, WB. Four latches. Slide numbers: 4.1 ns (sum), 1.2 ns (max), latency 6.0 ns, speedup 3.42.

## 6. Answers to the checks

1. 3 cycles. One cycle is not possible because the units share one bus, and the steps of the fetch each use the bus. (The slide gives the number 3. The reason is derived.)
2. 4.1 ns. The cycle must be long enough for the load, which is the most time-consuming instruction (1.0 + 0.6 + 0.9 + 1.2 + 0.4). The ADD would need only 2.9 ns, but it also gets 4.1 ns.
3. The number of gallons that arrive each hour (throughput). The time for one gallon (latency) is long.
4. N − 1 latches. The data memory is in the MEM stage.
5. Cycle 11. (IF 7, ID 8, EX 9, MEM 10, WB 11.)
6. 1-stage: 0.5 + 0.4 + 0.7 + 0.6 = 2.2 ns. Pipeline: cycle = 0.7 ns, latency = 4 × 0.7 = 2.8 ns.
7. Sum = 8 ns. Longest stage = 3 ns. Speedup = 8 / 3 = 2.67.
8. Branch: 20 − 1 = 19 cycles. Load: 30 − 18 = 12 cycles.

## 7. Notes for the tutor

- This is a short refresher lesson. Plan 30 to 45 minutes. The learner knows the 5-stage pipeline from earlier courses.
- Teach in the order of section 2. The three designs (2.1, 2.2, 2.4) are one story: high CPI with a short cycle, CPI of 1 with a long cycle, then CPI of 1 with a short cycle.
- Spend most time on: the stage table (2.6, 2.7, Example A) and the two dependences (2.8, Example C). The learner must be able to say "longest stage sets the cycle time" and "latency is worse, throughput is better" without help.
- The learner cannot see the diagrams in this file. If the learner is confused, tell the learner to open slides 5 and 7 to 11 of the PDF.
- Do not teach forwarding, stalls in detail, or branch prediction here. The slides of this lecture do not have them. Branch prediction is L03.
- The explanations marked "derived" or "Not in the slides" are not on the slides: the reason for 3 cycles, Plan C, the cause of 3.42 and not 5, the warm-up count, and the answer to Lecture 01 slide 6.
- Slide 15 says "32 cycles" for a comparison in stage 32. Lecture 03 slide 2 says B − 1 cycles. Use B − 1, and tell the learner that an exam statement decides.
- After the lesson, send the learner to `problems/P02-pipelining.md`.
