# L15 - Synchronization and Memory Consistency

> **Source:** Lecture 15 slides, "Synchronization and Memory Consistency". Slide references look like `[s12]`.
> **Exam weight: high.** Sample Final 1 P4 (10 points) is a sequential consistency problem. Sample Final 2 P5 (15 points) is a barrier problem.
> **Rules for interleavings and barrier traces:** `01-CONVENTIONS.md`, sections 10 and 11.
> **Before this lesson:** L13 (multiprocessing), L14 (cache coherence). The MESI rules are also in `01-CONVENTIONS.md`, section 9.

## 1. What you must be able to do

1. Explain why a mutex needs an atomic read-and-update instruction.
2. Read and write the LL/SC code sequences: atomic exchange, test-and-set, atomic add, test-and-test-and-set.
3. Trace two processors through an LL/SC sequence. Find the SC that fails.
4. Explain the simple barrier and the sense-reversal barrier.
5. Show how a broken lock or a broken barrier fails. Write the failure as a list of `[Core: Line]` events.
6. Decide if a result is possible under sequential consistency. Give the interleaving, or give the reason why not.
7. Define coherence, consistency, sequential consistency, relaxed consistency, data race and release consistency.
8. Apply the three ordering rules of release consistency.

## 2. The ideas, one step at a time

### 2.1 Parallelism is now the work of the programmer

All performance methods before this point were "free" for the user. Examples are pipelining, branch prediction, out-of-order execution and caches. The user buys the new processor and the old program runs faster. A new compilation or a new program can give more benefit, but it is not necessary. [s2]

Multiprocessing is different. The **ISA** (instruction set architecture) is the interface between the software and the hardware. Multiprocessing moves the problem of finding the parallelism **above the ISA**. The hardware cannot find the parallelism. The programmer (or the compiler) must divide the work into threads. [s2]

This has two results, and they are the two parts of this lesson:

- The threads must cooperate correctly. This is **synchronization** (sections 2.2 to 2.10).
- The programmer can see the order in which the hardware does memory accesses. This is **memory consistency** (sections 2.11 to 2.16).

**Check 1.** A user replaces a processor that has no branch predictor with one that has a good branch predictor. Must the user change the program to get a benefit? A user replaces a 1-core processor with a 4-core processor. Must the user change the program to get a benefit?

### 2.2 The mutex

The slide example is a shared sum. Many processors add values to one shared variable. [s3]

The statement `sum = sum + x` is three steps: load `sum`, add, store `sum`. Two processors can both load the old value. Then one of the two updates is lost. Example (the numbers are mine, the slide gives only the name of the example): `sum` is 10. P0 adds 5. P1 adds 3. P0 loads 10. P1 loads 10. P0 stores 15. P1 stores 13. The result is 13, not 18.

**Mutual exclusion** means: only one processor at a time executes a given part of the code. That part of the code is the **critical section**. (The name "critical section" is not in the slides. It is the usual name.)

A **mutex** is a variable that gives mutual exclusion. Only one processor can **own** the mutex. [s3]

1. Many processors call `lock()`. Only one succeeds. The others **block** (they wait).
2. The winner updates the shared sum.
3. The winner calls `unlock()`. This releases the mutex.
4. One of the waiting processors gets the mutex. The sequence continues.

```
lock(m);
sum = sum + x;      /* critical section */
unlock(m);
```

The mutex is a shared variable. The value 1 means "owned". The value 0 means "free". [s3]

**Check 2.** `sum` is 20. P0 adds 4 and P1 adds 6, with no mutex. Give the three possible final values of `sum`.

### 2.3 Why it is not easy to acquire a mutex

To **release** a mutex is easy. Set it to 0. [s4]

To **acquire** a mutex is not easy. [s4]

- It is easy to **spin**. To spin is to test a variable again and again in a loop until it has the necessary value. Here: wait until the mutex is 0.
- But when the mutex becomes 0, the other waiting processors see the 0 too.
- Then two processors both set the mutex to 1. Both think that they own it.

This code is a broken lock:

```
L1  while (lk == 1) ;    /* spin until the lock is free */
L2  lk = 1;              /* take the lock */
```

The failure with two cores (`lk` starts at 0):

```
[C1: L1] [C2: L1] [C1: L2] [C2: L2]
```

C1 reads 0 and goes on. C2 reads 0 and goes on, because C1 did not write yet. Both write 1. Both are in the critical section.

The problem is the time between the test (L1) and the set (L2). An operation is **atomic** if it executes as one step that cannot be divided. No other processor can access the variable between its read and its write.

The lock needs a way to **atomically see that the mutex is 0 and set it to 1**. [s4]

**Check 3.** In the broken lock, which event of C2 must come between which two events of C1 to make the lock fail?

### 2.4 Atomic exchange and test-and-set

The hardware gives **atomic read-and-update instructions**. [s5]

**Atomic exchange.** `EXCH R1,78(R2)` swaps the content of register R1 and the memory location at address 78 + R2. The swap is atomic. [s5]

To acquire a mutex with EXCH: [s5]

1. Put 1 in R1.
2. Execute EXCH on the mutex. Now the mutex holds 1 and R1 holds the old value of the mutex.
3. Look at R1.
   - If R1 is 1, the mutex was owned by a different processor. Try again later.
   - If R1 is 0, the mutex was free, and the EXCH set it to 1. You have acquired the mutex.

Why is it safe to write 1 before you know the result? If the mutex was 1, you wrote 1 on 1. Nothing changed. If the mutex was 0, you are the one that changed it.

The slide gives this sequence in words. As code it looks like this (the code is mine):

```
lock:  mov   R1,#1
       exch  R1,0(R2)     ; R2 = address of the mutex
       bnez  R1,lock      ; old value 1: owned by another processor. Try again
                          ; old value 0: this processor owns the mutex
```

**Test-and-set** is a different atomic read-and-update instruction. It tests the old value of a memory location and sets the location to 1, in one atomic step. [s5, s7]

**Check 4.** Two processors execute `EXCH` on a free mutex at almost the same time, each with 1 in its register. What does each processor find in its register after the EXCH?

### 2.5 Load-linked and store-conditional

