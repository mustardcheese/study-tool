# L04 - Dependences and ILP

> **Source:** Lecture 4 slides, "Dependences and ILP". Slide references look like `[s12]`.
> **Exam weight: medium, indirect.** No problem of the three sample exams is only on this lecture. But the Tomasulo and ROB problems (Sample Midterm P4 and P5, Sample Final 1 P1) use its ideas: dependences, register renaming, out-of-order execution. Short questions on dependence types or ILP are possible.
> **Rules:** `01-CONVENTIONS.md` has no section for this lecture. The scheduling rules of this lesson are in section 2.3. They come from the cycle numbers on slides 13 to 15.
> **Before this lesson:** L02 (pipelining), L03 (branch prediction).
> **This is a refresher lesson.** You studied this topic for the midterm. The explanations are short. The worked examples in section 3 are the important part.

## 1. What you must be able to do

1. Say what "correct execution" means for a processor that does many instructions at the same time.
2. Explain "superscalar", "issue width" and "window size".
3. Find all RAW, WAR and WAW dependences in a code sequence.
4. Explain the difference between a dependence and a hazard, and between a true dependence and a false (name) dependence.
5. Rename the registers of a code sequence and show that only RAW dependences stay.
6. Calculate ILP = number of instructions / longest dependence path, also for a loop.
7. Give the execution cycle of each instruction for an in-order and an out-of-order processor with a given issue width.
8. Explain why ILP is not IPC.

## 2. The ideas, one step at a time

### 2.1 ILP and correct execution

**Instruction-level parallelism (ILP)** is the execution of more than one instruction at the same time. A pipeline completes at most 1 instruction in each cycle. To get more, the processor needs more logic. This is the step from the 486 (pipelined) to the Pentium. [s2]

The ISA defines execution **one instruction at a time**: fetch the instruction, read its sources, do the operation, write the destination, increment the PC. Then do the next instruction. [s3]

A pipeline already breaks this rule. It fetches I2 before I1 is complete. It works on different steps of different instructions at the same time. [s4]

**Correct execution** means: the processor state (registers, PC, memory) is the same as if the processor had executed the instructions one at a time. The processor can squash instructions that are not part of the correct execution. Examples: instructions fetched after a taken branch, instructions after a page fault. [s5]

The toll booth picture [s6]: four cars (A, B, C, D) travel in a fixed order. At the toll they use two lanes at the same time. After the toll they are in the same order again. A person who looks only before and after the toll sees no difference.

This is the **illusion of sequentiality**. If all looks correct from outside, the processor can do what it wants inside. [s7]

- The outside view is the **architecture** (the ISA).
- The inside is the **microarchitecture**: all that the ISA does not define. Examples: pipelining, caches, branch prediction.

**Check 1.** A pipelined processor fetches I2 before I1 has written its result. Why is this still correct execution?

### 2.2 Superscalar processors and issue width

The simple recipe for ILP: [s8]

1. Read and decode some instructions in each cycle. A processor that fetches 1 instruction for each cycle cannot execute more than 1 for each cycle.
2. If the instructions are independent, do them at the same time.
3. If they are not independent, do them one at a time.

Example, the original Pentium [s9]: Fetch gets up to 32 bytes. Decode1 decodes up to 2 instructions. Then there are two parallel pipes, each with Decode2 (read the operands, check the dependences), Execute and Writeback.

Three types of processor: [s10]

- A **scalar** processor executes one instruction at a time. A pipelined processor is scalar.
- A **vector** processor executes one instruction at a time, but on vector data. `X[0:7] + Y[0:7]` is one instruction.
- A **superscalar** processor can execute more than one unrelated instruction at the same time. Example: `ADD X + Y` and `MUL W * Z`.

The decode stage must find the parallelism that is "legal". For two instructions it checks: [s11]

- Is there a **data dependence**? Does one instruction make a value that the other needs? Do both write the same register?
- Is there a **resource conflict**? Example: most processors have one divider. Two divides cannot execute at the same time.

A processor that can do N instructions for each cycle in the ideal case is "N-way superscalar", "N-issue" or "N-wide". N is the **issue width**. It is the peak execution bandwidth. 3 to 6 is typical. [s12]

