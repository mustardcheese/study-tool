# S15 - Synchronization and Memory Consistency: solutions

Numeric answers checked with a script: A6, A7, B1, B2, B3, B4, B5, B6, B7, C1, C2.

> Problems: `problems/P15-synchronization.md`. Lesson: `lessons/L15-synchronization.md`. Rules: `01-CONVENTIONS.md`, sections 10 and 11.
> A program executed each interleaving in this file. A search of all interleavings confirmed each "not possible" answer and each list of all results.
> For a "yes" answer, your interleaving can be different from the one here. Execute your interleaving line by line to check it.

## Part A: quick checks

**A1.** Release: the owner only stores 0 in the mutex. Acquire: the processor must see that the mutex is 0 and set it to 1 in one atomic step, because other waiting processors see the 0 at the same time. [s4]

**A2.** EXCH swaps R1 and the mutex. R1 now holds the old value of the mutex, which is 0. The mutex now holds the old value of R1, which is 1. **Before: 0 (free). Now: 1. The processor owns the mutex.** [s5]

**A3.** LL loads the value as a normal load does, and it puts the address in the link register. SC fails if its address is not the same as the address in the link register. The link register is cleared when a different processor writes to that address. **SC returns 1 if it stored, and 0 if it failed.** [s6]

**A4.** **False.** A different processor can write the lock between the LL and the SC. That write clears the link register, and the SC fails. A read of 0 does not guarantee success. [s6, s8]

**A5.** The one difference is the position of `bnez R2,try`. In the left version it is after the `sc`. In the right version it is before the `sc`. **The right version (test-and-test-and-set) sends fewer invalidations.** If the LL reads 1, it goes back with no SC, so it does not write while the lock is owned. The left version writes 1 on 1 on each pass, and each write invalidates the copies in the other caches. [s8, s9]

**A6.** log2(256) = **8 levels**. **2 increments for each level.** 2 × log2(256) = **16**. [s13]

**A7.** Each failed check doubles the delay. The delays are 10, 20, 40, 80, 160, 320. **The sixth delay is 320 cycles.** The total of the first five is 10 + 20 + 40 + 80 + 160 = **310 cycles**. [s14]

**A8.** Coherence is about the order of accesses to the same address. Consistency is about the order of accesses to different addresses. [s15]

**A9.** **(F, D) = (1, 0)** is not possible in program order. To produce it, Proc 2 must execute its loads in the other order: `LD D` first (it reads 0), and `LD F` after the two stores (it reads 1). [s15]

**A10.** (1) Acquire and release are not reordered. (2) Reads are not reordered with an acquire before them. (3) Writes are not reordered with a release after them. All other orders are possible. [s20]

## Part B: exam-style problems

### B1. Sequential consistency: two gates

**Preparation.**

1. Gates: P1 line 1 passes when X is not 0. P0 line 2 passes when Y is not 0.
2. X is written by P0 line 1 (value 1) and P0 line 4 (value Ytmp + 3). Y is written by P1 line 3 (value Xtmp + 1) and P1 line 5 (value Xtmp).
3. P1 cannot start before P0 line 1. P1 line 2 reads X = 1, because P0 line 4 cannot execute before Y is written. Thus P1 line 3 always writes Y = 2.
4. P0 line 3 reads Y = 2 (before P1 line 5) or the value that P1 line 5 wrote.
5. P1 line 4 reads X = 1 (before P0 line 4) or the value that P0 line 4 wrote.

**(A) Yes.**

```
[P0: 1] [P1: 1,2,3] [P0: 2,3,4,5] [P1: 4,5]
```

Check: X = 1. P1 passes its gate, Xtmp = 1, Y = 2. P0 passes its gate, Ytmp = 2, X = 5, prints **"5 2"**.

**(B) No.**

- P0 line 1 has no condition. It always executes and sets X to 1.
- After that, X is never 0 again. The only other write to X is line 4, and it writes Ytmp + 3, which is 3 or more.
- Thus P1 always passes its gate at line 1. P1 has no other gate, so P1 always completes.
- P1 line 3 writes Y = Xtmp + 1, which is not 0. P1 line 5 writes Y = Xtmp, and Xtmp is a value of X after line 1, so it is not 0. Y is never 0 again.
- Thus P0 always passes its gate at line 2. **No processor can get stuck.**

