# S11 - Caching and Memory Technology: solutions

Numeric answers checked with a script: A10, B1, B2, B3, B4, B5, B6, C1, C2

> Problems: `problems/P11-memory.md`. Lesson: `lessons/L11-memory.md`. Rules: `01-CONVENTIONS.md`.
> Slide references such as `[s13]` are to the Lecture 11 slides.
> The DRAM answers (A10, B5, B6, C2) use the timing model that the problem file states. The slides give no model. If an exam gives a different rule, use the rule of the exam.

## Part A

**A1.** [s3]

- **Compulsory:** the first access to a block. Each cache has these misses.
- **Capacity:** the cache is too small. An infinite cache does not have these misses.
- **Conflict:** the associativity is too low. A fully associative cache of the same size does not have these misses.

**A2.** **True.** A conflict miss is a miss that does not occur in a fully associative cache of the same size. In a fully associative cache, a block can go in any line, so two blocks never compete for one set. [s3]

**A3.** A victim cache holds the blocks that the main cache replaced a short time ago. It helps with **conflict misses**. A miss on one of those blocks gets the block fast from the victim cache. [s4]

**A4.** [s5]

- Decrease: one miss brings in more nearby bytes. If the program has spatial locality, the next accesses are hits.
- Increase: the cache has 8 times fewer lines. This gives more capacity misses and conflict misses. (The graph on s5 shows the increase for small caches. The reason is not written on the slide.)

**A5.** **The inner loop over the second index.** In C, the last index changes first in memory. `m[r][c]` and `m[r][c+1]` are next to each other. `m[r][c]` and `m[r+1][c]` are 300 elements apart. [s8]

**A6.** [s10]

- Hit under miss: the cache permits hits while one miss is in progress. A second miss must wait.
- Miss under miss: the cache permits hits and more misses while other misses are in progress. The memory system must permit more than one pending request.

**A7.** Cache pollution: a prefetched block that the program does not use replaced other, useful data in the cache. A **prefetch buffer** decreases it: prefetched blocks go into a small separate buffer and move to the cache only when the program accesses them. [s13]

**A8.** **False.** A non-binding prefetch is a non-faulting cache prefetch. If the address is bad, it becomes a NOP. [s14]

**A9.** The read moves the charge of the cell capacitor onto the bitline. After the read, the cell holds a voltage near one half of Vdd, so the stored value is gone. The values are in the row buffer, and the chip writes them back into the cells. [s23, s24]

**A10.**

1. New row = RAS delay + CAS delay + data = 2 + 2 + 1.
2. Open row = CAS delay + data = 2 + 1.

**New row: 5 bus cycles. Open row: 3 bus cycles.**

## Part B

### B1. The 3 Cs

**A)**

1. Lines = 64 / 16 = 4. Sets = 4 / 2 = 2.
2. Offset = log2(16) = 4 bits. Index = log2(2) = 1 bit. Tag = 8 − 5 = 3 bits.

| Name of the part | **tag** | **index** | **offset** |
|---|---|---|---|
| Bits used | 7 through **5** | **4** through **4** | **3** through 0 |

**B)** Method:

1. Block = address / 16 (remove the last hex digit). Set = block mod 2. Even blocks go to set 0. Odd blocks go to set 1.
2. Trace the real cache: two lists (one for each set), each with a maximum of 2 blocks, in LRU order.
3. Trace the fully associative cache: one list with a maximum of 4 blocks, in LRU order.
4. Keep a list of all blocks seen.
5. For each miss of the real cache: not seen before = compulsory. Seen before and a miss in the fully associative cache = capacity. Seen before and a hit in the fully associative cache = conflict.

| # | Address | Block | Set | Hit in this cache? | Hit in the fully associative cache? | Type of miss |
|---|---|---|---|---|---|---|
| 1 | 0x04 | 0 | 0 | miss | miss | **compulsory** |
| 2 | 0x28 | 2 | 0 | miss | miss | **compulsory** |
| 3 | 0x40 | 4 | 0 | miss | miss | **compulsory** |
| 4 | 0x0C | 0 | 0 | miss | hit | **conflict** |
| 5 | 0x1F | 1 | 1 | miss | miss | **compulsory** |
| 6 | 0x20 | 2 | 0 | miss | hit | **conflict** |
| 7 | 0x34 | 3 | 1 | miss | miss | **compulsory** |
| 8 | 0x60 | 6 | 0 | miss | miss | **compulsory** |
| 9 | 0x08 | 0 | 0 | miss | miss | **capacity** |
| 10 | 0x44 | 4 | 0 | miss | miss | **capacity** |
| 11 | 0x3C | 3 | 1 | **hit** | hit | (hit) |
| 12 | 0x6C | 6 | 0 | miss | hit | **conflict** |