Atomic instructions work, but each one is specialized: it does one fixed operation. The idea of LL/SC is a **pair of linked instructions**. With the pair you can build many different atomic operations. [s6]

**Load-linked (LL):** [s6]

- It works like a normal load.
- It also remembers the address in a special register, the **link register**.

**Store-conditional (SC):** [s6]

- It works like a normal store, but it **fails** if its address is not the same as the address in the link register.
- It returns 1 if it is successful. It returns 0 if it fails.
- If it fails, it does not write to memory.

**What clears the link register:** the processor snoops the writes of the other processors (it monitors them on the bus, as in L14). If the address of such a write matches the link address, the processor clears its link register. [s6]

The result: if SC succeeds, no other processor wrote to that address between the LL and the SC. Thus the LL, the instructions between, and the SC behaved as one atomic operation. If SC fails, nothing was written. The program goes back and tries again.

Where does the result of SC go? Look at the slide code: `sc R3,0(R1)` is followed by `beqz R3,...`. SC puts its result (1 or 0) into the register that held the value to store. After the SC, R3 does not hold the stored value. It holds 1 or 0. [s7]

Two processors that do LL/SC on the same address at the same time: the SC that comes first succeeds. That SC is a write. The other processor sees the write and clears its link register. Its SC fails, and it tries again.

Note: the slides do not say if a successful SC also clears the link register of its own processor. This makes no difference in the slide code. The tables in this course keep it set.

**Check 5.** P0 executes LL on address X. Then P1 executes a normal store to address X. Then P0 executes SC on address X. Does the SC write? What value does it return?

### 2.6 The three LL/SC code sequences

All three sequences are on slide 7. In all three, R1 holds the address of the shared variable.

**Atomic exchange** (swap R4 with the memory word at 0(R1)): [s7]

```
swap: mov   R3,R4
      ll    R2,0(R1)
      sc    R3,0(R1)
      beqz  R3,swap
      mov   R4,R2
```

| Line | What it does |
|---|---|
| `mov R3,R4` | Copy the value to store into R3. SC will overwrite R3, so R4 keeps the original. |
| `ll R2,0(R1)` | R2 = old value in memory. The link register gets the address. |
| `sc R3,0(R1)` | Try to store R3. After this, R3 = 1 (stored) or 0 (failed). |
| `beqz R3,swap` | If SC failed, start again. The `mov` at `swap` puts the correct value in R3 again. |
| `mov R4,R2` | Success. R4 = old memory value. Memory = old R4. The swap is complete. |

**Atomic test-and-set** (test if 0(R1) is zero, set it to one): [s7]

```
t&s:  mov   R3,1
      ll    R2,0(R1)
      sc    R3,0(R1)
      bnez  R2,t&s
      beqz  R3,t&s
```

| Line | What it does |
|---|---|
| `mov R3,1` | R3 = 1, the value to store. |
| `ll R2,0(R1)` | R2 = old value of the lock. |
| `sc R3,0(R1)` | Try to store 1. R3 = 1 or 0. |
| `bnez R2,t&s` | The old value was not 0: the lock was owned. Try again. |
| `beqz R3,t&s` | The SC failed: a different processor wrote the lock between the LL and the SC. Try again. |
| (next line) | The old value was 0 and this processor stored 1. It owns the lock. |

This sequence is a complete lock acquire. It spins until it has the lock.

**Atomic add to a shared variable** (add R4 to the memory word): [s7]

```
upd:  ll    R2,0(R1)
      add   R3,R2,R4
      sc    R3,0(R1)
      beqz  R3,upd
```

| Line | What it does |
|---|---|
| `ll R2,0(R1)` | R2 = old value. |
| `add R3,R2,R4` | R3 = old value + R4. |
| `sc R3,0(R1)` | Try to store the sum. R3 = 1 or 0. |
| `beqz R3,upd` | If SC failed, a different processor changed the variable. Load the new value and add again. |

This sequence solves the shared sum problem of section 2.2 with no mutex.

**Check 6.** In the atomic exchange, a student moves the label `swap` down by one line, to the `ll`. What goes wrong after an SC that fails?

### 2.7 Locks that cause fewer invalidations: test-and-test-and-set

A simple swap lock (or test-and-set lock) works. But it causes many invalidations. [s8]

From L14: a store to a block that other caches hold sends an invalidation on the bus. Each other cache loses its copy. It must miss to read the block again.

- While one processor owns the lock, each spinning processor writes to the lock again and again.
- Each write sends an invalidation.
- Most of these writes are redundant. They swap 1 with 1.

The more efficient method is **test-and-swap** (also named **test-and-test-and-set**): [s8]

- Read the lock first. Do the swap only if the read gives 0.
- A read of 0 does not guarantee success, because the read and the swap together are not atomic. A different processor can take the lock between them. The swap itself is still atomic, so the lock stays correct.
- But if the read gives 1, there is little chance of success. Do not write.
- Rule: **write only when there is a good chance to succeed.**

Slide 9 shows two code versions: [s9]

```
Version 1 (left)                Version 2 (right)
try:  mov   R3,#1               try:  mov   R3,#1
      ll    R2,0(R1)                  ll    R2,0(R1)
      sc    R3,0(R1)                  bnez  R2,try
      bnez  R2,try                    sc    R3,0(R1)
      beqz  R3,try                    beqz  R3,try
```

- **Version 1** is the plain test-and-set of slide 7. The SC comes before the test of R2. The processor writes on each loop pass, also when the lock is owned.
- **Version 2** is test-and-test-and-set. The only change is that `bnez R2,try` moves up, before the `sc`. If the lock is owned (R2 is not 0), the processor goes back to `try` with no SC. It writes only when the LL read 0.

Why version 2 is better: while the lock is owned, the spin loop is `mov`, `ll`, `bnez`. These instructions only read. The block of the lock stays in state Shared in the caches of all spinning processors. There are no invalidations and no misses. In version 1 each spinning processor writes, so the block moves from cache to cache all the time.

Both versions are correct locks. Only the performance is different.

**Check 7.** A lock is owned for a long time. Ten processors spin on it. In which version do the spinning processors send invalidations? Why are these writes redundant?