**(C) Yes.** P1 completes all its lines before P0 reads Y.

```
[P0: 1] [P1: 1,2,3,4,5] [P0: 2,3,4,5]
```

Check: X = 1. P1: Xtmp = 1, Y = 2, Xtmp = 1, Y = 1. P0: passes the gate, Ytmp = 1, X = 4, prints **"4 1"**.

**(D) Yes.** P0 line 3 must read Y before P1 line 5 changes it. P1 line 4 must read X before P0 line 4 changes it.

```
[P0: 1] [P1: 1,2,3] [P0: 2,3] [P1: 4,5] [P0: 4,5]
```

Check: X = 1. P1: Xtmp = 1, Y = 2. P0: passes the gate, Ytmp = 2. P1: Xtmp = 1, Y = 1. P0: X = 5, prints **"5 1"**.

**(E) No.**

1. Y = 4 can only come from P1 line 5 with Xtmp = 4. (P1 line 3 always writes 2.)
2. Xtmp = 4 means that P1 line 4 read X = 4. Thus P0 line 4 wrote 4 **before P1 line 4**.
3. P0 line 4 writes 4 only if Ytmp = 1. Thus P0 line 3 read Y = 1.
4. Y = 1 can only come from P1 line 5. Thus **P1 line 5 is before P0 line 3**.
5. The chain is: P1 line 5, then P0 line 3, then P0 line 4, then P1 line 4. But in program order P1 line 4 is before P1 line 5. This is a circle. **Not possible.**

**All results (from the search):** "5 2", "5 1", "5 5", "4 1". For "5 5":

```
[P0: 1] [P1: 1,2,3] [P0: 2,3,4] [P1: 4,5] [P0: 5]
```

### B2. Sequential consistency: who writes C?

**Preparation.**

1. Gate: P0 line 5 passes when C is not 0.
2. C is written by P0 line 4 (only if Btmp = 0) and by P1 line 4 (only if Atmp = 0).
3. Btmp = 0 means: P0 line 2 is before P1 line 1. Atmp = 0 means: P1 line 2 is before P0 line 1.
4. A is written by P0 line 1 (value 1) and P1 line 5 (value 4). The printed A is the one that was written last before the printf.

**(A) Yes.** P0 executes all its lines first.

```
[P0: 1,2,3,4,5,6] [P1: 1,2,3,5]
```

Check: A = 1, Btmp = 0, test true, C = 5, the gate passes, P0 prints **"1 0 5"**. Then P1: B = 2, Atmp = 1, test false, A = 4.

**(B) Yes.** Both processors do their first line before the other one reads. Then both tests are false, and no processor writes C.

```
[P0: 1] [P1: 1] [P0: 2,3] [P1: 2,3,5] [P0: 5 waits]
```

Check: A = 1, B = 2. Btmp = 2, test false. Atmp = 1, test false, A = 4. P1 is done. C is 0 forever. **P0 is stuck at line 5.**

**(C) Yes.** P1 executes all its lines before P0 starts. The write `A=1` of P0 then comes after the write `A=4` of P1.

```
[P1: 1,2,3,4,5] [P0: 1,2,3,5,6]
```

Check: B = 2, Atmp = 0, test true, C = 7, A = 4. P0: A = 1, Btmp = 2, test false, the gate passes (C = 7), P0 prints **"1 2 7"**.

This is the only interleaving for part (C). C = 7 needs Atmp = 0, so P1 line 2 is before P0 line 1. A printed as 1 with P1 line 5 before the printf needs P1 line 5 before P0 line 1.

**(D) Yes.** P0 reads B = 0 first. Then P1 executes all its lines. Then P0 continues.

```
[P0: 1,2] [P1: 1,2,3,5] [P0: 3,4,5,6]
```

Check: A = 1, Btmp = 0. P1: B = 2, Atmp = 1, test false, A = 4. P0: test true, C = 5, the gate passes, P0 prints **"4 0 5"**.

