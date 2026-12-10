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

### 2.1 From multi-socket to shared caches

Three steps came before the many-core chip. Know the one-sentence message of each step.

- **Multi-socket.** A **socket** is a place on the motherboard for one processor chip. The first way to get more than one processor is to add sockets. Each chip is a usual single-core chip. Power delivery, heat removal and I/O are "not too bad". Each chip has its own set of pins and its own cooling. This machine is the SMP of L13. [s2]
- **Early dual-core.** The early dual-core chips are two copies of a single-core design on the same die. The cores share no cache. Each core has its own L2 cache. [s3]
- **Shared caches.** The next step: the cores share a cache (the L2 cache of the IBM Power 5). There is only one copy of each block in L2. Thus there is "no need to keep two copies coherent". [s4]

### 2.4 Many cores: a large shared LLC, and its problem

The **LLC (last-level cache)** is the cache level that is nearest to memory. It is the largest and slowest cache. In this lecture it is L3.

With many cores, the **off-chip bandwidth** becomes a problem. All cores share it. The solution is a **large on-chip LLC**. It decreases the number of accesses that go off the chip. The large LLC is **shared**. There are two reasons: [s5]

- **Prevent replication.** More than one core accesses the same data. With private caches, each core has its own copy. A shared cache has one copy.
- **Prevent underutilization.** Some code needs more cache than other code. A shared cache gives the space to the code that needs it.

But one large LLC becomes a **bottleneck**. It must service the L1 / L2 misses of tens of cores. Thus the LLC is divided into parts.

### 2.5 The distributed cache: tiles, static and dynamic placement

A **tile** is one core, its L1 and L2 caches, and a part of the LLC (L3). The LLC is all the LLC parts of all tiles together. Each tile answers the requests for its own part. [s6]

After a miss in L2, the core must find the block in L3. **Which tile can have it?** There are two answers.

| | Static | Dynamic |
|---|---|---|
| Where can a block be? | in one tile only (from its address) | in any tile |
| First lookup after an L2 miss | the tile that the address gives | the local tile (maybe neighbors) |
| If the block is not there | it is not in the LLC (my conclusion, not on the slide) | ask the home tile where to look |
| Advantage | simple, one lookup | most data is in the local tile |

- **Static placement.** The **lower bits of the index select the tile**. The **upper bits are the index in that tile**. From the upper bits to the lower bits, the address fields are: tag, index in the tile, tile number, block offset.
- **Dynamic placement.** The **home tile** of the block knows where it is. The address of the block gives the home tile.

### 2.6 The network and the directory

**The network.** A bus connects all caches to one set of wires. Only one message is on the bus at a time. With many coherent caches, **the bus is a bottleneck**. The solution is a **point-to-point network**. Each link connects two tiles only. The usual form is a **mesh**: the tiles are in a grid, and each tile connects to its neighbors (left, right, up, down). [s7]

**Coherence.** The L2 caches (and the L1 caches) of the cores are private. These caches must be kept coherent (L14). The chip has a point-to-point network. It wants to avoid broadcasts. This is the same problem as in a DSM machine, and it has the same solution: a **directory**. [s8]

- Each block has a **home tile**. The address of the block gives the home tile.
- The directory entry of the block is in the home tile. It points to the sharers. A **sharer** is a core that has a copy of the block.

The new problem: the chip cannot have an entry for each possible block. The chip has no space for that. And the chip cannot go to the (off-chip) memory to get a directory entry. That is too slow. The next section gives the solution.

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

A full directory entry has one presence bit for each core. With many cores, the entry is large. There are three optimizations. [s12]

| Directory | Idea | Cost |
|---|---|---|
| Partial | limited entries. Entry only for blocks in some L1 | replacement invalidates L1 copies: a new kind of coherence miss |
| Coarse | one bit for a group of tiles | broadcast in the group |
| Sparse | K pointers. A pointer is the number of one core | overflow: invalidate copies (option 1) or change to coarse (option 2) |

**Bits in one entry.** (Not in the slides.) Count only the bits that identify the sharers. N is the number of cores.

- Full: N bits.
- Coarse with groups of G tiles: N / G bits.
- Sparse with K pointers: K × log2(N) bits. One pointer must be able to name each of the N cores.

Example for N = 64: full = 64 bits. Coarse with groups of 4 = 16 bits. Sparse with K = 4: 4 × 6 = 24 bits.