**11 misses: 6 compulsory, 2 capacity, 3 conflict. 1 hit.**

The state of the three caches after each access (LRU first):

| # | Block | Real cache, set 0 | Real cache, set 1 | Fully associative cache |
|---|---|---|---|---|
| 1 | 0 | 0 | | 0 |
| 2 | 2 | 0, 2 | | 0, 2 |
| 3 | 4 | 2, 4 (0 goes out) | | 0, 2, 4 |
| 4 | 0 | 4, 0 (2 goes out) | | 2, 4, 0 |
| 5 | 1 | 4, 0 | 1 | 2, 4, 0, 1 |
| 6 | 2 | 0, 2 (4 goes out) | 1 | 4, 0, 1, 2 |
| 7 | 3 | 0, 2 | 1, 3 | 0, 1, 2, 3 (4 goes out) |
| 8 | 6 | 2, 6 (0 goes out) | 1, 3 | 1, 2, 3, 6 (0 goes out) |
| 9 | 0 | 6, 0 (2 goes out) | 1, 3 | 2, 3, 6, 0 (1 goes out) |
| 10 | 4 | 0, 4 (6 goes out) | 1, 3 | 3, 6, 0, 4 (2 goes out) |
| 11 | 3 | 0, 4 | 1, 3 | 6, 0, 4, 3 |
| 12 | 6 | 4, 6 (0 goes out) | 1, 3 | 0, 4, 3, 6 |

Points to see:

- Accesses 4, 6 and 12: the block is still in the fully associative cache. The real cache lost it because too many even blocks compete for the 2 lines of set 0. The cause is the placement rule. These are conflict misses.
- Accesses 9 and 10: the trace has 6 different blocks and the cache has 4 lines. The fully associative cache also lost these blocks. These are capacity misses.

**C)**

- (i) The fully associative cache misses on accesses 1, 2, 3, 5, 7, 8, 9, 10: **8 misses** (the compulsory and the capacity misses).
- (ii) An infinite cache misses only on the first access to each block: **6 misses** (the compulsory misses).
- To remove the conflict misses: **increase the associativity** (4-way is fully associative for this cache) [s6], or add a **victim cache** [s4].

### B2. Victim cache

**A)** Blocks 2, 6, 10 and 14 go to L1 line 2. Block 3 goes to line 3.

| # | Block | L1 line | Result | L1 line 2 / line 3 after the access | Victim cache after the access (oldest first) |
|---|---|---|---|---|---|
| 1 | 2 | 2 | memory | 2 / empty | empty |
| 2 | 6 | 2 | memory | 6 / empty | 2 |
| 3 | 2 | 2 | **victim hit** | 2 / empty | 6 |
| 4 | 3 | 3 | memory | 2 / 3 | 6 |
| 5 | 6 | 2 | **victim hit** | 6 / 3 | 2 |
| 6 | 6 | 2 | **L1 hit** | 6 / 3 | 2 |
| 7 | 10 | 2 | memory | 10 / 3 | 2, 6 |
| 8 | 3 | 3 | **L1 hit** | 10 / 3 | 2, 6 |
| 9 | 2 | 2 | **victim hit** | 2 / 3 | 6, 10 |
| 10 | 14 | 2 | memory (6 goes out of the victim cache) | 14 / 3 | 10, 2 |
| 11 | 6 | 2 | memory (10 goes out of the victim cache) | 6 / 3 | 2, 14 |
| 12 | 10 | 2 | memory (2 goes out of the victim cache) | 10 / 3 | 14, 6 |

**2 L1 hits, 3 victim hits, 7 accesses to memory.**

**B)** With the victim cache: **7** accesses go to memory. Without it, each victim hit is also a memory access: 7 + 3 = **10**.

**C)**

1. With the victim cache: 2 × 1 + 3 × 3 + 7 × 53 = 2 + 9 + 371 = **382 cycles**.
2. Without the victim cache: 2 × 1 + 10 × 51 = 2 + 510 = **512 cycles**.

**D)** Four blocks (2, 6, 10, 14) now want L1 line 2. The L1 line and the 2 victim entries hold only three of them. When block 14 arrives (access 10), the oldest victim entry (block 6) goes out. Access 11 needs exactly that block. Its arrival pushes out block 10, and access 12 needs block 10. A victim cache helps only if the number of competing blocks is not larger than 1 + the number of victim entries. [s4: the slide example uses 16 victim lines]

