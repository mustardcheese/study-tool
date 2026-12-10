# L10 - Caches and Cache Hierarchies

> **Source:** Lecture 10 slides, "Caches and Cache Hierarchies". Slide references look like `[s12]`.
> **Exam weight: very high.** Sample Midterm P6 (25 points), Sample Final 1 P2, Sample Final 2 P1 and P2 are cache problems.
> **Rules for traces and address breakdowns:** `01-CONVENTIONS.md`, sections 6 and 7.
> **Before this lesson:** L09 (virtual memory, TLB).

## 1. What you must be able to do

1. Divide an address into tag, index and offset for any cache.
2. Trace a sequence of loads and stores. For each access, give hit or miss, and count write-backs.
3. Explain the placement, replacement and write policies.
4. Explain PIPT, VIVT and VIPT caches. Decide if the TLB access and the cache access can overlap.
5. Count the metadata bits of a cache.
6. Calculate AMAT for one and two cache levels.
7. Name the methods that decrease hit time and miss penalty.

## 2. The ideas, one step at a time

### 2.1 Why a cache is necessary

Main memory is slow. A memory access takes 60 to 100 ns. A 2 GHz processor has a cycle time of 0.5 ns. Thus one memory access costs 100 ns / 0.5 ns = 200 cycles. [s4]

Programs have **locality**. Locality is the property that makes a cache work. [s2]

- **Temporal locality:** if the program uses a data item now, it will probably use it again soon.
- **Spatial locality:** if the program uses a data item now, it will probably use nearby items soon.

A **cache** is a small, fast memory near the processor. It keeps recently used data (temporal locality). It also brings in the nearby data (spatial locality). [s2, s5]

The goal is a low **average** memory access time. [s5]

**Check 1.** A processor runs at 4 GHz. Memory latency is 80 ns. How many cycles is one memory access?

### 2.2 Blocks, lines and the offset

Memory is divided into **blocks**. A block is a group of adjacent bytes. The block size is a power of two, usually 16 to 128 bytes. [s6]

The cache has **lines**. One line holds one block.

On a miss, the cache brings in the full block, not only the requested byte. This uses spatial locality. [s5]

The lowest bits of an address give the position of the byte in its block. These bits are the **block offset**. A block of 2^b bytes has b offset bits.

Example [s6]: block size 128 bytes gives 7 offset bits. Address `0x7fffa3f4` is in the block that starts at `0x7fffa380`. To get the block start, set the 7 offset bits to zero: `0x3f4` = `0011 1111 0100`, and with the low 7 bits cleared it is `0011 1000 0000` = `0x380`.

**Check 2.** Block size is 64 bytes. Which of these addresses are in the same block as `0x1234`: `0x1200`, `0x123F`, `0x1240`?

### 2.3 Placement: where can a block go?

There are three placement policies. [s7]

| Policy | Where a block can go | Lines per set |
|---|---|---|
| Direct-mapped | one line only | 1 |
| N-way set-associative | one of N lines (one set) | N |
| Fully associative | any line | all lines (one set) |

The cache is divided into **sets**. The **index** bits of the address select the set. The block can go in any line of that set.

- Number of lines = cache size / block size.
- Number of sets = number of lines / N.
- Index bits = log2(number of sets). They are immediately above the offset bits.

Important: "N-way" means N lines in each set. It does **not** mean N sets. [s9]

Direct-mapped is the same as 1-way set-associative. Fully associative is the same as N-way where N is the number of lines. [s10]

### 2.4 Identification: is the block in the cache?

Many blocks share one set. The cache must know which block a line holds. Each line has: [s11]

- a **valid bit**: 1 if the line holds data, 0 if it is empty.
- a **tag**: the upper address bits of the block in the line.

The **tag** is all the address bits above the index. A **cache lookup** does these steps:

1. Use the index bits to select the set.
2. Compare the tag of the address with the tag of each valid line in the set.
3. If one matches, it is a **hit**. Use the offset bits to select the byte.
4. If none matches, it is a **miss**. Get the block from memory.

The three slide examples (64-bit addresses): [s12-s14]