### 2.8 Barrier synchronization and the simple barrier

A **barrier** is a point in a parallel program that all threads must reach before one of them can continue. The rule is: **all must arrive before any can leave**. Programs use a barrier between different parallel sections. [s10]

A barrier uses two shared variables: [s10]

- a **counter** that counts how many threads have arrived,
- a **flag** that is set when the last thread arrives.

The simple barrier of the slide (the line numbers are mine): [s11]

```
L1   lock(counterlock);
L2     if(count==0) release=0;   /* First resets release */
L3     count++;                  /* Count arrivals */
L4   unlock(counterlock);
L5   if(count==total){           /* All arrived */
L6     count=0;                  /* Reset counter */
L7     release = 1;              /* Release processes */
L8   }else {                     /* Wait for more to come */
L9     spin(release==1);         /* Wait for release to be 1 */
L10  }
```

How it works for one use:

1. Each thread that arrives takes the lock and increments `count`. The first thread also resets `release` to 0.
2. A thread that is not the last one finds `count` not equal to `total`. It spins at L9 until `release` is 1.
3. The last thread finds `count` equal to `total`. It resets `count` to 0 and sets `release` to 1.
4. All spinning threads see `release` equal to 1 and leave.

**The problem: the simple barrier is not really reusable.** [s11] The slide uses two processes, one slow and one fast. Here C1 is the slow one and C2 is the fast one. `total` is 2.

| Step | Events | count | release | What happens |
|---|---|---|---|---|
| 1 | `[C1: L1,L2,L3,L4,L5]` | 1 | 0 | Slow arrives first. It is not the last. |
| 2 | `[C1: L9 waits]` | 1 | 0 | Slow reads `release`. It reads 0. It spins. |
| 3 | `[C2: L1,L2,L3,L4,L5,L6,L7]` | 0 | 1 | Fast arrives. It is the last. It sets `release` to 1. |
| 4 | `[C2: Work]` | 0 | 1 | Fast goes on and executes other code. Slow did not read `release` again yet. |
| 5 | `[C2: L1,L2,L3,L4,L5]` | 1 | 0 | Fast comes to the barrier again. `count` is 0, so L2 resets `release` to 0. |
| 6 | `[C2: L9 waits]` | 1 | 0 | Fast starts to spin. |
| 7 | `[C1: L9 waits]` | 1 | 0 | Slow reads `release` again. It sees 0 again. |

Now both processors are stuck and will never leave. Slow waits in the first barrier for a 1 that is gone. Fast waits in the second barrier for slow to arrive.

The cause: `release = 1` is a signal that exists only for a short time. The reset for the next barrier (L2) erases the signal before the slow thread reads it.

The same failure as one list:

```
[C1: L1,L2,L3,L4,L5] [C1: L9 waits] [C2: L1,L2,L3,L4,L5,L6,L7] [C2: Work] [C2: L1,L2,L3,L4,L5] [C2: L9 waits] [C1: L9 waits]
```

**Check 8.** In the table above, between which two steps must slow read `release` to leave the first barrier correctly?

### 2.9 The correct barrier: sense reversal

The correct barrier of the slide (the line numbers are mine): [s12]

```
L1   localSense=!localSense;     /* Toggle local sense */
L2   lock(counterlock);
L3     count++;                  /* Count arrivals */
L4     if(count==total){         /* All arrived */
L5       count=0;                /* Reset counter */
L6       release=localSense;     /* Release processes */
L7     }
L8   unlock(counterlock);
L9   spin(release==localSense);  /* Wait to be released */
```

Start values: `localSense = 0` in each thread, `release = 0`.

`localSense` is a **local** variable. Each thread has its own copy. All other variables are shared.

The idea in three points:

1. No thread resets `release` at the start of a barrier. The **meaning** of `release` alternates. The first barrier opens when `release` becomes 1. The second barrier opens when `release` becomes 0. The third opens when it becomes 1 again.
2. `localSense` is the value that `release` will have when the current barrier opens. Each thread toggles its `localSense` when it arrives (L1). To **toggle** is to change 0 to 1 or 1 to 0.
3. A thread waits until `release` equals its `localSense` (L9).

Why this works: **the release in the first barrier acts as the reset for the second barrier**. [s12]

- When fast comes back, it does not change `release`. It only waits for `release` to become 0.
- Slow eventually sees that `release` is 1. It stops spinning and does its work. It comes back to the barrier. It is the last one, so it sets `release` to 0. Both go forward. [s12]

The same schedule that broke the simple barrier (C1 slow, C2 fast, `total` = 2):

| Events | count | release | localSense C1 | localSense C2 | What happens |
|---|---|---|---|---|---|
| `[C1: L1,L2,L3,L4,L8]` | 1 | 0 | 1 | 0 | Slow arrives at barrier 1. Not the last. |
| `[C1: L9 waits]` | 1 | 0 | 1 | 0 | Slow waits for `release` = 1. |
| `[C2: L1,L2,L3,L4,L5,L6,L8,L9]` | 0 | 1 | 1 | 1 | Fast arrives, is the last, sets `release` to 1 and leaves. |
| `[C2: Work]` | 0 | 1 | 1 | 1 | |
| `[C2: L1,L2,L3,L4,L8]` | 1 | 1 | 1 | 0 | Fast arrives at barrier 2. It does **not** change `release`. |
| `[C2: L9 waits]` | 1 | 1 | 1 | 0 | Fast waits for `release` = 0. |
| `[C1: L9]` | 1 | 1 | 1 | 0 | Slow reads `release` = 1. The signal is still there. Slow leaves barrier 1. |
| `[C1: Work]` | 1 | 1 | 1 | 0 | |
| `[C1: L1,L2,L3,L4,L5,L6,L8,L9]` | 0 | 0 | 0 | 0 | Slow arrives at barrier 2, is the last, sets `release` to 0 and leaves. |
| `[C2: L9]` | 0 | 0 | 0 | 0 | Fast reads `release` = 0 and leaves barrier 2. |

Two more points about this code:

- The test `count==total` and the two resets (L4 to L6) are **inside** the lock. Thus only one thread can find `count` equal to `total`.
- `release` changes only one time for each barrier, and only when the last thread arrives.