**Check 2.** Is a 5-stage pipelined processor scalar or superscalar? What is its maximum IPC?

### 2.3 In-order scheduling: the two slide examples

The slides use a simple model. All instructions are already fetched and decoded. Each instruction executes in one cycle ("single-cycle"). The question is only: in which cycle does each instruction execute?

The rules of the model (the slides do not list them; they follow from the cycle numbers on slides 13 to 15):

| Rule | Statement |
|---|---|
| S1 | An N-issue processor executes at most N instructions in each cycle. |
| S2 | If B reads a register that A writes (RAW), B executes in a **later** cycle than A. |
| S3 | If B writes a register that A reads (WAR), B can execute in the **same** cycle as A, or later. B cannot execute before A. |
| S4 | If B writes a register that A also writes (WAW), B cannot execute before A. The slides do not show the two in the same cycle. In the problems of this course material the result does not depend on that case. |
| S5 | **In-order:** an instruction cannot execute in an earlier cycle than an instruction that is before it in the program. If one instruction must wait, all later instructions wait. |
| S6 | **Out-of-order:** each ready instruction can execute. If more than N are ready, the oldest go first. (The tie rule is not in the slides.) |

**2-issue, in-order** [s13]:

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `ADD R1, R2, R3` | 1 | first instruction |
| I2 | `SUB R4, R1, R5` | 2 | reads R1 from I1 (RAW). Cycle 1 is not possible |
| I3 | `XOR R6, R7, R8` | 2 | independent, but it cannot go before I2 (in-order). It goes with I2 |
| I4 | `SW R6, 0(R4)` | 3 | reads R6 from I3 and R4 from I2. Both execute in cycle 2 |
| I5 | `MUL R6, R5, R9` | 3 | goes with I4. It writes R6 that I4 reads (WAR). The same cycle is permitted |
| I6 | `ADD R7, R1, R6` | 4 | reads R6 from I5 (RAW) |
| I7 | `SLR R6, R1, R4` | 4 | goes with I6 |

Result: 7 instructions in 4 cycles. CPI = 4 / 7 = 0.57.

"Why cycle 3?" (the question on the slide for I4): I4 has RAW dependences on I2 and on I3. Both execute in cycle 2. Thus I4 must wait for cycle 3.

**3-issue, in-order** [s14]: the cycles are the same: 1, 2, 2, 3, 3, 4, 4. The third slot does not help. I4 cannot use the free slot in cycle 2, because of its RAW dependences. I6 cannot use the free slot in cycle 3, because it reads R6 from I5. Still 7 instructions in 4 cycles.

Note: the body of slide 14 says "execute up to two at a time". That is a copy of slide 13. The title is correct: three.

Lesson of the two examples: more issue width does not help if the dependences do not permit parallel execution.

**Check 3.** In the 2-issue in-order example, I3 has no dependence on I1 or I2. Why does it not execute in cycle 1?

### 2.4 Reordering: the third slide example

Now the 2-issue processor can execute the instructions in a different order. [s15]

| | Instruction | Cycle | Reason |
|---|---|---|---|
| I1 | `ADD R1, R2, R3` | 1 | |
| I2 | `SUB R4, R1, R5` | 2 | RAW on I1 (R1) |
| I3 | `XOR R6, R7, R8` | **1** | independent. It moves up to cycle 1 |
| I4 | `SW R6, 0(R4)` | 3 | RAW on I3 (R6) and on I2 (R4). I2 executes in cycle 2 |
| I5 | `MUL R6, R5, R9` | 3 | its sources are ready in cycle 1. But it writes R6, and I4 must first read the R6 of I3 (WAR). It cannot go before I4 |
| I6 | `ADD R7, R1, R6` | 4 | RAW on I5 (R6) |
| I7 | `SLR R6, R1, R4` | 4 | its sources are ready in cycle 3. But it writes R6, and I6 must first read the R6 of I5 (WAR). It cannot go before I6 |

Result: still 7 instructions in 4 cycles. Reordering alone gives nothing here.

The cause is the register R6. I3, I5 and I7 all write R6. The instructions I5 and I7 do not need a value from the instructions before them. They only use the same register **name**. Sections 2.7 and 2.8 remove this problem.

