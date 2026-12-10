# L07 - Interrupts, Exceptions, and Memory Dependences

> **Source:** Lecture 7 slides, "Interrupts, Exceptions, and Memory Dependences". Slide references look like `[s12]`.
> **Exam weight: high.** Sample Midterm P5C (8 points): exception timeline, cycle by cycle. Conceptual questions on commit, checkpoints and the load-store queue.
> **Rules for timing tables:** `01-CONVENTIONS.md`, section 4 (T1 to T11) and section 5 (R1 to R5, and the exception timeline).
> **Before this lesson:** L06 (the reorder buffer). **After this lesson:** L08 (compiler ILP).
> **Refresher lesson.** Go fast through section 2. Spend your time on section 3.

## 1. What you must be able to do

1. Give the differences between an interrupt and an exception. Name the exceptions of each pipeline stage.
2. Define a precise exception.
3. Explain the rule "treat a fault like a result". Say what the outside world sees for a given ROB.
4. Write the timeline of an exception in a ROB processor, cycle by cycle.
5. Compare the two methods of recovery from a branch misprediction: wait for commit, and RAT checkpoints. Apply the four steps of checkpoint recovery.
6. Explain why loads and stores are a problem for out-of-order execution. Name the two problems (memory disambiguation, store-to-load forwarding).
7. Fill in the values of the loads in a load-store queue (LSQ). Say which loads must wait.

## 2. The ideas, one step at a time

### 2.1 Why speculative execution is safe [s2]

**Speculative execution** means: the processor executes instructions before it knows that they must execute. Example: the instructions after a predicted branch.

The ROB makes this safe:

- The ROB keeps the program order.
- The ROB holds the results temporarily. If an instruction was wrong, only the ROB knows. The architected state (ARF and memory) does not change.
- The recovery of the register renaming makes sure that the processor continues with the correct register mapping.

Thus, after an error, the processor can do two things: (1) undo the effects, and (2) continue from the correct point.

**Check 1.** A wrong-path instruction writes its result in cycle 9. Where is this result? Why is the architected state still correct?

### 2.2 Exceptions and interrupts [s3-s5]

An **exception** is an unprogrammed change of control flow. The program does not ask for it. The system runs an exception handler. [s3]

| | Interrupt | Exception (trap) |
|---|---|---|
| Cause | An external event: network, keyboard, internal timer | An internal event: an exceptional condition (overflow), an error (parity), a page fault |
| Timing | Asynchronous to the program | Synchronous to the program |
| When it is handled | It can be handled between instructions | At the instruction that causes it |
| What the system does | It suspends the user program and then continues it | The handler must remedy the condition. Then the instruction is retired and the program continues, or the program is aborted |

[s4]

Each stage can cause exceptions: [s5]

| Stage | Exceptions |
|---|---|
| Fetch | page fault on the instruction fetch, misaligned memory access, memory-protection violation |
| Decode | undefined or illegal opcode |
| Execute | arithmetic exception |
| Memory | page fault for data, misaligned memory access, memory-protection violation, memory error |

**Check 2.** Is a timer event an interrupt or an exception? Is a divide-by-zero an interrupt or an exception? Which one is synchronous to the program?

### 2.3 Precise exceptions [s6]

Exceptions must be precise. An exception is **precise** if the state of the machine is the same as if the program executed, in order, up to the instruction that causes the exception:

- All earlier instructions have executed.
- No later instruction has changed the process state.
- The instruction that causes the exception has executed or has not executed. This depends on the definition of the architecture and on the cause of the exception.

In an out-of-order processor, later instructions can complete before the instruction that faults. The ROB solves this: later instructions do not change the ARF or memory before they commit.

**Check 3.** Instruction 7 faults. Instruction 9 completed 20 cycles before that. What must be true about instruction 9 for the exception to be precise?

### 2.4 A fault is a result [s7-s9]

The problem: what happens if a speculatively executed instruction faults? [s7] The slide shows two cases with the instructions A, B, C, D, E in the ROB. E finds a divide-by-zero before C and D complete.

- Case 1: A and B commit. If the processor raises the fault when E executes, the outside world sees: A, B, fault. It must see: A, B, C, D, fault.
- Case 2: B is a mispredicted branch. C, D and E are wrong-path instructions. The fault of E must **never** be seen.

The solution: **treat a fault like a result.** [s8]

