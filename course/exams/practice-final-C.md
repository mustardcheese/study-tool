# Practice Final C (cumulative)

> Key: `exams/practice-final-C-key.md`. Rules: `01-CONVENTIONS.md`.
> Time: 120 minutes. Closed book. Paper and pen. No calculator is necessary.
> Total: 100 points. Show your work.
> This exam has the format of the instructor's sample finals, with one more problem of short questions on the lectures that the sample finals do not cover. All problems are new.

---

## Problem 1. [10 points] Performance

A) [4 points] A program spends 80% of its execution time in code that can run in parallel. The other 20% must run on one core. What is the speedup on 16 cores? Assume that the parallel code is 16 times faster on 16 cores.

B) [2 points] What is the maximum speedup with any number of cores?

C) [4 points] A different design change increases the clock frequency from 2 GHz to 2.5 GHz. The same change increases the CPI from 1.2 to 1.6. The instruction count does not change. What is the speedup? Is the new design better?

---

## Problem 2. [15 points] Tomasulo's algorithm

A processor uses Tomasulo's algorithm (no ROB). It has four reservation stations that all instruction types share. The tables show the state at one moment. Three instructions are in the reservation stations: one ADD, one MUL and one SUB. No other instruction is in the processor.

| RS | Busy | Operation | Operand 1 | Operand 2 |
|---|---|---|---|---|
| RS0 | yes | ADD | value 5 | waits for RS2 |
| RS1 | yes | MUL | waits for RS0 | waits for RS0 |
| RS2 | yes | SUB | value 9 | value 4 |
| RS3 | no | | | |

Register alias table (RAT): R1 is renamed to RS1. R2 is renamed to RS0. R4 is renamed to RS2. All other registers have their values in the register file.

A) [3 points] In which order were the three instructions issued? Explain.

B) [3 points] Which value and which tag does each of the three instructions broadcast when it completes? (SUB calculates operand 1 − operand 2.)

C) [2 points] How many of the three instructions can be executing at this moment? Give all possible answers.

D) [4 points] The next instruction is `ADD R4, R2, R4`. It issues now, before any broadcast. Which reservation station does it get? What do its operand fields contain? What changes in the RAT?

E) [3 points] After part D, SUB broadcasts its result. List each place that captures the value. Does the register file write this value into R4? Explain.

---

## Problem 3. [15 points] Caches

A processor has a 2-way set-associative, write-back, write-allocate, physically indexed, 1 KB cache with 32-byte lines and LRU replacement. The cache starts empty. An array starts at physical address `0x80004000` and is `0x600` bytes long. Each element is 4 bytes. A program does two passes and accesses no other memory:

- Pass 1: it reads each element, from the first to the last.
- Pass 2: it writes each element, from the first to the last.

A) [3 points] How many cache misses occur in pass 1?

B) [4 points] How many cache misses occur in pass 2? Explain.

C) [3 points] How many write-backs occur before the program ends?

D) [2 points] Which of the "3 Cs" describes the misses of pass 2?

E) [3 points] We keep the line size and the associativity. What is the smallest cache size (a power of 2) that gives zero misses in pass 2? Show that it works.

---

## Problem 4. [20 points] Cache coherence

A shared-memory system has three processors: P0, P1 and P2. Each has a direct-mapped data cache with four 64-byte blocks. The system uses the MESI protocol. Addresses are 16 bits. All lines start in state I.

A) [2 points] Which bits of the address are the tag, the index and the offset?

B) [16 points] The accesses below occur in this order. All of them use the same row of the caches. For each access, say if it puts a request on the bus, and give the state and tag of that row in each cache after the access. (LB = load byte, SB = store byte.)