**Check 4.** In the reordering example, cycle 2 holds only I2. Why can I5 not use the free slot of cycle 2?

### 2.5 The types of dependence

In all definitions, A is before B in program order. [s16, s18-s20]

| Name | Other names | Definition | Example |
|---|---|---|---|
| **RAW** (read after write) | true dependence | A writes a location. B reads it. B needs the value of A | A: `R1 = R2 + R3`, B: `R4 = R1 * R4` |
| **WAR** (write after read) | anti-dependence | A reads a location. B writes it. If B writes before A reads, A gets the wrong value | A: `R1 = R3 / R4`, B: `R3 = R2 * R4` |
| **WAW** (write after write) | output dependence | A and B write the same location. If B writes first, the location ends with the value of A, which is wrong | A: `R1 = R2 + R3`, B: `R1 = R3 * R4` |

The slides say: "B has a RAW dependence on A".

A **control dependence** exists when the instructions after a branch depend on the outcome of the branch. The solutions are branch prediction and predication (L03). [s16]

Data dependences exist for registers and for memory. [s17]

- Register dependences use the register number. The register names are known at decode.
- Memory dependences use the memory address. This is harder: the address is not known until execute.

What happens if the processor ignores a dependence? Start values: R1 = 5, R2 = −2, R3 = 9, R4 = 3. [s21]

| Type | Code | Correct order (A, then B) | Wrong order (B, then A) |
|---|---|---|---|
| RAW | A: `R1 = R2 + R3`, B: `R4 = R1 * R4` | R1 = 7, R4 = 7 × 3 = 21 | R4 = 5 × 3 = **15**, R1 = 7 |
| WAR | A: `R1 = R3 / R4`, B: `R3 = R2 * R4` | R1 = 9 / 3 = 3, R3 = −6 | R3 = −6, R1 = −6 / 3 = **−2** |
| WAW | A: `R1 = R2 + R3`, B: `R1 = R3 * R4` | R1 = 7, then R1 = 27 | R1 = 27, then R1 = **7** |

**How to find all dependences in a code sequence.** Do these steps for each instruction B, from top to bottom. (The slides show dependences as arrows. They do not give a procedure. This procedure gives each direct dependence one time.)

1. For each **source** register of B: find the last instruction A before B that writes this register. B has a RAW dependence on A.
2. For the **destination** register of B: find the last instruction A before B that writes this register. B has a WAW dependence on A.
3. For the **destination** register of B: find each instruction A before B that reads this register and that is after the writer of step 2. (If step 2 found no writer, look at all instructions before B.) B has a WAR dependence on each such A.

Traps:

- A store (`SW R6, 0(R4)`) and a branch (`BNEZ R1, top`) write no register. All their registers are sources.
- The first register of `ADD R1, R2, R3` is the destination.
- If no instruction in the sequence writes a source register, the value comes from before the sequence. There is no dependence in the sequence.

**Check 5.** R1 = 8, R2 = 2, R3 = 5. A: `R4 = R1 + R2`. B: `R1 = R2 * R3`. Which type of dependence does B have on A? What is R4 if the processor executes B before A?

### 2.6 Dependences and hazards

A **dependence** is a property of the instructions in the code. A **hazard** needs the code **and** the hardware. [s22]

A hazard exists when two instructions with a dependence are so near to each other that the result of the program can change **on a given microarchitecture**.

Not all dependences cause hazards. Example (not in the slides): in a simple 5-stage pipeline, an instruction that reads R1 ten instructions after the write of R1 has a RAW dependence but no hazard. The value is in the register file long before the read.

**Check 6.** True or false: "If the code has no dependences, no processor has a hazard on it. If the code has a dependence, each processor has a hazard on it."

### 2.7 False dependences

The number of registers is finite. Most RISC ISAs have 32, x86 has 8, x86-64 has 16. At some time the program must use a register again and overwrite its value. [s23]

WAR and WAW dependences come only from this reuse of a register **name**. They are **name dependences**, also **false dependences**. No value goes from A to B. Only RAW is a **true dependence**.