**(E) No.**

1. Btmp = 0 needs: P0 line 2 before P1 line 1.
2. C = 7 at the printf needs P1 line 4 to execute. That needs Atmp = 0. That needs: P1 line 2 before P0 line 1.
3. Program order: P0 line 1 before P0 line 2. P1 line 1 before P1 line 2.
4. Together: P0 line 1, P0 line 2, P1 line 1, P1 line 2, P0 line 1. This is a circle. **Not possible.**

In words: the two processors cannot both read the old value of the other one's variable, because each one writes its own variable before it reads.

**All results (from the search):** "1 0 5", "4 0 5", "1 2 7", "4 2 7", or P0 is stuck. For "4 2 7":

```
[P1: 1,2] [P0: 1,2,3] [P1: 3,4,5] [P0: 5,6]
```

### B3. All possible final values

**Method.**

1. The last write to X is P0 line 4 or P1 line 2.
2. A write "loses" an earlier update if its read was before that update.
3. Try each position of the two lines of P1 between the four lines of P0.

**(A) The possible final values are 2, 10, 11 and 12.**

| Final X | Interleaving | What is lost |
|---|---|---|
| 12 | see below | nothing |
| 11 | see below | one increment of P0 |
| 10 | see below | both increments of P0 |
| 2 | see below | the update of P1 |

X = 12: P0 completes, then P1.

```
[P0: 1,2,3,4] [P1: 1,2]
```

X = 11: P1 reads 0. P0 increments to 1. P1 writes 10. P0 increments 10 to 11.

```
[P1: 1] [P0: 1,2] [P1: 2] [P0: 3,4]
```

X = 10: P1 reads 0. P0 does both increments. P1 writes 10.

```
[P1: 1] [P0: 1,2,3,4] [P1: 2]
```

X = 2: P0 reads 0. P1 writes 10. P0 writes 1 on top of it, then increments to 2.

```
[P0: 1] [P1: 1,2] [P0: 2,3,4]
```

A second way to get 11: `[P0: 1,2] [P1: 1] [P0: 3,4] [P1: 2]`. P1 reads 1 and writes 11 on top of 2.

**(B)** The last write is P1 line 2 or P0 line 4.

- P1 line 2 writes u + 10, which is 10 or more.
- P0 line 4 writes t + 1, where line 3 read t. Line 3 executes after P0 line 2, and P0 line 2 writes 1 or more. A write of P1 between them writes 10 or more. Thus t is 1 or more, and line 4 writes 2 or more.

**The final value is never 1.**

**(C) Only 12.** With the mutex, each read-and-write pair is one critical section. No other processor can write X between the read and the write of a pair. Thus no update is lost. The three updates (+1, +1, +10) can execute in three orders, and each order gives 0 + 1 + 1 + 10 = **12**.

### B4. A barrier that resets its flag

**How to find the failure.** `release = 1` is written one time (L5). Each thread that leaves writes `release = 0` (L9). If a thread executes L9 before a different thread has read `release` at L8, that thread never sees the 1.

**(A) Interleaving:**

```
[C1: L1,L2,L3,L7] [C1: L8 waits] [C2: L1,L2,L3,L4,L5,L7,L8,L9] [C1: L8 waits] [C2: Work] [C2: L1,L2,L3,L7] [C2: L8 waits]
```

| Events | count | release | What happens |
|---|---|---|---|
| `[C1: L1,L2,L3,L7]` | 1 | 0 | C1 arrives first. The test at L3 is false. |
| `[C1: L8 waits]` | 1 | 0 | C1 waits for `release` = 1. |
| `[C2: L1,L2,L3,L4,L5,L7,L8,L9]` | 0 | 0 | C2 arrives, sets `release` = 1, passes L8, and resets `release` to 0 at L9. |
| `[C1: L8 waits]` | 0 | 0 | C1 reads `release` again. It is 0. C1 did not read it while it was 1. |
| `[C2: Work]` | 0 | 0 | |
| `[C2: L1,L2,L3,L7]` | 1 | 0 | C2 arrives at the second barrier. `count` is 1. The test is false. |
| `[C2: L8 waits]` | 1 | 0 | C2 waits. |

