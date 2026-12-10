# P16 - Many-Core: practice problems

> Solutions: `solutions/S16-many-core.md`. Rules: `01-CONVENTIONS.md`, sections 2 and 6.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.
> The cube root of 2 is 1.26. Use this value in all problems.

## Part A: quick checks (about 1-2 minutes each)

A1. A motherboard has four sockets with one single-core chip in each socket. Why are power delivery and heat removal "not too bad" in this machine?

A2. What is an early dual-core chip, in one sentence? Do its two cores share a cache?

A3. A many-core chip has a large last-level cache (LLC). Give the two reasons why this cache is shared.

A4. What does one tile contain?

A5. True or false, with a reason: "With static placement in a distributed LLC, a block can be in any tile."

A6. Why does a many-core chip not use a bus to connect its coherent caches? What does it use?

A7. A partial directory causes a new kind of coherence miss. Which event causes it? Why does the slide say that "there was no real communication"?

A8. A chip has 256 cores. How many bits identify the sharers in a sparse directory entry with K = 3 pointers? How many in a full bit vector?

A9. A program is one task (not parallel). Chip 1 has one 3-wide core. Chip 2 has two 2-wide cores. Which chip is faster for this program? Explain.

A10. A machine has 2 sockets, 12 cores in each socket and 2-way SMT in each core. How many threads can execute at the same time? How many actual cores does it have?

## Part B: exam-style problems

### B1. [12 points, 12 minutes] Power, frequency and the number of cores

A chip has a power budget of 120 W. Two designs use the same core.

- Design X: 4 cores. Each core uses 30 W at 4.0 GHz.
- Design Y: 8 cores. Each core uses 15 W.

Use these relations: power is proportional to V^3, and frequency is proportional to V. The performance of a core is proportional to its frequency.

A) [2 points] What is the supply voltage of design Y, as a fraction of the supply voltage of design X?

B) [2 points] What is the clock frequency of design Y?

For parts C, D and E use this model. A workload takes time 1 on **one** core at 4.0 GHz. A fraction F of that time is parallel, with ideal speedup on all cores of the chip. The other part is serial and uses one core.

C) [3 points] Workload 1 has F = 0.6. Calculate its time on design X and on design Y. Which design is faster?

D) [3 points] Workload 2 has F = 0.95. Calculate its time on design X and on design Y. Which design is faster?

E) [2 points] Design Y gets a new feature: when 4 or fewer cores are active, the active cores run at 4.0 GHz. When more than 4 cores are active, all cores run at the frequency of part B. Calculate the time of workload 1 on this chip. Which name does the lecture give to this idea?

### B2. [12 points, 12 minutes] Directory entry formats

A many-core chip has 64 tiles, numbered 0 to 63. Each tile has one core. In this problem, count only the bits of a directory entry that identify the sharers. Do not count the tag, the dirty bit or other state. A pointer holds one tile number. Do not count bits that show if a pointer is in use.

A) [1 point] How many bits does a full entry have (one bit for each core)?

B) [2 points] A coarse directory uses groups of 4 tiles. Group g contains tiles 4g to 4g + 3. How many bits does an entry have?

C) [2 points] A sparse directory has K = 3 pointers in each entry. How many bits does an entry have?

D) [2 points] What is the largest K for which a sparse entry has fewer bits than a full entry?

E) [3 points] A block is in the private caches of the cores in tiles 9, 10 and 40. The core in tile 9 writes to the block. For each format, how many tiles other than tile 9 get an invalidation message, and how many of those tiles have no copy of the block?

| Format | Tiles that get an invalidation (not tile 9) | Tiles of those with no copy |
|---|---|---|
| Full | | |
| Coarse, groups of 4 | | |
| Sparse, K = 3 | | |

F) [2 points] Go back to the state before the write: tiles 9, 10 and 40 have copies, and the sparse entry (K = 3) is full. Now the core in tile 20 reads the block. Describe what the directory does with Option 1 and with Option 2 of the lecture. Which option is better for a table that 30 cores read often and no core writes?

### B3. [14 points, 14 minutes] Tiled LLC and partial directory

A chip has 16 tiles in a 4 × 4 mesh. Each tile has a core, private L1 and L2 caches, and one part of the L3 cache (the LLC). Blocks are 64 bytes. The LLC part of each tile has 2048 sets. Physical addresses are 40 bits.

**Static placement.** The lower bits of the index select the tile. The upper bits of the index select the set in that tile.

A) [3 points] How is the address divided?

