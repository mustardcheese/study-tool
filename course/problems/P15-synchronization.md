# P15 - Synchronization and Memory Consistency: practice problems
> Solutions: `solutions/S15-synchronization.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

Notation for all interleavings in this file:

- `[P0: 1,2]` means: P0 executes its line 1, then its line 2.
- `[C1: L3]` means: core C1 executes line L3 of the barrier or lock code. `[C1: Work]` is the code between two barrier calls.
- `[C1: L9 waits]` means: C1 is at line L9 and cannot pass it now.
- Each line is one step. An `if(...)` line and the line below it are two steps. If the test is false, leave out the line below it.

## Part A: quick checks (about 1-2 minutes each)

A1. To release a mutex is easy. To acquire a mutex is not easy. Explain the two statements in one sentence each.

A2. R1 holds 1. The processor executes `EXCH R1,0(R2)` on a mutex. After the instruction, R1 holds 0. What was the value of the mutex before the instruction? What is its value now? Does the processor own the mutex?

A3. What two things does LL do? When does SC fail? What does SC return?

A4. True or false, with a reason: "If LL reads 0 from a lock, the SC that follows always succeeds."

A5. Slide 9 shows two code versions. What is the one difference between them? Which version sends fewer invalidations while the lock is owned, and why?

A6. A barrier is used by 256 processors. A binary combining tree replaces it. How many levels does the tree have? How many increments does each level need? What is the value of 2 × log2(numProc)?

A7. A processor uses exponential back-off. The first delay between two checks is 10 cycles. What is the sixth delay? What is the total of the first five delays?

A8. Define coherence and consistency in one sentence each.

A9. Slide 15: Proc 1 does `ST 1->D` then `ST 1->F`. Proc 2 does `LD F` then `LD D`. Which result (F, D) is not possible if both keep program order? What must Proc 2 do to produce it?

A10. Give the three ordering rules of release consistency.

## Part B: exam-style problems

### B1. [10 points, 8 minutes] Sequential consistency: two gates

A shared-memory system with two processors executes the following two code fragments in parallel (one on each processor). All variables are initially zero. `Xtmp` and `Ytmp` are each used by one processor only. The system uses sequential consistency.

```
Processor P0                    Processor P1
1: X=1;                         1: while(X==0);
2: while(Y==0);                 2: Xtmp=X;
3: Ytmp=Y;                      3: Y=Xtmp+1;
4: X=Ytmp+3;                    4: Xtmp=X;
5: printf("%d %d\n",X,Y);       5: Y=Xtmp;
```

(A) [2 points] Is it possible for the printout in P0 to be "5 2"? If yes, show the execution interleaving that produces this printout. If no, explain why not.

(B) [2 points] Is it possible for P0 or P1 to get stuck and never complete? If yes, show the execution interleaving that produces this situation. If no, explain why not.

(C) [2 points] Is it possible for the printout in P0 to be "4 1"? If yes, show the execution interleaving. If no, explain why not.

(D) [2 points] Is it possible for the printout in P0 to be "5 1"? If yes, show the execution interleaving. If no, explain why not.

(E) [2 points] Is it possible for P0 to print 4 as the value of Y? If yes, show the execution interleaving. If no, explain why not.

### B2. [10 points, 8 minutes] Sequential consistency: who writes C?

A shared-memory system with two processors executes the following two code fragments in parallel. All variables are initially zero. `Atmp` and `Btmp` are each used by one processor only. The system uses sequential consistency.

```
Processor P0                           Processor P1
1: A=1;                                1: B=2;
2: Btmp=B;                             2: Atmp=A;
3: if(Btmp==0)                         3: if(Atmp==0)
4:   C=5;                              4:   C=7;
5: while(C==0);                        5: A=4;
6: printf("%d %d %d\n",A,Btmp,C);
```

(A) [2 points] Is it possible for the printout in P0 to be "1 0 5"? If yes, show the execution interleaving. If no, explain why not.

(B) [2 points] Is it possible for P0 to get stuck and never print out anything? If yes, show the execution interleaving. If no, explain why not.

(C) [2 points] Is it possible for the printout in P0 to be "1 2 7" in an execution where P1 completes its line 5 before P0 prints? If yes, show the execution interleaving. If no, explain why not.

(D) [2 points] Is it possible for the printout in P0 to be "4 0 5"? If yes, show the execution interleaving. If no, explain why not.

(E) [2 points] Is it possible for P0 to print 0 as the value of Btmp and 7 as the value of C? If yes, show the execution interleaving. If no, explain why not.

### B3. [10 points, 8 minutes] All possible final values

Two processors execute the following code in parallel. `X` is shared and starts at zero. `t` and `u` are private. The system uses sequential consistency.

```
Processor P0          Processor P1
1: t=X;               1: u=X;
2: X=t+1;             2: X=u+10;
3: t=X;
4: X=t+1;
```

(A) [6 points] List all possible final values of X. For each value, show one execution interleaving that produces it.

| Final X | Interleaving |
|---|---|
| | |
| | |
| | |
| | |

(Use as many rows as you need.)

(B) [2 points] Explain why the final value 1 is not possible.

(C) [2 points] The programmer adds a mutex. P0 puts `lock(m)` before line 1 and `unlock(m)` after line 2, and again `lock(m)` before line 3 and `unlock(m)` after line 4. P1 puts `lock(m)` before line 1 and `unlock(m)` after line 2. List all possible final values of X now. Explain.

### B4. [15 points, 12 minutes] A barrier that resets its flag

A shared-memory system uses this implementation of a barrier:

```
Line
L1    lock(cl);
L2    count++;
L3    if (count == total) {
L4      count = 0;
L5      release = 1;
L6    }
L7    unlock(cl);
L8    while (release != 1) ;      /* wait */
L9    release = 0;                /* reset for the next barrier */
```

`cl`, `count`, `total` and `release` are global variables shared by all threads. `count` and `release` start with zero values. The lock `cl` is correctly initialized. Each thread calls the barrier, does some work, and calls the barrier again.

(A) [9 points] This implementation is not correct. Show a (sequentially consistent) execution order for two threads (`total` is 2) that leads to incorrect behavior. Write it as a sequence of [Core: Line] events. End the sequence when both threads wait forever.

Interleaving:

Explain your answer (a short answer is better):

(B) [3 points] Show a different execution order in which a thread waits forever at L8 in its **first** call of the barrier, although both threads have arrived at the barrier.

(C) [3 points] The sense-reversal barrier of slide 12 has no line like L9. Explain why it does not need to reset `release`.

### B5. [15 points, 12 minutes] A lock from a test and a set

A programmer writes a lock without an atomic instruction. Two threads each execute the following code one time. `lk` and `sum` are shared and start at zero. `tmp` is local in each thread.

```
Line
L1    while (lk == 1) ;     /* wait until the lock is free */
L2    lk = 1;               /* take the lock */
L3    tmp = sum;
L4    sum = tmp + 1;
L5    lk = 0;               /* release the lock */
```

(A) [6 points] The programmer expects that `sum` is 2 at the end. Show a (sequentially consistent) execution order for two threads, as a sequence of [Core: Line] events, that ends with `sum` equal to 1.

Interleaving:

Explain your answer:

(B) [2 points] List all possible final values of `sum`.

(C) [2 points] Is it possible that `lk` is 0 while a thread is between L3 and L4 (it has read `sum` but has not written it)? If yes, show the execution order. If no, explain why not.

(D) [5 points] Write the lock acquire (the replacement for L1 and L2) in assembler with the atomic exchange instruction `EXCH`. R1 holds the address of `lk`. Then explain why your execution order of part (A) is not possible with this lock.

### B6. [15 points, 12 minutes] LL and SC

Two processors execute this sequence on the same memory word. R1 holds the address of the word on both processors.

```
upd:  ll    R2,0(R1)
      add   R3,R2,R4
      sc    R3,0(R1)
      beqz  R3,upd
