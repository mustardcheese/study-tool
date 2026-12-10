# L08 - Compiler ILP Techniques

> **Source:** Lecture 8 slides, "Compiler ILP Techniques". Slide references look like `[s12]` and use the slide numbers of the PDF file.
> **Exam weight: one large problem.** Sample Final 2 P3 (20 points) is a VLIW "unroll and schedule" problem. The Sample Midterm and Sample Final 1 have no problem from this lecture.
> **Rules for VLIW schedules:** `01-CONVENTIONS.md`, section 8.
> **Before this lesson:** L03 (predication), L04 (dependences, register renaming).
> **This lesson is a refresher.** Sections 2.6, 2.7 and Example A have the most weight.

## 1. What you must be able to do

1. Unroll a loop for a VLIW processor and schedule it in the minimum number of rows. Give the total number of cycles.
2. Explain why a schedule with fewer rows is not possible.
3. Change the offset of a load or a store when the pointer update moves.
4. Count the stall cycles of a loop on a single-issue pipeline. Reorder the loop to remove stalls.
5. Apply tree height reduction. Say when it is not permitted.
6. Reorder code for a multiple-issue processor. Rename registers where it is necessary.
7. Unroll a loop in C with a remainder loop. Give the three benefits and the problems of loop unrolling.
8. Write software-pipelined code: start-up code, loop, finish-up code.
9. Explain predication for scheduling, function inlining, data speculation, the poison bit, vectors and media extensions.

## 2. The ideas, one step at a time

### 2.1 Why the compiler must help

**ILP (instruction-level parallelism)** is the number of instructions that can execute at the same time.

The hardware sees only limited ILP. There are two causes. [s2]

- **Dependence chains.** A **dependence chain** is a sequence of instructions in which each instruction needs the result of the instruction before it. The instructions of a chain cannot execute at the same time. A long chain limits ILP for all hardware.
- **A limited window.** The processor looks at only a limited number of instructions at one time. The ROB (reorder buffer) and the RS (reservation stations) set this limit. If two independent instructions are far apart in the program, the hardware does not see them together.

The compiler can help with each cause. [s2]

| Cause | Question on the slide | Compiler method |
|---|---|---|
| Dependence chains | "Shorten dependence chains?" | Tree height reduction (2.2) |
| Limited window | "Move dependent instructions farther apart?" | Scheduling (2.3 to 2.9) |

**Scheduling** is the work of the compiler that selects the order of the instructions. A good order puts independent instructions near each other. Then they can execute together, and a dependent instruction does not wait.

**Check 1.** Name the two causes of limited ILP. For each cause, name the compiler method that helps.

### 2.2 Tree height reduction

**Tree height reduction** uses associativity to make the longest dependence chain shorter. [s3]

**Associativity** is this property: (a + b) + c = a + (b + c). The grouping does not change the result.

Slide example: R8 = R2 + R3 + R4 + R5.

| | Before | After |
|---|---|---|
| Code | `ADD R6,R2,R3` | `ADD R6,R2,R3` |
| | `ADD R7,R6,R4` | `ADD R7,R4,R5` |
| | `ADD R8,R7,R5` | `ADD R8,R7,R6` |
| Meaning | R8 = ((R2+R3)+R4)+R5 | R8 = (R2+R3)+(R4+R5) |
| Dependences | I1 → I2 → I3 (a chain) | I1 → I3 and I2 → I3 |
| Height | 3 | 2 |

The **height** is the number of instructions on the longest chain. After the change, I1 and I2 are independent. They can execute at the same time.

For a sum of n values, the chain has height n − 1. The balanced tree has height log2(n), rounded up. The number of ADD instructions stays n − 1.

**Limits.** [s3]

- "Not all Math operations are associative!"
- "C defines L-to-R semantics for most arithmetic." L-to-R is left to right. The C language says that `a + b + c + d` means `((a + b) + c) + d`. The compiler can change the grouping only if the result is the same.

Example of an operation that is not associative: floating-point addition. Each addition rounds its result. `(1e16 + 1.0) + 1.0` gives `1e16`. `1e16 + (1.0 + 1.0)` gives `1.0000000000000002e16`. (Not in the slides. The slides give no example.)

**Check 2.** The code calculates R9 = R1 + R2 + R3 + R4 + R5 + R6 + R7 + R8 from left to right. How many ADD instructions are there? What is the height of the chain? What is the minimum height?

### 2.3 Scheduling a loop body for a single-issue pipeline

The slide loop adds a scalar to each element of an array. [s4]

```
for (i=1000; i>0; i--)
    x[i] = x[i] + s;

Loop: L.D    F0,0(R1)      ; F0 = array element
      ADD.D  F0,F0,F2      ; add the scalar in F2
      S.D    F0,0(R1)      ; store the result
      ADDUI  R1,R1,#-8     ; decrement the pointer by 8 bytes (one double word)
      BNE    R1,R2,Loop    ; branch if R1 != R2
```

The slide assumes a **single-issue** processor: it starts one instruction in each cycle. The pipeline needs these distances: [s4]

| Producer → consumer | Stall cycles if the consumer is immediately after the producer |
|---|---|
| Load → FP operation | 1 |
| FP operation → store | 2 |
| Integer operation → branch | 1 |

A **stall** is a cycle in which no instruction starts. An instruction that is between the producer and the consumer replaces one stall.

The third row is my reading of the slide. The slide says only "Branch +1 cycle". The slide code shows the stall between `ADDUI` and `BNE`, and slide 5 draws a dependence arrow from `ADDUI` to `BNE`.

