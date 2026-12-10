# S16 - Many-Core: solutions

> Problems: `problems/P16-many-core.md`. Slide references are to lecture 16.

Numeric answers checked with a script: A8, A10, B1, B2, B3 (A, B, E, F), B4, C1, C2.

## Part A

**A1.** Each chip has its own set of pins and its own cooling. [s2]

**A2.** It is two copies of a single-core design on the same die. **The cores do not share a cache**: in the block diagram on the slide, each core has its own L2 cache, and the cores connect only at the system bus. [s3]

**A3.** (1) To prevent replication: more than one core accesses the same data, and a shared cache keeps one copy. (2) To prevent underutilization: some code needs more cache than other code. [s5]

**A4.** One core, its L1 and L2 caches, and a part of the LLC (L3). [s6]

**A5.** **False.** With static placement, the address of the block gives the tile number. The block can be in that tile only. "Any tile" is dynamic placement. [s6]

**A6.** With many coherent caches, the bus is a bottleneck. The chip uses a point-to-point network, often a mesh. [s7]

**A7.** The directory of a tile has no free entry. It replaces an entry and invalidates the L1 copies of that block. When the processor accesses the block again, it misses in L1. No other core wrote the block, so no data was communicated between cores. The miss occurs only because a directory entry was replaced. [s11]

**A8.** One pointer = log2(256) = 8 bits. Sparse: 3 × 8 = **24 bits**. Full: **256 bits**. [s12]

**A9.** **Chip 1.** On chip 2, the task uses one 2-wide core and the other core is idle. A 2-wide core is slower than a 3-wide core. This is the "performance degradation" case. [s14]

**A10.** 2 × 12 × 2 = **48 threads**. 2 × 12 = **24 cores**. [s18]

## Part B

### B1

Method: slide 16. Power for each core changes from 30 W to 15 W. [s16]

**A)** V_X^3 / V_Y^3 = 30 / 15 = 2. V_Y = V_X / (cube root of 2) = V_X / 1.26 = **0.794 V_X**.

**B)** Frequency is proportional to V. f_Y = 4.0 GHz / 1.26 = **3.17 GHz**.

For C, D and E: time = (serial part + parallel part / cores) × (4.0 / f). For design Y the factor 4.0 / f is 1.26.

**C)** F = 0.6.

- X: 0.4 + 0.6 / 4 = 0.4 + 0.15 = **0.55**.
- Y: (0.4 + 0.6 / 8) × 1.26 = 0.475 × 1.26 = **0.599**.
- **Design X is faster.** The serial part is large, and X has the faster cores.

**D)** F = 0.95.

- X: 0.05 + 0.95 / 4 = 0.05 + 0.2375 = **0.2875**.
- Y: (0.05 + 0.95 / 8) × 1.26 = 0.16875 × 1.26 = **0.213**.
- **Design Y is faster.** The parallel part is large, and Y has two times the cores.

**E)** In the serial part, one core is active. It runs at 4.0 GHz. In the parallel part, 8 cores are active. They run at 3.17 GHz.

- Serial part: 0.4.
- Parallel part: (0.6 / 8) × 1.26 = 0.075 × 1.26 = 0.0945.
- Time = 0.4 + 0.0945 = **0.495**.

This is better than design X (0.55) and better than design Y with a fixed clock (0.599). The lecture name is **"TurboBoost"**: when most cores are active, use the low clock. When few cores are active, use the high clock. [s17]

### B2

Method: lesson section 2.9. Full = N bits. Coarse = N / group size. Sparse = K × log2(N). [s12]

**A)** **64 bits.**

**B)** 64 / 4 = **16 bits** (one bit for each of the 16 groups).

**C)** One pointer = log2(64) = 6 bits. 3 × 6 = **18 bits**.

**D)** 6 × K < 64. K = 10 gives 60 bits. K = 11 gives 66 bits. **K = 10.**

**E)**

| Format | Tiles that get an invalidation (not tile 9) | Tiles of those with no copy |
|---|---|---|
| Full | **2** (tiles 10 and 40) | **0** |
| Coarse, groups of 4 | **7** (tiles 8, 10, 11, 40, 41, 42, 43) | **5** (tiles 8, 11, 41, 42, 43) |
| Sparse, K = 3 | **2** (tiles 10 and 40) | **0** |

