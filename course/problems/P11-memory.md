# P11 - Caching and Memory Technology: practice problems
> Solutions: `solutions/S11-memory.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

**DRAM timing model for this file.** The slides give no rule for these calculations. All DRAM problems in this file use the model of lesson L11, section 2.15:

- In "A0", the letter is the row and the digit is the column.
- The memory keeps one row open. At the start, no row is open. The memory does one access at a time.
- An access to a row that is not open costs RAS delay + CAS delay + data transfer.
- An access to the open row costs CAS delay + data transfer.
- The delays are in bus cycles. One data transfer takes 1 bus cycle with SDRAM and 0.5 bus cycle with DDR.
- A write costs the same as a read.

## Part A: quick checks (about 1-2 minutes each)

A1. Name the 3 Cs. Give the cause of each type of miss.

A2. True or false, with a reason: "A fully associative cache has no conflict misses."

A3. What does a victim cache hold? Which type of miss does it help?

A4. A cache has a fixed size. The block size increases from 32 bytes to 256 bytes. Give one reason why the miss rate can decrease and one reason why it can increase.

A5. A C program has `double m[200][300];`. Which loop order gives better spatial locality: the inner loop over the first index, or the inner loop over the second index? Why?

A6. What is the difference between "hit under miss" and "miss under miss"?

A7. Define cache pollution. Which structure decreases it?

A8. True or false, with a reason: "A non-binding prefetch with a bad address causes an exception."

A9. Why is a DRAM read "destructive"? What does the chip do after each read?

A10. Use the DRAM model above. SDRAM, RAS delay = 2, CAS delay = 2. How many bus cycles does an access to a new row take? An access to the open row?

## Part B: exam-style problems

### B1. [15 points, 12 minutes] The 3 Cs

A 64-byte, 2-way set-associative cache has 16-byte blocks and LRU replacement. Addresses are 8 bits. The cache starts empty. The processor does loads from these addresses, in this order:

`0x04, 0x28, 0x40, 0x0C, 0x1F, 0x20, 0x34, 0x60, 0x08, 0x44, 0x3C, 0x6C`

A) [3 points] How is the address broken down for the cache access?

| Name of the part | ?? | ?? | ?? |
|---|---|---|---|
| Bits used | 7 through ?? | ?? through ?? | ?? through 0 |

B) [9 points] Fill in the table. The "block" is the address divided by 16. The fully associative cache has the same size (4 lines) and LRU replacement. The type is compulsory, capacity or conflict.

| # | Address | Block | Set | Hit in this cache? | Hit in the fully associative cache? | Type of miss |
|---|---|---|---|---|---|---|
| 1 | 0x04 | | | | | |
| 2 | 0x28 | | | | | |
| 3 | 0x40 | | | | | |
| 4 | 0x0C | | | | | |
| 5 | 0x1F | | | | | |
| 6 | 0x20 | | | | | |
| 7 | 0x34 | | | | | |
| 8 | 0x60 | | | | | |
| 9 | 0x08 | | | | | |
| 10 | 0x44 | | | | | |
| 11 | 0x3C | | | | | |
| 12 | 0x6C | | | | | |

C) [3 points] How many misses does this trace have in (i) a fully associative cache of the same size, (ii) an infinite cache? Name one change to the cache that removes the conflict misses.

### B2. [15 points, 12 minutes] Victim cache

A direct-mapped L1 cache has 4 lines. Line number = block address mod 4. The L1 cache has a fully associative victim cache with 2 entries. Both start empty. The rules are:

- On an L1 miss, the processor looks in the victim cache.
- Victim hit: the requested block moves to its L1 line. The block that was in that L1 line moves to the victim cache.
- Victim miss: the block comes from memory into its L1 line. The block that was in that L1 line (if there was one) moves to the victim cache. If the victim cache is full, the block that entered it the longest time ago goes out.

The block addresses of the trace are: `2, 6, 2, 3, 6, 6, 10, 3, 2, 14, 6, 10`.

A) [9 points] Fill in the table. Result = "L1 hit", "victim hit" or "memory".

| # | Block | L1 line | Result | Victim cache after the access (oldest first) |
|---|---|---|---|---|
| 1 | 2 | | | |
| 2 | 6 | | | |
| 3 | 2 | | | |
| 4 | 3 | | | |
| 5 | 6 | | | |
| 6 | 6 | | | |
| 7 | 10 | | | |
| 8 | 3 | | | |
| 9 | 2 | | | |
| 10 | 14 | | | |
| 11 | 6 | | | |
| 12 | 10 | | | |

B) [2 points] How many accesses go to memory with the victim cache? How many go to memory without it?

C) [2 points] An L1 hit takes 1 cycle. An L1 miss with a victim hit takes 3 cycles in total. An L1 miss that goes to memory takes 53 cycles in total with the victim cache, and 51 cycles in total without the victim cache. Calculate the total time of the trace with and without the victim cache.

D) [2 points] Blocks 6 and 10 were in the caches before. Why do accesses 11 and 12 go to memory, although there is a victim cache? Explain:

### B3. [12 points, 10 minutes] Loop interchange

```
double a[64][16];         // 8-byte elements, the array starts at address 0x40000
for (j = 0; j < 16; j++)
  for (i = 0; i < 64; i++)
    sum = sum + a[i][j];