**Check 9.** Three threads use the correct barrier. Start values are as on the slide. What is the value of `release` after the first barrier opens? After the second? After the third? What is `localSense` of a thread while it waits at the third barrier?

### 2.10 Large-scale systems: barriers and locks

**Barriers with many processors.** [s13]

The processors update the counter one by one. With many processors this takes a long time.

The solution is a **combining tree** of barriers. The slide example is a binary tree:

- **Level 1:** make pairs of processors. Each pair has its own barrier. Processors 0 and 1 synchronize on one barrier, processors 2 and 3 on another, and so on.
- **Level 2:** make pairs of pairs. Processors 0 and 2 increment a count at level 2. Processors 1 and 3 only wait for this barrier to be released.
- **Level 3:** processors 0 and 4 increment the counter. Processors 1, 2, 3, 5, 6 and 7 only spin until this level 3 barrier is released.
- **Highest level:** all processes spin, and a small number of "representatives" are counted.

Why this works well: [s13]

- Each level is fast: only **2 increments for each level** (each barrier in the tree counts 2 arrivals).
- There are few levels: **log2(numProc) levels**.
- For a large number of processors, 2 × log2(numProc) is still small. Example: 1024 processors give 2 × 10 = 20, not 1024.

**Locks with many processors.** [s14]

- There is contention also with test-and-test-and-set. **Contention** means that many processors want the same lock at the same time. Each write to the lock goes to many spinning processors.
- If all processors test less frequently, contention decreases for locks with high contention. But this hurts locks with low contention, because a processor waits when the lock is already free.
- The solution is **exponential back-off**:
  - If a processor has waited for a long time, the lock probably has high contention.
  - Each time the processor checks and fails, it **doubles the time between checks**.
  - Result: locks with low contention are fast (the checks are frequent at first). Locks with high contention scale (the checks are infrequent in long waits).
- The slide also lists "special hardware support". It gives no details.

**Check 10.** A barrier has 64 processors. How many levels does a binary combining tree have? What is 2 × log2(numProc)? A processor uses exponential back-off with a first delay of 10 cycles. What are the first five delays?

### 2.11 Coherence and consistency

Two words that are easy to mix: [s15]

- **Coherence** is about the order of accesses to the **same address**. (L14: all processors must see the writes to one location in one order.)
- **Consistency** is about the order of accesses to **different addresses**.

The slide example. D and F start at 0. [s15]

```
Program order                Execution order
Proc 1      Proc 2           Proc 1     Proc 2
ST 1->D     LD F             ST D       LD D
ST 1->F     LD D             ST F       LD F
```

**Program order** is the order of the instructions in the program. **Execution order** is the order in which the processor really does them. An out-of-order processor (L05, L06) can do the two loads of Proc 2 in the other order. On one processor this is invisible. With two processors it is not.

**Possible results on Proc 2 if each processor keeps program order:** (F, D) can be (0,0), (0,1) or (1,1). [s15]

| (F, D) | One order that gives it |
|---|---|
| (0,0) | LD F, LD D, ST D, ST F |
| (0,1) | LD F, ST D, ST F, LD D |
| (1,1) | ST D, ST F, LD F, LD D |

Why (1,0) is not possible in program order: F = 1 needs "ST F before LD F". D = 0 needs "LD D before ST D". Program order gives "ST D before ST F" and "LD F before LD D". Together: ST D, ST F, LD F, LD D, ST D. The chain comes back to its start. No order can do this.

**The execution order can also give (1,0).** [s15] Proc 2 does LD D first: LD D (reads 0), ST D, ST F, LD F (reads 1).

Thus the reordering of instructions is exposed to the programmer. The slide says: we need something that makes sense intuitively. [s15] That is a consistency model (section 2.13).

**Check 11.** In the slide example, Proc 2 keeps program order, but Proc 1 does its two stores in the other order (ST F first). Give an order of the four accesses that produces (F, D) = (1,0).

### 2.12 Why this matters: flag synchronization

Does real code depend on such an order? If no program needs consistency, its absence is not a problem. The slide gives a realistic example: **flag synchronization**. [s16]

- The producer makes the data and then sets a flag.
- The consumer waits for the flag to be 1 and then reads the data.

```
Source code                       Assembler code
Proc 1       Proc 2               Proc 1      Proc 2
D=Val1;      while(F==0);         ST D        wait: LD F
F=1;         Val2=D;              ST F              BEQZ F,wait
                                                    LD D
```

The programmer expects `Val2 = Val1`. This situation can occur: [s16]

1. Proc 2 has a cache miss on F. The `LD F` takes a long time.
2. Proc 2 does not wait. Its branch predictor predicts the `BEQZ` as not taken (the loop ends). Proc 2 executes `LD D` speculatively. It reads the **old** value of D.
3. Proc 1 writes D. Then Proc 1 writes F.
4. Proc 2 gets F. It checks the branch. F is 1, so the branch was predicted correctly. There is no misprediction and no flush.

Result: Proc 2 saw the flag as 1, but it has the old data. `LD D` executed before `LD F` got its value. This is the load reordering of section 2.11, and it breaks a program that looks correct.

**Check 12.** In the flag example, why does Proc 2 not flush the `LD D` in step 4?

### 2.13 Sequential consistency

**Sequential consistency (SC)**, the definition from the slide: [s17]

> The result of any execution should be the same as if the accesses executed by each processor were kept in order and the accesses among different processors were arbitrarily interleaved.

All processors see the same interleaved order. [s17]

The definition has two parts:

1. The accesses of **each one** processor are in program order.
2. The accesses of **different** processors are interleaved in any way. There is one interleaved order for the full system.

An **interleaving** is one such merged order of all the steps.

(Do not mix the two meanings of "SC". The instruction SC is store-conditional. The model SC is sequential consistency.)

**Simple implementation:** a processor issues its next access only when all previous accesses are complete (its own accesses and those of the other processors). This is very slow. [s17]

**Better implementation:** a processor issues accesses as it sees fit, but it detects and fixes potential violations of sequential consistency. [s17] Example for the flag code (the detail is not in the slides): Proc 2 reads D early. Then it sees the write of Proc 1 to D. It discards the early `LD D` and executes it again, as it does for a misprediction.