| # | Access | Bus request? | P0 state, tag | P1 state, tag | P2 state, tag |
|---|---|---|---|---|---|
| 1 | P0: LB 0x2440 | | | | |
| 2 | P1: LB 0x2444 | | | | |
| 3 | P2: LB 0x2478 | | | | |
| 4 | P1: SB 0x2450 | | | | |
| 5 | P0: LB 0x2440 | | | | |
| 6 | P2: LB 0x3140 | | | | |
| 7 | P2: SB 0x2460 | | | | |
| 8 | P1: LB 0x3148 | | | | |
| 9 | P1: SB 0x3150 | | | | |
| 10 | P1: LB 0x2440 | | | | |
| 11 | P0: SB 0x3170 | | | | |
| 12 | P2: LB 0x2440 | | | | |
| 13 | P0: LB 0x2440 | | | | |

C) [2 points] Which accesses cause a write-back of a block to memory because the block is replaced?

---

## Problem 5. [15 points] Parallel processing and locks

**Part 1.** A shared-memory system with two processors executes the two code fragments below in parallel. X, Y and Z are shared variables. t is private. All variables start at zero. The system uses sequential consistency. Each line executes atomically.

```
Processor P0                      Processor P1
1: X = 1;                         1: t = X;
2: while (Y == 0);                2: Y = t + 1;
3: Z = X + Y;                     3: X = Y + 1;
4: printf("%d %d %d", X, Y, Z);   4: Y = 0;
```

For each part: if yes, show an interleaving. If no, explain why not.

A) [2 points] Can P0 wait at line 2 for all time and print nothing?

B) [2 points] Can P0 print "3 2 5"?

C) [2 points] Can P0 print "1 1 2"?

D) [2 points] Can P0 print "1 0 1"?

E) [2 points] Can the third number that P0 prints be 4?

**Part 2.** A programmer writes this lock. `lockvar` is shared and starts at 0.

```
lock:    L1: while (lockvar == 1) /* wait */;
         L2: lockvar = 1;
unlock:  L3: lockvar = 0;
```

F) [3 points] Show an interleaving of two cores, as `[Core: Line]` events, that puts the two cores in the critical section at the same time.

G) [2 points] What must the hardware supply to make a correct lock? Name two instructions (or instruction pairs) from the lecture that supply it.

---

## Problem 6. [15 points] Dependability and RAID

The probability that one disk drive fails during one hour is P = 0.02. Drive failures are independent.

A) [2 points] What is the MTTF of one drive?

B) [3 points] What is the MTTF of a RAID 0 array of three drives? (You can leave the answer as a fraction.)

C) [2 points] What is the MTTF of a RAID 1 array of two drives, if a failed drive is replaced in the same hour?

D) [2 points] When the RAID 1 array of part C fails, the repair takes 100 hours. What is the availability of the array?

E) [6 points] One stripe of a 4-disk RAID 5 array holds the data bytes D0 = `0xA7`, D1 = `0x3C`, D2 = `0x5F` and a parity byte.

1. What is the parity byte?
2. The disk with D1 fails. Show how the array calculates D1 again.
3. All disks work again. A program writes the new value `0x11` to D0. Calculate the new parity byte from the old parity byte, and do not use D1 or D2.

---

## Problem 7. [10 points] Short questions

A) [2 points] An access is a miss in a 2-way set-associative cache. The same access would be a hit in a fully associative cache of the same size. Which type of miss is this? Name one hardware method that decreases this type of miss.

B) [2 points] A C program adds two matrices. Which loop order is better for the cache, and why?

```
Version 1:                          Version 2:
for (j = 0; j < 10000; j++)         for (i = 0; i < 40000; i++)
  for (i = 0; i < 40000; i++)         for (j = 0; j < 10000; j++)
    c[i][j] = a[i][j] + b[i][j];        c[i][j] = a[i][j] + b[i][j];
```

C) [2 points] A processor core has 2-way simultaneous multithreading (SMT). Name two things that the core must have one of for each thread. Name two things that the threads share.

D) [2 points] One 4.0 GHz core uses 120 W. A new chip has four cores in the same 120 W. Power is proportional to V³ and frequency is proportional to V. Write the expression for the clock frequency of each core, and give its approximate value.

E) [2 points] A many-core processor uses a partial directory for coherence. Describe the new type of coherence miss that this causes.