```

The data cache is 2 KB, 2-way set-associative, with 64-byte blocks and LRU replacement. It starts empty. `sum`, `i` and `j` are in registers.

A) [3 points] How many elements are in one block? How many blocks is one row of the array? How many blocks is the full array?

B) [3 points] How many cache misses does the loop have as written? Explain:

C) [3 points] Write the loop after loop interchange. How many cache misses does it have?

D) [3 points] The cache changes to 16 KB (2-way, 64-byte blocks). The loop is the original loop (not interchanged). How many cache misses does it have? Explain:

### B4. [12 points, 10 minutes] Which design is better?

A processor has a direct-mapped L1 data cache. The hit time is 1 cycle. The miss rate is 8%. The miss penalty is 60 cycles. The designers have three options.

- **Option V (victim cache):** add a victim cache to the direct-mapped cache. Each L1 miss first checks the victim cache. The check takes 2 cycles. 50% of the L1 misses are victim hits and are complete after the check. The other L1 misses continue to memory and take the 60 cycles in addition to the check.
- **Option W (2-way cache):** change the cache to 2-way set-associative. The hit time becomes 1.2 cycles. The miss rate becomes 5%.
- **Option P (hardware prefetcher):** add a prefetcher to the direct-mapped cache. Without the prefetcher, 8% of the accesses are misses. With the prefetcher, 40% of these accesses become hits (no penalty), 20% become partial misses with a penalty of 20 cycles, and 40% stay full misses with a penalty of 60 cycles.

A) [2 points] Calculate the AMAT of the original design.

B) [6 points] Calculate the AMAT of each option.

C) [2 points] Which option is the best? Give its speedup of memory access time over the original design.

D) [2 points] Give two reasons why the real gain of the prefetcher can be smaller than this calculation shows. Explain:

### B5. [15 points, 12 minutes] DRAM latency

A system has a 400 MHz memory bus and a 3.2 GHz processor. The memory has RAS delay = 5 and CAS delay = 2. Use the DRAM model at the top of this file. All accesses are reads. All are in the queue of the memory controller at the start:

`P0, P1, Q0, P1, Q2, Q3, R0, P2, R1, R0, Q0, R3`

A) [2 points] How many CPU cycles is one bus cycle? How many bus cycles does an access to a new row take with SDRAM? An access to the open row?

B) [4 points] The memory is SDRAM and it does the accesses in the given order. How long does the sequence take, in bus cycles and in CPU cycles?

C) [3 points] The memory is DDR and it does the accesses in the given order. How long does the sequence take, in CPU cycles?

D) [4 points] The memory is SDRAM. The memory controller changes the order to get the minimum number of row accesses. It does not coalesce. Give the new order. How long does the sequence take, in CPU cycles?

E) [2 points] The controller also coalesces accesses to the same address. How many accesses does it do? How long does the sequence take, in CPU cycles (SDRAM)?

### B6. [12 points, 10 minutes] Memory reference scheduling

The queue of a memory controller holds these requests. Request 1 is the oldest. R = read, W = write. The memory is SDRAM with RAS delay = 4 and CAS delay = 3. Use the DRAM model at the top of this file.

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Request | R A1 | W B0 | R A1 | W A1 | R B0 | R C2 | R A1 | W B0 |

A) [3 points] List each pair of requests that has a dependence. Give the type (RAW, WAW or WAR) of each one.

B) [2 points] How many bus cycles do the 8 requests take in the given order?

C) [3 points] Give an order that has the minimum number of row accesses and keeps all dependences. How many bus cycles does it take?

D) [2 points] Which requests can the controller coalesce into one access? Can it coalesce request 7 with request 1? Explain:

E) [2 points] An out-of-order processor does not have to keep WAR and WAW dependences between registers. Why must the memory controller keep them? Explain:

## Part C: challenge

### C1. Conflicts in loops

**Part 1.** Use the array and the original loop (not interchanged) of problem B3. The cache is now 4 KB, 2-way set-associative, with 64-byte blocks and LRU replacement.

A) The cache has 64 lines. The inner loop touches 64 different blocks. A student says: "All 64 blocks fit in the cache, so only the first pass of the inner loop has misses." Is the student correct? How many misses does the loop have?

B) Classify the misses of this loop (compulsory, capacity, conflict). Then classify the misses of the loop with the 2 KB cache of problem B3 B. Explain the difference.

**Part 2.**

```
int a[1024], b[1024];     // 4-byte elements. a starts at 0x10000, b starts at 0x12000
for (i = 0; i < 1024; i++)
  a[i] = a[i] + b[i];     // load a[i], load b[i], store a[i]
```

The data cache is 4 KB, direct-mapped, with 32-byte blocks. It starts empty. Each iteration does three accesses in this order: load `a[i]`, load `b[i]`, store `a[i]`.

C) Show that `a[i]` and `b[i]` always use the same cache line.

D) How many of the 3072 accesses are misses? Give the pattern of hits and misses in one iteration.

E) How many of the misses are compulsory? What type are the other misses?

F) How many misses does the loop have if the cache is 2-way set-associative (4 KB, 32-byte blocks, LRU)?

G) The direct-mapped cache gets a victim cache with 1 entry (rules of problem B2). How many accesses go to memory?

### C2. DRAM latency and AMAT

A 2 GHz processor has two cache levels and a 200 MHz memory bus.

- L1: hit time 1 CPU cycle, miss rate 5%.
- L2: hit time 10 CPU cycles, local miss rate 20%.
- Memory: SDRAM, RAS delay = 4, CAS delay = 3. Use the DRAM model at the top of this file.

A) Each memory access transfers one data item. 60% of the memory accesses go to the open row. Calculate the average memory latency in CPU cycles. Then calculate the AMAT.

B) A scheduler in the memory controller increases the fraction of open-row accesses to 90%. Calculate the new average memory latency and the new AMAT.

C) Now use a better model of the data transfer. Each memory access transfers one 64-byte cache block. One data transfer moves 8 bytes. 60% of the memory accesses go to the open row. Calculate the average memory latency in CPU cycles and the AMAT for SDRAM. Then do the same for DDR.

D) In which of the cases A and C does DDR help more? Explain why.