**How to solve an exam problem on sequential consistency.** The exam gives two code fragments and asks "Is it possible for P0 to print ...?" (`01-CONVENTIONS.md`, section 10).

Rules of the model:

- Each line is one step. The exam code uses temporary variables (`Atmp`, `Btmp`) so that each line has only one access to a shared variable.
- An `if(...)` line and the line below it are two steps.
- `while(C==0);` is a gate. The processor can pass the gate at any moment when `C` is not 0. If `C` is 0, the processor waits there.
- A processor that waits at a gate when all other processors are done is **stuck** forever.

Procedure:

1. Number the lines of each processor.
2. Find each gate. Find which lines of the other processor can open it.
3. For the result in the question, find which write gives each printed value.
4. Write the order conditions: "line X before line Y". Add the program order of each processor.
5. If the conditions make a circle (X before Y before ... before X), the result is **not possible**. Give the circle as the reason.
6. If there is no circle, write the interleaving. Then execute it from left to right and check each value.

A result is possible if **one** interleaving gives it. You do not need a likely interleaving.

**Check 13.** P0 runs `1: A=1;` then `2: x=B;`. P1 runs `1: B=1;` then `2: y=A;`. All variables start at 0. Under sequential consistency, is `x = 0` and `y = 0` possible? Give the order conditions.

### 2.14 Relaxed consistency and data races

Sequential consistency is easy to understand but it limits the hardware. **Relaxed consistency models** permit more reordering. [s18]

They use two kinds of memory accesses: [s18]

- **Data accesses:** the usual loads and stores of the program data.
- **Synchronization accesses:** the accesses that are part of synchronization operations (for example lock and unlock).

The rule of these models: [s18]

- Synchronization accesses determine the order. Data accesses are ordered by synchronization.
- The models assume this property of the program: any two accesses to the same variable in two different processes, such that at least one of the accesses is a write, are always ordered by synchronization operations.

This gives good performance also with a simple implementation: [s18]

- Sequential consistency for the synchronization accesses (there are few of them).
- The data accesses can be freely reordered, except around the synchronization accesses.

A **data race** occurs when data accesses to the same variable in different processors are **not** ordered by synchronization. [s19] From the rule above: there must be two accesses to the same variable, from two different processes, and at least one of them is a write.

- Most programs are data-race-free. Thus relaxed consistency models work well. [s19]
- There are many relaxed models: Weak Consistency, Processor Consistency, Release Consistency, Lazy Release Consistency, Scope Consistency. [s19]
- All work correctly for data-race-free programs. [s19]
- But when there are data races, a more relaxed model gives weirder program behavior. [s19]

The flag code of section 2.12 has data races on F and on D. It has no synchronization operations at all. That is why a relaxed model can break it.

**Check 14.** Thread 1 does `lock(L); x = 5; unlock(L);`. Thread 2 does `y = x;` with no lock. Is there a data race? Thread 3 and thread 4 both do `z = w;` with no lock, and no thread writes `w`. Is there a data race on `w`?

### 2.15 Release consistency

**Release consistency** is one relaxed model. It defines two types of synchronization operations: [s20]

- **Acquire:** the thread intends to read shared data. Examples: `mutex_lock()`, `cond_wait()`.
- **Release:** the thread is done writing shared data. Examples: `mutex_unlock()`, `cond_signal()`.

Any ordering of accesses is possible, **except**: [s20]

1. Acquire and release are not reordered.
2. Reads are not reordered with an acquire before them.
3. Writes are not reordered with a release after them.

In other words:

- A read that comes after an acquire in the program stays after that acquire.
- A write that comes before a release in the program stays before that release.
- All other moves are permitted. A read can move **down** past a release. A write can move **up** past an acquire.

**Example 1: it works.** [s21]

```
Thread 1                 Thread 2
mutex_lock(L);           mutex_lock(L);
x=x+1;                   x=x-1;
y=y+1;                   y=y-1;
mutex_unlock(L);         mutex_unlock(L);
```

The slide says: "Works just fine!" The reason: each statement reads a variable and then writes it.

- The read of `x` cannot move above the lock (rule 2).
- The write of `x` cannot move below the unlock (rule 3).
- The write of `x` needs the value that the read gives, so it comes after the read.

Thus all the accesses stay between the lock and the unlock. The critical section is complete. The final values are always x = 0 and y = 0.

**Example 2: it does not work as expected.** [s22]

```
Thread 1                 Thread 2
mutex_lock(L);           mutex_lock(L);
a_local=x;               x=1;
b_local=y;               y=1;
mutex_unlock(L);         mutex_unlock(L);
```

The programmer expects that thread 1 gets (a_local, b_local) = (0,0) or (1,1). The slide draws two arrows:

- In thread 1, the read `b_local=y` moves **down, below the unlock**. No rule keeps a read before a release.
- In thread 2, the write `y=1` moves **up, above the lock**. No rule keeps a write after an acquire.

With one of these moves, thread 1 can get (0,1): it reads the old `x` and the new `y`.

- Order with the first arrow: thread 1 does lock, reads x = 0, unlock. Thread 2 does its full critical section. Then thread 1 reads y = 1.
- Order with the second arrow: thread 2 writes y = 1 early. Thread 1 does its full critical section and reads x = 0, y = 1. Then thread 2 does lock, x = 1, unlock.

(Not in the slides.) The three rules also permit the same moves for `x`. Then (1,0) is also possible. The slide draws only the arrows for `y`.

Why example 2 fails and example 1 does not: thread 1 of example 2 only **reads**, and rule 2 holds a read only at the acquire. Thread 2 only **writes**, and rule 3 holds a write only at the release. In example 1 each read-then-write pair is held at both ends.

**Check 15.** A thread executes `mutex_lock(L); t = x; mutex_unlock(L);`. Can the read of `x` execute before the lock? Can it execute after the unlock? Give the rule for each answer.

### 2.16 Lessons learned about consistency

The trade-off is performance versus complexity versus programmability. [s23]