Coarse: tile 9 and tile 10 are in group 2 (tiles 8 to 11). Tile 40 is in group 10 (tiles 40 to 43). The entry has the bits of group 2 and group 10 set. The message goes to the two groups and is broadcast to all 8 members. Tile 9 is the writer, so 7 other tiles get the message. Only tiles 10 and 40 have a copy.

Sparse: the three pointers hold 9, 10 and 40. The entry is exact, as the full entry is.

**F)**

- **Option 1:** the directory invalidates one of the three copies (for example the copy of tile 9). That pointer is now free, and it gets the value 20. Only three cores have the block at a time.
- **Option 2:** the entry changes to the coarse form. The bits of group 2 (tiles 9 and 10), group 5 (tile 20) and group 10 (tile 40) are set. All four cores keep their copies.

**Option 2 is better** for a table that 30 cores read. With Option 1, only 3 of the 30 cores can have a copy. Each read by a different core invalidates a copy, so the cores miss again and again. With Option 2, all 30 cores keep their copies. There is no write, so the group broadcasts of the coarse form are never necessary. [s12]

### B3

**A)** Offset = log2(64) = 6 bits. Tile number = log2(16) = 4 bits. Set in the tile = log2(2048) = 11 bits. Tag = 40 − 21 = 19 bits. [s6]

| Name of the part | Tag | Set in the tile | Tile number | Block offset |
|---|---|---|---|---|
| Bits used | 39 through **21** | **20** through **10** | **9** through **6** | **5** through 0 |

**B)** `0x12345ABCD0` = `0001 0010 0011 0100 0101 1010 1011 1100 1101 0000`.

1. Offset = bits 5-0 = `01 0000`.
2. Tile number = bits 9-6 = `0011` = **tile 3**.
3. Set in the tile = bits 20-10 = `110 1010 1111` = **0x6AF** (1711).
4. Tag = bits 39-21 = `000 1001 0001 1010 0010` = **0x91A2**.

**C)** [s6]

1. The core in tile 5 looks in the LLC part of its local tile (tile 5), and possibly in neighboring tiles. The block is not there.
2. The core asks the home tile (tile 2) where to look.
3. Tile 2 answers: the block is in tile 13.
4. The core gets the block from tile 13. The system can bring the block to tile 5, so that the next lookup is local.

**D)** Most data is found in the local tile. Then the lookup needs no message to a different tile. [s6]

**E)** [s11]

| Step | Access | L1 hit or miss? | Which L1 copy does the directory invalidate? | Directory of H after the step |
|---|---|---|---|---|
| 1 | Core 1 reads X | miss | none | X {1} |
| 2 | Core 2 writes Y | miss | none | X {1}, Y {2} |
| 3 | Core 3 reads Z | miss | **X in core 1** (the entry of X was created first) | Y {2}, Z {3} |
| 4 | Core 1 reads X | **miss** | **Y in core 2** | Z {3}, X {1} |
| 5 | Core 2 reads Y | **miss** | **Z in core 3** | X {1}, Y {2} |
| 6 | Core 3 reads X | miss | none (X has an entry: add core 3) | X {1, 3}, Y {2} |
| 7 | Core 1 reads X | hit | none | X {1, 3}, Y {2} |

**F)**

- **Steps 4 and 5** are the new kind of coherence miss. Core 1 had X and core 2 had Y. No other core wrote these blocks. The copies were invalidated only because the directory replaced their entries.
- **Step 4**: the copy of Y in core 2 is dirty (core 2 wrote Y in step 2). The directory asks for a write-back when it invalidates the copy.
- With 3 entries, the directory never replaces an entry. Steps 1, 2, 3 and 6 are first accesses and miss. Steps 4, 5 and 7 are hits. **4 misses** (in place of 6).

Step 6 is not the new kind of miss: core 3 never had X before.

### B4

**A)** 2 × 4 × 2 = **16 virtual CPUs**. 2 × 4 = **8 cores**. [s18]