**Without scheduling:** 9 cycles for each iteration (5 instructions and 4 stalls). [s4]

```
Loop: L.D    F0,0(R1)
      stall
      ADD.D  F0,F0,F2
      stall
      stall
      S.D    F0,0(R1)
      ADDUI  R1,R1,#-8
      stall
      BNE    R1,R2,Loop
```

**With scheduling:** the compiler moves ("hoists") the `ADDUI` into the stall after the load. The result is 7 cycles for each iteration (5 instructions and 2 stalls). [s5]

```
Loop: L.D    F0,0(R1)
      ADDUI  R1,R1,#-8
      ADD.D  F0,F0,F2
      stall
      stall
      S.D    F0,8(R1)      ; the offset changes from 0 to 8
      BNE    R1,R2,Loop
```

Two things changed.

- The `ADDUI` now fills the stall between `L.D` and `ADD.D`. Four cycles are now between it and the `BNE`, so the branch does not stall.
- The store offset changed. The `S.D` now executes after the `ADDUI`. R1 is 8 smaller than before. The store must write to the old address. Old address = (new R1) + 8.

**Offset rule.** A pointer update `Rp = Rp + D` moves above a load or a store that uses Rp. Then the new offset = old offset − D. Here D = −8, so the new offset = 0 − (−8) = 8.

The solid arrows on slide 5 are data dependences (`L.D` → `ADD.D` → `S.D`, and `ADDUI` → `BNE`). The dashed arrow goes from `S.D` to `ADDUI`: the store reads R1 and the `ADDUI` writes R1. The offset change removes this limit.

**Check 3.** The code has `S.D F4,16(R2)` and then `ADDI R2,R2,#24`. The compiler moves the `ADDI` above the `S.D`. Write the new `S.D`.

### 2.4 Scheduling for multiple issue: renaming

A **multiple-issue** processor starts more than one instruction in each cycle. Two instructions can start together only if the second does not need the result of the first. The compiler puts independent instructions next to each other. [s6]

Slide example:

```
A: R1 = R2 + R3
B: R4 = R1 - R5
C: R1 = LOAD 0[R7]
D: R2 = R1 + R6
E: R6 = R3 + R5
F: R5 = R6 - R4
```

The data dependences are A → B, C → D, E → F and B → F. The pairs (A, B), (C, D) and (E, F) are dependent, so the instructions of a pair cannot start together.

The good order is A, C, B, E, D, F. Then each pair (A, C), (B, E), (D, F) is independent. But this order is **wrong** if the registers stay the same (the slide shows it with a red cross):

- C writes R1 before B reads R1. B gets the loaded value, not the result of A.
- E writes R6 before D reads R6. D gets the new R6, not the old R6.

The solution is **register renaming** by the compiler: give C and E new destination registers. [s6]

```
A:  R1 = R2 + R3
C': R8 = LOAD 0[R7]
B:  R4 = R1 - R5
E': R9 = R3 + R5
D': R2 = R8 + R6
F': R5 = R9 - R4
```

The slide says: "Same functionality, no stalls". A two-issue processor starts A and C' in cycle 1, B and E' in cycle 2, D' and F' in cycle 3.

Note: after this code, the loaded value is in R8 and not in R1. The value R3 + R5 is in R9 and not in R6. Code that comes later must read R8 and R9. (My note. The slide does not say this.)

**Check 4.** In the slide example, why is the order A, C, B wrong when C keeps the destination R1?

### 2.5 Limits of scheduling: registers and branches

**Registers.** Scheduling is "largely limited by architected registers". [s7]

- Renaming by the compiler needs free registers. The compiler has only the registers of the instruction set.
- Scheduling and register allocation affect each other. Scheduling can cause more **spills** and **fills**. A spill stores a register value to memory because no register is free. A fill loads the value back.

**Branches.** Code motion across a branch is limited. [s7]

Slide example. The top block is `R1 = R2 + R3` and `BEQZ R1`. The left block is `R5 = R1 - R4`. The right block is `R1 = LOAD 0[R6]`. The compiler wants to move the LOAD up into the top block, so that the load starts early.

- Problem 1: the LOAD writes R1, but the top block and the left block use R1 for a different value. The compiler must "allocate registers differently". The slide changes the result of the ADD to R8, in the top block and in the left block. (The `BEQZ` must then test R8 also. The slide does not mark this.)
- Problem 2: the LOAD now executes each time, also when the branch goes left. Its result is then not used. This is **dynamic dead code**: an instruction that executes, but whose result is not used on this path.

**Predication.** "Branches make scheduling harder. Predication may help." [s8]

- The slide shows a "50-50" branch: each direction has 50% probability. There is no "common case". The compiler cannot select one path and schedule for it.
- **If-conversion** (L03) replaces the branch with predicated instructions. The two sides and the code before and after them become "a single large block for scheduling".

**The loop branch.** The scheduling of 2.3 moves instructions only inside one iteration. The compiler cannot move an instruction from one iteration to a different iteration: the loop branch is between them. If-conversion does not remove a loop branch. [s9]

This is the reason for loop unrolling (2.6) and for software pipelining (2.10).

**Check 5.** In the slide 7 example, the LOAD moves above the branch. (a) Why must the compiler change a register? (b) What is the cost when the branch goes left?

### 2.6 Loop unrolling

**Loop unrolling** changes a loop with M iterations into a loop with M/N iterations. Each new iteration does the work of N old iterations. [s10]

```
for (i=1000; i>0; i--)            for (i=1000; i>0; i-=4) {
    x[i] = x[i] + s;                  x[i]   = x[i]   + s;
                                      x[i-1] = x[i-1] + s;
                                      x[i-2] = x[i-2] + s;
                                      x[i-3] = x[i-3] + s;
                                  }
```