- With **stronger** consistency, programs are easier to write and to debug.
- With **weaker** consistency, performance is easier to get.
- More hardware can close the performance gap.

In the past: [s23]

- Hardware was expensive, so it was not easy to close the performance gap with more hardware.
- Hardware was expensive, so it was necessary to get maximum performance.
- The programmers were experts, so they were able to use weaker consistency.
- Result: weaker consistency was invented and used.

Now: hardware is cheap, and there are many different programmers. [s23] The slide stops here. The conclusion that follows from the list: stronger consistency with more hardware is now the better choice. (This last sentence is my reading of the slide.)

**Check 16.** Give one advantage of stronger consistency and one advantage of weaker consistency.

## 3. Worked examples (exam style)

### Example A: is this printout possible? (sequential consistency)

A shared-memory system with two processors executes these two code fragments in parallel. All variables start at zero. `Atmp` and `Btmp` are each used by one processor only. The system uses sequential consistency.

```
Processor P0                    Processor P1
1: A=3;                         1: Atmp=A;
2: while(B==0);                 2: B=Atmp+1;
3: Btmp=B;                      3: if(Atmp==0)
4: A=Btmp*2;                    4:   B=0;
5: printf("%d %d\n",A,B);
```

**Preparation.**

- Gate: P0 line 2 passes only when B is not 0. Only P1 writes B.
- P1 line 1 reads A before or after P0 line 1. Thus `Atmp` is 0 or 3.
- If `Atmp` is 3: B becomes 4 and stays 4. The test in line 3 is false. Line 4 does not execute.
- If `Atmp` is 0: B becomes 1 (line 2) and then 0 again (line 4). B is not 0 only **between** P1 line 2 and P1 line 4.

**(A) Is "8 4" possible?** Yes. P1 must read A after P0 writes it.

```
[P0: 1] [P1: 1,2,3] [P0: 2,3,4,5]
```

Check: A = 3. Atmp = 3, B = 4, test false. P0 passes the gate, Btmp = 4, A = 8. It prints "8 4".

**(B) Can P0 get stuck and never print?** Yes. P1 reads A = 0 and completes all its lines before P0 reads B at the gate.

```
[P1: 1,2,3,4] [P0: 1] [P0: 2 waits]
```

Check: Atmp = 0, B = 1, test true, B = 0. P1 is done. B stays 0. P0 waits at line 2 forever.

**(C) Is "2 1" possible?** Yes. P0 does all its lines while B is 1.

```
[P1: 1,2] [P0: 1,2,3,4,5] [P1: 3,4]
```

Check: Atmp = 0, B = 1. P0: A = 3, passes the gate, Btmp = 1, A = 2, prints "2 1".

**(D) Is "0 0" possible?** Yes. This one is not easy to see. P0 passes the gate while B is 1. Then P1 sets B to 0. Then P0 reads B.

```
[P1: 1,2] [P0: 1,2] [P1: 3,4] [P0: 3,4,5]
```

Check: Atmp = 0, B = 1. P0: A = 3, passes the gate. P1: test true, B = 0. P0: Btmp = 0, A = 0, prints "0 0".

**(E) Is "8 0" possible?** No.

- A = 8 needs Btmp = 4. Thus P0 line 3 read B = 4.
- B = 4 comes only from P1 line 2 with Atmp = 3.
- With Atmp = 3 the test in P1 line 3 is false. P1 line 4 (`B=0`) never executes.
- No other line writes B. Thus B is still 4 when P0 prints. The printout is "8 4".

**All results:** "8 4", "2 1", "2 0", "0 0", or P0 is stuck. (For "2 0": `[P1: 1,2] [P0: 1,2,3] [P1: 3,4] [P0: 4,5]`.)

Points to see:

- A gate passes at one moment. What happens to the variable after that moment does not send the processor back.
- "Stuck" needs the gate variable to be 0 after the other processor is done.
- For "not possible", follow each printed value back to the write that made it.

### Example B: a broken barrier (two threads)

Implementation 1 is the correct barrier of slide 12. In Implementation 2, a programmer moved `count = 0` to the end. `ls` is local in each thread. `count`, `release`, `total` and the lock `cl` are shared. All variables start at 0. `total` is 2.

```
Line  Implementation 1              Implementation 2
L1    ls = !ls;                     ls = !ls;
L2    lock(cl);                     lock(cl);
L3    count++;                      count++;
L4    if (count == total) {         if (count == total) {
L5      count = 0;                    release = ls;
L6      release = ls;               }
L7    }                             unlock(cl);
L8    unlock(cl);                   while (release != ls) ;
L9    while (release != ls) ;       count = 0;
```

Show an interleaving for two threads that leads to incorrect behavior in Implementation 2.

**How to find it.**

1. Find what the change permits. In Implementation 2, **each** thread writes `count = 0` when it leaves (L9), also the thread that waited. And this write is outside the lock.
2. Find when that write does damage. It does damage if the other thread has already arrived at the **next** barrier and incremented `count`. Then L9 erases an arrival.
3. Make it occur: one thread waits at L8. The other thread releases it, leaves, works and arrives at the next barrier. Only then the first thread continues.

**Interleaving** (line numbers of Implementation 2):

```
[C1: L1,L2,L3,L4,L7] [C1: L8 waits] [C2: L1,L2,L3,L4,L5,L7,L8,L9] [C2: Work] [C2: L1,L2,L3,L4,L7] [C2: L8 waits] [C1: L8,L9] [C1: Work] [C1: L1,L2,L3,L4,L7] [C1: L8 waits] [C2: L8 waits]
```