If B uses a different register, the false dependence is gone. Start values as in section 2.5, and R5 = 4. [s24, s25]

| Type | Original code | Code with a new register | Result in each order |
|---|---|---|---|
| WAR | A: `R1 = R3 / R4`, B: `R3 = R2 * R4` | A: `R1 = R3 / R4`, B: `R5 = R2 * R4` | R1 = 3, R5 = −6. R3 stays 9 |
| WAW | A: `R1 = R2 + R3`, B: `R1 = R3 * R4` | A: `R5 = R2 + R3`, B: `R1 = R3 * R4` | R1 = 27, R5 = 7 |

With no dependence, each order gives the correct result.

Why not add more registers to the ISA? This is a bad solution. [s26]

- A change of the ISA can break binary compatibility. All code must be compiled again.
- It does not help against the reuse that comes from loops and function calls.
- It is not scalable.
- (x86-64 added registers, but in a way that is mostly compatible with old code.)

Reuse cannot be avoided. [s27]

- A loop body that writes R1 writes R1 again in each iteration. This makes many false dependences.
- Loop unrolling helps a little. But the registers run out, and the code becomes larger.
- Function calls are the same. If `printf` writes R1, each call uses R1 again. Inlining helps a little for short functions, with the same limits.

**Check 7.** Why are WAR and WAW dependences called "name dependences"? Give two reasons why "add more registers to the ISA" is not the solution.

### 2.8 Register renaming

The solution is in hardware. **Register renaming**: the processor has more registers than the ISA defines. It maps the ISA registers (the "logical" or "architected" registers) to **physical registers** for a time, so that no value is overwritten too early. [s28]

It needs: a mapping mechanism, the physical registers (some allocated, some free), and a mechanism to allocate and free them.

Slide example: [s29]

```
I1: ADD R1, R2, R3
I2: SUB R2, R1, R5
I3: AND R5, R11, R7
I4: OR  R8, R5, R2
I5: XOR R2, R4, R11
```

- I3 cannot execute before I2, because I3 overwrites R5 and I2 must read the old R5 (WAR).
- I5 cannot execute before I2, because I2 would then overwrite R2 with an old value (WAW).

The slide draws 5 arrows: RAW I2 on I1 (R1), RAW I4 on I2 (R2), RAW I4 on I3 (R5), WAR I3 on I2 (R5), WAW I5 on I2 (R2). The procedure of section 2.5 finds two more WAR dependences that the slide does not draw: I2 on I1 (R2) and I5 on I4 (R2).

The fix: [s30]

1. Give I3 a temporary name S for the value that it makes.
2. I4 uses that value. Change its source R5 to S also. All uses of R5 from I3 to the next instruction that writes R5 must change to S.
3. Remove the WAW in the same way: change R2 in I5 (and in the instructions after it) to T.

```
I1: ADD R1, R2, R3
I2: SUB R2, R1, R5
I3: AND S,  R11, R7
I4: OR  R8, S,  R2
I5: XOR T,  R4, R11
```

How does the hardware know when to rename? The simple solution: **rename for each instruction**. Each time the processor decodes an instruction that writes a register, it gives that register a new name. It remembers the name, and later readers use it. [s31]

In this course material, the procedure for renaming on paper is:

1. Go through the instructions in program order.
2. First change each source register to its current name. A register that no earlier instruction of the sequence has written keeps its ISA name.
3. Then give the destination a new name: P1 for the first instruction that writes a register, P2 for the second, and so on. Record "this ISA register is now Pk".

After renaming, only RAW dependences stay.

**Check 8.** Rename this sequence with the procedure above: `I1: ADD R1, R2, R3`, `I2: SUB R4, R1, R5`, `I3: ADD R1, R6, R7`, `I4: MUL R8, R1, R4`.

### 2.9 ILP as a number

1. Arrange the instructions by their dependences. An instruction goes one level below the lowest instruction that it depends on.
2. **ILP = number of instructions / length of the longest dependence path.** Count the instructions on the path, not the arrows. [s32]

Slide example: [s32]

```
I1: R2 = 17
I2: R1 = 49
I3: R3 = -8
I4: R5 = LOAD 0[R3]
I5: R4 = R1 + R2
I6: R7 = R4 - R3
I7: R6 = R4 * R5
```