Some compilers do this (`gcc -funroll-loops`). You can also do it by hand. [s10]

Notes on slide 10:

- The slide prints `x[i+1]`, `x[i+2]`, `x[i+3]`. That is a misprint. With `i-=4`, those lines would change x[4] to x[1003]. The original loop changes x[1] to x[1000]. The assembly code of slide 12 uses the offsets 0, −8, −16, −24, which agree with `x[i-1]`, `x[i-2]`, `x[i-3]`.
- Naming. The PDF slide says "the loop has been unrolled N times". The .pptx file of the same lecture says "unrolled N−1 times" and "unrolled once means N=2". The exam does not depend on this: it says "unroll so three old iterations are now one iteration". If a statement is not clear, write your assumption.

**Three benefits.**

1. **Less loop overhead.** [s11] The **loop overhead** is the work that controls the loop: the pointer or counter update and the branch. The slide asks "How many branches?". The original loop executes its branch 1000 times. The unrolled loop executes it 250 times. (Not in the slides. The slide does not give the numbers.)
2. **Better scheduling.** [s12] One new iteration has more instructions and no branches between them. The compiler can reorder the instructions of four old iterations. The slide result:

```
Loop: L.D     F0,0(R1)
      L.D     F4,-8(R1)
      L.D     F6,-16(R1)
      L.D     F8,-24(R1)
      ADD.D   F0,F0,F2
      ADD.D   F4,F4,F2
      ADD.D   F6,F6,F2
      ADD.D   F8,F8,F2
      DADDUI  R1,R1,#-32
      S.D     F0,32(R1)
      S.D     F4,24(R1)
      S.D     F6,16(R1)
      S.D     F8,8(R1)
      BNE     R1,R2,Loop
```

   See three details. Each copy has its own register (F0, F4, F6, F8): this is renaming. There is one pointer update of −32, not four updates of −8. The stores are after the update, so each store offset is 32 larger: 0 becomes 32, −8 becomes 24, −16 becomes 16, −24 becomes 8.

   With the rules of 2.3, this code has no stall: 14 cycles for 4 elements. (Not in the slides. This is my calculation. See Example B.)
3. **It removes small loops.** [s13] `for(i=0;i<4;i++) a[i]*=2;` becomes four statements with no loop. Before, the four small blocks `for(0)` to `for(3)` have branches between them. It is "difficult to schedule/hoist" instructions from the code after the loop to the code before the loop. After, there are "no branches in the way".

**Problems.** [s14]

- The code is larger ("code bloat").
- The number of iterations is possibly not a multiple of the unroll factor.
- The number of iterations is possibly not known at compile time.
- The loop is possibly a `while` loop.

Note: slide 14 says "What if N not a multiple of M?". With the letters of slide 10, the problem is that M (the number of iterations) is not a multiple of N (the unroll factor).

**The remainder loop.** [s14] The slide solution for an unknown number of iterations `j`:

```
for (i=0; i<j; i++)               j1 = j - j%4;
    a[i] *= 2;                    for (i=0; i<j1; i+=4) {
                                      a[i]   *= 2;
                                      a[i+1] *= 2;
                                      a[i+2] *= 2;
                                      a[i+3] *= 2;
                                  }
                                  for (i=j1; i<j; i++)
                                      a[i] *= 2;
```

- `j1` is the largest multiple of 4 that is not larger than `j`.
- The first loop is the unrolled loop. It does `j1` old iterations.
- The second loop is the **remainder loop**. It is the original loop. It does the last `j % 4` iterations (0, 1, 2 or 3).

The slides ask about a `while` loop but give no answer. (Not in the slides: for a `while` loop the number of iterations is not known when the loop starts. Thus `j1` cannot be calculated, and each copy of the body must keep its own exit test.)

**Check 6.** A loop has 103 iterations. The compiler unrolls it so that four old iterations are one new iteration, with a remainder loop. How many iterations does the unrolled loop do? How many does the remainder loop do? How many times does a loop branch execute, in total?

### 2.7 The exam problem: unroll and schedule for a VLIW processor

This section is not on the lecture slides. It comes from Sample Final 2 P3 and from `01-CONVENTIONS.md`, section 8. The problem uses the ideas of 2.3 to 2.6.

A **VLIW (very long instruction word)** processor has several units. One VLIW instruction says what **each** unit starts in one cycle. The exam writes the program as a table. Each row is one VLIW instruction and one cycle. Each column is one unit.

The exam statement says: "The processor does not check for dependences nor does it stall to avoid violating program dependences. The program must be written so that all dependences are satisfied." Thus the compiler (you) does all the scheduling. Nothing waits automatically. An operation that reads a register too early gets the old value.

**Timing rules** (conventions, section 8):

| Rule | Statement |
|---|---|
| V1 | An operation reads its source registers in its first row. |
| V2 | An operation with latency L that starts in row r writes its result at the end of row r + L − 1. |
| V3 | The first row that can read the new value is row r + L. |
| V4 | An operation in a row from r to r + L − 1 reads the **old** value of that register. This is permitted and useful. |
| V5 | Each unit can start one new operation in each row (the units are pipelined). |
| V6 | The branch is in the last row. Loop time = rows × iterations. |

Rule V4 is the cause of two habits in the exam code:

- A pointer update can be in the same row as a load that uses the old pointer.
- A store can be in the last row, together with the branch. The store reads its registers in that row. The loop does not wait for the store to complete.