### B3. Loop interchange

**A)**

1. Elements in one block = 64 / 8 = **8**.
2. One row = 16 elements × 8 bytes = 128 bytes = **2 blocks**.
3. Array = 64 rows × 2 blocks = **128 blocks** (8192 bytes = 8 KB). The array starts on a block border (`0x40000` is a multiple of 64).

**B)**

1. The inner loop changes `i`. Two accesses in sequence are one row apart (128 bytes). They are in different blocks.
2. The loop comes back to the same block (`a[i][j+1]`) after 63 accesses to other blocks.
3. The cache has 2048 / 64 = 32 lines. It cannot hold 64 blocks. The block is gone when the loop comes back.

**Each access is a miss: 64 × 16 = 1024 misses.**

**C)**

```
for (i = 0; i < 64; i++)
  for (j = 0; j < 16; j++)
    sum = sum + a[i][j];
```

The accesses now go through memory in address order. The first access to each block is a miss, and the next 7 accesses are hits. **Misses = 128** (one for each block). [s8]

**D)**

1. The 16 KB cache has 16384 / 64 = 256 lines in 128 sets.
2. The array has 128 blocks in sequence. Each block goes to a different set. All of the array fits in the cache at the same time. Nothing is replaced.
3. Thus only the first access to each block is a miss. For `j` = 0, the loop touches the first block of each row: 64 misses. For `j` = 1 to 7: hits. For `j` = 8, the loop touches the second block of each row: 64 misses. For `j` = 9 to 15: hits.

**Misses = 128.** With a cache that holds the full array, the loop order does not change the number of misses. Loop interchange is important when the data is larger than the cache.

### B4. Which design is better?

**A)** AMAT = 1 + 0.08 × 60 = **5.8 cycles**.

**B)**

- Option V: each L1 miss costs the check (2 cycles). One half of the misses also cost 60 cycles. Miss cost = 2 + 0.50 × 60 = 32 cycles. AMAT = 1 + 0.08 × 32 = **3.56 cycles**.
- Option W: AMAT = 1.2 + 0.05 × 60 = **4.2 cycles**.
- Option P: average penalty of the accesses that were misses = 0.40 × 0 + 0.20 × 20 + 0.40 × 60 = 28 cycles. AMAT = 1 + 0.08 × 28 = **3.24 cycles**.

**C)** **Option P (the prefetcher) is the best.** Speedup = 5.8 / 3.24 = **1.79**.

(For comparison: option V gives 5.8 / 3.56 = 1.63. Option W gives 5.8 / 4.2 = 1.38.)

**D)** Two of these reasons: [s12, s13, s16]

- **Cache pollution:** some prefetched blocks are not used. They replace useful lines, and this causes new misses. The calculation assumes that the miss rate does not increase.
- **Contention for memory bandwidth:** the prefetches use the memory at the same time as the normal misses. The normal misses can get slower. The calculation assumes that the 60-cycle penalty does not increase.
- The prefetcher works only when the misses have a pattern that its algorithm can predict. The fractions are different for each program.

### B5. DRAM latency

**A)**

1. CPU cycles for each bus cycle = 3.2 GHz / 400 MHz = **8**.
2. New row = 5 + 2 + 1 = **8 bus cycles**.
3. Open row = 2 + 1 = **3 bus cycles**.

**B)**

| Access | P0 | P1 | Q0 | P1 | Q2 | Q3 | R0 | P2 | R1 | R0 | Q0 | R3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Row | new | same | new | new | new | same | new | new | new | same | new | new |
| Bus cycles | 8 | 3 | 8 | 8 | 8 | 3 | 8 | 8 | 8 | 3 | 8 | 8 |

9 accesses to a new row and 3 accesses to the open row: 9 × 8 + 3 × 3 = **81 bus cycles** = 81 × 8 = **648 CPU cycles**.

**C)** With DDR, one data transfer takes 0.5 bus cycle. The RAS delay and the CAS delay do not change. [s27]

1. New row = 5 + 2 + 0.5 = 7.5 bus cycles. Open row = 2 + 0.5 = 2.5 bus cycles.
2. Total = 9 × 7.5 + 3 × 2.5 = 67.5 + 7.5 = 75 bus cycles.

**75 bus cycles = 600 CPU cycles.**

**D)** All accesses are reads, so there are no dependences. The controller puts the accesses of each row together: [s30]