**Explanation:** C2 sets `release` to 1 and resets it to 0 before C1 reads it. C1 stays in the first barrier forever. C2 waits in the second barrier for C1, which never arrives. Only a thread that finds `count == total` writes 1, and that cannot occur again. **Both threads wait at L8 forever.**

**(B)** The thread that sets `release` can be the one that gets stuck. The waiting thread passes L8 and resets `release` before the last thread reads it at L8.

```
[C1: L1,L2,L3,L7] [C2: L1,L2,L3,L4,L5] [C1: L8,L9] [C2: L7] [C2: L8 waits]
```

Check: C1 arrives, `count` = 1. C2 arrives, `count` = 2, then `count` = 0 and `release` = 1. C1 passes L8 and sets `release` = 0 at L9. C2 unlocks and reads `release` = 0 at L8. **C2 waits forever in its first call**, although both threads arrived. (C1 goes on. At the next barrier it finds `count` = 1 and also waits forever.)

**(C)** In the sense-reversal barrier, `release` is not a short signal. It changes one time for each barrier, when the last thread arrives, and it keeps that value until the last thread arrives at the **next** barrier. That thread cannot arrive before all threads have left the current barrier. Each thread toggles its `localSense`, so the value that opened barrier 1 is the "closed" value for barrier 2. **The release of one barrier acts as the reset for the next barrier.** No thread must write a reset, so no reset can erase the signal. [s12]

### B5. A lock from a test and a set

**(A) Interleaving:**

```
[C1: L1] [C2: L1] [C1: L2] [C2: L2] [C1: L3] [C2: L3] [C1: L4] [C2: L4] [C1: L5] [C2: L5]
```

**Explanation:** C1 reads `lk` = 0 at L1. C2 also reads `lk` = 0 at L1, because C1 has not executed L2 yet. Both set `lk` to 1 and both enter. Both read `sum` = 0 at L3. Both write 1 at L4. **`sum` is 1.** The test (L1) and the set (L2) are two steps, not one atomic step.

**(B) 1 and 2.** If one thread completes L1 and L2 before the other executes L1, the lock works and `sum` is 2. If both pass L1 before one of them executes L2, both are in the critical section. Then `sum` is 1 or 2, as it depends on the order of L3 and L4.

**(C) Yes.**

```
[C1: L1] [C2: L1] [C1: L2] [C2: L2] [C1: L3] [C2: L3,L4,L5]
```

Check: both threads enter, as in part (A). C1 reads `sum` at L3. C2 completes and sets `lk` = 0 at L5. Now `lk` is 0, and C1 is between L3 and L4. The lock shows "free" while a thread is in the critical section.

**(D)**

```
acq:  mov   R3,#1
      exch  R3,0(R1)      ; R3 = old value of lk, lk = 1, in one atomic step
      bnez  R3,acq        ; old value 1: owned, try again
                          ; old value 0: this thread owns the lock
```

Why the order of part (A) is not possible: in part (A), the L1 of C2 comes between the L1 and the L2 of C1. With EXCH, the read of `lk` and the write of 1 are one atomic instruction. No event of C2 can come between them. The EXCH that executes first reads 0 and writes 1. The EXCH that executes second reads 1, so that thread tries again until the owner stores 0. [s4, s5]

### B6. LL and SC

**(A)** Rules: LL loads the word and sets the link of its processor. An SC stores only if the link of its processor is set. An SC that stores clears the link of the other processor. SC puts 1 (stored) or 0 (failed) in R3.