**Method.**

1. Read the given loop. Find the chain of each element: load, arithmetic, store. Find the pointer updates.
2. Make U copies of the chain. Give each copy its own registers. Check the number of registers.
3. Calculate the **lower bound** for the number of rows (see below).
4. Put the loads in the first rows: one load for each LD/ST unit in each row.
5. Put each arithmetic operation in the first row in which all its sources are ready: (row of the source) + (latency of the source).
6. Put each store in the first row in which its value is ready and an LD/ST unit is free.
7. The row of the last store is the last row. Put the branch there.
8. Put one update for each pointer into a free arithmetic slot. The amount is U × (old amount). The update of the pointer that the branch tests must obey: start row + latency ≤ last row.
9. Set each offset. Copy k (k = 0, 1, ..., U − 1) uses the element that is k elements after the first one. If the operation reads the pointer **before** the update is written (rule V4), the offset is k × (element size). If it reads the pointer **after** the update is written, subtract the update amount.
10. Total cycles = rows × (old iterations / U).

**Lower bound.** Use these two arguments. The larger number is the bound.

- **Chain bound.** Follow the slowest chain. Example: there is one LD/ST unit and the new iteration has 4 loads. The loads need 4 different rows. So one load starts in row 4 or later. Add the load latency: that is the first row for its arithmetic operation. Add the arithmetic latency: that is the first row for its store. The last row cannot be earlier than this store.
- **Unit bound.** Count the operations of each kind of unit. Rows ≥ (operations of that kind) / (number of units of that kind), rounded up.

If your schedule has exactly this number of rows, it is the minimum. You then have the answer to "why are fewer rows not possible?".

The bound assumes that all operations of a new iteration start in the rows of that iteration. The exam schedule has this property. Software pipelining (2.10) does not.

**Memory.** The exam loop reads two vectors and writes a third vector. No load reads a location that a store of an earlier iteration writes. Section 8 gives no timing rule for that case. The problems of this course do not use it.

A full example is in section 3, Example A.

**Check 7.** The LD/ST unit has latency 5. The arithmetic units have latency 2. Row 2 has `LW R4, 0(R0)` and `ADDI R0, R0, 8`. Each element is 4 bytes. (a) Which is the first row that can use the new R4? (b) A load in row 3 must read the element after the one that row 2 reads. Write its address operand. (c) Write the address operand if this load is in row 4.

### 2.8 Function inlining

**Function inlining** replaces a call with the body of the function. The slide calls it "sort of like unrolling a function". [s15]

```
main() {                          main() {
  ...                               ...
  c = max(a,b);                     if (a>=b) c=a; else c=b;
  ...                               ...
  c = max(a,b);                     if (a>=b) c=a; else c=b;
}                                 }
max(a,b) {
  if (a>=b) return a;
  else return b;
}
```

Benefits (similar to loop unrolling):

- It removes the function call overhead:
  - CALL and RETURN instructions, and possible branch mispredictions for them.
  - The passing of arguments and of the return value, stack allocation, and the spills and fills of caller-save and callee-save registers.
- It gives a larger block of instructions for scheduling.

Problems (similar to loop unrolling):

- More register pressure. **Register pressure** is the number of values that need a register at the same time.
- Code bloat. This is the primary problem.
- Recursive functions. The slide asks "Recursive functions?" and gives no answer. (Not in the slides: a function that calls itself cannot be inlined fully, because the copy has a call that needs a new copy.)

**Check 8.** Give two benefits and two problems of function inlining.

### 2.9 Why unrolling is often not enough

Slide example: [s16]

```
for (i=0; i<100; i++)             for (i=0; i<100; i+=2) {
    prod *= a[i];                     prod *= a[i];
                                      prod *= a[i+1];
                                  }

Loop: LD  F0,0(R1)                Loop: LD  F0,0(R1)
      MUL F7,F7,F0                      LD  F1,8(R1)
      ADD R1,R1,8                       MUL F7,F7,F0
      BNE R1,R2,Loop                    MUL F7,F7,F1
                                        ADD R1,R1,16
                                        BNE R1,R2,Loop
```

Two problems stay after unrolling.

- "Need a lot of unrolling to hide load latency." In the original loop the `MUL` is immediately after its `LD`. In the unrolled loop the first `MUL` is only one instruction farther from its `LD`. A long load latency needs many instructions between them, so it needs a large unroll factor.
- "Muls also slow and critical." Each `MUL` needs the F7 that the `MUL` before it wrote. The second `MUL` of one iteration gives F7 to the first `MUL` of the next iteration. This chain goes through all iterations. Unrolling does not make it shorter.

A dependence from one iteration to a later iteration is a **loop-carried dependence**. (The name is not on the slide.)

**Check 9.** In the unrolled loop of slide 16, which register carries a dependence from one iteration to the next? Does a larger unroll factor remove this dependence?

### 2.10 Software pipelining

**The idea.** [s17]

- Instruction pipelining (hardware): each stage does a different operation on a different instruction. Stage 4 writes back instruction i. Stage 3 does the memory access for instruction i+1. Stage 2 executes instruction i+2. Stage 1 decodes instruction i+3. Stage 0 fetches instruction i+4.
- **Software pipelining**: each instruction in the loop body does an operation from a **different logical iteration** of the loop.

A **logical iteration** is one iteration of the original loop (the work for one value of i).

**Example.** [s18-s20]

```
for (i=0; i<100; i++)
    sum += a[i]*b[i];
```

We want to load a[i] and b[i], then "after some time" do the multiply, then "after some time" do the add. The work of one logical iteration has three software pipeline **stages**: [s18]