| Level | Instructions | They depend on |
|---|---|---|
| 1 | I1, I2, I3 | nothing |
| 2 | I4, I5 | I4 on I3. I5 on I1 and I2 |
| 3 | I6, I7 | I6 on I5 and I3. I7 on I5 and I4 |

The longest path has 3 instructions (example: I1, I5, I6). **ILP = 7 / 3 = 2.33.** (Not in the slides. The slide gives the code and the formula. The PDF does not show the result.)

The longest path is also the minimum number of cycles in the model of section 2.3, with no limit on the issue width.

For the ILP of a program, use only the RAW dependences. Register renaming removes the name dependences, and branch prediction removes most control dependences (L05, slide 2).

**Check 9.** A code sequence has 12 instructions. Its longest dependence path has 4 instructions. What is its ILP?

### 2.10 Out-of-order scheduling and the window

**Dynamic scheduling** (out-of-order scheduling): in each cycle the processor finds the instructions whose operands are ready, and starts them. [s33]

```
I1: ADD R1, R2, R3
I2: SUB R4, R1, R5
I3: AND R6, R1, R7
I4: OR  R8, R2, R6
I5: XOR R10, R2, R11
```

- Cycle 1: operands ready for I1 and I5. Start I1 and I5.
- Cycle 2: operands ready for I2 and I3 (they waited for R1). Start I2 and I3.
- Cycle 3: I4 (it waited for R6 from I3). The slide stops after cycle 2.

The **window size (W)** is the number of instructions ahead that the processor looks at. Do not confuse it with the issue width (N). Example: a 4-issue out-of-order processor can have a 128-entry window. It looks at up to 128 instructions and starts at most 4 of them in each cycle. [s33]

In this example I5 executes before I2, I3 and I4. How does the processor keep the illusion of sequentiality? Slide 36 asks the question with the toll booth: four cars need 5 s, 5 s, 30 s and 5 s. One at a time takes 45 s. A "4-issue" toll booth takes 30 s, but the cars leave in a different order. The answer is the reorder buffer (L06).

**Check 10.** A 4-issue out-of-order processor has a 128-entry window. What is the maximum number of instructions that it starts in one cycle? Among how many instructions does it look for them?

### 2.11 ILP in a loop

Slide example: a loop that adds the squares of the values in a linked list. [s34, s35]

```
Loop prologue             Loop body                    Loop epilogue
(P1) LUI  R1, R0, 0xC738  top:                         bottom:
(P2) ORI  R1, R1, 0x4200  (1) LOAD F3, 0[R1]           (E1) SQRT F2, F2
(P3) SUB  F2, F2, F2      (2) FMUL F3, F3, F3
(P4) BEQZ R1, bottom      (3) FADD F2, F2, F3
                          (4) LOAD R1, 8[R1]
                          (5) BNEZ R1, top
```

The slides show the code and not the result. The analysis below is from the rules of this lesson. (Not in the slides.) Assumptions: RAW dependences only (renaming removes the reuse of F3 in each iteration), perfect branch prediction, N iterations.

RAW dependences:

- In one iteration: (2) on (1). (3) on (2). (5) on (4).
- From one iteration to the next: (4) on the previous (4), through R1. (1) on the previous (4), through R1. (3) on the previous (3), through F2.
- Prologue: (P2) on (P1). (P4) on (P2). The first (1) and (4) on (P2). The first (3) on (P3).
- Epilogue: (E1) on the last (3).

Two chains go through all iterations: the pointer chain (4) → (4) → ... and the sum chain (3) → (3) → ... Each iteration adds one instruction to each chain.

- Number of instructions = 4 + 5N + 1 = 5N + 5.
- Longest path = N + 5. One such path: (P1), (P2), (1), (2), then (3) of each of the N iterations, then (E1). That is 2 + 2 + N + 1.
- **ILP = (5N + 5) / (N + 5).** For N = 10 it is 55 / 15 = 3.67. For large N it approaches **5**: each iteration adds 5 instructions and only 1 level.

Points to see:

- The dependences that go from one iteration to the next decide the ILP of a loop.
- Without renaming, each iteration writes F3 again. That is a false dependence between iterations.

**Check 11.** What is the ILP of the slide loop for N = 95 iterations?

### 2.12 ILP is not IPC

- **ILP** is a property of the **program**. It also depends on the ISA and the compiler. Example: SIMD or FMAC (fused multiply-accumulate) instructions change the number of instructions and the form of the dependence graph. [s37]
- **IPC** depends on the real machine. **ILP is an upper limit for IPC.**
- The IPC that a machine gets depends on: instruction latencies, cache hit rates, branch prediction rates, structural conflicts, the window size, and more.

The next lectures (L05 to L07) show how to build a processor that uses ILP.

**Check 12.** A program has ILP = 3. What is the maximum IPC on a 2-issue processor? On a 6-issue processor?

## 3. Worked examples (exam style)

All four examples use the rules of section 2.3. Examples A, B and C use this code:

```
I1: ADD R1, R2, R3
I2: MUL R4, R1, R5
I3: SUB R6, R4, R1
I4: ADD R1, R7, R8
I5: MUL R4, R1, R7
I6: SUB R9, R4, R7
```

### Example A: find all dependences

Use the three steps of section 2.5 for each instruction.

| B | Sources: last writer before B (RAW) | Destination: last writer before B (WAW) | Destination: readers after that writer (WAR) |
|---|---|---|---|
| I1 | R2, R3: none | R1: none | none |
| I2 | R1: **I1**. R5: none | R4: none | none |
| I3 | R4: **I2**. R1: **I1** | R6: none | none |
| I4 | R7, R8: none | R1: **I1** | I2 and I3 read R1 after I1: **I2, I3** |
| I5 | R1: **I4**. R7: none | R4: **I2** | I3 reads R4 after I2: **I3** |
| I6 | R4: **I5**. R7: none | R9: none | none |

Result:

- **RAW (5):** I2 on I1 (R1). I3 on I2 (R4). I3 on I1 (R1). I5 on I4 (R1). I6 on I5 (R4).
- **WAR (3):** I4 on I2 (R1). I4 on I3 (R1). I5 on I3 (R4).
- **WAW (2):** I4 on I1 (R1). I5 on I2 (R4).

Points to see:

- I5 reads R1 from I4, not from I1. Always use the **last** writer before the reader.
- The 5 WAR and WAW dependences are false dependences. They all come from the reuse of R1 and R4.

### Example B: rename the registers

Use the procedure of section 2.8. Sources first, then the destination.

| | Original | Sources become | Destination becomes | Renamed |
|---|---|---|---|---|
| I1 | `ADD R1, R2, R3` | R2, R3 (no change) | R1 → P1 | `ADD P1, R2, R3` |
| I2 | `MUL R4, R1, R5` | R1 → P1 | R4 → P2 | `MUL P2, P1, R5` |
| I3 | `SUB R6, R4, R1` | R4 → P2, R1 → P1 | R6 → P3 | `SUB P3, P2, P1` |
| I4 | `ADD R1, R7, R8` | R7, R8 (no change) | R1 → P4 | `ADD P4, R7, R8` |
| I5 | `MUL R4, R1, R7` | R1 → P4 | R4 → P5 | `MUL P5, P4, R7` |
| I6 | `SUB R9, R4, R7` | R4 → P5 | R9 → P6 | `SUB P6, P5, R7` |

Map at the end: R1 = P4, R4 = P5, R6 = P3, R9 = P6.

Dependences after renaming: I2 on I1 (P1). I3 on I2 (P2). I3 on I1 (P1). I5 on I4 (P4). I6 on I5 (P5). These are the same 5 RAW dependences. **No WAR and no WAW dependence stays**, because each name is written only one time.

The code is now two independent chains: I1, I2, I3 and I4, I5, I6. The longest path has 3 instructions. ILP = 6 / 3 = **2**.

### Example C: three processors

Give the execution cycle of each instruction for: (1) a 2-issue in-order processor, (2) a 2-issue out-of-order processor with no renaming, (3) a 2-issue out-of-order processor with renaming.