| Cache | Offset | Lines | Sets | Index | Tag |
|---|---|---|---|---|---|
| Direct-mapped, 32-byte line, 256 bytes | bits 0-4 | 8 | 8 | bits 5-7 | bits 8-63 |
| Fully associative, 16-byte line, 1024 bytes | bits 0-3 | 64 | 1 | none | bits 4-63 |
| 8-way, 64-byte line, 2 KB | bits 0-5 | 32 | 4 | bits 6-7 | bits 8-63 |

Note: slide 14 prints "index bits (5..6)" and "tag bits (7..63)" for the third cache. With a 6-bit offset (bits 0-5), the index is bits 6-7 and the tag is bits 8-63. Use the method, not the misprint.

**Check 3.** A cache is 16 KB, 4-way, with 64-byte blocks. Addresses are 32 bits. Give the bit ranges of offset, index and tag.

### 2.5 Replacement: which block goes out?

A miss needs a free line in the set. If all lines of the set are valid, the cache must replace one. [s15]

- **Random:** replace a random line.
- **FIFO:** replace the line that has been in the cache for the longest time.
- **LRU (least recently used):** replace the line that was accessed the longest time ago.
- **NMRU (not most recently used):** one pointer for each set shows the last accessed line. Replace a random line that is not that one. This is an approximation of LRU. [s18]
- **LFU (least frequently used).**

**LRU counters** [s16]. Each line in a set has a counter. In an N-way set the counters hold the values 0 to N − 1. The line with counter 0 is the least recently used.

When a line is accessed:

1. Read its counter value X.
2. Set its counter to the maximum (N − 1).
3. Decrement each other counter that is larger than X.

On a replacement, select the line with counter 0.

Slide example, 4-way set, start A=0, B=1, C=2, D=3: [s17]

| Access | A | B | C | D | Note |
|---|---|---|---|---|---|
| start | 0 | 1 | 2 | 3 | |
| A | 3 | 0 | 1 | 2 | |
| D | 2 | 0 | 1 | 3 | |
| C | 1 | 0 | 3 | 2 | |
| A | 3 | 0 | 2 | 1 | |
| E | 2 | E=3 | 1 | 0 | miss: B has 0, E replaces B |
| C | 1 | E=2 | 3 | 0 | |
| B | 0 | E=1 | 2 | B=3 | miss: D has 0, B replaces D |

LRU is expensive. All counters of the set can change on each access, not only on a replacement. The LRU state needs log2(N) bits for each line. [s18]

LRU can be bad. If N + 1 blocks take turns in an N-way set, each access is a miss. [s19]

On an exam trace you do not need the counters. Keep each set as a list in order of last use. The first item is the next one to replace.

**Check 4.** A 2-way set holds X (older) and Y (newer). The accesses are X, Z, Y. Which accesses miss, and which block does each miss replace?

### 2.6 Write policy

Two independent decisions. [s20]

**Does a write miss bring the block into the cache?**

- **Write-allocate:** yes.
- **No-write-allocate:** no. The cache stays as it was.

**When does memory get the new data?**

- **Write-through:** immediately, on each write.
- **Write-back:** only when the line is replaced.

A write-back cache has a **dirty bit** for each line. [s21]

- A line starts clean.
- The first write to the line makes it dirty. A dirty line has newer data than memory.
- When the cache replaces a dirty line, it must first write the line to memory. This is a **write-back**.
- When the cache replaces a clean line, it writes nothing.

The exams use write-back, write-allocate caches.

**Check 5.** A write-back, write-allocate cache does: load A (miss), store A (hit), then a miss replaces A. Is there a write-back? Then: load B (miss), then a miss replaces B. Is there a write-back?

### 2.7 The cache and the TLB

The program uses virtual addresses. Memory uses physical addresses. The TLB (translation look-aside buffer) translates the virtual page number to the physical page number (L09). The page offset bits do not change in translation.

Which address does the cache use? There are three designs.

**PIPT: physically indexed, physically tagged** (also "PAPT"). [s22-s23]

- First the TLB translates. Then the cache uses the physical address.
- Disadvantage: the two accesses are in series. Hit time is longer.
- TLB access and cache access **cannot overlap**.

**VIVT: virtually indexed, virtually tagged.** [s24]

- The cache uses the virtual address only. No TLB access is necessary for a hit.
- Advantage: low latency.
- Disadvantage 1: the cache must be flushed on a process change. The same virtual address in two processes is different data.
- Disadvantage 2: it is not clear how to check permissions (the TLB holds them).
- Disadvantage 3: **aliasing**. Two virtual pages can map to one physical page. Then one physical block can be in two lines.