**B)** 13 = 8 × 1 + 2 × 2 + 1. CPU13 is socket 1, core 2, thread 1. The other thread of that core is 8 + 4 + 0 = **CPU12**, in **socket 1**.

**C)** CPU0 and CPU1 are the two SMT threads of one core. The hardware executes A and B on that one core. They share its issue slots, its execution units and its caches. The other 7 cores are idle. [s19]

A better placement: **A on CPU0 and B on CPU2** (or B on a CPU of socket 1, for example CPU8). Each task then has a full core. The OS must know which virtual CPUs share a core, and fill empty cores first.

**D)** Placement of the OS: 0.65 + 0.65 = **1.3**. Better placement: 1.0 + 1.0 = **2.0**. The better placement gives 2.0 / 1.3 = 1.54 times the throughput.

**E)**

1. CPU0 to CPU11 are 6 cores (cores 0-3 of socket 0, cores 0-1 of socket 1), each with two tasks. Two cores are idle. Throughput = 6 × 2 × 0.65 = **7.8**.
2. Best placement: first one task on each of the 8 cores, then the 4 remaining tasks on the second threads of 4 cores. 4 cores have two tasks, 4 cores have one task. Throughput = 4 × 1.3 + 4 × 1.0 = **9.2**.

## Part C

### C1

**A)** T_X = (1 − F) + F / N. T_Y = 1.26 × ((1 − F) + F / (2N)).

**B)** N = 4:

1. T_X = 1 − F + F / 4 = 1 − 0.75 F.
2. T_Y = 1.26 × (1 − F + F / 8) = 1.26 × (1 − 0.875 F) = 1.26 − 1.1025 F.
3. Set them equal: 1 − 0.75 F = 1.26 − 1.1025 F.
4. 0.3525 F = 0.26.
5. **F\* = 0.738.**

For F > F\* **design Y is faster** (more cores help the large parallel part). For F < F\* design X is faster. Check with B1: F = 0.6 is below 0.738 (X faster), and F = 0.95 is above it (Y faster).

**C)** N = 16:

1. T_X = 1 − (15 / 16) F = 1 − 0.9375 F.
2. T_Y = 1.26 × (1 − (31 / 32) F) = 1.26 − 1.2206 F.
3. 0.2831 F = 0.26.
4. **F\* = 0.918.**

Trend: with more cores, the parallel part is already short on design X. More of the time is the serial part, and the serial part needs a fast clock. Thus "two times the cores at a lower clock" wins only for programs that are almost fully parallel. This is Amdahl's law again.

### C2

**A)** A pointer names one of 1024 tiles: log2(1024) = **10 bits**. 32 / 10 = 3.2, so **K = 3** (30 bits used).

**B)** 1024 / 32 = **32 tiles** in each group.

**C)** A full bit vector has **1024 bits**. The 32-bit entry is 1024 / 32 = **32 times smaller**.

**D)** Four sharers do not fit in 3 pointers. The entry is in the **coarse form**, with 4 group bits set. The invalidation goes to all members of 4 groups: 4 × 32 = 128 tiles. The writer is one of them. **127 tiles** get the message. 3 of them have a copy. **124 tiles have no copy.**

**E)** Follow the pointers (oldest first):

| Read by | Result | Pointers after |
|---|---|---|
| 1, 2, 3 (first round) | miss, miss, miss (first accesses) | 1, 2, 3 |
| 4 | miss. Invalidate the copy of core 1 | 2, 3, 4 |
| 1 | miss. Invalidate the copy of core 2 | 3, 4, 1 |
| 2 | miss. Invalidate the copy of core 3 | 4, 1, 2 |
| 3 | miss. Invalidate the copy of core 4 | 1, 2, 3 |
| 4 | miss. Invalidate the copy of core 1 | 2, 3, 4 |

**All 4 reads of each round are misses.** The core that reads next is always the core whose copy was invalidated most recently.

With Option 2, the entry changes to the coarse form when core 4 reads the first time. All four cores keep their copies. After the first round, **no read is a miss**. This is the reason for the slide statement: Option 1 is "bad for widely shared data". [s12]