- Stage 1: the loads.
- Stage 2: the multiply.
- Stage 3: the add to sum.

Slide 19 assumes "LOAD – 3 CPI, MUL – 3 CPI, ADD – 1 CPI". Here this means a latency of 3 cycles, 3 cycles and 1 cycle.

The original loop written with temporaries: [s19]

```
for (i=0; i<100; i++) {
    a0 = a[i]; b0 = b[i];
    prod = a0 * b0;
    sum += prod;
}
```

In this body each statement waits for the statement before it. The multiply waits 3 cycles for the loads. The add waits 3 cycles for the multiply.

The software-pipelined loop: [s20]

```
p2 = a[0]*b[0];                 // start-up: stages 1 and 2 for iteration 0
a1 = a[1]; b1 = b[1];           // start-up: stage 1 for iteration 1
for (i=2; i<100; i++) {
    sum += p2;                  // stage 3 for iteration i-2
    p2 = a1*b1;                 // stage 2 for iteration i-1
    a1 = a[i]; b1 = b[i];       // stage 1 for iteration i
}
sum += p2;                      // finish-up: stage 3 for iteration 98
sum += a1*b1;                   // finish-up: stages 2 and 3 for iteration 99
```

How to read it:

- In one pass of the loop body, the three statements work on three different logical iterations: i−2, i−1 and i.
- No statement of the body uses a value that the same pass produces. `sum += p2` uses the p2 of the pass before. `p2 = a1*b1` uses the a1 and b1 of the pass before. Thus the three operations can start together, and no operation waits.
- The order of the statements is important: last stage first. `sum += p2` must read p2 before `p2 = a1*b1` writes it.
- The **start-up code** does the first stages of the first iterations. The loop then starts with i = 2.
- The **finish-up code** does the stages that are still missing for the last two iterations.
- The loop body executes 98 times (i = 2 to 99).

Note: slide 20 labels the first finish-up line "Stage 2 for it 98". That is a misprint. `sum += p2` is stage 3 for iteration 98. The last pass of the loop (i = 99) did stage 2 for iteration 98.

**General pattern for k stages.** (Not in the slides. It is the slide pattern, written for any k.)

1. Start-up: for iteration 0 do stages 1 to k−1. For iteration 1 do stages 1 to k−2. Continue until an iteration gets only stage 1.
2. Loop from i = k−1: stage k for iteration i−(k−1), then stage k−1 for iteration i−(k−2), ..., then stage 1 for iteration i.
3. Finish-up: do the missing stages for the last k−1 iterations.
4. The loop body executes n − (k−1) times. The code is correct only if n ≥ k−1.

**Problems.** [s21]

- The code gets bigger: start-up code and finish-up code, and the loop body is a bit larger.
- It "eats up registers". It needs registers for the temporary values (a1, b1, p2). The registers "play the role of pipeline latches".
- The exit condition must be known early: "just after stage 1 of the last iteration" is complete. The loop must stop then. Stage 1 of an iteration that does not exist must not execute.
- It works only for loops.

**Check 10.** In the slide 20 code, the loop variable is i = 50. Which logical iteration does each of the three statements work on? How many times does the loop body execute in total?

### 2.11 Software pipelining versus loop unrolling

Slide 22 is a figure with two graphs. Each graph shows the "number of overlapped operations" against time. More overlap is better.

- **(a) Software pipelining.** The overlap goes up during the start-up code. It then stays at the maximum for the full loop. It goes down during the wind-down (finish-up) code. The loop pays the start-up and the wind-down **one time**.
- **(b) Loop unrolling.** The overlap goes up at the start of **each** unrolled iteration and goes down at its end. The time at the maximum is "proportional to number of unrolls". The slopes of two adjacent unrolled iterations overlap a little ("overlap between unrolled iterations").

Conclusion from the figure: software pipelining keeps the loop at maximum overlap almost all the time. Unrolling gets to the maximum only in the middle of each unrolled iteration. A larger unroll factor makes this middle part longer.

The two methods also solve different problems. Unrolling decreases the loop overhead (2.6). Software pipelining does not: its loop still has one branch for each logical iteration. (Not in the slides.)

**Check 11.** Which of the two methods pays the start-up cost and the wind-down cost only one time for the full loop?

### 2.12 Data speculation and exceptions

**Why.** The compiler wants to schedule loads early. The compiler puts the load early in the code. The hardware starts the load early. Then the loaded value "arrives in time to be used". [s23]

**Problem: possibly conflicting stores.** [s23]

```
ST  F2,100(R3)                  LD  F1,0(R1)
LD  F1,0(R1)          ?         ST  F2,100(R3)
ADD F2,F1,F3                    ADD F2,F1,F3
```

The compiler wants to move the `LD` above the `ST`. If 100(R3) and 0(R1) are the same address, the original load reads the value that the store wrote. The moved load reads the old value. That is wrong. The compiler usually cannot prove that the two addresses are different.

**Solution: "Tell HW what we're doing."** [s23] The moved load is a special instruction: an **advanced load** (also "speculative load"). A **check** stays at the place of the original load. [s24]

The PDF slides do not show the mechanism. Hidden slides in the .pptx file show it. (Not in the PDF slides.)

- New instructions: the speculative (advance) load `LD.A` and the load check `CHK.A`.
- New hardware: the ALAT (advance load address table), also named MCB (memory conflict buffer).
- The speculative load puts its data address and its destination register into the ALAT.
- Each store looks for its data address in the ALAT. If it finds a matching entry, it **poisons** the destination register of that entry.
- The check is OK if the register is not poisoned. If it is poisoned, recovery code loads the data again.