**VIPT: virtually indexed, physically tagged.** [s25]

- The index comes from the virtual address. Thus the cache reads the set while the TLB translates.
- The tag comparison uses the physical tag from the TLB.
- Advantage: TLB access and cache access **overlap**. No flush on a process change.
- Disadvantage: aliasing still limits the index.

**The aliasing limit.** If all index bits are inside the page offset, the virtual index equals the physical index. Then aliases go to the same set and the physical tag finds them. The condition is:

> offset bits + index bits ≤ page offset bits, or: cache size / associativity ≤ page size.

This is why L1 caches have high associativity. Example: a 32 KB, 8-way cache with 4 KB pages: 32 KB / 8 = 4 KB. It is exactly at the limit.

The main argument for a virtual tag (VIVT): a hit does not wait for the TLB at all, so the hit latency is lower.

**Check 6.** Page size is 4 KB. Which of these caches can be VIPT without aliasing problems: (a) 16 KB direct-mapped, (b) 16 KB 4-way, (c) 64 KB 8-way?

### 2.8 Cache performance

- **Miss rate** = fraction of memory accesses that miss. Hit rate = 1 − miss rate. [s26]
- **AMAT** (average memory access time) = hit time + miss rate × miss penalty.
- Memory stall cycles = cache misses × (total miss latency − overlapped miss latency).
- CPU time = cycle time × (execution cycles + memory stall cycles).

Three ways to decrease AMAT: decrease the hit time, the miss penalty, or the miss rate. A fourth way to decrease stall time: overlap the miss latency with other work (L11). [s27]

Slide example [s28]: memory latency 100 cycles.

| Cache | Hit time | Hit rate | AMAT |
|---|---|---|---|
| 16 KB | 3 cycles | 85% | 3 + 0.15 × 100 = 18 |
| 8 KB | 1 cycle | 75% | 1 + 0.25 × 100 = 26 |
| 32 KB | 4 cycles | 90% | 4 + 0.10 × 100 = 14 |

The larger cache is the best of the three here. The miss penalty is so large that the miss rate is more important than the hit time.

### 2.9 Decrease the hit time [s29-s30]

- **Small and simple caches** are faster.
- **Index with the virtual address** (VIVT or VIPT).
- **Pipelined cache:** the access takes more than one cycle, but a new access can start in each cycle. This improves bandwidth, not latency.
- **Trace cache:** for instruction caches.
- **Way prediction:** predict which of the N lines of the set has the data. Access it as fast as a direct-mapped cache. If the prediction is wrong, access again as a set-associative cache.

### 2.10 Decrease the miss penalty

**Multilevel caches.** [s31]

- L1: very fast, small. L2: fast, larger. L3: slower, large.
- A miss in L1 can hit in L2. Then the penalty is the L2 hit time, not the memory latency.

Equations:

- AMAT = hit time L1 + miss rate L1 × miss penalty L1
- miss penalty L1 = hit time L2 + miss rate L2 × miss penalty L2
- miss penalty L2 = hit time L3 + miss rate L3 × miss penalty L3

Slide example [s32]: L1 = 8 KB, 1 cycle, 75% hit rate. L2 = 128 KB, 6 cycles, 60% hit rate. Memory = 100 cycles.

- Miss penalty L1 = 6 + 0.40 × 100 = 46 cycles.
- AMAT = 1 + 0.25 × 46 = 12.5 cycles.

This is better than each single cache in section 2.8 (18, 26 and 14 cycles).

**Local and global miss rate.** [s33]

- Local miss rate of L2 = L2 misses / L1 misses. Only L1 misses get to L2.
- Global miss rate of L2 = L2 misses / all memory references = miss rate L1 × local miss rate L2.
- The multilevel AMAT equations use the local miss rate.
- MPKI = misses per 1000 instructions.

**Inclusion and exclusion.** [s33]

- Inclusion: a block that is in L1 is always in L2 also.
- Exclusion: a block that is in L1 is never in L2. This saves L2 space.

**Other methods.** [s34-s35]

