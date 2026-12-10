# L16 - Many-Core

> **Source:** Lecture 16 slides, "Many-Core". Slide references look like `[s12]`.
> **Exam weight: low.** No sample exam has a problem on this lecture. The lecture is mostly concepts. One calculation is on the slides (power and frequency, slide 16).
> **Rules:** `01-CONVENTIONS.md`, section 2 (Amdahl's law) and section 6 (cache address fields).
> **Before this lesson:** L10 (cache index and tag), L13 (SMP, DSM, SMT, Amdahl's law for parallel programs), L14 (coherence, directories, coherence misses).

## 1. What you must be able to do

1. Explain the steps from multi-socket to dual-core to shared caches to many-core.
2. Explain why many cores need a large shared last-level cache, and why that cache becomes a bottleneck.
3. Explain the distributed (tiled) last-level cache. Find a block with static placement and with dynamic placement.
4. Explain why a many-core chip uses a mesh network and a directory in the home tile.
5. Explain the partial directory and the new kind of coherence miss that it causes.
6. Explain the coarse directory and the sparse directory. Count the bits of an entry.
7. Read the two bar charts: multi-core with two tasks and with one task.
8. Do the power calculation: more cores at the same total power give a lower frequency.
9. Explain the "TurboBoost" idea.
10. Count the threads of a machine (sockets × cores × SMT), and explain why the OS must know which virtual CPUs share a core.

## 2. The ideas, one step at a time

### 2.1 Multiple cores with multiple sockets

A **socket** is a place on the motherboard for one processor chip. The first way to get more than one processor is to add sockets. The pictures show a board with two processor chips and a board with four (CPU0 to CPU3). [s2]

Advantages: [s2]

- The changes are minimal. Each chip is a usual single-core chip.
- Power delivery, heat removal and I/O are "not too bad". Each chip has its own set of pins and its own cooling.

This machine is the SMP of L13: separate processors that share one memory.

**Check 1.** Why are power delivery and heat removal not a large problem in a multi-socket machine?

### 2.2 Early dual-core

A **core** is one complete processor (pipeline, registers, L1 caches) on a chip. A **dual-core** chip has two cores on one piece of silicon (one **die**).

The early dual-core chips are two copies of a single-core design on the same die. [s3]

The slide shows two pictures: [s3]

- The block diagram of the Intel "Smithfield". It shows two identical columns. Each column is one full core: BTB and I-TLB, decoder, trace cache, rename, queues, schedulers, register files, L1 data cache and D-TLB. Each column also has its own block "L2 Cache and Control". The two columns connect only at the top, at the "System Bus".
- A die photograph of the AMD dual-core Athlon FX. It shows two halves that look the same. The photograph has the numbers 1 to 5 on its areas. The slide gives no legend for the numbers.

The point: the cores share no cache. Each core has its own L2 cache. Thus the two L2 caches can hold the same block, and a coherence protocol (L14) must keep them coherent. (This last sentence is a conclusion from slide 4, which says that a shared L2 has "no need to keep two copies coherent".)

**Check 2.** In the Smithfield block diagram, does each core have its own L2 cache, or do the two cores share one L2 cache?

### 2.3 Multi-core with shared caches

The next step: the cores share a cache. The slide shows the die of the IBM Power 5. [s4]

- CPU0 and CPU1 are at the top of the die.
- The **L2 cache** is below them (three blocks with the label L2). It is **shared between the two CPUs**. There is only one copy of each block in L2. Thus there is "no need to keep two copies coherent".
- The **L3 cache** is also shared. Only the tags of L3 are on the chip (the area "L3 Directory/control"). The data of L3 is off the chip.

**Check 3.** In the IBM Power 5: (a) why is no coherence protocol necessary between "the L2 of CPU0" and "the L2 of CPU1"? (b) Which part of the L3 cache is on the chip?

### 2.4 Many cores: a large shared LLC, and its problem

The **LLC (last-level cache)** is the cache level that is nearest to memory. It is the largest and slowest cache. In this lecture it is L3.

With many cores, the **off-chip bandwidth** becomes a problem. The off-chip bandwidth is the quantity of data that the chip can exchange with memory in a unit of time. All cores share it. [s5]

The solution has two parts: [s5]

- A **large on-chip LLC**. It decreases the number of accesses that go off the chip.
- The large LLC is **shared**. There are two reasons:
  - **Prevent replication.** More than one core accesses the same data. With private caches, each core has its own copy. A shared cache has one copy.
  - **Prevent underutilization.** Some code needs more cache than other code. With private caches, a core that needs little cache wastes its part. A shared cache gives the space to the code that needs it.

But one large LLC becomes a **bottleneck**: [s5]

- It must service the L1 / L2 misses of tens of cores.
- The slide asks: "How many requests per cycle can a large cache do?" The slide does not give a number. The answer that the next slide implies: not sufficient for tens of cores. Thus the LLC is divided into parts.

**Check 4.** Give the two reasons why the large LLC is a shared cache and not one private cache for each core.

### 2.5 The distributed cache: tiles, static and dynamic placement

A **tile** is one core, its L1 and L2 caches, and a part of the LLC (L3). The LLC is all the LLC parts of all tiles together. [s6]

```
one tile:   +----------------------+
            | core + L1 + L2       |     private to this core
            | one part of the LLC  |     the full LLC = all the parts together
            +----------------------+
```

(Not in the slides: this is the conclusion from slides 5 and 6.) Now each tile answers the requests for its own part. Many requests can be in work at the same time. The bottleneck of 2.4 is gone.

A new question comes: after a miss in L2, the core must find the block in L3. **Which tile can have it?** There are two answers. [s6]

**Static placement.** The address of the block gives the tile number.

- The tile number is usually part of the "index": the **lower bits of the index select the tile**. The **upper bits are the index in that tile**.
- Each block has only one possible tile. The core calculates the tile from the address and sends the request there.

Address fields for static placement (the offset is as in L10):

```
| tag | index in the tile | tile number | block offset |
  upper bits                              lower bits
```

Example (my numbers): 16 tiles, 64-byte blocks, 1024 sets in the LLC part of each tile. Offset = bits 5-0. Tile number = log2(16) = 4 bits = bits 9-6. Index in the tile = log2(1024) = 10 bits = bits 19-10. Tag = bits 20 and higher.

**Dynamic placement.** A block can be in any tile. The **home tile** of the block knows where it is. The address of the block gives the home tile.

1. After an L2 miss, the core looks in the LLC part of its **local tile** (and possibly in neighboring tiles).
2. If the block is not there, the core asks the **home tile** where to look.
3. The system can then bring the block to the local tile.

Why is dynamic placement good? Most data is found in the local tile. A local lookup is fast, because no message goes across the chip. [s6]

| | Static | Dynamic |
|---|---|---|
| Where can a block be? | in one tile only (from its address) | in any tile |
| First lookup after an L2 miss | the tile that the address gives | the local tile (maybe neighbors) |
| If the block is not there | it is not in the LLC (my conclusion, not on the slide) | ask the home tile where to look |
| Advantage | simple, one lookup | most data is in the local tile |

**Check 5.** A chip has 8 tiles and 64-byte blocks. The placement is static, and the tile number is the lowest bits of the index. (a) Which bits of the address are the tile number? (b) Which tile holds the block of address `0x1F40`? (c) With dynamic placement, where does a core look first?

### 2.6 The network on the chip: a mesh

A bus connects all caches to one set of wires. Only one message is on the bus at a time. With many coherent caches, **the bus is a bottleneck**. [s7]

Solution: a **point-to-point network**. Each link connects two tiles only. Messages on different links do not disturb each other. [s7]

The usual form is a **mesh**: the tiles are in a grid, and each tile connects to its neighbors (left, right, up, down). A mesh is easy to build: the designers tile the same design many times. The slide picture is a grid of 4 × 4 tiles. [s7]

```
[ ]--[ ]--[ ]--[ ]
 |    |    |    |
[ ]--[ ]--[ ]--[ ]
 |    |    |    |
[ ]--[ ]--[ ]--[ ]
 |    |    |    |
[ ]--[ ]--[ ]--[ ]
```

(Not in the slides.) A message between two tiles that are not neighbors goes through the tiles between them.

A real chip, the Intel Xeon (Skylake): [s9-s10]

- Slide 9 is a die photograph. It shows a grid of tiles that look the same.
- Slide 10 is the block diagram. It shows a grid of tiles. Each tile has two parts: a block "CHA/SF/LLC" and a block "SKX Core". Lines connect each tile to its neighbors in the rows and in the columns: this is the mesh.
- The legend: CHA = Caching and Home Agent. SF = Snoop Filter. LLC = Last Level Cache. SKX Core = Skylake Server Core. UPI = Intel UltraPath Interconnect.
- The top row holds I/O blocks (UPI, PCIe, DMI). Two positions at the left and right sides hold the memory controllers (DDR4).

The diagram shows the ideas of 2.5 in a product: each tile has a core and a part of the LLC, and the L3 cache is distributed across the mesh.

**Check 6.** Why does a many-core chip not use a bus for coherence messages? Which network does it use?

### 2.7 Many-core coherence: a directory in the home tile

The L2 caches (and the L1 caches) of the cores are private. The same block can be in the private caches of more than one core. These caches must be kept coherent (L14). [s8]

The chip has a point-to-point network. It wants to avoid broadcasts. This is the same problem as in a DSM machine: [s8]

- To write: find which caches have shared copies (to invalidate them).
- To read: find which cache has the most recent data.

It has the same solution: a **directory**. Reminder from L14 (three lines):

- A directory entry for a block records which caches have a copy (one presence bit for each node) and if a copy is dirty.
- All misses go to the home node of the block. The directory sends messages only to the caches that have the block.
- Thus no broadcast is necessary.

On a many-core chip: [s8]

- Each block has a **home tile**. The address of the block gives the home tile.
- The directory entry of the block is in the home tile. It points to the sharers. A **sharer** is a core that has a copy of the block.

The new problem: [s8]

- The chip cannot have an entry for each possible block. In a DSM machine, the directory has one entry for each block of memory. The chip has no space for that.
- The chip cannot go to the (off-chip) memory to get a directory entry. That is too slow. The purpose of the entry is to find which L2 caches have the data.

The next section gives the solution.

**Check 7.** Why does a many-core chip not keep one directory entry for each block of memory?

### 2.8 The partial directory, and a new kind of coherence miss

A **partial directory** has a limited number of entries in each tile. [s11]

Rules: [s11]

- An entry is used only for a block that is in some L1 cache. (Slide 8 speaks of L2 and L1 caches. Slide 11 says "L1". Read it as: the private caches of the cores.)
- The entry of a block is in the home tile of the block.
- When a block is no longer in any L1 cache, its entry can be used again.

When a tile has no free directory entry and a new block needs one: [s11]

1. Pick an entry to replace, as a cache does.
2. Invalidate all L1 copies of the block of that entry. Ask for a write-back if a copy is dirty.
3. Give the entry to the new block.

(Not in the slides.) Step 2 is necessary. A block in a private cache with no directory entry is not permitted: the directory could not find that copy later.

**The new kind of coherence miss.** [s11]

1. The directory replaces the entry of block B. It invalidates B in the L1 cache of a core.
2. That core accesses B again. The access is a miss in L1.
3. This is a coherence miss: an invalidation caused it. But there was **no real communication**. No other core wrote B. The miss occurs only because the directory replaced an entry.

Compare with L14: a true sharing miss and a false sharing miss occur because a different core wrote to the block. This third kind occurs with no write by any core.

**Check 8.** The directory of a tile is full. A core reads a new block whose home is this tile. (a) What does the directory do with one of its old entries? (b) The core that had the old block reads it again. What occurs, and why is it called a coherence miss?

### 2.9 Cheaper directories: partial, coarse and sparse

A full directory entry has one presence bit for each core. With many cores, the entry is large. These three optimizations apply to DSM machines and to many-core chips. [s12]

**Optimization 1: partial directory.** Fewer entries. See 2.8.

**Optimization 2: coarse directory.** Each bit represents a **group** of tiles, not one tile. [s12]

- To reach the sharers, the directory sends a message to the group. The message is then broadcast to all members of the group.
- The tiles of a group are neighbors. Thus the broadcast is not too wasteful.
- Cost: some tiles of the group get a message although they have no copy.

**Optimization 3: sparse directory.** The entry contains **pointers** for up to K sharers. A pointer is the number of one core. [s12]

- For small K, this uses fewer bits than one bit for each core.
- Problem: what if more than K cores share the block? There are two options.

| | When the entry has no free pointer | Good | Bad |
|---|---|---|---|
| **Option 1** | Invalidate some copies. This makes a pointer free. | few sharers | widely shared data: the copies are invalidated again and again |
| **Option 2** | Change this entry to a coarse directory entry. | No group broadcasts for blocks with few sharers (most data is like this). Wide sharing is supported (with group broadcasts). | |

**Bits in one entry.** The slides give no numbers. This calculation follows from the definitions. (Not in the slides.) Count only the bits that identify the sharers. N is the number of cores.

- Full: N bits.
- Coarse with groups of G tiles: N / G bits.
- Sparse with K pointers: K × log2(N) bits. One pointer must be able to name each of the N cores.

Example for N = 64: full = 64 bits. Coarse with groups of 4 = 16 bits. Sparse with K = 4: 4 × 6 = 24 bits.

Note on names: use the names of the slides. Some textbooks use the words "sparse directory" with a different meaning.

**Check 9.** A chip has 16 cores. How many sharer bits does one entry have (a) in a full directory, (b) in a coarse directory with groups of 4, (c) in a sparse directory with K = 2?

### 2.10 Multi-core benefits: two tasks and one task

The slides compare four designs on a time axis. A shorter bar is better. The baseline is one 3-wide out-of-order CPU. [s13-s14]

**With two tasks (A and B)** [s13]:

| Design | What the chart shows | Result |
|---|---|---|
| One 3-wide OOO CPU | Task A, then Task B | baseline |
| One 4-wide OOO CPU | Task A, then Task B. Each is a little shorter. | small benefit |
| Two 3-wide OOO CPUs | Task A and Task B at the same time. The two end after the time of one task. | large benefit |
| Two 2-wide OOO CPUs | Task A and Task B at the same time. Each task is slower than on a 3-wide CPU. | benefit: less than two 3-wide CPUs, more than one 4-wide CPU |

The slide adds: "This assumes you have two tasks/programs to execute…"

**With only one task (A)** [s14]:

| Design | What the chart shows | Result |
|---|---|---|
| One 3-wide OOO CPU | Task A | baseline |
| One 4-wide OOO CPU | Task A, a little shorter | small benefit |
| Two 3-wide OOO CPUs | Task A on one CPU. The other CPU is idle. | **no benefit** over 1 CPU |
| Two 2-wide OOO CPUs | Task A on one 2-wide CPU. The other CPU is idle. Task A is longer than the baseline. | **performance degradation** |

The message: a wider core gives a small gain for each task. More cores give a large gain only if there is more than one task. If the cores are also smaller (2-wide), one task alone becomes slower.

**Check 10.** A chip has two 2-wide cores. A second chip has one 3-wide core. Which chip completes the work first (a) with two tasks, (b) with one task?

### 2.11 Execution latency and bandwidth

For program execution: **latency** is the time to complete one task. **Bandwidth** (throughput) is the number of tasks completed in a unit of time. [s15]

- **Desktop processing:** the user typically wants one application to execute as quickly as possible. The goal is minimum latency.
- **Server / enterprise processing:** it is often throughput oriented. The goal is maximum bandwidth. The latency of one task is less important.
- Slide example: a company that processes thousands of requests each second. It is acceptable if one request takes a little more time, if all requests get done and none takes too long.

Connect this with 2.10: many small cores are good for a server (many tasks). They are bad for one desktop application (one task).

**Check 11.** Which metric is more important for a desktop, and which for a server? Which of the two is the better user of a chip with many small cores?

### 2.12 Performance and power

Two times the CPUs do not always give two times the performance. One reason is power. [s16]

A chip has a power budget. With 2 times the CPUs on one chip, each CPU gets 1/2 of the power. (It can be a little better than 1/2 if the CPUs share resources.) [s16]

The slide gives two approximate relations: [s16]

- **P is proportional to V^3** (power and supply voltage).
- **f is proportional to V** (clock frequency and supply voltage).

(Not in the slides: the usual reason for the first relation is that dynamic power is proportional to V^2 × f, and f is proportional to V.)

**The slide calculation** [s16]:

1. One CPU: 3.8 GHz at 100 W.
2. Dual-core with the same total power: 50 W for each CPU.
3. V_old^3 / V_new^3 = 100 W / 50 W = 2.
4. V_new = V_old / (cube root of 2) = V_old / 1.26 = 0.794 V_old. The slide rounds this to **0.8 V_old**.
5. f_new = 0.794 × 3.8 GHz = 3.02 GHz. The slide writes **3.0 GHz**. (With the rounded 0.8 the result is 3.04 GHz.)

Result: at the same total power, the chip has one core at 3.8 GHz or two cores at 3.0 GHz.

What this means for performance (Not in the slides: these three lines assume that the performance of a core is proportional to f):

- Each of the two cores has 3.0 / 3.8 = 79% of the speed of the one core.
- With two tasks: throughput = 2 × 0.79 = 1.58 times. This is less than 2 times.
- With one task: 0.79 times. This is slower. It is the "performance degradation" of slide 14.

The slide has a callout: "Benefit of Multi-Socket: Full power budget per socket!" With two sockets, each chip has its own power delivery and cooling (2.1). Thus each chip can use the full 100 W, and the voltage does not decrease.

**General method.** (Not in the slides: it is the slide calculation with k in place of 2.) One core uses power P1 at frequency f1. Now k times the cores share the same total power:

1. Power for each core = P1 / k.
2. V_new / V_old = cube root of (1 / k).
3. f_new = f1 × cube root of (1 / k).

For k = 2 the factor is 0.794. For k = 4 the factor is 0.630.

**So which design is better: N cores at 3.8 GHz, or 2N cores at 3.0 GHz?** [s17]

"We don't have to choose!" The answer of the slide:

- Build 2N cores.
- When most of the cores are active, clock them at 3.0 GHz.
- When few cores are active, clock them at 3.8 GHz. (Not in the slides: this is possible because the idle cores use little power. The active cores can then use more of the budget.)
- Give this a good name, "like maybe TurboBoost".

**Check 12.** (a) One core uses 100 W at 3.8 GHz. The same power budget is given to two cores. Give the power and the frequency of each core, as on the slide. (b) On a chip with the "TurboBoost" idea, only one core is active. Which frequency does it use, 3.0 GHz or 3.8 GHz?

### 2.13 All of this combines, and the OS must understand it

The methods can be used together. Slide example: [s18]

- a dual-socket motherboard,
- a 16-core chip in each socket,
- 2-way SMT in each core.

```
threads = sockets × cores for each socket × SMT threads for each core = 2 × 16 × 2 = 64
actual cores = 2 × 16 = 32, in two physical packages
```

A **virtual CPU** is what the OS sees as one CPU: one SMT thread of one core.

**OS confusion** [s19]. It sounds as if the OS can pretend that there are 64 equal CPUs. It is not that simple.

The picture on the slide:

- The hardware (left): 2 cores. Each core is a 2-way SMT core. (The cores can be two sockets or two cores of one chip.)
- The view of the OS (right): 4 virtual CPUs, CPU0 to CPU3. CPU0 and CPU1 are the two SMT threads of the first core. CPU2 and CPU3 are the two SMT threads of the second core.
- The OS has two tasks, A and B. It puts A on CPU0 and B on CPU1. CPU2 and CPU3 are idle.
- The result in the hardware: the first core executes A and B together ("A/B"). The second core is **idle**.

Why this placement is bad: A and B share one core. They share its issue slots, its execution units and its caches (L13: SMT gives much less than 2 times the performance, and cache thrashing can make it worse). A full core does nothing.

The good placement: A on CPU0 and B on CPU2. Then each task has a full core. (The slide shows only the bad placement. The good placement is the conclusion.)

The rule for the OS (Not in the slides: it is the conclusion from the picture): the virtual CPUs are not equal. The OS must know which virtual CPUs are SMT threads of the same core. It must fill the empty cores first. It uses the second SMT thread of a core only when all cores have a task.

**Check 13.** A machine has 2 sockets, 8 cores in each socket, and 2-way SMT. (a) How many virtual CPUs does the OS see? How many actual cores are there? (b) The OS has two tasks and puts them on CPU0 and CPU1, which are the two threads of one core. Is this a good placement?

## 3. Worked examples (exam style)

### Example A: more cores at the same power

One core uses 90 W at 3.6 GHz. A new chip has 3 of these cores and the same 90 W budget. P is proportional to V^3 and f is proportional to V. The performance of a core is proportional to f.

1. Power for each core = 90 / 3 = 30 W.
2. V_new / V_old = cube root of (30 / 90) = cube root of (1 / 3) = 0.693.
3. f_new = 0.693 × 3.6 GHz = **2.50 GHz**.
4. With three tasks: throughput = 3 × 0.693 = **2.08 times** the one-core chip.
5. With one task: **0.69 times** (slower), if the chip has no "TurboBoost".

### Example B: N fast cores or 2N slow cores?

Use the slide frequencies. Design X has 2 cores at 3.8 GHz. Design Y has 4 cores at 3.0 GHz. A program has a parallel fraction F (a fraction of its time on one 3.8 GHz core). The parallel part has ideal speedup on all cores.

Model: time = (serial part + parallel part / cores) × (3.8 / f). The unit is the time on one 3.8 GHz core.

**F = 0.5.**

- X: 0.5 + 0.5 / 2 = **0.75**.
- Y: (0.5 + 0.5 / 4) × (3.8 / 3.0) = 0.625 × 1.267 = **0.792**.
- **X is faster.** The serial part is large, and X has the faster cores.

**F = 0.9.**

- X: 0.1 + 0.9 / 2 = **0.55**.
- Y: (0.1 + 0.9 / 4) × 1.267 = 0.325 × 1.267 = **0.412**.
- **Y is faster.** The parallel part is large, and Y has more cores.

**Y with the "TurboBoost" idea, F = 0.5.** The serial part uses one core, so that core is at 3.8 GHz. The parallel part uses all 4 cores at 3.0 GHz.

- Time = 0.5 + (0.5 / 4) × 1.267 = 0.5 + 0.158 = **0.658**.
- This is better than X (0.75) and better than Y with a fixed clock (0.792). This is why "we don't have to choose". [s17]

### Example C: find a block in a static tiled LLC

A chip has 16 tiles. Blocks are 64 bytes. The LLC part of each tile has 1024 sets. The placement is static: the lower index bits give the tile. A core has an L2 miss for address `0x12345678`.

1. Offset = bits 5-0. Tile = bits 9-6. Set in the tile = bits 19-10. Tag = bits 31-20.
2. `0x12345678` = `0001 0010 0011 0100 0101 0110 0111 1000`.
3. Offset = `11 1000` = 0x38.
4. Tile = bits 9-6 = `1001` = **9**.
5. Set in the tile = bits 19-10 = `01 0001 0101` = 0x115 = **277**.
6. Tag = bits 31-20 = **0x123**.

The core sends the request to tile 9. Tile 9 looks in set 277 of its LLC part for tag 0x123. No other tile can have this block.

With dynamic placement, the core first looks in its own tile. If the block is not there, it asks the home tile of the block (the address gives the home tile) where to look.

### Example D: directory entry sizes, and what occurs on overflow

A chip has 64 cores. Count only the sharer bits of one entry.

- Full: **64 bits**.
- Coarse, groups of 4 tiles: 64 / 4 = **16 bits**.
- Sparse, K = 4 pointers: one pointer = log2(64) = 6 bits. 4 × 6 = **24 bits**.

A block is in the caches of 5 cores. The sparse entry has only 4 pointers. What occurs when the fifth core reads the block?

- Option 1: the directory invalidates one of the 4 copies and gives its pointer to the fifth core. Now only 4 of the 5 cores have a copy. When the fifth one reads the block again, it misses and removes the copy of a different core. If all 5 cores continue to read the block, these misses do not stop. This is bad for widely shared data.
- Option 2: the entry changes to the coarse form. All 5 cores keep their copies. A later write sends the invalidation to each group that has a sharer, and each tile of those groups gets it.

### Example E: a partial directory and its misses

The home tile of blocks P, Q and R has a directory with only 2 entries. It replaces the entry that it created first. All caches start empty. The L1 caches are large (they never replace these blocks). All accesses are reads.

| Step | Access | L1 result | Directory action | Directory after |
|---|---|---|---|---|
| 1 | Core 0 reads P | miss (first access) | new entry P | P {0}, free |
| 2 | Core 1 reads Q | miss (first access) | new entry Q | P {0}, Q {1} |
| 3 | Core 0 reads P | hit | none | P {0}, Q {1} |
| 4 | Core 2 reads R | miss (first access) | full: replace P. Invalidate P in core 0. New entry R | Q {1}, R {2} |
| 5 | Core 0 reads P | **miss** | full: replace Q. Invalidate Q in core 1. New entry P | R {2}, P {0} |
| 6 | Core 1 reads Q | **miss** | full: replace R. Invalidate R in core 2. New entry Q | P {0}, Q {1} |

The misses of steps 5 and 6 are the new kind of coherence miss. No core wrote P or Q. With 3 directory entries, steps 5 and 6 are hits.

## 4. Common mistakes

- You say that more cores always give more performance. With one task, the other cores are idle. With smaller or slower cores, one task is slower. [s14]
- You halve the frequency when the power for each core is halved. Correct: the frequency goes down by the cube root: 2 times the cores give 0.794 times the frequency.
- You apply the cube root to the wrong ratio. The ratio is power for each core new / old, not the number of cores.
- You say that static placement lets a block be in any tile. In static placement, the address gives the one possible tile.
- You say that with dynamic placement the core asks the home tile first. It looks in the local tile first. It asks the home tile only if the block is not there.
- You put the tile number in the upper bits of the index. On the slide, the lower bits of the index are the tile number.
- You say that the miss after a directory replacement is a true sharing miss. No core wrote the block. There was no communication.
- You forget that a directory replacement must invalidate the L1 copies of the old block.
- You count a sparse entry as K bits. It is K pointers, and each pointer has log2(N) bits.
- You count 64 cores for 2 sockets × 16 cores × 2-way SMT. There are 64 threads and 32 cores.
- You say that the OS can use the 64 virtual CPUs as 64 equal CPUs. Two virtual CPUs of one core share that core.

## 5. Summary sheet

```
threads = sockets * cores per socket * SMT threads per core      slide: 2 * 16 * 2 = 64 threads, 32 cores

same total power, k times the cores:   power per core = P / k
P ~ V^3   ->  V_new = V_old * cuberoot(1 / k)
f ~ V     ->  f_new = f_old * cuberoot(1 / k)
slide: 100 W at 3.8 GHz -> 2 cores at 50 W -> V_new = 0.8 V_old -> f_new = 3.0 GHz
cuberoot(1/2) = 0.794     cuberoot(1/3) = 0.693     cuberoot(1/4) = 0.630

N fast cores or 2N slow cores:  time ~ ((1 - F) + F / cores) / f     (model, not on the slides)
"TurboBoost": 2N cores. Most active -> low clock. Few active -> high clock.

static tiled LLC:   | tag | index in tile | tile number | offset |
directory entry, sharer bits (N cores):  full = N    coarse = N / group size    sparse = K * log2(N)
```

| Step | What changes | Slide |
|---|---|---|
| Multi-socket | more chips. Each has its own pins, cooling and full power budget | s2, s16 |
| Early dual-core | two copies of one core on one die. No shared cache | s3 |
| Shared caches | one L2 (and L3) for the cores. No coherence between copies | s4 |
| Many-core | large shared LLC to save off-chip bandwidth. It becomes a bottleneck | s5 |
| Tiles | each tile = core + L1 / L2 + part of the LLC. Static or dynamic placement | s6 |
| Mesh | point-to-point network. The bus is a bottleneck | s7 |
| Directory | in the home tile. It points to the sharers | s8 |

| Directory | Idea | Cost |
|---|---|---|
| Partial | limited entries. Entry only for blocks in some L1 | replacement invalidates L1 copies: a new kind of coherence miss |
| Coarse | one bit for a group of tiles | broadcast in the group |
| Sparse | K pointers | overflow: invalidate copies (option 1) or change to coarse (option 2) |

| Tasks | Two 3-wide cores | Two 2-wide cores | One 4-wide core |
|---|---|---|---|
| Two tasks | large benefit | benefit | small benefit |
| One task | no benefit | degradation | small benefit |

Desktop: minimum latency of one application. Server: maximum throughput (bandwidth).
OS: two tasks on the two SMT threads of one core is bad if a different core is idle.

## 6. Answers to the checks

1. Each chip has its own set of pins and its own cooling. [s2]
2. Each core has its own L2 cache. The two cores connect only at the system bus. [s3]
3. (a) There is only one L2 cache. The two CPUs share it, so there are not two copies of a block. (b) Only the tags (the "L3 Directory/control"). The L3 data is off the chip. [s4]
4. To prevent replication (more than one core accesses the same data), and to prevent underutilization (some code needs more cache than other code). [s5]
5. (a) Offset = bits 5-0. Tile number = 3 bits = bits 8-6. (b) `0x1F40` = `0001 1111 0100 0000`. Bits 8-6 = `101` = tile 5. (c) In the LLC part of its local tile (and possibly in neighboring tiles). [s6]
6. With many coherent caches, a bus is a bottleneck. The chip uses a point-to-point network, often a mesh. [s7]
7. The chip has no space for an entry for each possible block. It also cannot go to the off-chip memory to get a directory entry. [s8]
8. (a) It picks an entry to replace, invalidates all L1 copies of that block (with a write-back if necessary), and gives the entry to the new block. (b) The access is a miss in L1. It is a coherence miss because an invalidation removed the block. But no real communication occurred: no other core wrote the block. [s11]
9. (a) 16 bits. (b) 16 / 4 = 4 bits. (c) 2 × log2(16) = 2 × 4 = 8 bits.
10. (a) The two 2-wide cores. The two tasks execute at the same time. (b) The one 3-wide core. On the dual-core chip, one core is idle and the task executes on a slower 2-wide core. [s13-s14]
11. Desktop: latency of one application. Server: throughput (bandwidth). The server is the better user of many small cores, because it has many tasks. [s15]
12. (a) 50 W and 3.0 GHz for each core. (b) 3.8 GHz. Few cores are active, so the active core can use the high clock. [s16-s17]
13. (a) 2 × 8 × 2 = 32 virtual CPUs. 16 actual cores. (b) No. The two tasks share one core, and 15 cores are idle. A good placement puts the tasks on two different cores. [s18-s19]

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The lecture is mostly concepts. The exam weight is low. Plan for one session of 60 to 90 minutes.
- The lecture has two halves. Sections 2.1 to 2.9 are about the chip organisation (caches, network, directory). Sections 2.10 to 2.13 are about performance, power and the OS.
- Spend most time on: the tile and static / dynamic placement (2.5, Example C), the partial directory and its coherence miss (2.8, Example E), the power calculation (2.12, Examples A and B), and the OS picture (2.13).
- The learner must know L14 (MSI / MESI, directory, true and false sharing) before 2.7. Give only the three-line reminder. Do not teach the directory protocol again.
- Slides 2, 3, 4, 9 and 10 are pictures. The learner needs only the one-sentence message of each picture. Do not ask for details of the die photographs.
- The bit counts in 2.9 and the time model in Example B are not on the slides. They follow from the slide definitions. Say this to the learner.
- Use the directory names of slide 12 (partial, coarse, sparse). Do not use names from other textbooks.
- After the lesson, send the learner to `problems/P16-many-core.md`.
