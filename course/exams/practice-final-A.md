# Practice Final A (cumulative)

> Key: `exams/practice-final-A-key.md`. Rules: `01-CONVENTIONS.md`.
> Time: 120 minutes. Closed book. Paper and pen. No calculator is necessary.
> Total: 100 points. Show your work.
> This exam has the format of the instructor's sample finals. All problems are new.

---

## Problem 1. [10 points] Caches

Consider a 2-way set-associative, 16 KB, VIPT, write-back, write-allocate L1 data cache with LRU replacement and 32-byte blocks. Virtual addresses are 48 bits. Physical addresses are 44 bits. Pages are 8 KB.

A) [4 points] Complete the sentence.

First, we use the ______ (bits ____ through ____) from the ______ address to ______. Second, we use the ______ (bits ____ through ____) from the ______ address to ______. Finally, we use the ______ (bits ____ through ____) to ______.

B) [3 points] Which metadata bits does the cache keep for each block? How many metadata bits does the cache have in total?

Answer: ______ bits for each block, ______ bits in total

C) [2 points] The processor reads virtual address `0x7F0000003F5C`. The physical address is `0xABCDEF01F5C`. Give the index and the tag that the cache uses.

Index = ______, Tag = ______

D) [1 point] The designers want a 32 KB cache with the same block size and the same page size. What is the minimum associativity that keeps the VIPT cache free of aliasing?

---

## Problem 2. [15 points] More caches

A processor has a 4-way set-associative, write-back, write-allocate, physically indexed, 2 KB cache with 16-byte lines and LRU replacement. The cache starts empty. A program adds 1 to each element of an array, from the first element to the last. For each element it does one load and then one store. It accesses no other memory. The array starts at physical address `0x3C0FF7F4` and is `0x1000` bytes long. Each element is 4 bytes.

A) [4 points] How many cache misses occur? How many cache hits occur?

Answer: ______ misses, ______ hits

B) [3 points] Which set is the first one that has no empty line?

Answer: Set ______

C) [4 points] How many write-backs occur before the program ends?

Answer: ______

D) [4 points] What is the tag of the last cache line that is written back to memory?

Answer: ______

---

## Problem 3. [20 points] Compiler optimizations for ILP

A VLIW processor executes one row of the table in each cycle. It has one branch unit, one load/store unit and two arithmetic units. Latencies: LW and SW 3 cycles, MUL 4 cycles, ADD and ADDI 1 cycle, BNE 1 cycle. Each unit can start one new operation in each cycle (the units are pipelined). The processor does not check dependences.

The loop multiplies two vectors of 100 words, element by element:

```
Loop: LW   R4, 0(R0)
      LW   R5, 0(R1)
      MUL  R6, R4, R5
      SW   R6, 0(R2)
      ADDI R0, R0, 4
      ADDI R1, R1, 4
      ADDI R2, R2, 4
      BNE  R2, R3, Loop
```

A) [6 points] Schedule one iteration in the minimum number of rows. How many cycles does the full loop take?

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | | | | |
| 10 | | | | |

Answer: ______ cycles

B) [9 points] Unroll the loop two times. Use R7, R8 and R9 for the second element. Schedule the unrolled loop in the minimum number of rows. How many cycles does the full loop take?

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | | | | |
| 10 | | | | |
| 11 | | | | |
| 12 | | | | |
| 13 | | | | |

Answer: ______ cycles

C) [2 points] What is the speedup of part B over part A?

D) [3 points] Without a full schedule: what is the minimum number of rows if we unroll the loop four times? How many cycles does the full loop take then? Explain.

---

## Problem 4. [20 points] Cache coherence

A shared-memory system has two processors, P0 and P1. Each has a direct-mapped data cache with eight 16-byte blocks. The system uses the MESI protocol. Addresses are 16 bits. The table shows the state and the tag (in hex) of each line.

| Row | P0 state | P0 tag | P1 state | P1 tag |
|---|---|---|---|---|
| 0 | S | 24 | S | 24 |
| 1 | M | 24 | E | 34 |
| 2 | S | 34 | S | 34 |
| 3 | E | 24 | M | 34 |
| 4 | M | 24 | I | 24 |
| 5 | M | 3C | S | 2C |
| 6 | E | 3C | M | 2C |
| 7 | S | 24 | E | 3C |

A) [2 points] Which bits of the address are the tag, the index and the offset?

B) [16 points] The accesses below occur in this order. Each access starts from the state that the previous access left. For each access, say if it puts a request on the bus, and give the state and tag of the accessed row in the two caches after the access. (LB = load byte, SB = store byte.)

| # | Access | Bus request? | Row | P0 state, tag after | P1 state, tag after |
|---|---|---|---|---|---|
| 1 | P1: SB 0x12F8 | | | | |
| 2 | P0: SB 0x1A28 | | | | |
| 3 | P0: SB 0x1234 | | | | |
| 4 | P1: LB 0x121C | | | | |
| 5 | P0: LB 0x1648 | | | | |
| 6 | P1: SB 0x1E64 | | | | |
| 7 | P1: LB 0x1203 | | | | |
| 8 | P0: SB 0x1E78 | | | | |

C) [2 points] Which of the eight accesses cause a write-back of a block to memory because the block is replaced?

---

## Problem 5. [15 points] Parallel processing

A shared-memory system with two processors executes the two code fragments below in parallel. A, B, C and D are shared variables. t0 and t1 are private. All variables start at zero. The system uses sequential consistency. Each line executes atomically.

```
Processor P0                 Processor P1
1: A = 1;                    1: B = 2;
2: t0 = B;                   2: t1 = A;
3: while (D == 0);           3: if (t1 == 0) A = 5;
4: C = A + t0;               4: D = 1;
5: printf("%d %d", A, C);
```

For each part: if yes, show an interleaving that gives the result. If no, explain why not.

A) [3 points] Can P0 print "1 1"?

B) [3 points] Can P0 print "5 7"?

C) [3 points] Can P0 print "5 5"?

D) [3 points] Can P0 print "1 7"?

E) [3 points] Can P0 wait at line 3 for all time and print nothing?

---

## Problem 6. [20 points] Storage

A 15,000 RPM disk drive has 3 platters, 50,000 tracks on each surface, 500 sectors on each track and 4,096 data bytes in each sector. Each sector also has an error-detection code that detects all errors in its sector but cannot correct them. The head takes 2 microseconds to move from one cylinder to the adjacent cylinder. Longer movements have the same speed. The disk controller has zero latency and the I/O bus has infinite bandwidth.

A) [2 points] How many heads does the disk drive have?

B) [3 points] The drive does no other work. What is the worst-case time to read one sector?

Answer: ______ microseconds. Show your work:

C) [3 points] What is the best-case time to read all of the data on one full disk?

Answer: ______ microseconds. Show your work:

D) [3 points] We put four of these drives in a RAID 5 array. How many bytes of data can the array hold?

E) [3 points] The RAID 5 array of part D is full. What is the best-case time to read all of its data?

Answer: ______ microseconds. Show your work:

F) [3 points] In the RAID 5 array of part D, with very good luck, what is the maximum number of damaged sectors that still lets us recover all of the data?

G) [3 points] In the RAID 5 array of part D, with very bad luck, what is the minimum number of damaged sectors that loses data? Describe where the damaged sectors are. What is the answer for RAID 6?