| | Instruction | (1) In-order | (2) Out-of-order, no renaming | (3) Out-of-order, renaming |
|---|---|---|---|---|
| I1 | `ADD R1, R2, R3` | 1 | 1 | 1 |
| I2 | `MUL R4, R1, R5` | 2 | 2 | 2 |
| I3 | `SUB R6, R4, R1` | 3 | 3 | 3 |
| I4 | `ADD R1, R7, R8` | 3 | 3 | **1** |
| I5 | `MUL R4, R1, R7` | 4 | 4 | **2** |
| I6 | `SUB R9, R4, R7` | 5 | 5 | **3** |
| | Total cycles | 5 | 5 | 3 |

Reasons:

(1) In-order. I2 waits for I1 (RAW). I3 waits for I2 (RAW), so cycle 2 holds only I2. I4 goes with I3 in cycle 3: it has no RAW dependence, and its WAR dependences on I2 and I3 permit the same cycle. I5 waits for I4 (RAW): cycle 4. I6 waits for I5 (RAW): cycle 5.

(2) Out-of-order, no renaming. The sources of I4 (R7, R8) are ready in cycle 1. But I4 writes R1, and I2 and I3 must first read the R1 of I1 (WAR). I4 cannot execute before I3, which executes in cycle 3. Thus I4 executes in cycle 3, I5 in cycle 4, I6 in cycle 5. The out-of-order processor gets nothing. This is the same effect as on slide 15.

(3) Out-of-order, renaming. Only the RAW dependences stay. Cycle 1: I1 and I4 are ready. Cycle 2: I2 and I5. Cycle 3: I3 and I6.

IPC: 6 / 5 = 1.2 for (1) and (2). 6 / 3 = 2.0 for (3). Processor (3) gets the full ILP of the code (2.0).

### Example D: ILP and IPC

Use the code of slide 32 (section 2.9). Its ILP is 7 / 3 = 2.33. Give the cycles on an out-of-order processor with renaming, for an issue width of 2 and of 3.

| | Instruction | Depends on | 2-issue | 3-issue |
|---|---|---|---|---|
| I1 | `R2 = 17` | | 1 | 1 |
| I2 | `R1 = 49` | | 1 | 1 |
| I3 | `R3 = -8` | | 2 | 1 |
| I4 | `R5 = LOAD 0[R3]` | I3 | 3 | 2 |
| I5 | `R4 = R1 + R2` | I1, I2 | 2 | 2 |
| I6 | `R7 = R4 - R3` | I5, I3 | 3 | 3 |
| I7 | `R6 = R4 * R5` | I5, I4 | 4 | 3 |
| | Total cycles | | 4 | 3 |

- 2-issue: cycle 1 has three ready instructions (I1, I2, I3). Only two can start. The oldest go first, so I3 waits. Then I4 and I7 are one cycle late. IPC = 7 / 4 = 1.75.
- 3-issue: each level of the dependence graph executes in one cycle. IPC = 7 / 3 = 2.33 = ILP.

Point to see: the ILP is the limit. The 2-issue processor does not get to it, because the issue width is too small in cycle 1.

## 4. Common mistakes

- You take the first register of a store or a branch as a destination. `SW R6, 0(R4)` reads R6 and R4 and writes no register.
- You draw a RAW dependence to an older writer and not to the last writer before the reader.
- You forget the WAR dependences. For each destination, look for the earlier readers of the old value.
- You count the arrows of the longest path. Count the instructions.
- You put a RAW-dependent instruction in the same cycle as its producer. It must be in a later cycle.
- You put a WAR-dependent instruction in a later cycle when the same cycle is permitted (slide 13: I4 and I5 are both in cycle 3).
- In-order: you let an instruction execute in an earlier cycle than an instruction before it.
- You say "issue width" when you mean "window size". The issue width is how many instructions start in each cycle. The window size is how many instructions the processor looks at.
- You say that a dependence is a hazard. A hazard also needs a microarchitecture on which the dependence can change the result.
- You say that ILP is the IPC of the processor. ILP is a property of the program and an upper limit for IPC.
- When you rename, you give the destination its new name before you rename the sources of the same instruction. For `ADD R1, R1, R2` the source R1 is the old name.

## 5. Summary sheet