| Name of the part | Tag | Set in the tile | Tile number | Block offset |
|---|---|---|---|---|
| Bits used | 39 through __ | __ through __ | __ through __ | __ through 0 |

B) [2 points] A core has an L2 miss for physical address `0x12345ABCD0`. Which tile gets the request? Which set of that tile, and which tag (in hex)?

**Dynamic placement.**

C) [2 points] The core in tile 5 has an L2 miss for a block. The home tile of the block is tile 2. The block is now in the LLC part of tile 13. Tile 13 is not a neighbor of tile 5. List the steps that find the block, in order.

D) [1 point] Why is dynamic placement good, as the lecture says?

**Partial directory.** Blocks X, Y and Z have the same home tile H. The directory of tile H has only 2 entries. When it needs an entry and none is free, it replaces the entry that it created first. At the start, the directory is empty and no cache has X, Y or Z. The L1 caches are large: they never replace these blocks.

E) [4 points] Complete the table.

| Step | Access | L1 hit or miss? | Which L1 copy does the directory invalidate? (block and core, or "none") | Directory of H after the step (block {cores}) |
|---|---|---|---|---|
| 1 | Core 1 reads X | | | |
| 2 | Core 2 writes Y | | | |
| 3 | Core 3 reads Z | | | |
| 4 | Core 1 reads X | | | |
| 5 | Core 2 reads Y | | | |
| 6 | Core 3 reads X | | | |
| 7 | Core 1 reads X | | | |

F) [2 points] Which steps are the new kind of coherence miss? In which step must a core write a block back? How many misses does the sequence have if the directory of H has 3 entries?

### B4. [10 points, 10 minutes] OS scheduling

A server has 2 sockets. Each socket has a 4-core chip. Each core has 2-way SMT. The OS numbers the virtual CPUs in this way:

```
virtual CPU number = 8 × socket + 2 × core + thread      (socket 0-1, core 0-3, thread 0-1)
```

Example: CPU0 and CPU1 are the two SMT threads of core 0 in socket 0.

A) [2 points] How many virtual CPUs does the OS see? How many actual cores does the server have?

B) [2 points] Which virtual CPU shares a core with CPU13? In which socket is it?

C) [2 points] The OS has two tasks, A and B. It thinks that all virtual CPUs are equal. It puts A on CPU0 and B on CPU1. Describe what the hardware does. Give a better placement and explain.

D) [2 points] A task that is alone on a core has speed 1.0. When two tasks are on the two SMT threads of one core, each has speed 0.65. Calculate the total throughput (sum of the speeds) for the placement of the OS in part C and for your better placement.

E) [2 points] Now the OS has 12 tasks. Use the speeds of part D. Calculate the total throughput (1) if the OS puts the tasks on CPU0 to CPU11, and (2) if the OS knows the hardware and uses the best placement.

## Part C: challenge

### C1. For which programs do 2N slow cores win?

Use the model of B1. Design X has N cores at frequency f. Design Y has 2N cores, with the same total power, at frequency f / 1.26. A workload has a parallel fraction F with ideal speedup.

A) Write the time of the workload on X and on Y (time on one core at frequency f = 1).

B) For N = 4, find the parallel fraction F* for which the two designs have the same time. Which design is faster for F > F*?

C) Calculate F* for N = 16. Explain the trend from N = 4 to N = 16.

### C2. A directory for 1024 cores

A chip has 1024 tiles with one core in each tile. Each directory entry has 32 bits for the sharer information and 1 mode bit. The directory is sparse, with Option 2 of the lecture: when an entry has no free pointer, it changes to the coarse form (the mode bit records the form).

A) How many bits does a pointer have (one tile number)? What is the largest K that fits in the 32 bits? Do not count bits that show if a pointer is in use.

B) In the coarse form, the 32 bits are one bit for each group. All groups have the same size. How many tiles are in a group?

C) A full bit vector has how many bits? How many times smaller is the 32-bit entry?

D) Four cores have a copy of a block. They are in four different groups. One of the four cores writes to the block. In which form is the entry? How many tiles get an invalidation message (do not count the writer)? How many of those have no copy?

E) Now use Option 1 in place of Option 2. When the entry has no free pointer, the directory invalidates the copy of the pointer that it wrote first. Then it uses that pointer again. Four cores read the same block in a loop, in the order 1, 2, 3, 4, 1, 2, 3, 4, and so on. No core writes. How many of the 4 reads of each round are misses? Compare with Option 2.