- **Early restart:** the block comes from memory piece by piece. When the necessary word arrives, the processor continues. The remaining words fill the line after that.
- **Critical word first:** transfer the requested word first, then the remaining words (with wrap-around). Use it together with early restart.
- **Load miss priority:** loads have dependent instructions. If a load miss and a store want memory, let the load go first. This needs a **write buffer** that holds the stores.
- **Merging write buffer:** combine many writes to one block into one block write.

**Check 7.** L1: 2 cycles, 10% miss rate. L2: 10 cycles, 25% local miss rate. Memory: 200 cycles. Calculate AMAT. Calculate the global miss rate of L2.

## 3. Worked examples (exam style)

### Example A: breakdown and trace

A 1 KB, 2-way set-associative, write-back, write-allocate cache has 64-byte blocks and LRU replacement. Addresses are 16 bits. The cache starts empty. Trace: `LD 0x1234`, `ST 0x1238`, `LD 0x3234`, `LD 0x5234`, `ST 0x1234`, `LD 0x3230`.

**Step 1: breakdown.**

- Lines = 1024 / 64 = 16. Sets = 16 / 2 = 8.
- Offset = log2(64) = 6 bits: bits 5 through 0.
- Index = log2(8) = 3 bits: bits 8 through 6.
- Tag = bits 15 through 9 (7 bits).

**Step 2: divide each address.** `0x1234` = `0001 0010 0011 0100`. Offset = low 6 bits = `11 0100` = 0x34. Index = next 3 bits = `000` = 0. Tag = top 7 bits = `0001 001` = 0x09.

| Access | Tag | Index | Offset | Hit? | Set 0 after the access (LRU first) |
|---|---|---|---|---|---|
| LD 0x1234 | 0x09 | 0 | 0x34 | miss | 09 |
| ST 0x1238 | 0x09 | 0 | 0x38 | **hit** | 09 (dirty) |
| LD 0x3234 | 0x19 | 0 | 0x34 | miss | 09 (dirty), 19 |
| LD 0x5234 | 0x29 | 0 | 0x34 | miss, **write-back** of 09 | 19, 29 |
| ST 0x1234 | 0x09 | 0 | 0x34 | miss | 29, 09 (dirty) |
| LD 0x3230 | 0x19 | 0 | 0x30 | miss | 09 (dirty), 19 |

**Result:** 1 hit, 5 misses, 1 write-back.

Points to see:

- `0x1234` and `0x1238` are in the same block. The second access is a hit.
- The set is full after two blocks. The third block replaces the least recently used one (tag 09). Tag 09 is dirty, so there is a write-back.
- The fifth access replaces tag 19, which is clean. No write-back.

### Example B: VIPT fields and metadata

A 64 KB, 16-way, VIPT, write-back cache has 64-byte blocks and LRU replacement. Virtual addresses are 32 bits. Physical addresses are 40 bits. Pages are 4 KB.

- Lines = 65536 / 64 = 1024. Sets = 1024 / 16 = 64.
- Offset = 6 bits (bits 5-0). Index = 6 bits (bits 11-6). Tag = physical bits 39-12 (28 bits).
- Aliasing: 64 KB / 16 = 4 KB ≤ page size. All index bits are in the page offset. The design is correct.

Sequence of an access:

1. Use the **index** (bits 11-6) of the **virtual** address to select the set. The TLB translates at the same time.
2. Use the **tag** (bits 39-12) of the **physical** address to find the matching line of the 16.
3. Use the **offset** (bits 5-0) to select the byte.

Metadata for each line: valid 1 + dirty 1 + LRU log2(16) = 4 + tag 28 = **34 bits**. Total = 34 × 1024 = 34,816 bits.

### Example C: an array that is larger than the cache

A 2 KB, 4-way, write-back, write-allocate, physically indexed cache has 32-byte lines and LRU replacement. The cache starts empty. A program writes zero to each element of an array, first to last. The array starts at physical address `0x20010F10`, is `0x1000` bytes long, and has 8-byte elements.

**Geometry.** Lines = 2048 / 32 = 64. Sets = 64 / 4 = 16. Offset 5 bits, index 4 bits, tag = bits 31-9.

**(a) Number of misses.** `0x1000` bytes = `0x1000 / 0x20` = 0x80 = 128 blocks, if the array starts on a block boundary. The array starts at offset 0x10, in the middle of block `0x20010F00`. Thus it also uses half of one more block at the end. Blocks = 129. Each block is accessed for the first time one time. **129 misses.**

