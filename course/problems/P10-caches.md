# P10 - Caches and Cache Hierarchies: practice problems

> Solutions: `solutions/S10-caches.md`. Rules: `01-CONVENTIONS.md`, sections 6 and 7.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

## Part A: quick checks (about 1-2 minutes each)

A1. A cache is 8 KB, 2-way set-associative, with 32-byte blocks. Addresses are 32 bits. Give the number of lines, the number of sets, and the bit ranges of offset, index and tag.

A2. True or false, with a reason: "An 8-way set-associative cache has 8 sets."

A3. Which bit does each line of a write-back cache have that a write-through cache does not need?

A4. A write-back, write-allocate cache has a store miss. What happens to the cache line? What happens to memory?

A5. A 4-way set uses LRU counters. The counters are A = 2, B = 0, C = 3, D = 1. The processor accesses D. Give the four counters after the access.

A6. Hit time is 1 cycle. Miss rate is 5%. Miss penalty is 60 cycles. Calculate AMAT.

A7. Why must a VIVT cache be flushed when the processor changes to a different process?

A8. Pages are 4 KB. Blocks are 64 bytes. What is the largest direct-mapped cache that can be VIPT with no aliasing problem? What is the largest 8-way cache?

A9. The L1 miss rate is 4%. The global L2 miss rate is 1%. What is the local L2 miss rate?

A10. Name two methods that decrease the miss penalty, other than multilevel caches.

## Part B: exam-style problems

### B1. [15 points, 12 minutes] Direct-mapped trace

A processor has a 512-byte, direct-mapped, write-back, write-allocate data cache with 32-byte blocks. Addresses are 16 bits. The cache starts empty.

A) [3 points] How is the address divided for cache access?

| Name of the part | | | |
|---|---|---|---|
| Bits used | 15 through __ | __ through __ | __ through 0 |

B) [10 points] Complete the table (values in hex).

| Access | Tag | Index | Offset | Hit? | Write-back? |
|---|---|---|---|---|---|
| LD 0x0A64 | | | | | |
| LD 0x0A7C | | | | | |
| ST 0x0C68 | | | | | |
| LD 0x0A60 | | | | | |
| ST 0x0E64 | | | | | |
| LD 0x0C6C | | | | | |
| ST 0x0A70 | | | | | |
| LD 0x0E7F | | | | | |

C) [2 points] Give the total number of misses and the total number of write-backs.

### B2. [10 points, 10 minutes] The same trace, 2-way

Change the cache of B1 to 2-way set-associative with LRU replacement. The size (512 bytes) and the block size (32 bytes) stay the same.

A) [2 points] Give the new bit ranges of tag, index and offset.

B) [6 points] Trace the same eight accesses. For each access give the tag, hit or miss, and write-back or not.

C) [2 points] The 2-way cache has fewer misses than the direct-mapped cache. Explain why in one or two sentences.

### B3. [25 points, 20 minutes] TLB and cache

A processor has an 8 KB, direct-mapped, write-back, write-allocate, physically indexed, physically tagged data L1 cache with 512-byte blocks. It also has a fully associative, 4-entry data TLB with LRU replacement. Virtual and physical addresses are 32 bits. Pages are 8 KB.

A) [5 points] Can the TLB access and the cache access overlap? Why?

B) [5 points] How is the address divided for cache access and for TLB access?

| Cache: name of the part | | | |
|---|---|---|---|
| Bits used | 31 through __ | __ through __ | __ through 0 |

| TLB: name of the part | | |
|---|---|---|
| Bits used | 31 through __ | __ through 0 |

C) [15 points] The cache and the TLB start empty. Complete the table (values in hex).

| Access | Cache tag | Cache index | Cache offset | Cache hit? | TLB page number | TLB page offset | TLB hit? |
|---|---|---|---|---|---|---|---|
| LD 0x00013A10 | | | | | | | |
| ST 0x00013BF0 | | | | | | | |
| LD 0x00015A14 | | | | | | | |
| ST 0x00013A18 | | | | | | | |
| LD 0x00017C00 | | | | | | | |
| LD 0x00019A00 | | | | | | | |
| LD 0x0001BA00 | | | | | | | |
| ST 0x00015A1C | | | | | | | |
| LD 0x00013C04 | | | | | | | |
| LD 0x0001DBFF | | | | | | | |

D) [bonus] How many write-backs occur during this sequence?

### B4. [10 points, 8 minutes] VIPT cache

Consider a 4-way set-associative, 32 KB, VIPT, write-back, write-allocate L1 data cache with LRU replacement and 64-byte blocks. Virtual addresses are 48 bits. Physical addresses are 40 bits. Pages are 8 KB.

A) [4 points] Complete the sentence.
First, we use the ______ (bits __ through __) from the ______ address to ______. Second, we use the ______ (bits __ through __) from the ______ address to ______. Finally, we use the ______ (bits __ through __) to ______.

B) [3 points] Which metadata bits does the cache keep for each 64-byte block? How many metadata bits does each block have? How many does the cache have in total?

C) [3 points] The processor reads virtual address `0x00000001FA7C`. The physical address is `0xABCDE1A7C`. Give the index and the tag that the cache uses.

### B5. [15 points, 12 minutes] An array that does not fit

A processor has an 8-way set-associative, write-back, write-allocate, physically indexed, 8 KB cache with 64-byte lines and LRU replacement. The cache starts empty (all lines invalid). The processor writes zero to each element of an array, from the first element to the last. It accesses no other memory. The array starts at physical address `0x7A3F5E20` and is `0x3000` bytes long. Each element is 4 bytes.

A) [3 points] How many cache misses occur?

B) [4 points] Which set is the first one that has no empty line? Answer: Set ____.

C) [4 points] How many write-backs occur before the scan ends?

D) [4 points] What is the tag of the last cache line that is written back to memory?

### B6. [10 points, 8 minutes] Cache hierarchy design

Memory latency is 120 cycles. Compare three designs.

- Design A: one 32 KB cache. Hit time 3 cycles, miss rate 6%.
- Design B: an 8 KB L1 (hit time 1 cycle, miss rate 14%) and a 256 KB L2 (hit time 9 cycles, local miss rate 20%).
- Design C: Design B plus an L3 (hit time 25 cycles, local miss rate 30%).

A) [6 points] Calculate the AMAT of each design.

B) [2 points] For Design C, give the global miss rate of L2 and of L3.

C) [2 points] Design B has a higher L1 miss rate than Design A. Explain why it is still faster.

## Part C: challenge

### C1. A designer wants a VIPT L1 cache

Pages are 4 KB. Blocks are 64 bytes. Virtual addresses are 32 bits. Physical addresses are 36 bits. The designer wants a 64 KB L1 cache that is VIPT with no aliasing problem, write-back, with LRU.

A) What is the minimum associativity?

B) For that cache, give the bit ranges of offset, index and tag, and the total number of metadata bits.

C) The designer makes the cache 8-way to save power. Which index bit is now a problem? Describe what can go wrong.

### C2. A pattern that defeats LRU

Blocks A, B and C go to the same set. The program accesses them in the order A, B, C, A, B, C, ... for a long time.

A) What is the miss rate in a 2-way set with LRU?

B) What is the miss rate in a direct-mapped cache?

C) What is the miss rate in a 3-way set (after the first three accesses)?

D) The pattern changes to A, A, B, B, C, C, A, A, ... What is the miss rate in the 2-way LRU set now?