| Events | count | release | ls C1 | ls C2 | What happens |
|---|---|---|---|---|---|
| `[C1: L1,L2,L3,L4,L7]` | 1 | 0 | 1 | 0 | C1 arrives at barrier 1. |
| `[C1: L8 waits]` | 1 | 0 | 1 | 0 | C1 waits for `release` = 1. |
| `[C2: L1,L2,L3,L4,L5,L7,L8,L9]` | 0 | 1 | 1 | 1 | C2 arrives, sets `release` = 1, leaves, resets `count`. |
| `[C2: Work]` | 0 | 1 | 1 | 1 | |
| `[C2: L1,L2,L3,L4,L7]` | 1 | 1 | 1 | 0 | C2 arrives at barrier 2. `count` = 1. |
| `[C2: L8 waits]` | 1 | 1 | 1 | 0 | C2 waits for `release` = 0. |
| `[C1: L8,L9]` | 0 | 1 | 1 | 0 | C1 leaves barrier 1. Its L9 sets `count` to 0. **The arrival of C2 is erased.** |
| `[C1: Work]` | 0 | 1 | 1 | 0 | |
| `[C1: L1,L2,L3,L4,L7]` | 1 | 1 | 0 | 0 | C1 arrives at barrier 2. `count` is 1, not 2. |
| `[C1: L8 waits]` | 1 | 1 | 0 | 0 | C1 waits for `release` = 0. |
| `[C2: L8 waits]` | 1 | 1 | 0 | 0 | C2 also waits. No thread can change `release`. |

**Explanation (the short answer for the exam):** C1 resets `count` after C2 has already arrived at the second barrier. `count` then shows 1 after both arrivals. No thread finds `count == total`, so no thread sets `release`. Both wait at L8 forever.

### Example C: two processors in an LL/SC sequence

Two processors execute the atomic add of slide 7 on the same memory word. R1 holds the same address on both. The word starts at 7. P0 has R4 = 1. P1 has R4 = 4. Registers R2 and R3 start at 0.

```
upd:  ll    R2,0(R1)
      add   R3,R2,R4
      sc    R3,0(R1)
      beqz  R3,upd
```

The instructions execute in this order:

```
[P0: ll] [P0: add] [P1: ll] [P1: add] [P0: sc] [P1: sc] [P1: beqz] [P1: ll] [P1: add] [P1: sc] [P1: beqz] [P0: beqz]
```

| Event | P0 R2 | P0 R3 | P0 link | P1 R2 | P1 R3 | P1 link | Memory |
|---|---|---|---|---|---|---|---|
| `[P0: ll]` | 7 | 0 | set | 0 | 0 | clear | 7 |
| `[P0: add]` | 7 | 8 | set | 0 | 0 | clear | 7 |
| `[P1: ll]` | 7 | 8 | set | 7 | 0 | set | 7 |
| `[P1: add]` | 7 | 8 | set | 7 | 11 | set | 7 |
| `[P0: sc]` | 7 | 1 | set | 7 | 11 | clear | 8 |
| `[P1: sc]` | 7 | 1 | set | 7 | 0 | clear | 8 |
| `[P1: beqz]` | 7 | 1 | set | 7 | 0 | clear | 8 |
| `[P1: ll]` | 7 | 1 | set | 8 | 0 | set | 8 |
| `[P1: add]` | 7 | 1 | set | 8 | 12 | set | 8 |
| `[P1: sc]` | 7 | 1 | clear | 8 | 1 | set | 12 |
| `[P1: beqz]` | 7 | 1 | clear | 8 | 1 | set | 12 |
| `[P0: beqz]` | 7 | 1 | clear | 8 | 1 | set | 12 |

Points to see:

- The SC of P0 succeeds. It writes 8. It is a write to the linked address of P1, so the link of P1 is cleared.
- The SC of P1 fails. It writes nothing. R3 of P1 becomes 0. The value 11 is discarded.
- P1 branches back, loads the new value 8, and stores 12.
- **Final value: 12 = 7 + 1 + 4.** No update is lost.
- With normal `LD` and `ST` in the same order, P1 stores 11 on top of 8. The update of P0 is lost.

### Example D: which moves does release consistency permit?

A thread executes this code. Use the three rules of slide 20.

```
S1: mutex_lock(L);       /* acquire */
S2: t = x;               /* read x  */
S3: y = t + 2;           /* write y, uses t */
S4: mutex_unlock(L);     /* release */
S5: v = w;               /* read w  */
S6: z = 9;               /* write z */
```

| Question | Answer | Reason |
|---|---|---|
| Can S2 execute before S1? | No | Rule 2: a read is not reordered with an acquire before it. |
| Can S3 execute after S4? | No | Rule 3: a write is not reordered with a release after it. |
| Can S2 execute after S4? | No | No rule holds a read before a release. But S3 needs the value `t`, so S2 is before S3, and S3 is before S4. |
| Can S5 execute before S4? | Yes | No rule holds a read after a release. |
| Can S5 execute before S1? | No | Rule 2. S1 is an acquire before the read S5. |
| Can S6 execute before S4? | Yes | No rule holds a write after a release. |

Point to see: S2 and S3 together are held inside the critical section, as in slide 21. S5 and S6 are outside it and can move into it.

## 4. Common mistakes

- You say that a read of 0 from the lock means the lock is yours. It does not. Only a successful atomic write (EXCH, or an SC that returns 1) gives you the lock.
- You forget that SC overwrites its register with 1 or 0. After `sc R3,0(R1)`, R3 is not the stored value.
- You put the retry label after the LL. A retry must execute the LL again. If not, the link register is clear and the SC fails forever.
- You mix the two versions on slide 9. Version 2 (test before SC) is test-and-test-and-set. It is the better one.
- You say that test-and-test-and-set is "more correct". Both versions are correct. Version 2 only sends fewer invalidations.
- In a barrier trace, you give each thread the same `localSense`. `localSense` is private. Keep one column for each thread.
- In a barrier trace, you stop after the first barrier. Most barrier bugs need a fast thread that arrives at the **second** barrier before the slow thread leaves the first.
- You forget to say why the end state is wrong. End the trace with "waits" events for all threads, and say which variable can never change.
- In a sequential consistency problem, you change the order of the lines of one processor. Program order of each processor is fixed.
- You say "not possible" because the interleaving is not likely. One interleaving is sufficient for "possible".
- You forget that a `while(X==0);` gate can pass in a short window, and that the variable can change after the processor passes.
- You mix coherence and consistency. Coherence: same address. Consistency: different addresses.
- You mix SC (store-conditional) and SC (sequential consistency).
- You say that two reads make a data race. A data race needs at least one write.
- You apply release consistency rules in the wrong direction. Reads are held **after the acquire**. Writes are held **before the release**.

## 5. Summary sheet