**(b) Number of write-backs.** Each block is written, so each line is dirty. The cache holds 64 lines. Each miss after the cache is full replaces a dirty line. At the end, 64 dirty lines stay in the cache. Write-backs = 129 − 64 = **65**.

**(c) First set with no empty line.** The first block has index = bits 8-5 of `0x20010F00`. `0xF00` = `1111 0000 0000`. Bits 8-5 = `1000` = 8. The blocks go to sets 8, 9, ..., 15, 0, 1, ... in turn. Set 8 gets a block first each time. **Set 8** is full first.

**(d) Tag of the last line written back.** With LRU and a sequential scan, the lines go out in the order they came in. The last write-back is the 65th block. Its address is `0x20010F00` + 64 × `0x20` = `0x20010F00` + `0x800` = `0x20011700`. Tag = address >> 9 = **`0x10008B`**.

### Example D: which design is better?

Memory latency is 150 cycles. Design 1: L1 only, 2 cycles, 8% miss rate. Design 2: L1 1 cycle with 12% miss rate, plus L2 8 cycles with 30% local miss rate.

- Design 1: AMAT = 2 + 0.08 × 150 = 14 cycles.
- Design 2: miss penalty L1 = 8 + 0.30 × 150 = 53. AMAT = 1 + 0.12 × 53 = 7.36 cycles.
- Design 2 is better. Speedup of memory access = 14 / 7.36 = 1.90.

## 4. Common mistakes

- You use N sets for an N-way cache. Correct: sets = lines / N.
- You forget that a store miss allocates the line (write-allocate), and that the new line is dirty.
- You count a write-back when a clean line is replaced. Count only dirty lines.
- You do not update the LRU order on a hit.
- You convert hex digits to fields without a binary step when the field borders are not on 4-bit borders. Write the binary.
- You use the virtual address for the tag of a VIPT cache. The tag is physical.
- You use the global L2 miss rate in the AMAT equation. Use the local rate.
- You say "the array is X blocks" and forget that it starts in the middle of a block.
- You give the hit **rate** when the equation needs the miss rate.

## 5. Summary sheet

```
lines  = size / block          sets = lines / assoc
offset = log2(block)           index = log2(sets)        tag = remaining upper bits
tag comparisons per access = assoc
metadata per line = valid(1) + dirty(1) + LRU(log2 assoc) + tag
VIPT is safe if  size / assoc <= page size
AMAT = hit + missrate * penalty
penalty_L1 = hit_L2 + local_missrate_L2 * penalty_L2
global_missrate_L2 = missrate_L1 * local_missrate_L2
write-backs (sequential write of B blocks into a cache of C lines, B > C) = B - C
```

| Goal | Methods |
|---|---|
| Decrease hit time | small simple cache, virtual index, pipelined cache, trace cache, way prediction |
| Decrease miss penalty | multilevel caches, early restart, critical word first, load miss priority, merging write buffer |
| Decrease miss rate | see L11 |

## 6. Answers to the checks

1. Cycle time = 0.25 ns. 80 / 0.25 = 320 cycles.
2. The block is `0x1200` to `0x123F`. `0x1200` and `0x123F` are in it. `0x1240` is in the next block.
3. Lines = 16384 / 64 = 256. Sets = 64. Offset bits 5-0. Index bits 11-6. Tag bits 31-12.
4. X is a hit. The order becomes Y (older), X (newer). Z is a miss and replaces Y. Y is a miss and replaces X.
5. First case: yes, the line is dirty. Second case: no, the line is clean.
6. (a) 16 KB / 1 = 16 KB > 4 KB: no. (b) 16 KB / 4 = 4 KB: yes. (c) 64 KB / 8 = 8 KB > 4 KB: no.
7. Miss penalty L1 = 10 + 0.25 × 200 = 60. AMAT = 2 + 0.10 × 60 = 8 cycles. Global L2 miss rate = 0.10 × 0.25 = 2.5%.

## 7. Notes for the tutor

- Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The learner knows L09 (pages, TLB). The learner did a cache trace on the midterm, so 2.2 to 2.6 can go fast if the checks are correct.
- Spend most time on: traces with write-backs (Example A), VIPT (2.7, Example B), the array scan (Example C).
- Do not teach miss-rate methods or prefetching here. They are in L11.
- After the lesson, send the learner to `problems/P10-caches.md`.