```

The word starts at 10. P0 has R4 = 5. P1 has R4 = 3. R2 and R3 start at 0 on both processors. Both link registers start clear.

(A) [7 points] The instructions execute in the order of the table. Fill in the table. Each row shows the values **after** the event. For a link register write "set" or "clear". (If an SC succeeds, leave the link register of the same processor as it is.)

| Event | P0 R2 | P0 R3 | P0 link | P1 R2 | P1 R3 | P1 link | Memory |
|---|---|---|---|---|---|---|---|
| `[P0: ll]` | | | | | | | |
| `[P1: ll]` | | | | | | | |
| `[P0: add]` | | | | | | | |
| `[P1: add]` | | | | | | | |
| `[P1: sc]` | | | | | | | |
| `[P0: sc]` | | | | | | | |
| `[P0: beqz]` | | | | | | | |
| `[P1: beqz]` | | | | | | | |
| `[P0: ll]` | | | | | | | |
| `[P0: add]` | | | | | | | |
| `[P0: sc]` | | | | | | | |
| `[P0: beqz]` | | | | | | | |

(B) [2 points] Each processor now uses a normal load and a normal store (`ld R2,0(R1)`, `add R3,R2,R4`, `st R3,0(R1)`) with no loop. The order is: P0 ld, P1 ld, P0 add, P1 add, P1 st, P0 st. What is the final value of the word? Which update is lost?

(C) [6 points] A programmer writes a lock acquire with the atomic exchange of slide 7. The programmer makes one change: the label `swap` is one line lower. R1 holds the address of the lock (0 = free, 1 = owned).

```
1  acq:  mov   R4,#1
2        mov   R3,R4
3  swap: ll    R2,0(R1)
4        sc    R3,0(R1)
5        beqz  R3,swap
6        mov   R4,R2
7        bnez  R4,acq       ; old value 1: the lock was owned, try again
                            ; old value 0: this processor owns the lock
