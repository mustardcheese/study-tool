# Practice Final B (cumulative)

> Key: `exams/practice-final-B-key.md`. Rules: `01-CONVENTIONS.md`.
> Time: 120 minutes. Closed book. Paper and pen. No calculator is necessary.
> Total: 100 points. Show your work.
> This exam has the format of the instructor's sample finals. All problems are new.

---

## Problem 1. [20 points] Tomasulo's algorithm with a ROB

A processor uses Tomasulo's algorithm with a reorder buffer. It fetches, decodes, issues and commits one instruction in each cycle.

- One adder: latency 1 cycle. 2 adder reservation stations.
- One multiplier: latency 5 cycles, not pipelined. 2 multiplier reservation stations.
- One common data bus. If two instructions want it in the same cycle, ADD has priority over MUL.
- The ROB has 4 entries.
- All registers are ready before I1.

A) [14 points] Complete the table. "Execute" is the cycle in which execution begins.

| | Instruction | Fetch | Decode | Issue | Execute | Write Result | Commit |
|---|---|---|---|---|---|---|---|
| I1 | ADD R5, R1, R1 | 1 | 2 | 3 | | | |
| I2 | MUL R1, R2, R4 | 2 | 3 | | | | |
| I3 | ADD R4, R1, R3 | 3 | 4 | | | | |
| I4 | MUL R2, R1, R5 | 4 | 5 | | | | |
| I5 | ADD R5, R4, R3 | 5 | 6 | | | | |
| I6 | MUL R2, R3, R5 | 6 | 7 | | | | |
| I7 | ADD R1, R5, R4 | 7 | 8 | | | | |

B) [2 points] Which instructions wait for a reservation station? For each one, say which instruction frees the station.

C) [2 points] Which instruction has its Write Result delayed by the common data bus?

D) [2 points] I5 writes its result long before it commits. Why does the processor not commit I5 immediately? Give one thing that in-order commit makes possible.

---

## Problem 2. [20 points] TLBs and caches

A processor has a 2 KB, 2-way set-associative, write-back, write-allocate, physically indexed, physically tagged data L1 cache with 128-byte blocks and LRU replacement. It also has a fully associative, 4-entry data TLB with LRU replacement. Virtual and physical addresses are 32 bits. Pages are 4 KB. For this problem, each virtual page maps to the physical page with the same number, so the physical address equals the virtual address.

A) [4 points] How is the address divided for cache access and for TLB access?

| Cache: name of the part | | | |
|---|---|---|---|
| Bits used | 31 through __ | __ through __ | __ through 0 |

| TLB: name of the part | | |
|---|---|---|
| Bits used | 31 through __ | __ through 0 |

B) [12 points] The cache and the TLB start empty. Complete the table (values in hex).

| # | Access | Cache tag | Cache index | Cache offset | Cache hit? | TLB page number | TLB page offset | TLB hit? |
|---|---|---|---|---|---|---|---|---|
| 1 | LD 0x00023314 | | | | | | | |
| 2 | ST 0x00023358 | | | | | | | |
| 3 | LD 0x00027300 | | | | | | | |
| 4 | LD 0x00023B90 | | | | | | | |
| 5 | ST 0x0002B33C | | | | | | | |
| 6 | LD 0x00023BA4 | | | | | | | |
| 7 | LD 0x00027340 | | | | | | | |
| 8 | ST 0x0002F308 | | | | | | | |
| 9 | LD 0x00023310 | | | | | | | |
| 10 | LD 0x00033B80 | | | | | | | |
| 11 | ST 0x0002B300 | | | | | | | |
| 12 | LD 0x00027B84 | | | | | | | |

C) [2 points] How many write-backs occur? Which accesses cause them?

D) [2 points] Could this cache be virtually indexed and physically tagged with no aliasing problem? Why?

---

## Problem 3. [10 points] Virtual memory

A processor has 36-bit virtual addresses and 16 KB pages. Each page table entry is 8 bytes.

A) [2 points] What is the size of a flat (one-level) page table for one process?

B) [3 points] The system uses a two-level page table. Level 1 uses 10 bits of the address. Level 2 uses 12 bits. A program uses only one 64 MB region that starts at virtual address 0. What is the total size of its page tables?

C) [2 points] A different program uses 64 MB in two 32 MB regions. One region starts at virtual address 0. The other region ends at the top of the address space. What is the total size of its page tables?

D) [2 points] The data TLB is fully associative with 64 entries. What is the largest amount of memory that a program can access with no TLB miss (after the entries are loaded)?

E) [1 point] Each TLB entry also holds a process ID. What does this make unnecessary at a context switch?

---

## Problem 4. [20 points] Cache coherence

A shared-memory system has two processors, P0 and P1. Each has a direct-mapped data cache with four 16-byte blocks. The system uses the MESI protocol. All lines start in state I. Each part shows the state and tag of **row 0** in the two caches. Give the **shortest** sequence of accesses that produces that state from the start state. Write each access as "P0 Load 0x40" or "P1 Store 0x80". Then explain.

A) [3 points] P0: M, tag 1. P1: I, tag 1.

B) [3 points] P0: E, tag 2. P1: S, tag 1.

C) [3 points] P0: I, tag 1. P1: E, tag 2.

D) [4 points] P0: E, tag 1. P1: I, tag 1.

E) [3 points] This state cannot occur. Explain why. P0: E, tag 1. P1: S, tag 1.

F) [4 points] This state cannot occur. Explain why. P0: I, tag 1. P1: I, tag 2.

---

## Problem 5. [15 points] Barriers

A programmer writes this version of the sense-reversal barrier:

```
Line
1     locSens = !locSens;
2     tmp = cnt;
3     cnt = tmp + 1;
4     pthread_mutex_lock(cntlock);
5     if (cnt == tot) {
6       cnt = 0;
7       rel = locSens;
8     }
9     pthread_mutex_unlock(cntlock);
10    while (rel != locSens)
11      /* Wait */;
```

`locSens` and `tmp` are local in each thread. `cntlock`, `cnt`, `tot` and `rel` are shared. All variables start at zero (`cntlock` is correctly initialized).

A) [8 points] Show a sequentially consistent execution order for two threads (`tot` is 2) that leads to incorrect behavior. Write it as a sequence of `[Core: Line]` events, for example `[C1: L1] [C2: L1] [C1: L2] ...`.

B) [3 points] Explain what goes wrong.

C) [4 points] Lines 2 and 3 can be made correct with no lock, with the LL and SC instructions. Write the instruction sequence. R1 holds the address of `cnt`.

---

## Problem 6. [15 points] Storage

A 10,000 RPM disk drive has 4 platters, 200,000 tracks on each surface, 600 sectors on each track and 512 data bytes in each sector. The head moves at 200,000 cylinders per second. The disk controller has zero latency and the I/O bus has infinite bandwidth.

A) [2 points] What is the worst-case time to read one sector?

Answer: ______ microseconds. Show your work:

B) [2 points] What is the average rotational latency?

C) [3 points] Three of these drives are in a RAID 0 array, and the array is full. What is the best-case time to read all of its data?

Answer: ______ microseconds. Show your work:

D) [3 points] Four of these drives are in a RAID 5 array, and the array is full. What is the best-case time to read all of its data?

Answer: ______ microseconds. Show your work:

E) [2 points] Six of these drives are in a RAID 6 array. How many bytes of data can the array hold?

F) [3 points] A program changes one data block in a RAID 5 array. How many disk reads and how many disk writes does the array do? Which blocks? Why is RAID 5 better than RAID 4 for a workload with many small writes?