A register result stays in the ROB until the instruction is the oldest one and is known to be non-speculative. Do the same with a fault:

1. At execute, make a note of the fault in the ROB entry. Do not expose it to the outside world.
2. If the instruction gets to commit, expose the fault at that time.

Slide example [s9]:

```
A  LOAD R1 = 0[R2]      cache miss (slow)
B  ADD  R3 = R1 + R4    waits for A
C  SUB  R1 = R5 - R6
D  DIV  R4 = R7 / R1    divide by zero
E  LOAD R6 = 0[R7]      fault
```

The order of events on the slide:

1. A has a cache miss. B waits for A. C and E execute. E faults. The fault is noted in the ROB entry of E.
2. D executes with the result of C. D finds a divide-by-zero. The fault is noted in the ROB entry of D.
3. The miss of A is resolved. A, B and C commit (3 commits).
4. D is at the head of the ROB. The slide says: "Fault deferred until architecturally correct point. Now raise fault."
5. The processor flushes the rest of the ROB. It starts to fetch the fault handler.
6. The fault of E "never happened". E was flushed before it got to commit.

The outside world sees: A, B, C, then the divide-by-zero of D. Note that E faulted **first** in time, but D is first in **program order**. Program order decides.

(The ROB on the slide has three columns of marks with the letters E, C and F. The slide does not define them. My reading: executing, completed, fault.)

**The exception timeline for exams** (`01-CONVENTIONS.md`, section 5, from the Sample Midterm key):

1. The instruction finds the fault when it executes. It writes its result as usual. The result is the fault mark, not a value.
2. All other instructions continue as if nothing happened. They issue, execute, write and commit as in the normal table. A later instruction can execute with the bad operand.
3. In the cycle in which the faulting instruction would commit, the processor does **not** commit it. It flushes this instruction and all later instructions.
4. In the next cycle, the processor fetches the first instruction of the exception handler. All RS and the ROB are empty.

**Check 4.** The ROB holds, from the head: P (finished), Q (not finished), R (finished, with a fault mark), S (finished, with a fault mark). Which fault does the outside world see? What must happen before it is seen?

### 2.5 Recovery from a branch misprediction [s10-s11]

**Method 1: the same as for exceptions.** [s10]

1. Wait for the mispredicted branch to commit.
2. Flush the wrong-path instructions that are still in the pipeline.
3. Start to fetch instructions from the correct path.

This method wastes time. The processor detects the misprediction long before the branch commits.

Why can the processor not fetch the correct path immediately? The wrong-path instructions changed the RAT. Correct-path instructions would read register mappings that wrong-path instructions made. The processor must first "neutralize" the wrong-path register changes. (The slide text says "if we just start fetching wrong-path instructions". My reading: it means the correct-path instructions that are fetched before the wrong-path changes are removed.)

**Method 2: checkpointing.** [s11]

A **checkpoint** is a copy of the RAT. At each branch, the processor makes a copy of the RAT (the register mapping at the time of the branch). The copies come from a free pool of checkpoints.

On a misprediction:

1. Mark the wrong-path instructions in the ROB, so that they commit as NOPs.
2. Deallocate the RAT checkpoints of the wrong path (the checkpoints of branches that are younger than the mispredicted branch).
3. Recover the RAT from the checkpoint of the mispredicted branch.
4. Start to fetch the correct instructions, and continue normal renaming.

The processor does not wait for the branch to commit. The correct-path instructions can issue while older instructions are still in the ROB.

| | Wait for commit | Checkpoints |
|---|---|---|
| When the correct path starts | after the branch commits | when the misprediction is detected |
| Extra hardware | none | one RAT copy for each branch in the ROB, and a free pool |
| Wrong-path instructions | flushed | marked, commit as NOPs |

(The slide does not say when the checkpoint of a correctly predicted branch goes back to the free pool.)

**Check 5.** A branch is mispredicted. Two younger branches are in the ROB. How many checkpoints does the processor deallocate in step 2? Which checkpoint gives the RAT in step 3?

### 2.6 Memory instructions: the last problem [s12-s14]

The status so far: [s12]

- Control dependences: eliminated with branch prediction.
- False register dependences: eliminated with register renaming.
- RAW register dependences: obeyed with the wakeup in the RS.
- Exceptions and branch mispredictions: fixed with the ROB.

What about memory dependences?