```
correct execution = same registers, PC and memory as one-at-a-time execution
scalar: 1 instruction at a time (also a pipeline)      superscalar: more than 1
issue width N = instructions started in each cycle     window W = instructions looked at
RAW (true):   A writes, B reads      B in a LATER cycle than A
WAR (anti):   A reads,  B writes     B in the SAME cycle or later      false (name) dependence
WAW (output): A writes, B writes     B not before A                    false (name) dependence
renaming: new name for each written register -> only RAW stays
ILP = number of instructions / instructions on the longest RAW path
minimum cycles (single-cycle model, no width limit) = longest path
loop: ILP = (instructions for N iterations) / (longest path for N iterations)
ILP >= IPC.   CPI = cycles / instructions.   IPC = instructions / cycles
```

Find dependences, for each instruction B:

```
1. each source of B      -> last earlier writer             = RAW
2. destination of B      -> last earlier writer             = WAW
3. destination of B      -> earlier readers after that writer = WAR
```

| Slide example | Processor | Cycles of I1 to I7 |
|---|---|---|
| s13 | 2-issue, in-order | 1, 2, 2, 3, 3, 4, 4 |
| s14 | 3-issue, in-order | 1, 2, 2, 3, 3, 4, 4 |
| s15 | 2-issue, reordering | 1, 2, 1, 3, 3, 4, 4 |

## 6. Answers to the checks

1. The final state (registers, PC, memory) is the same as for one-at-a-time execution. That is the definition of correct. How the processor gets there is microarchitecture.
2. Scalar. A pipeline completes at most 1 instruction in each cycle, so the maximum IPC is 1.
3. The processor is in-order. I2 is before I3 and I2 cannot execute in cycle 1 (RAW on I1). I3 cannot execute in an earlier cycle than I2.
4. I5 writes R6. I4 must read the R6 that I3 wrote, and I4 executes in cycle 3. If I5 executes in cycle 2, I4 reads the wrong R6. This is a WAR dependence of I5 on I4.
5. WAR: A reads R1 and B writes R1. Correct: R4 = 8 + 2 = 10. If B executes first, R1 = 2 × 5 = 10, and then R4 = 10 + 2 = 12, which is wrong.
6. The first sentence is true: a hazard needs a dependence. The second is false: a hazard also depends on the hardware. Not all dependences cause hazards.
7. They exist only because two instructions use the same register name. No value goes from one to the other. More ISA registers: (1) breaks binary compatibility, all code must be compiled again, (2) does not remove the reuse in loops and function calls, (3) is not scalable.
8. `I1: ADD P1, R2, R3`, `I2: SUB P2, P1, R5`, `I3: ADD P3, R6, R7`, `I4: MUL P4, P3, P2`. With the method of slide 30 (rename only where necessary): `I3: ADD S, R6, R7`, `I4: MUL R8, S, R4`.
9. 12 / 4 = 3.
10. It starts at most 4 instructions in one cycle. It looks among up to 128 instructions.
11. Instructions = 5 × 95 + 5 = 480. Longest path = 95 + 5 = 100. ILP = 4.8.
12. 2-issue: the IPC is at most 2 (the issue width is the limit). 6-issue: the IPC is at most 3 (the ILP is the limit).

## 7. Notes for the tutor

- The learner studied this lecture for the midterm. Start with Check 5 and Check 8. If both are correct, go directly to section 3.
- Spend most time on Examples A, B and C. They are the base for the Tomasulo and ROB lessons (L05, L06), which have heavy exam problems.
- Use the rules S1 to S6 of section 2.3 for each cycle table. They come from slides 13 to 15. Do not add latencies, reservation stations or a common data bus here. Those are in L05.
- The slides do not give the result for the ILP of slide 32 and for the loop of slide 35. The results in sections 2.9 and 2.11 come from the formula of slide 32. If the learner has the instructor's result from class notes and it is different, use the instructor's result and find which assumption is different.
- The slides do not say if two writes to one register can execute in the same cycle (rule S4). Do not make a problem whose answer depends on it.
- Memory dependences (slide 17) are concept only here. Do not trace them.
- After the lesson, send the learner to `problems/P04-ilp.md`.