```

(C1) [2 points] What does this code store into the lock after an SC that fails?

(C2) [4 points] The lock is free. P0 and P1 both execute `acq` at the same time. Show an execution order in which both processors own the lock at the same time. Use the line numbers 1 to 7, for example `P0: 1,2,3`. Give the value of the lock after each SC that succeeds.

### B7. [10 points, 8 minutes] Data races and release consistency

(A) [4 points] All variables are shared and start at zero. `L` and `M` are two different mutexes. For each program, say if it has a data race. If yes, name the variable.

| Program | Thread 1 | Thread 2 | Data race? On which variable? |
|---|---|---|---|
| 1 | `lock(L); x=x+1; unlock(L);` | `lock(L); x=x+2; unlock(L);` | |
| 2 | `lock(L); x=x+1; unlock(L);` | `y=x;` | |
| 3 | `lock(L); x=1; unlock(L);` | `lock(M); x=2; unlock(M);` | |
| 4 | `lock(L); a=x; unlock(L);` (a is local) | `b=x;` (b is local) | |

(B) [3 points] A thread executes the code below on a system with release consistency (the three rules of slide 20). `u`, `x`, `y`, `z` are shared. `p`, `q` are local. For each change of order, write "allowed" or "not allowed". If it is not allowed, give the rule.

```
S1: p = u;
S2: mutex_lock(L);
S3: q = x;
S4: y = 3;
S5: mutex_unlock(L);
S6: z = 4;
```

| Change of order | Allowed? Rule? |
|---|---|
| S3 executes before S2 | |
| S3 executes after S5 | |
| S4 executes before S2 | |
| S4 executes after S5 | |
| S1 executes after S2 | |
| S6 executes before S5 | |

(C) [3 points] `x` and `y` are shared and start at zero. `a` and `b` are local.

```
Thread 1                 Thread 2
mutex_lock(L);           mutex_lock(L);
a = x;                   x = 1;
y = a;                   b = y;
mutex_unlock(L);         mutex_unlock(L);
```

(C1) List the possible results (a, b) under sequential consistency.

(C2) Under release consistency (slide 20), one more result is possible. Give it. Say which access moves, and in which direction.

## Part C: challenge

### C1. A barrier with a shared sense variable (three threads)

A programmer copies the barrier of slide 12 but declares `sense` as a **global** variable. All threads share it.

```
Line
L1    sense = !sense;               /* sense is shared: this is the bug */
L2    lock(cl);
L3    count++;
L4    if (count == total) {
L5      count = 0;
L6      release = sense;
L7    }
L8    unlock(cl);
L9    while (release != sense) ;
```

`sense`, `count` and `release` start at zero. Three threads C1, C2 and C3 use the barrier (`total` is 3). Each thread calls the barrier, does `Work`, and calls the barrier again.

(A) Show an execution order in which C1 leaves its first barrier call before C3 has executed one line of the barrier. Use as few events as you can.

(B) Show an execution order that ends with all three threads waiting at L9 forever. Give the values of `sense`, `count` and `release` at the end. Explain why no thread can continue.

(C) Now use the correct barrier of slide 12 (`localSense` is local, start value 0 in each thread; line numbers as above with `localSense` in the place of `sense`). Fill in the table for this execution order. Each row shows the values after the events.

| Events | count | release | localSense C1 | localSense C2 | localSense C3 |
|---|---|---|---|---|---|
| `[C1: L1,L2,L3,L4,L8]` | | | | | |
| `[C2: L1,L2,L3,L4,L8]` | | | | | |
| `[C3: L1,L2,L3,L4,L5,L6,L8,L9]` | | | | | |
| `[C3: Work]` | | | | | |
| `[C3: L1,L2,L3,L4,L8]` | | | | | |
| `[C1: L9]` | | | | | |
| `[C1: Work]` | | | | | |
| `[C1: L1,L2,L3,L4,L8]` | | | | | |
| `[C2: L9]` | | | | | |
| `[C2: Work]` | | | | | |
| `[C2: L1,L2,L3,L4,L5,L6,L8,L9]` | | | | | |

(D) In the order of part (C), C3 arrives at the second barrier before C1 and C2 leave the first. Explain why C1 and C2 can still leave the first barrier.

### C2. What a relaxed order permits

All variables start at zero. In parts (A) to (C) the code is the code of slide 15:

```
Proc 1         Proc 2
ST 1->D        LD F
ST 1->F        LD D
```

(A) The system uses sequential consistency. List all possible results (F, D) that Proc 2 can read. Give one interleaving for each. Explain why the remaining result is not possible.

(B) Proc 1 keeps program order. Proc 2 can execute its two loads in any order. List all possible results (F, D). Give the execution order for each result that part (A) did not have.

(C) Proc 2 keeps program order. Proc 1 can execute its two stores in any order. Is the result (F, D) = (1, 0) possible? Give the execution order or the reason.

(D) New code. `r1` and `r2` are registers.

```
Proc 1            Proc 2
ST 1->A           ST 1->B
LD B  (to r1)     LD A  (to r2)
```

(D1) List all possible results (r1, r2) under sequential consistency. Explain why the remaining result is not possible.

(D2) Proc 1 can execute its load before its store. Proc 2 keeps program order. Which new result becomes possible? Give the execution order.

(E) The flag code of slide 16: Proc 1 does `ST 5->D` then `ST 1->F`. Proc 2 does `wait: LD F`, `BEQZ F,wait`, `LD D`. Which values can `LD D` read under sequential consistency? Which values can it read if Proc 2 executes `LD D` early, as on slide 16? What must a "better implementation" of sequential consistency (slide 17) do in that situation?

(F) Each reordering in parts (B), (C) and (D2) changes the order of two accesses of **one** processor to **different** addresses. Explain why a processor that runs alone can do these reorderings with no change in the result of the program.