```
mutex: shared variable, 1 = owned, 0 = free.  release: store 0.  acquire: atomic read-and-update.
EXCH with 1:  old value 0 -> acquired.  old value 1 -> try again.

LL  : load + remember address in link register
SC  : store only if link address matches. Result 1 = success, 0 = fail (in the source register)
link is cleared when another processor writes to the linked address

swap: mov  R3,R4        t&s: mov  R3,1         upd: ll   R2,0(R1)
      ll   R2,0(R1)          ll   R2,0(R1)          add  R3,R2,R4
      sc   R3,0(R1)          sc   R3,0(R1)          sc   R3,0(R1)
      beqz R3,swap           bnez R2,t&s            beqz R3,upd
      mov  R4,R2             beqz R3,t&s

test-and-test-and-set: ll / bnez R2,try / sc / beqz R3,try   (test BEFORE the sc: no write while owned)

simple barrier : first arrival resets release=0. last sets release=1. NOT reusable.
sense reversal : localSense=!localSense; lock; count++; if(count==total){count=0; release=localSense;} unlock;
                 spin(release==localSense);      init: localSense=0, release=0
combining tree : 2 increments per level, log2(P) levels, 2*log2(P) is small
back-off       : each failed check doubles the time between checks

coherence   = order of accesses to the SAME address
consistency = order of accesses to DIFFERENT addresses
slide 15: program order gives (F,D) = (0,0), (0,1), (1,1). Reordered loads also give (1,0).
sequential consistency: each processor in program order + any interleaving, the same for all
data race: two accesses, same variable, different processors, at least one write, not ordered by sync
release consistency: acquire/release not reordered; reads stay after the acquire before them;
                     writes stay before the release after them; all other moves are permitted
```

| Exam question | Method |
|---|---|
| "Is it possible for P0 to print ...?" | Order conditions. A circle means no. If there is no circle, write the interleaving and execute it. |
| "Can P0 get stuck?" | Find an interleaving where the gate variable is 0 after the other processor is done. |
| "Show an interleaving that fails" (barrier, lock) | One thread stops at the bad place. The other thread goes around one more time. End with all threads at "waits". |
| LL/SC trace | The first SC wins and clears the other link. The other SC returns 0 and the loop repeats. |

## 6. Answers to the checks

1. Branch predictor: no change is necessary, the benefit is free. Four cores: yes. The programmer must divide the program into threads, because the hardware cannot find the parallelism. [s2]
2. 30 (no update lost), 24 (the update of P1 is lost), 26 (the update of P0 is lost).
3. The L1 (test) of C2 must come between the L1 (test) and the L2 (set) of C1. Then both read 0.
4. The EXCH instructions execute one after the other, because each is atomic. The first processor finds 0 and owns the mutex. The second finds 1 and must try again.
5. The store of P1 clears the link register of P0. The SC of P0 does not write. It returns 0.
6. After an SC that fails, R3 is 0. The code goes back to `ll` and does not execute `mov R3,R4` again. The next SC stores 0, not the value of R4.
7. In version 1. Each loop pass does an SC. The lock is 1 and the SC writes 1, so the write changes nothing, but it still invalidates the copies in the other caches.
8. Between step 3 and step 5. In that time `release` is 1.
9. After barrier 1: 1. After barrier 2: 0. After barrier 3: 1. While a thread waits at barrier 3, its `localSense` is 1 (it toggled three times: 1, 0, 1).
10. log2(64) = 6 levels. 2 × 6 = 12. Delays: 10, 20, 40, 80, 160 cycles.
11. ST F, LD F (reads 1), LD D (reads 0), ST D.
12. A flush occurs only on a misprediction. The branch was predicted not taken, and F is 1, so the prediction was correct. The processor has no reason to think that the `LD D` is wrong.
13. Not possible. x = 0 needs "P0 line 2 before P1 line 1". y = 0 needs "P1 line 2 before P0 line 1". Program order: "P0 line 1 before P0 line 2" and "P1 line 1 before P1 line 2". Together: P0 line 1, P0 line 2, P1 line 1, P1 line 2, P0 line 1. This is a circle.
14. First case: yes, a data race on `x`. The read in thread 2 is not ordered with the write in thread 1 by a synchronization operation. Second case: no. Both accesses are reads.
15. Before the lock: no (rule 2, a read is not reordered with an acquire before it). After the unlock: yes (no rule holds a read before a release).
16. Stronger: programs are easier to write and to debug. Weaker: performance is easier to get.

## 7. Notes for the tutor

- This lesson is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The exam points are in three skills. Spend most of the time on them:
  1. Sequential consistency interleavings (2.13, Example A). Make the learner write the order conditions and then the interleaving. Make the learner execute each interleaving line by line.
  2. Barrier failures in `[Core: Line]` notation (2.8, 2.9, Example B). Make the learner keep a table of `count`, `release` and one `localSense` for each thread.
  3. LL/SC traces (2.5, 2.6, Example C).
- Sections 2.1, 2.10 and 2.16 are short recall items. Do not spend much time there.
- For release consistency, use only the three rules of slide 20 and the two examples of slides 21 and 22. Do not teach other definitions of release consistency from textbooks.
- Use the notation of `01-CONVENTIONS.md`, sections 10 and 11. This lesson adds one item: `[C1: L9 waits]` means that C1 is at line L9 and cannot pass it now.
- All interleavings in this lesson were checked with a program that executes them. The result sets (for example the five results of Example A) come from a search of all interleavings.
- Two facts for you, not for the lesson. Do not start a discussion about them. Use them only if the learner finds the problem alone.
  - The simple barrier of slide 11 tests `count==total` outside the lock (L5). A search of all interleavings finds more failures than the one on the slide. The exam answer for slide 11 is the failure that the slide gives.
  - Sample Final 2 P5 says that its Implementation 1 is correct. That code also tests the count outside the lock. A search of all interleavings finds a failure for it too (both threads pass the test, one goes around, the other then resets the count). On the exam, accept the statement of the exam and give the failure of Implementation 2 only.
- Do not use the sample exam problems as examples. They are for timed practice.
- After the lesson, send the learner to `problems/P15-synchronization.md`.