### 2.10 Multi-core benefits: two tasks and one task

The slides compare designs on a time axis. The baseline is one 3-wide out-of-order CPU. [s13] [s14]

| Tasks | Two 3-wide cores | Two 2-wide cores | One 4-wide core |
|---|---|---|---|
| Two tasks | large benefit | benefit | small benefit |
| One task | no benefit | degradation | small benefit |

The message: a wider core gives a small gain for each task. More cores give a large gain only if there is more than one task. If the cores are also smaller (2-wide), one task alone becomes slower.

**Latency and bandwidth.** **Latency** is the time to complete one task. **Bandwidth** (throughput) is the number of tasks completed in a unit of time. A desktop wants minimum latency for one application. A server wants maximum bandwidth. Thus many small cores are good for a server (many tasks). They are bad for one desktop application (one task).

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

The methods can be used together. Slide example: a dual-socket motherboard, a 16-core chip in each socket, 2-way SMT in each core. [s18]

```
threads = sockets × cores for each socket × SMT threads for each core = 2 × 16 × 2 = 64
actual cores = 2 × 16 = 32, in two physical packages
```

A **virtual CPU** is what the OS sees as one CPU: one SMT thread of one core.

**OS confusion** [s19]. The virtual CPUs are not equal. The picture on the slide: the hardware has 2 cores, and each core is a 2-way SMT core. The OS sees 4 virtual CPUs, CPU0 to CPU3. CPU0 and CPU1 are the two SMT threads of the first core. The OS puts task A on CPU0 and task B on CPU1. The result in the hardware: the first core executes A and B together. The second core is **idle**.

The good placement: A on CPU0 and B on CPU2. Then each task has a full core. The OS must know which virtual CPUs are SMT threads of the same core. It must fill the empty cores first.

**Check 13.** A machine has 2 sockets, 8 cores in each socket, and 2-way SMT. (a) How many virtual CPUs does the OS see? How many actual cores are there? (b) The OS has two tasks and puts them on CPU0 and CPU1, which are the two threads of one core. Is this a good placement?

## 3. Worked examples (exam style)

### Example A: more cores at the same power

One core uses 90 W at 3.6 GHz. A new chip has 3 of these cores and the same 90 W budget. P is proportional to V^3 and f is proportional to V. The performance of a core is proportional to f.

1. Power for each core = 90 / 3 = 30 W.
2. V_new / V_old = cube root of (30 / 90) = cube root of (1 / 3) = 0.693.
3. f_new = 0.693 × 3.6 GHz = **2.50 GHz**.
4. With three tasks: throughput = 3 × 0.693 = **2.08 times** the one-core chip.
5. With one task: **0.69 times** (slower), if the chip has no "TurboBoost".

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

8. (a) It picks an entry to replace, invalidates all L1 copies of that block (with a write-back if necessary), and gives the entry to the new block. (b) The access is a miss in L1. It is a coherence miss because an invalidation removed the block. But no real communication occurred: no other core wrote the block. [s11]
12. (a) 50 W and 3.0 GHz for each core. (b) 3.8 GHz. Few cores are active, so the active core can use the high clock. [s16-s17]
13. (a) 2 × 8 × 2 = 32 virtual CPUs. 16 actual cores. (b) No. The two tasks share one core, and 15 cores are idle. A good placement puts the tasks on two different cores. [s18-s19]

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The lecture is mostly concepts. The exam weight is low. This lesson is a short version. Plan for 30 to 45 minutes.
- The lecture has two halves. Sections 2.1 to 2.9 are about the chip organisation (caches, network, directory). Sections 2.10 to 2.13 are about performance, power and the OS.
- Spend most time on: the tile and static / dynamic placement (2.5), the partial directory and its coherence miss (2.8), the power calculation (2.12, Example A), and the OS picture (2.13).
- The learner must know L14 (MSI / MESI, directory, true and false sharing) before 2.6. Do not teach the directory protocol again.
- Slides 2, 3, 4, 9 and 10 are pictures. The learner needs only the one-sentence message of each picture. Do not ask for details of the die photographs.
- The bit counts in 2.9 are not on the slides. They follow from the slide definitions. Say this to the learner.
- Use the directory names of slide 12 (partial, coarse, sparse). Do not use names from other textbooks.
- After the lesson, send the learner to `problems/P16-many-core.md`.