```
P0 P1 P1 P2 | Q0 Q2 Q3 Q0 | R0 R1 R0 R3
```

3 accesses to a new row and 9 accesses to the open row: 3 × 8 + 9 × 3 = 51 bus cycles.

**51 bus cycles = 408 CPU cycles.** (A different order of the three groups, or a different order inside a group, gives the same time.)

**E)** P1, Q0 and R0 each occur two times. The controller does each of them one time: 12 − 3 = **9 accesses** (`P0 P1 P2 | Q0 Q2 Q3 | R0 R1 R3`).

3 accesses to a new row and 6 accesses to the open row: 3 × 8 + 6 × 3 = 42 bus cycles.

**42 bus cycles = 336 CPU cycles.**

### B6. Memory reference scheduling

**A)** A dependence exists between two requests to the same address if at least one of them is a write. [s31]

| Pair | Address | Type |
|---|---|---|
| 1 and 4 | A1 | **WAR** (write 4 is after read 1) |
| 3 and 4 | A1 | **WAR** (write 4 is after read 3) |
| 4 and 7 | A1 | **RAW** (read 7 is after write 4) |
| 2 and 5 | B0 | **RAW** (read 5 is after write 2) |
| 5 and 8 | B0 | **WAR** (write 8 is after read 5) |
| 2 and 8 | B0 | **WAW** (write 8 is after write 2) |

Requests 1 and 3 are two reads of the same address. Two reads have no dependence. Request 6 (C2) has no dependence.

**B)** New row = 4 + 3 + 1 = 8 bus cycles. Open row = 3 + 1 = 4 bus cycles.

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Request | R A1 | W B0 | R A1 | W A1 | R B0 | R C2 | R A1 | W B0 |
| Row | new | new | new | same | new | new | new | new |
| Bus cycles | 8 | 8 | 8 | 4 | 8 | 8 | 8 | 8 |

7 × 8 + 1 × 4 = **60 bus cycles**.

**C)** Put the requests of each row together. Keep the old order inside each row. Two requests to the same address are always in the same row, so all dependences stay in their old order.

```
1: R A1   3: R A1   4: W A1   7: R A1  |  2: W B0   5: R B0   8: W B0  |  6: R C2
```

3 accesses to a new row and 5 accesses to the open row: 3 × 8 + 5 × 4 = **44 bus cycles**.

(The three groups can be in a different order. Requests 1 and 3 can change places. No other change inside a group is permitted.)

**D)** The controller can coalesce **requests 1 and 3**: they are two reads of A1 with no write to A1 between them. They get the same value. Then there are 7 accesses: 3 × 8 + 4 × 4 = 40 bus cycles.

**It cannot coalesce request 7 with request 1.** Write 4 is between them. Request 1 must get the old value (WAR with write 4). Request 7 must get the new value (RAW with write 4). The two reads get different values.

It also cannot coalesce the two writes 2 and 8, because read 5 is between them and must get the value of write 2.

**E)** The processor removes WAR and WAW dependences between registers with register renaming: each new value gets a new place, so an old value is not overwritten. The memory controller has no "memory renaming". Each address has one place in memory. If a later write goes first, an earlier read gets the wrong value (WAR), or the wrong write stays in memory (WAW). Thus the controller must keep all three types. [s31]

## Part C

### C1. Conflicts in loops

**Part 1.**

**A)** **The student is not correct. The loop has 1024 misses.**

1. The cache has 64 lines in 32 sets (2 lines in each set).
2. Each row of the array is 2 blocks. For `j` = 0 to 7, the loop touches only the first block of each row. These are the blocks with even numbers (block number = address / 64; the first block of row `i` is 4096 + 2`i`).
3. Set = block number mod 32. Even block numbers go only to the 16 even sets.
4. Thus 64 blocks compete for 16 sets × 2 lines = 32 lines. In each set, 4 blocks take turns in 2 lines.
5. With LRU, each block is replaced before the loop comes back to it. Each access is a miss.
6. For `j` = 8 to 15, the same occurs with the odd blocks in the odd sets.

The number of lines is sufficient. The number of lines in the necessary sets is not.

**B)**

- 4 KB cache: a fully associative cache with 64 lines holds all 64 blocks of one pass. It has only 128 misses (64 at `j` = 0 and 64 at `j` = 8). Thus: **128 compulsory misses and 896 conflict misses.**
- 2 KB cache (problem B3 B): a fully associative cache with 32 lines cannot hold 64 blocks. It also misses on each access. Thus: **128 compulsory misses and 896 capacity misses.**