```
SW R1, 0(R2)
LW R1, 0(R3)
```

A store writes to memory only at commit. This prevents wrong data in memory if the store is cancelled. Question: from where does the load get its data?

Slide example [s13]:

```
Load  R3 = 0[R6]      begins, cache miss (slow)
Add   R7 = R3 + R9    waits for the load
Store R4 -> 0[R7]     waits: its address R7 is not known
Sub   R1 = R1 - R2    begins
Load  R8 = 0[R1]      begins, cache hit
```

The second load executes before the store. This is "a later load" that executed early.

- If R1 ≠ R7: the load got the correct data from memory.
- If R1 = R7: the load should have the value of the store (R4). It got an old value from the cache. Wrong.

The simple fix: do not let loads execute out of order. [s14] The slide shows the cost with a dependence graph of 8 instructions, A to H. Without the restriction, they need 3 cycles: ILP = 8/3 = 2.67. With the memory instructions in program order, they need 7 cycles: IPC = 8/7 = 1.14. The slide's conclusion: "No support for OOO load execution can reduce your ILP."

(My reading of the picture: A, B, E and H are loads, C and G are stores, D and F are not memory instructions. The dependences are A, B → C. B → D. E → F. D, F → G. With one cycle for each instruction, and each memory instruction at least one cycle after the previous memory instruction, the result is 7 cycles. This agrees with the slide.)

**Check 6.** Six instructions, each takes one cycle: A load. B uses A. C store, uses B. D load. E uses D. F load. No two instructions use the same address. How many cycles without the restriction? How many cycles if the memory instructions (A, C, D, F) must execute in program order, one in each cycle? Give the two IPC values.

### 2.7 What can go wrong, and the two problems [s15-s17]

The slide shows five cases. A, B and C are instructions in program order. "foo" and "bar" are addresses. [s15]

| Case | Sequence | What happens | Result |
|---|---|---|---|
| 1 | A: store foo. B: load bar. B reads memory | different addresses | No problem |
| 2 | A: store foo. B: load foo. B reads memory | A has not written memory. The value from memory is stale | Wrong |
| 3 | A: store foo. B: load foo. B gets the value from A | some data forwarding mechanism | No problem |
| 4 | A: store foo. B: store foo. C: load foo. C gets the value from A | C should use the value of B, the youngest earlier store | Wrong |
| 5 | A: store foo. B: load bar. B gets the value from A | forwarding from a different address | Wrong. "Luckily, this usually can't even happen" |

Why is there no such problem with registers? [s16]

- The operand specifiers of non-memory instructions are **absolute**. "R1" is one specific location.
- The operand specifiers of memory instructions are **ambiguous**. "0(R1)" is the memory location that the value of R1 gives. When the pointer changes, the location changes. The processor knows the location only after it computes the address.

Two problems: [s17]

- **Memory disambiguation.** The question of a load: "Are there earlier stores, not yet executed, to the same address as mine?" This is a binary question. The answer is yes or no.
- **Store-to-load forwarding.** The question of a load: "From which earlier store do I get my value?" The question of a store: "To which later loads do I give my value?" This is not a binary question. The answer is one or more instruction identifiers.

**Check 7.** Which of the two problems does case 2 show? Which problem does case 4 show?

### 2.8 The load-store queue (LSQ) [s18-s19]

The **LSQ (load-store queue)** is a queue of all loads and stores in program order. Each entry has: L or S, the address, and the value. [s18]

- **Disambiguation:** a load cannot execute until the addresses of all earlier stores are computed.
- **Forwarding:** the load searches the whole LSQ for a match (broadcast and search).

The rule for the value of a load:

1. Look at the **earlier** stores in the LSQ with the **same address**.
2. If there are some, take the value of the **youngest** one (the nearest one before the load).
3. If there are none, read the data cache.

Slide example [s18]. Data cache at the start: 0x3290 = 42, 0x3300 = 1, 0x3410 = 38, 0x3418 = 1234.

| # | L/S | Address | Value | Source of a load value |
|---|---|---|---|---|
| 1 (oldest) | L | 0x3290 | 42 | cache (no earlier store) |
| 2 | S | 0x3410 | 25 | |
| 3 | S | 0x3290 | −17 | |
| 4 | L | 0x3418 | 1234 | cache |
| 5 | L | 0x3290 | −17 | store #3 |
| 6 | L | 0x3300 | 1 | cache |
| 7 | S | 0x3290 | 0 | |
| 8 | L | 0x3410 | 25 | store #2 |
| 9 | L | 0x3290 | 0 | store #7 (the youngest earlier store, not #3) |
| 10 (youngest) | L | 0x3300 | 1 | cache |