```
LD.A  F1,0(R1)
ST    F2,100(R3)
CHK.A F1
ADD   F2,F1,F3
```

**Exceptions and speculation.** [s24]

- Problem: an advanced load "may trigger exceptions that may never happen in original code". Example: the original load is after a branch that tests the pointer. The moved load is before the branch. It can use a bad pointer.
- Solution: the speculative load does **not** raise the exception. It only **poisons** its destination register. A **poison bit** marks the register value as not valid.
- The check is where the original load was.
- The check starts a re-load if the register is poisoned.
- If the exception is really supposed to occur, the re-load raises it. The re-load is not speculative.

Thus the exception occurs only if the program gets to the place of the original load. That is the same behaviour as the original code.

**Check 12.** An advanced load reads from an address that causes a page fault. (a) What does the load do? (b) What occurs at the check? (c) What occurs if the program never gets to the check?

### 2.13 Vectors and media extensions

**Vectors.** [s25]

- Many scientific and engineering applications use vectors. Multimedia applications use short vectors.
- Idea: one instruction operates on a full vector as one data item.

```
for (i=0; i<64; i++)        →        mulv a,b,c
    a[i] = b[i]*c[i];
```

Why:

- Vector operations can be deeply pipelined.
- The processor fetches, decodes and issues only one operation.
  - There is no loop overhead for a vector operation.
  - No branch prediction is necessary.
- The access pattern is known to the hardware.

**Problems with vectors.** [s26]

- The compiler must be good. Example: `a[i] = b[i]*c[i] + d[i]` must become `mulv t,b,c` and `addv a,t,d`.
- Short vectors give less benefit. A deep pipeline has a high start-up cost.
- "Irregular" applications are very difficult to vectorize, also by hand: control-intensive code and pointer-intensive code.

**ISA media extensions.** [s27]

- Short vector registers for "media" data: pixels, sound samples. These values are typically not large (example: 16-bit sound).
- They use the "normal" execution units. The processor already has a 64-bit adder. That adder can easily do four 16-bit adds.
- Media-specific arithmetic: **saturation** instead of overflow. With saturation, a result that is too large becomes the largest value that fits. A result that is too small becomes the smallest value that fits.

Example (not in the slides): a signed 16-bit add of 30000 + 10000. The true sum is 40000. The largest 16-bit value is 32767. A normal add wraps around and gives −25536. A saturating add gives 32767. For sound, 32767 is a small error and −25536 is a loud click.

**Check 13.** A pixel value is an unsigned 8-bit number (0 to 255). Calculate 200 + 100 with a saturating add and with a normal (wrap-around) add.

## 3. Worked examples (exam style)

### Example A: unroll and schedule for a VLIW processor

A VLIW processor has 16 registers (R0 to R15) and these units:

1. One branch unit, latency 1 cycle.
2. One LD/ST unit (LW and SW), latency 3 cycles.
3. Two arithmetic units (all other operations), latency 2 cycles.

The loop subtracts the value in R3 from each element of a 30-element vector and writes the results into a second vector. R0 has the address of the source vector. R1 has the address of the result vector. R2 has the end address of the result vector. Each element is a 32-bit integer.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 4 | |
| 2 | | | ADDI R1, R1, 4 | |
| 3 | | | | |
| 4 | | | SUB R5, R4, R3 | |
| 5 | | | | |
| 6 | BNE R1, R2, Loop | SW R5, -4(R1) | | |

Row 1 has the label `Loop`. The loop takes 6 rows for each element: 6 × 30 = 180 cycles.

Task: unroll so that three old iterations are one new iteration. Schedule the new loop. Give the total number of cycles.

**Step 1: read the given loop.**

- `LW` starts in row 1. Latency 3: it writes R4 at the end of row 3. Row 4 is the first row that can read R4. The `SUB` is in row 4.
- `SUB` starts in row 4. Latency 2: it writes R5 at the end of row 5. The `SW` is in row 6.
- `ADDI R0` is in row 1, together with the `LW` that uses R0. The `LW` reads the old R0 (rule V4).
- `ADDI R1` is in row 2. It writes R1 at the end of row 3. The `SW` in row 6 reads the new R1. Thus its offset is −4.
- The `BNE` in row 6 reads the new R1.

The chain of one element is LW (3) → SUB (2) → SW. There are two pointer updates.

**Step 2: copies and registers.** Three copies. Use R4/R5, R6/R7, R8/R9. Registers in use: R0 to R9. That is 10 of 16.

**Step 3: lower bound.**

- Chain bound: there are 3 loads and one LD/ST unit. One load starts in row 3 or later. Its `SUB` starts in row 3 + 3 = 6 or later. Its `SW` starts in row 6 + 2 = 8 or later. Rows ≥ 8.
- Unit bound: LD/ST operations = 3 loads + 3 stores = 6. Rows ≥ 6. Arithmetic operations = 3 `SUB` + 2 `ADDI` = 5 on two units. Rows ≥ 3.
- Lower bound = 8 rows.

**Steps 4 to 9: the schedule.**

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R1, R1, 12 | |
| 2 | | LW R6, 4(R0) | | |
| 3 | | LW R8, 8(R0) | ADDI R0, R0, 12 | |
| 4 | | | SUB R5, R4, R3 | |
| 5 | | | SUB R7, R6, R3 | |
| 6 | | SW R5, -12(R1) | SUB R9, R8, R3 | |
| 7 | | SW R7, -8(R1) | | |
| 8 | BNE R1, R2, Loop | SW R9, -4(R1) | | |