| Event | P0 R2 | P0 R3 | P0 link | P1 R2 | P1 R3 | P1 link | Memory |
|---|---|---|---|---|---|---|---|
| `[P0: ll]` | 10 | 0 | set | 0 | 0 | clear | 10 |
| `[P1: ll]` | 10 | 0 | set | 10 | 0 | set | 10 |
| `[P0: add]` | 10 | 15 | set | 10 | 0 | set | 10 |
| `[P1: add]` | 10 | 15 | set | 10 | 13 | set | 10 |
| `[P1: sc]` | 10 | 15 | clear | 10 | 1 | set | 13 |
| `[P0: sc]` | 10 | 0 | clear | 10 | 1 | set | 13 |
| `[P0: beqz]` | 10 | 0 | clear | 10 | 1 | set | 13 |
| `[P1: beqz]` | 10 | 0 | clear | 10 | 1 | set | 13 |
| `[P0: ll]` | 13 | 0 | set | 10 | 1 | set | 13 |
| `[P0: add]` | 13 | 18 | set | 10 | 1 | set | 13 |
| `[P0: sc]` | 13 | 1 | set | 10 | 1 | clear | 18 |
| `[P0: beqz]` | 13 | 1 | set | 10 | 1 | clear | 18 |

Steps to see:

1. `P1: sc` succeeds. It writes 13. This write clears the link of P0.
2. `P0: sc` fails. It writes nothing. R3 of P0 becomes 0. The value 15 is discarded.
3. `P0: beqz` is taken (R3 is 0). `P1: beqz` is not taken (R3 is 1). P1 is done.
4. P0 loads the new value 13, adds 5, and stores 18. This SC clears the link of P1, which has no effect.

**Final value: 18 = 10 + 5 + 3.**

**(B)** Both processors load 10. P1 stores 13. Then P0 stores 15 on top of it. **The final value is 15. The update of P1 (+3) is lost.**

**(C1)** After an SC that fails, R3 is 0. The `beqz` goes to `swap`, which is now the `ll`. The line `mov R3,R4` does not execute again. **The next SC stores 0.** It stores "free" into the lock.

**(C2)** Execution order:

```
[P0: 1,2,3] [P1: 1,2,3] [P0: 4,5,6,7] [P1: 4,5,3,4,5,6,7] [P1: 1,2,3,4,5,6,7]
```

1. `[P0: 1,2,3]` and `[P1: 1,2,3]`: both have R3 = 1. Both LL read 0. Both links are set.
2. `[P0: 4,5,6,7]`: the SC of P0 succeeds. **Lock = 1.** The link of P1 is cleared. R4 = R2 = 0, so the `bnez` is not taken. **P0 owns the lock.**
3. `[P1: 4,5]`: the SC of P1 fails. R3 = 0. The `beqz` goes to line 3.
4. `[P1: 3,4,5,6,7]`: LL reads 1. The SC succeeds and stores R3 = 0. **Lock = 0**, while P0 owns it. R4 = R2 = 1, so the `bnez` goes to `acq`.
5. `[P1: 1,2,3,4,5,6,7]`: R3 = 1. LL reads 0. The SC succeeds. **Lock = 1.** R4 = R2 = 0. **P1 also owns the lock.**

Both processors are in the critical section. The correct code has the label `swap` on the `mov R3,R4`.

### B7. Data races and release consistency

**(A)** A data race needs two accesses to the same variable from different threads, at least one write, and no order from synchronization operations. [s18, s19]

| Program | Data race? | Reason |
|---|---|---|
| 1 | **No** | All accesses to `x` are between lock and unlock of the same mutex L. |
| 2 | **Yes, on `x`** | Thread 2 reads `x` with no synchronization. Thread 1 writes `x`. |
| 3 | **Yes, on `x`** | The two writes use different mutexes. L does not order thread 1 with thread 2. |
| 4 | **No** | Both accesses to `x` are reads. A data race needs at least one write. |

**(B)**

| Change of order | Allowed? Rule? |
|---|---|
| S3 executes before S2 | **Not allowed.** Rule 2: a read is not reordered with an acquire before it. |
| S3 executes after S5 | **Allowed.** No rule holds a read before a release. |
| S4 executes before S2 | **Allowed.** No rule holds a write after an acquire. |
| S4 executes after S5 | **Not allowed.** Rule 3: a write is not reordered with a release after it. |
| S1 executes after S2 | **Allowed.** S1 is a read before the acquire. No rule holds it there. |
| S6 executes before S5 | **Allowed.** S6 is a write after the release. No rule holds it there. |