The stores write the cache when they commit. On the slide, the cache changes to 0x3410 = 25 and 0x3290 = −17 (stores #2 and #3). After all entries commit, 0x3290 = 0.

**LSQ and ROB** [s19]:

| Step | For a load or a store |
|---|---|
| Issue | Allocate an LSQ entry, in addition to the ROB entry and the RS. |
| Execute | Two parts. (1) Generate the address (update the LSQ, do the lookup). (2) Produce the result (update the ROB, mark as done). |
| Commit | If it is a store, send the value to memory. Move the LSQ head, in addition to the ROB head. |

The LSQ keeps the address. For the value:

- A store uses the value field of the LSQ (for forwarding and for commit).
- A load puts the loaded value in the ROB, because its destination is a register.

**Check 8.** LSQ, oldest first: S 0x40 = 5. L 0x48. S 0x40 = 6. L 0x40. The cache holds 0x40 = 1 and 0x48 = 2. Give the values of the two loads. Give the cache after all entries commit.

## 3. Worked examples (exam style)

### Example A: what does the outside world see?

The ROB holds five instructions. The table shows the cycle in which each one completes (writes its result) and what it finds.

| | Instruction | Completes | Finds |
|---|---|---|---|
| A | MUL R1 = R2 × R3 | 14 | |
| B | LOAD R4 = 0[R1] | 16 | page fault |
| C | ADD R5 = R6 + R7 | 5 | |
| D | DIV R8 = R6 / R5 | 9 | divide by zero |
| E | STORE R6 -> 0[R7] | 6 | |

One instruction commits in each cycle. Commit is one cycle after the completion or later.

1. D notes its fault in cycle 9. Nothing is exposed. D is not at the head.
2. A commits in cycle 15.
3. B completes in 16 with the fault mark. B is at the head in cycle 17. The processor raises the **page fault** in cycle 17. It flushes B, C, D and E.
4. Cycle 18: the processor fetches the first instruction of the handler.

**The outside world sees: A, then the page fault of B.** The divide-by-zero of D is never seen, although it happened 7 cycles earlier. C does not commit. E does not write memory, because a store writes memory only at commit.

After the handler remedies the page fault, the program continues from B. If D executes again and still divides by zero, the outside world sees that fault at that time, after B and C. (Not in the slides. Derived from slides 4 and 6: the handler remedies the condition, the program continues, and the state is as if the program executed in order.)

### Example B: exception timeline in a table

Use the table of L06 Example A (adder latency 2, multiplier latency 3).

| | Instruction | Issue | Execute | Write | Commit |
|---|---|---|---|---|---|
| I1 | MUL R1,R2,R3 | 3 | 4 | 8 | 9 |
| I2 | ADD R4,R2,R3 | 4 | 5 | 7 | 10 |
| I3 | MUL R5,R4,R4 | 5 | 8 | 12 | 13 |
| I4 | ADD R6,R1,R4 | 6 | 9 | 11 | 14 |
| I5 | SUB R2,R4,R3 | 8 | 11 | 13 | 15 |
| I6 | MUL R4,R6,R2 | 9 | 14 | 17 | 18 |
| I7 | ADD R1,R5,R4 | 12 | 18 | 20 | 21 |

Question: "Suppose that I5 does not complete normally. It detects an overflow exception when it executes (it begins to execute in cycle 11). What happens in the next 5 cycles?"

Method: read the events of each cycle from the normal table. Change only the cycle in which I5 would commit, and the cycle after it.

| Cycle | What happens |
|---|---|
| 12 | I3 writes its result. I7 issues. I5 is still in the adder. Nothing special. |
| 13 | I3 commits. I5 writes its result as usual. The result is the "overflow" mark, not a value. |
| 14 | I4 commits. I6 begins to execute. It uses the bad result of I5 as R2. Nothing special. |
| 15 | I5 is at the head of the ROB. The processor does **not** commit it. It flushes I5 and all later instructions (I6, I7). |
| 16 | The processor fetches the first instruction of the exception handler. All RS and the ROB are empty. |

State of the ARF in cycle 16: I1 to I4 committed. R1, R4, R5 and R6 have the new values of I1, I2, I3 and I4. R2 has its old value, because I5 did not commit. The results of I6 and I7 never existed for the outside world.

### Example C: loads in an LSQ

Data cache at the start: 0x500 = 1, 0x508 = 2. Fill in the value of each load.

| # | L/S | Address | Value | Why |
|---|---|---|---|---|
| 1 (oldest) | S | 0x500 | 3 | |
| 2 | L | 0x500 | **3** | earlier store to 0x500: #1 |
| 3 | L | 0x508 | **2** | no earlier store to 0x508. Cache |
| 4 | S | 0x508 | 9 | |
| 5 | S | 0x500 | 4 | |
| 6 | L | 0x500 | **4** | earlier stores to 0x500: #1 and #5. Youngest: #5 |
| 7 (youngest) | L | 0x508 | **9** | earlier store to 0x508: #4 |

Points to see:

- Load #3 does not use store #4. Store #4 is **later** in program order.
- Load #6 uses store #5, not store #1 (case 4 of section 2.7).
- Final cache after all commits: 0x500 = 4, 0x508 = 9. The stores commit in order, so the last store to each address gives the final value.

Disambiguation question: "The address of store #4 is not computed yet. Which loads can execute?" Loads #2 and #3 can execute, because all earlier stores (only #1) have their addresses. Loads #6 and #7 must wait. This is true also for load #6, which has a different address: the processor does not know that before it computes the address of #4.

### Example D: recovery with checkpoints

All RAT entries point to the ARF at the start. The instructions get ROB1, ROB2, ... in program order. The processor makes a checkpoint at each branch.

| ROB entry | Instruction | Source tags | RAT after Issue (entries that point to the ROB) | Checkpoint |
|---|---|---|---|---|
| ROB1 | ADD R1,R2,R3 | ARF, ARF | R1 → ROB1 | |
| ROB2 | BNE R1, ... | ROB1 | R1 → ROB1 | CP-A: R1 → ROB1 |
| ROB3 | SUB R2,R1,R3 | ROB1, ARF | R1 → ROB1, R2 → ROB3 | |
| ROB4 | BEQ R2, ... | ROB3 | R1 → ROB1, R2 → ROB3 | CP-B: R1 → ROB1, R2 → ROB3 |
| ROB5 | MUL R1,R2,R2 | ROB3, ROB3 | R1 → ROB5, R2 → ROB3 | |
| ROB6 | ADD R3,R1,R2 | ROB5, ROB3 | R1 → ROB5, R2 → ROB3, R3 → ROB6 | |

**Case 1: the branch in ROB4 is mispredicted.**

1. Mark ROB5 and ROB6. They commit as NOPs.
2. No younger branch is in the ROB. There is no wrong-path checkpoint to deallocate.
3. RAT = CP-B: R1 → ROB1, R2 → ROB3, R3 → ARF.
4. Fetch the correct path. The next instruction that reads R1 gets the tag ROB1, not ROB5.

**Case 2: the branch in ROB2 is mispredicted.**

1. Mark ROB3, ROB4, ROB5 and ROB6.
2. Deallocate CP-B. The branch in ROB4 is a wrong-path instruction.
3. RAT = CP-A: R1 → ROB1, R2 → ARF, R3 → ARF.
4. Fetch the correct path.

In the two cases, ROB1 is not touched. It is older than the mispredicted branch.

## 4. Common mistakes

- You raise the fault in the cycle in which the instruction executes. Correct: the fault is noted at execute and raised at commit.
- You stop the other instructions when the fault is detected. Correct: all instructions continue as usual until the faulting instruction is at the head.
- You commit the faulting instruction. In the exam timeline, the processor does not commit it. It flushes this instruction and all later ones.
- You put the fetch of the handler in the cycle of the flush. Correct: one cycle later.
- You report the fault that happened first in time. Correct: the first fault in **program order** is the one that the outside world sees. A later fault "never happened".
- You report a fault of a wrong-path instruction. It never gets to commit, so it is never seen.
- You say that an interrupt is synchronous. An interrupt is asynchronous (external). An exception is synchronous (internal).
- With checkpoints, you recover the RAT from the newest checkpoint. Correct: from the checkpoint of the mispredicted branch. The younger checkpoints are deallocated.
- A load takes the value of the oldest matching store, or of a store that is later in program order. Correct: the youngest **earlier** store with the same address.
- You let a load execute when the address of an earlier store is not known, because "the addresses are different". The processor cannot know this before the address is computed.
- You write the store value to the cache at execute. A store writes memory only at commit.
- You mix the two problems. Disambiguation is a yes/no question. Forwarding asks "which store?".

## 5. Summary sheet

```
Interrupt : external, asynchronous, handled between instructions, suspend and resume
Exception : internal, synchronous, handler must remedy; then continue or abort
Stages    : fetch (page fault, misaligned, protection) | decode (illegal opcode)
            execute (arithmetic) | memory (page fault, misaligned, protection, memory error)
Precise   : all earlier instructions done, no later instruction changed the state

Fault = result : note it at execute, expose it at commit.
Timeline (fault found at execute):
   Write cycle        : writes the fault mark as usual
   until commit cycle : all instructions continue as in the normal table
   commit cycle C     : NOT committed; flush it and all later instructions
   cycle C + 1        : fetch first instruction of the handler; RS and ROB empty
Outside world sees: the instructions before the first fault in PROGRAM order, then that fault.

Branch misprediction:
   wait for commit : flush wrong path, fetch correct path (slow)
   checkpoints     : RAT copy at each branch. On a misprediction:
                     1 mark wrong-path ROB entries (commit as NOPs)
                     2 deallocate younger checkpoints
                     3 RAT = checkpoint of the mispredicted branch
                     4 fetch the correct path

Memory: store writes memory at commit only.
   Disambiguation : load waits until all EARLIER store addresses are computed (yes/no)
   Forwarding     : load value = youngest EARLIER store with the SAME address; if none, cache
   LSQ entry      : L/S, address, value. Issue allocates. Execute = address + result. Commit: store -> memory, move LSQ head.
   Store value in the LSQ. Load value in the ROB.
```

## 6. Answers to the checks

1. The result is in the ROB entry of the instruction (and dependent instructions captured it from the CDB). The ARF and memory change only at commit. A wrong-path instruction does not commit a value.
2. A timer event is an interrupt (external, asynchronous). A divide-by-zero is an exception (internal). The exception is synchronous to the program.
3. Instruction 9 must not have changed the process state. Its result is in the ROB only. It has not committed, and if it is a store, it has not written memory.
4. The fault of R. First P commits, then Q must finish and commit. Then R is at the head and its fault is raised. S is flushed, so its fault is never seen.
5. Two checkpoints (one for each younger branch). The checkpoint of the mispredicted branch gives the RAT.
6. Without the restriction: A, D, F in cycle 1. B, E in cycle 2. C in cycle 3. That is 3 cycles, IPC = 6/3 = 2.0. With the restriction: A in 1, B in 2, C in 3, D in 4, E in 5, F in 5. That is 5 cycles, IPC = 6/5 = 1.2.
7. Case 2 shows memory disambiguation: the load executed while an earlier store to the same address had not written. Case 4 shows store-to-load forwarding: the load took the value from the wrong store.
8. L 0x48 = 2 (cache, no earlier store to 0x48). L 0x40 = 6 (youngest earlier store). Cache after all commits: 0x40 = 6, 0x48 = 2.

## 7. Notes for the tutor

- The learner did this for the midterm. Ask checks 2, 4, 5 and 8 first. If they are correct, go to section 3.
- The exam item with the most points is the exception timeline (Example B). Make the learner write the normal events of each cycle first, and only then change the commit cycle of the faulting instruction. The usual errors are: the flush in the wrong cycle, a commit of the faulting instruction, and no mention of "RS and ROB are empty".
- For "what does the outside world see", ask for the order in the program, not the order in time.
- For the LSQ, make the learner say "youngest earlier store with the same address" aloud for each load.
- Slide ambiguities: the column letters E, C, F on slide 9 are not defined. The text of slide 10 says "wrong-path" where the meaning is the newly fetched instructions. Slide 14 is a picture; the dependences in section 2.6 are a reading of it. Slide 6 says that the faulting instruction "may or may not" have executed; the exam key does not commit it.
- Example B uses the simulator table of L06. Examples C and D were checked with scripts.
- After the lesson, send the learner to `problems/P07-exceptions-memory.md`.