Why each row is correct:

- Loads in rows 1, 2, 3. Their values are ready in rows 4, 5, 6.
- `SUB` in rows 4, 5, 6. Their results are ready in rows 6, 7, 8.
- `SW` in rows 6, 7, 8. The LD/ST unit is free in these rows.
- `ADDI R0, R0, 12` is in row 3. It writes at the end of row 4. All three loads read the old R0. Their offsets are 0, 4, 8.
- `ADDI R1, R1, 12` is in row 1. It writes at the end of row 2. All three stores read the new R1. Their offsets are 0 − 12, 4 − 12, 8 − 12 = −12, −8, −4.
- The `BNE` in row 8 reads the new R1.

The two `ADDI` operations can be in other rows also. The offsets stay the same if each load still reads the old R0 and each store still reads the new R1. Example: `ADDI R0, R0, 12` can be in row 2. It then writes at the end of row 3, and all three loads still read the old R0. If it is in row 1, it writes at the end of row 2. Then the load in row 3 reads the new R0, and it must be `LW R8, -4(R0)`.

**Step 10: total.** 8 rows × (30 / 3) iterations = **80 cycles**. The speedup is 180 / 80 = 2.25.

**Why are 7 rows not possible?** The one LD/ST unit starts one load in each row. The third load cannot start before row 3. Its value is not ready before row 6. The result of its `SUB` is not ready before row 8. The store must be in row 8 or later.

**Variation.** With two LD/ST units, the loads are in rows 1, 1, 2. The chain bound becomes 2 + 3 + 2 = 7 rows.

### Example B: single-issue scheduling of the slide loop

Use the loop and the stall rules of 2.3. The array has 1000 elements.

| Version | Cycles for each iteration | Elements for each iteration | Total cycles |
|---|---|---|---|
| Original [s4] | 5 instructions + 4 stalls = 9 | 1 | 9000 |
| Scheduled [s5] | 5 instructions + 2 stalls = 7 | 1 | 7000 |
| Unrolled four times and scheduled [s12] | 14 instructions + 0 stalls = 14 | 4 | 14 × 250 = 3500 |

The totals and the third row are my calculations. (Not in the slides.)

Why the unrolled code of 2.6 has no stall:

- Each `ADD.D` is 4 instructions after its `L.D`. One instruction between them is sufficient.
- Each `S.D` is 5 instructions after its `ADD.D`. Two instructions between them are sufficient.
- The `BNE` is 5 instructions after the `DADDUI`.

The time for each element goes from 9 cycles to 7 cycles to 3.5 cycles.

### Example C: software pipelining with four stages

```
for (i=0; i<60; i++)
    y[i] = x[i]*k + m;
```

Stages: (1) load x[i]. (2) multiply by k. (3) add m. (4) store to y[i].

Use the pattern of 2.10 with k = 4 stages. The temporaries are t1 (after stage 1), m2 (after stage 2) and s3 (after stage 3).

```
t1 = x[0]; m2 = t1*k; s3 = m2 + m;    // start-up: stages 1-3 for iteration 0
t1 = x[1]; m2 = t1*k;                 // start-up: stages 1-2 for iteration 1
t1 = x[2];                            // start-up: stage 1 for iteration 2
for (i=3; i<60; i++) {
    y[i-3] = s3;                      // stage 4 for iteration i-3
    s3 = m2 + m;                      // stage 3 for iteration i-2
    m2 = t1*k;                        // stage 2 for iteration i-1
    t1 = x[i];                        // stage 1 for iteration i
}
y[57] = s3;                           // finish-up: stage 4 for iteration 57
y[58] = m2 + m;                       // finish-up: stages 3-4 for iteration 58
y[59] = t1*k + m;                     // finish-up: stages 2-4 for iteration 59
```

- The loop body executes 60 − 3 = 57 times.
- The store index is i−3, not i. The store is three stages after the load.
- The statements are in the order: last stage first. Each statement reads a temporary before a later statement writes it.

### Example D: tree height reduction with different latencies

The code calculates `a*b + c + d + e`. A multiply takes 3 cycles. An add takes 1 cycle. There are sufficient units. The arithmetic is integer arithmetic, so the adds are associative.

- Left to right: `((a*b + c) + d) + e`. The chain is MUL, ADD, ADD, ADD: 3 + 1 + 1 + 1 = **6 cycles**.
- Better grouping: `(a*b) + ((c + d) + e)`. The two adds of `(c + d) + e` take 2 cycles. They execute while the multiply executes (3 cycles). Then one add combines the two parts: 3 + 1 = **4 cycles**.

The balanced grouping `(a*b + c) + (d + e)` takes 3 + 1 + 1 = 5 cycles. The best grouping puts the slowest operation near the end of the tree, not at the bottom.

## 4. Common mistakes

- You use a value one row too early. A load with latency 5 in row 3 writes at the end of row 7. The first row that can read the value is row 8 (3 + 5).
- You forget that a VLIW processor does not stall. A wrong schedule gives a wrong result, not a slower program.
- You do not change the offset when the pointer update is before the load or store. New offset = old offset − update amount.
- You change the offset when it must not change. An operation in the same row as the `ADDI`, or in a row before the `ADDI` writes, reads the old pointer.
- You keep the old increment (4) after unrolling. The new increment is U × 4.
- You put the `ADDI` of the branch pointer too late. The `BNE` must read the new pointer.
- You use the same register for two copies of the loop body. Each copy needs its own registers.
- You put two operations into one unit in one row.
- You multiply the rows by the old number of iterations. Total = rows × (old iterations / U).
- You apply tree height reduction to a floating-point sum. Floating-point addition is not associative. Change the grouping only if the statement permits it.
- In software pipelining, you write the statements of the loop body in the order stage 1, stage 2, stage 3. Then each stage uses the value of the same pass, and the code is the original loop.
- In software pipelining, you store to `y[i]` in the last stage. The last stage works on an earlier iteration.
- You forget the remainder loop when the number of iterations is not a multiple of the unroll factor.