The number of misses is the same (1024), but the cause is different. For the 4 KB cache, higher associativity or a victim cache can help. For the 2 KB cache, only a larger cache (or loop interchange) helps. Loop interchange removes all 896 non-compulsory misses in the two cases.

**Part 2.**

**C)** The cache has 4096 / 32 = 128 lines. Line = (address / 32) mod 128. Two addresses whose difference is a multiple of the cache size (4096 bytes) use the same line. The address of `b[i]` − the address of `a[i]` = `0x12000` − `0x10000` = `0x2000` = 8192 = 2 × 4096. Thus `a[i]` and `b[i]` always use the same line.

**D)** One block holds 32 / 4 = 8 elements. Each array is 4096 bytes = 128 blocks.

Iteration with `i` mod 8 = 0 (the first element of a new block):

1. Load `a[i]`: miss (new block).
2. Load `b[i]`: miss. It replaces the block of `a`.
3. Store `a[i]`: miss. It replaces the block of `b`.

Each other iteration:

1. Load `a[i]`: **hit**. The store of the iteration before left the block of `a` in the line.
2. Load `b[i]`: miss. It replaces the block of `a`.
3. Store `a[i]`: miss. It replaces the block of `b`.

Misses = 128 × 3 + 896 × 2 = 384 + 1792 = **2176 misses** (and 896 hits).

**E)** There are 128 + 128 = 256 different blocks. **256 misses are compulsory.** The other 2176 − 256 = **1920 misses are conflict misses**: a fully associative cache with 128 lines keeps the two current blocks at the same time.

**F)** With 2 lines in each set, the current block of `a` and the current block of `b` are in the cache together. Only the first access to each block is a miss. **256 misses.**

**G)** The block that goes out of the L1 line is always the block that the next miss needs. The 1-entry victim cache holds it. All 1920 conflict misses become victim hits. **256 accesses go to memory.** This is the thrashing case that s4 describes: "popular" blocks that want the same entry.

### C2. DRAM latency and AMAT

1 bus cycle = 2 GHz / 200 MHz = 10 CPU cycles.

**A)**

1. Open row = 3 + 1 = 4 bus cycles. New row = 4 + 3 + 1 = 8 bus cycles.
2. Average = 0.60 × 4 + 0.40 × 8 = 5.6 bus cycles = **56 CPU cycles**.
3. Miss penalty of L1 = 10 + 0.20 × 56 = 21.2 CPU cycles.
4. AMAT = 1 + 0.05 × 21.2 = **2.06 CPU cycles**.

**B)**

1. Average = 0.90 × 4 + 0.10 × 8 = 4.4 bus cycles = **44 CPU cycles**.
2. Miss penalty of L1 = 10 + 0.20 × 44 = 18.8 CPU cycles.
3. AMAT = 1 + 0.05 × 18.8 = **1.94 CPU cycles**.

**C)** One block = 64 / 8 = 8 data transfers (a burst of 8).

SDRAM: 8 transfers = 8 bus cycles.

1. Open row = 3 + 8 = 11 bus cycles. New row = 4 + 3 + 8 = 15 bus cycles.
2. Average = 0.60 × 11 + 0.40 × 15 = 12.6 bus cycles = **126 CPU cycles**.
3. AMAT = 1 + 0.05 × (10 + 0.20 × 126) = 1 + 0.05 × 35.2 = **2.76 CPU cycles**.

DDR: 8 transfers = 4 bus cycles.

1. Open row = 3 + 4 = 7 bus cycles. New row = 4 + 3 + 4 = 11 bus cycles.
2. Average = 0.60 × 7 + 0.40 × 11 = 8.6 bus cycles = **86 CPU cycles**.
3. AMAT = 1 + 0.05 × (10 + 0.20 × 86) = 1 + 0.05 × 27.2 = **2.36 CPU cycles**.

**D)** **DDR helps more in case C.**

- Case A with DDR: open row = 3.5, new row = 7.5 bus cycles. Average = 0.60 × 3.5 + 0.40 × 7.5 = 5.1 bus cycles = 51 CPU cycles. DDR saves 5 of 56 CPU cycles (9%).
- Case C: DDR saves 40 of 126 CPU cycles (32%).

DDR makes only the data transfer faster. The command frequency does not change, so the RAS delay and the CAS delay stay the same [s27]. With one data item for each access, the transfer is a small part of the time. With a burst of 8 items, the transfer is the largest part.