**(C1)** Under sequential consistency, each critical section executes as one unit.

- Thread 1 first: a = 0, y = 0. Then thread 2: x = 1, b = 0. Result (0, 0).
- Thread 2 first: x = 1, b = 0. Then thread 1: a = 1, y = 1. Result (1, 0).

**The results are (0, 0) and (1, 0).**

**(C2) The new result is (1, 1).** Thread 1 cannot change: its read is held after the lock (rule 2), its write is held before the unlock (rule 3), and the write needs the read. Thread 2 can change in two ways. Each one gives (1, 1):

- The read `b = y` of thread 2 moves **down, below the unlock**. Order: thread 2 does lock, x = 1, unlock. Thread 1 does its critical section: a = 1, y = 1. Then thread 2 reads b = 1.
- The write `x = 1` of thread 2 moves **up, above the lock**. Order: thread 2 writes x = 1. Thread 1 does its critical section: a = 1, y = 1. Then thread 2 does lock, b = 1, unlock.

One of the two is a complete answer. The result (0, 1) is not possible: `y` only gets the value of `a`, so b = 1 needs a = 1.

## Part C: challenge

### C1. A barrier with a shared sense variable

**(A)**

```
[C1: L1,L2,L3,L4,L8] [C1: L9 waits] [C2: L1] [C1: L9] [C1: Work]
```

Check: C1 sets `sense` = 1, `count` = 1, and waits because `release` (0) is not equal to `sense` (1). C2 executes only L1. It toggles the shared `sense` back to 0. Now `release` equals `sense`. **C1 leaves the barrier.** C2 has not incremented `count`, and C3 has not arrived.

**(B)**

```
[C1: L1,L2,L3,L4,L8] [C2: L1] [C1: L9] [C1: Work] [C1: L1,L2,L3,L4,L8] [C2: L2,L3,L4,L5,L6,L8] [C3: L1,L2,L3,L4,L8] [C1: L9 waits] [C2: L9 waits] [C3: L9 waits]
```

| Events | sense | count | release | What happens |
|---|---|---|---|---|
| `[C1: L1,L2,L3,L4,L8]` | 1 | 1 | 0 | C1 arrives. |
| `[C2: L1]` | 0 | 1 | 0 | C2 toggles `sense`. |
| `[C1: L9]` | 0 | 1 | 0 | C1 leaves too early, as in part (A). |
| `[C1: Work]` | 0 | 1 | 0 | |
| `[C1: L1,L2,L3,L4,L8]` | 1 | 2 | 0 | C1 arrives again. It is counted a second time. |
| `[C2: L2,L3,L4,L5,L6,L8]` | 1 | 0 | 1 | C2 makes `count` = 3. It thinks that all arrived. `release` = `sense` = 1. |
| `[C3: L1,L2,L3,L4,L8]` | 0 | 1 | 1 | C3 arrives. It toggles `sense` to 0. `count` = 1. |
| `[C1: L9 waits]` `[C2: L9 waits]` `[C3: L9 waits]` | 0 | 1 | 1 | All wait. |

**End values: `sense` = 0, `count` = 1, `release` = 1.** Each thread waits for `release` to equal `sense`. `sense` changes only at L1 and `release` changes only at L6. All three threads are at L9, so no thread can execute L1 or L6. **All three wait forever.**

**(C)**

| Events | count | release | localSense C1 | localSense C2 | localSense C3 |
|---|---|---|---|---|---|
| `[C1: L1,L2,L3,L4,L8]` | 1 | 0 | 1 | 0 | 0 |
| `[C2: L1,L2,L3,L4,L8]` | 2 | 0 | 1 | 1 | 0 |
| `[C3: L1,L2,L3,L4,L5,L6,L8,L9]` | 0 | 1 | 1 | 1 | 1 |
| `[C3: Work]` | 0 | 1 | 1 | 1 | 1 |
| `[C3: L1,L2,L3,L4,L8]` | 1 | 1 | 1 | 1 | 0 |
| `[C1: L9]` | 1 | 1 | 1 | 1 | 0 |
| `[C1: Work]` | 1 | 1 | 1 | 1 | 0 |
| `[C1: L1,L2,L3,L4,L8]` | 2 | 1 | 0 | 1 | 0 |
| `[C2: L9]` | 2 | 1 | 0 | 1 | 0 |
| `[C2: Work]` | 2 | 1 | 0 | 1 | 0 |
| `[C2: L1,L2,L3,L4,L5,L6,L8,L9]` | 0 | 0 | 0 | 0 | 0 |