## 5. Summary sheet

```
VLIW (conventions section 8)
  op with latency L in row r: reads sources in row r, writes at the end of row r+L-1
  first row that reads the new value = r + L        rows r .. r+L-1 read the OLD value
  total cycles = rows * (old iterations / U)
  pointer update after unrolling = U * old update
  offset for copy k: k*size if the op reads the old pointer; k*size - update if it reads the new pointer
  chain bound = (row of the last load) + load latency + arithmetic latencies on the chain
  unit bound  = ceil(operations of one kind / units of that kind)
  minimum rows = max(chain bound, unit bound), if all operations start in their own iteration

single-issue scheduling
  cycles per iteration = instructions + stalls
  pointer update moves above a load/store: new offset = old offset - update amount

tree height: n operands, n-1 operations, chain height n-1, tree height ceil(log2 n)

unrolling with remainder: j1 = j - j%N; unrolled loop does j1 old iterations; remainder loop does j%N

software pipelining with k stages
  loop body: stage k for iteration i-(k-1), ..., stage 1 for iteration i   (last stage first)
  loop body executes n-(k-1) times; start-up and finish-up do the other stages
```

| Method | Benefit | Problem |
|---|---|---|
| Tree height reduction | shorter dependence chain | only for associative operations |
| Scheduling with renaming | no stalls, more instructions start together | needs registers. Branches limit code motion |
| Predication (if-conversion) | one large block for scheduling | (L03) |
| Loop unrolling | less loop overhead, better scheduling, no small loops | code bloat, remainder loop, unknown count, `while` loops |
| Function inlining | no call overhead, larger block | code bloat, register pressure, recursion |
| Software pipelining | maximum overlap for the full loop | start-up and finish-up code, registers, early exit condition, loops only |
| Data speculation | loads start early | needs advanced load and check. Exceptions need the poison bit |
| Vectors | one fetch and decode, no loop overhead, no branch prediction | good compiler necessary, short vectors, irregular code |
| Media extensions | four 16-bit adds in one 64-bit adder, saturation | |

## 6. Answers to the checks

1. Dependence chains: tree height reduction makes them shorter. The limited window (ROB and RS limits): scheduling moves instructions so that the hardware finds independent instructions together.
2. 7 ADD instructions. Chain height 7. Minimum height log2(8) = 3.
3. `S.D F4,-8(R2)`. New offset = 16 − 24 = −8.
4. B must read the R1 that A wrote. If C is before B and writes R1, B reads the loaded value. C needs a different destination register (R8), and D must read R8.
5. (a) The LOAD writes R1. The branch and the left block use R1 for the result of the ADD. One of the two values needs a different register. (b) The LOAD executes, but its result is not used: dynamic dead code. Time and a memory access are wasted.
6. 103 = 4 × 25 + 3. The unrolled loop does 25 iterations. The remainder loop does 3. The loop branch executes 25 + 3 = 28 times (not 103).
7. (a) Row 2 + 5 = row 7. (b) The `ADDI` writes at the end of row 3. Row 3 reads the old R0: `4(R0)`. (c) Row 4 reads the new R0, which is 8 larger: `-4(R0)`.
8. Benefits: no call overhead (CALL/RETURN, argument passing, stack work, spills and fills), and a larger block for scheduling. Problems: code bloat, more register pressure, recursive functions.
9. F7. No. Each `MUL` still needs the result of the `MUL` before it.
10. `sum += p2` works on iteration 48. `p2 = a1*b1` works on iteration 49. The loads work on iteration 50. The body executes 98 times.
11. Software pipelining.
12. (a) It does not raise the exception. It poisons its destination register. (b) The check finds the poisoned register and does the load again. This load is not speculative, so it raises the page fault. (c) No exception occurs. That is correct, because the original code does not execute that load.
13. Saturating: 255. Wrap-around: 300 − 256 = 44.

## 7. Notes for the tutor

- The learner studied this lecture for the midterm. Go fast through 2.1 to 2.5 if the checks are correct.
- Spend most of the time on 2.6, 2.7 and Example A. This is the only problem type of this lecture on a sample exam (Sample Final 2 P3, 20 points).
- Make the learner say rule V2 to V4 in their own words before Example A. Then let the learner calculate the lower bound before they fill the table.
- Each time the learner writes a schedule, ask three questions. Is each value ready when it is read? Does each load and store read the old pointer or the new pointer? Does the `BNE` read the new pointer?
- Do not show Sample Final 2 P3 in this lesson. It is for timed practice. Its answer key has two typos. They are in `01-CONVENTIONS.md`, section 13.
- 2.10 (software pipelining): let the learner write the three-stage code from memory, then do Example C.
- 2.12: the ALAT mechanism is on hidden slides only. Teach it briefly. The PDF content (advanced load, check, poison, re-load) is the necessary part.
- Trace scheduling is on hidden slides only. It is not in the PDF. Do not teach it.
- 2.8, 2.11 and 2.13 are list knowledge. Ask the checks and continue.
- After the lesson, send the learner to `problems/P08-compiler-ilp.md`. B1 to B3 are the exam type. C1 uses 2.2 and 2.9 together.