After the last row, `release` is 0. C1 and C3 wait at L9 with `localSense` = 0, so both can leave the second barrier.

**(D)** When C3 arrives at the second barrier, it changes only its own `localSense` and `count`. It does not change `release`. `release` stays 1. C1 and C2 compare `release` with their own `localSense`, which is still 1, so they can leave at any later time. `release` cannot go back to 0 before all three threads arrive at the second barrier, and C1 and C2 can only arrive there after they leave the first. [s12]

### C2. What a relaxed order permits

**(A)** Under sequential consistency the results are **(0, 0), (0, 1) and (1, 1)**.

| (F, D) | Interleaving |
|---|---|
| (0, 0) | LD F, LD D, ST D, ST F |
| (0, 1) | LD F, ST D, ST F, LD D |
| (1, 1) | ST D, ST F, LD F, LD D |

**(1, 0) is not possible.** F = 1 needs "ST F before LD F". D = 0 needs "LD D before ST D". Program order gives "ST D before ST F" and "LD F before LD D". Together: ST D, ST F, LD F, LD D, ST D. This is a circle. [s15]

**(B) All four results are possible: (0, 0), (0, 1), (1, 0), (1, 1).** The new one is (1, 0). Proc 2 executes `LD D` first:

| (F, D) | Execution order |
|---|---|
| (1, 0) | LD D, ST D, ST F, LD F |

`LD D` reads 0. `LD F` reads 1. [s15]

**(C) Yes.** Proc 1 executes `ST F` first:

| (F, D) | Execution order |
|---|---|
| (1, 0) | ST F, LD F, LD D, ST D |

`LD F` reads 1. `LD D` reads 0, because `ST D` has not executed yet. The reordering of the stores has the same effect as the reordering of the loads.

**(D1)** Under sequential consistency the results (r1, r2) are **(0, 1), (1, 0) and (1, 1)**.

| (r1, r2) | Interleaving |
|---|---|
| (0, 1) | ST A, LD B, ST B, LD A |
| (1, 0) | ST B, LD A, ST A, LD B |
| (1, 1) | ST A, ST B, LD B, LD A |

**(0, 0) is not possible.** r1 = 0 needs "LD B before ST B". r2 = 0 needs "LD A before ST A". Program order gives "ST A before LD B" and "ST B before LD A". Together: ST A, LD B, ST B, LD A, ST A. This is a circle.

**(D2) The new result is (0, 0).** Proc 1 executes its load first:

| (r1, r2) | Execution order |
|---|---|
| (0, 0) | LD B, ST B, LD A, ST A |

`LD B` reads 0. `LD A` reads 0, because `ST A` has not executed yet.

**(E)** Under sequential consistency, `LD D` executes after Proc 2 reads F = 1. `ST D` is before `ST F`. Thus `LD D` reads **5 only**. If Proc 2 executes `LD D` early, it can read **0 or 5**. A better implementation of sequential consistency lets Proc 2 execute `LD D` early, but it must detect that a different processor wrote D after the early load. Then it must discard the result of that load and execute the load again. [s16, s17] (The slide says only "detects and fixes potential violations". The method is my explanation.)

**(F)** A processor that runs alone is the only one that reads and writes memory.

- Two loads from different addresses read the same values in each order, because no store comes between them.
- Two stores to different addresses leave the same memory content in each order.
- A load and a store to different addresses do not affect each other.

Thus the result of the program is the same. The order is visible only when a second processor reads or writes between the two accesses. This is why the hardware reorders, and why consistency is a problem of multiprocessors only. [s15]
