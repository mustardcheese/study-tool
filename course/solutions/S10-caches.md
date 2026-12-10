# S10 - Caches and Cache Hierarchies: solutions

> Problems: `problems/P10-caches.md`. Slide references are to lecture 10.

Numeric answers checked with a script: A5, A6, B1, B2, B3, B4, B5, B6.

## Part A

**A1.** Lines = 8192 / 32 = 256. Sets = 256 / 2 = 128. Offset = 5 bits (bits 4-0). Index = 7 bits (bits 11-5). Tag = bits 31-12 (20 bits).

**A2.** False. "8-way" means 8 lines in each set. The number of sets = lines / 8. [s9]

**A3.** The dirty bit. [s21]

**A4.** The cache gets the block from memory (write-allocate), writes the new data into the line, and sets the dirty bit. Memory does not change now. Memory gets the data when the line is replaced (write-back). [s20-s21]

**A5.** D has X = 1. Set D to 3. Decrement each counter larger than 1: A goes from 2 to 1, C goes from 3 to 2. B stays 0. **A = 1, B = 0, C = 2, D = 3.** [s16]

**A6.** AMAT = 1 + 0.05 × 60 = **4 cycles**. [s26]

**A7.** The same virtual address in two processes is different data. The virtual tag would give a false hit with the data of the old process. [s24]

**A8.** Condition: cache size / associativity ≤ page size. Direct-mapped: **4 KB**. 8-way: 8 × 4 KB = **32 KB**. [s24-s25]

**A9.** Global = L1 miss rate × local. Local = 1% / 4% = **25%**. [s33]

**A10.** Two of: early restart, critical word first, load miss priority (with a write buffer), merging write buffer. [s34-s35]

## Part B

### B1

**A)** Lines = 512 / 32 = 16. Direct-mapped, so 16 sets. Offset = 5 bits, index = 4 bits, tag = 7 bits.

| Name of the part | Tag | Index | Offset |
|---|---|---|---|
| Bits used | 15 through 9 | 8 through 5 | 4 through 0 |

**B)** Method for `0x0A64` = `0000 1010 0110 0100`: offset = low 5 bits = `0 0100` = 0x04. Index = next 4 bits = `0011` = 0x3. Tag = top 7 bits = `0000 101` = 0x05.

All eight addresses have index 3. Only one line is used.

| Access | Tag | Index | Offset | Hit? | Write-back? | Line 3 after the access |
|---|---|---|---|---|---|---|
| LD 0x0A64 | 05 | 3 | 04 | miss | no | 05 clean |
| LD 0x0A7C | 05 | 3 | 1C | **hit** | no | 05 clean |
| ST 0x0C68 | 06 | 3 | 08 | miss | no (05 was clean) | 06 dirty |
| LD 0x0A60 | 05 | 3 | 00 | miss | **yes** (06) | 05 clean |
| ST 0x0E64 | 07 | 3 | 04 | miss | no | 07 dirty |
| LD 0x0C6C | 06 | 3 | 0C | miss | **yes** (07) | 06 clean |
| ST 0x0A70 | 05 | 3 | 10 | miss | no | 05 dirty |
| LD 0x0E7F | 07 | 3 | 1F | miss | **yes** (05) | 07 clean |

**C)** **7 misses, 3 write-backs.**

### B2

**A)** Lines = 16. Sets = 16 / 2 = 8. Offset = bits 4-0. Index = bits 7-5 (3 bits). Tag = bits 15-8 (8 bits). The tag is now the top two hex digits.

**B)** All addresses have index 3 (`0x0A64`: bits 7-5 = `011`). Set 3 is shown with the least recently used line first.

| Access | Tag | Hit? | Write-back? | Set 3 after the access |
|---|---|---|---|---|
| LD 0x0A64 | 0A | miss | no | 0A |
| LD 0x0A7C | 0A | **hit** | no | 0A |
| ST 0x0C68 | 0C | miss | no | 0A, 0C dirty |
| LD 0x0A60 | 0A | **hit** | no | 0C dirty, 0A |
| ST 0x0E64 | 0E | miss | **yes** (0C) | 0A, 0E dirty |
| LD 0x0C6C | 0C | miss | no (0A was clean) | 0E dirty, 0C |
| ST 0x0A70 | 0A | miss | **yes** (0E) | 0C, 0A dirty |
| LD 0x0E7F | 0E | miss | no (0C was clean) | 0A dirty, 0E |

**6 misses, 2 hits, 2 write-backs.**

**C)** Three blocks compete for one line in the direct-mapped cache. In the 2-way cache, two of them can stay in the set together. The fourth access (`LD 0x0A60`) finds its block still in the set.

### B3

**A)** **No.** The cache is physically indexed. It needs the physical address to select the line, so it waits for the TLB. (The Sample Midterm key gives the same answer for the same type of cache. You can add: this cache could be virtually indexed with no aliasing problem, because 8 KB / 1 = 8 KB = page size. Then the two accesses could overlap.)

**B)** Cache: lines = 8192 / 512 = 16. Offset = 9 bits, index = 4 bits. TLB: page = 8 KB = 2^13.

| Cache: name of the part | Tag | Index | Block offset |
|---|---|---|---|
| Bits used | 31 through 13 | 12 through 9 | 8 through 0 |

| TLB: name of the part | Virtual page number | Page offset |
|---|---|---|
| Bits used | 31 through 13 | 12 through 0 |

**C)** Method for `0x00013A10`: the low 13 bits are `1 1010 0001 0000`. Block offset = low 9 bits = `0 0001 0000` = 0x010. Index = bits 12-9 = `1101` = 0xD. Tag = address >> 13 = 0x9. Page number = 0x9. Page offset = low 13 bits = 0x1A10.

| Access | Tag | Index | Offset | Cache hit? | Page number | Page offset | TLB hit? |
|---|---|---|---|---|---|---|---|
| LD 0x00013A10 | 9 | D | 010 | miss | 9 | 1A10 | miss |
| ST 0x00013BF0 | 9 | D | 1F0 | **hit** | 9 | 1BF0 | **hit** |
| LD 0x00015A14 | A | D | 014 | miss (write-back of tag 9) | A | 1A14 | miss |
| ST 0x00013A18 | 9 | D | 018 | miss | 9 | 1A18 | **hit** |
| LD 0x00017C00 | B | E | 000 | miss | B | 1C00 | miss |
| LD 0x00019A00 | C | D | 000 | miss (write-back of tag 9) | C | 1A00 | miss |
| LD 0x0001BA00 | D | D | 000 | miss | D | 1A00 | miss |
| ST 0x00015A1C | A | D | 01C | miss | A | 1A1C | miss |
| LD 0x00013C04 | 9 | E | 004 | miss | 9 | 1C04 | miss |
| LD 0x0001DBFF | E | D | 1FF | miss (write-back of tag A) | E | 1BFF | miss |

Cache: 1 hit, 9 misses. TLB: 2 hits, 8 misses.

TLB details (4 entries, LRU, least recently used first):

- After access 4: A, 9.
- Access 5 adds B. Access 6 adds C. The TLB is full: A, 9, B, C.
- Access 7 (page D) replaces A: 9, B, C, D.
- Access 8 (page A) is a miss. It replaces 9: B, C, D, A.
- Access 9 (page 9) is a miss. It replaces B: C, D, A, 9.
- Access 10 (page E) replaces C.

**D)** **3 write-backs.** Access 3 replaces tag 9 (dirty from the store of access 2). Access 6 replaces tag 9 (dirty from the store of access 4). Access 10 replaces tag A (dirty from the store of access 8). The other replaced blocks are clean.

### B4

Lines = 32768 / 64 = 512. Sets = 512 / 4 = 128. Offset = 6 bits. Index = 7 bits. Page offset = 13 bits, so offset + index = 13 bits fits exactly in the page offset.

**A)** First, we use the **index** (bits **6** through **12**) from the **virtual** address to **select the set**. Second, we use the **tag** (bits **13** through **39**) from the **physical** address to **find which line of the set matches**. Finally, we use the **offset** (bits **0** through **5**) to **select the byte in the block**.

**B)** Valid: 1 bit. Dirty: 1 bit. LRU: log2(4) = 2 bits. Tag: 40 − 13 = 27 bits. **31 bits for each block.** Total = 31 × 512 = **15,872 bits**.

**C)** The low 13 bits of the two addresses are the same (0x1A7C), as they must be. Index = bits 12-6 of `0x1A7C` = `1 1010 0111 1100` >> 6 = `110 1001` = **0x69** (105). Tag = physical address >> 13 = **0x55E6F0**.

### B5

Lines = 8192 / 64 = 128. Sets = 128 / 8 = 16. Offset = 6 bits, index = 4 bits (bits 9-6), tag = bits 31-10.

**A)** `0x3000` / `0x40` = 0xC0 = 192 blocks if the array started on a block boundary. The array starts at offset 0x20 of block `0x7A3F5E00`. Thus it also uses the first half of one more block. 193 blocks, each accessed for the first time one time. **193 misses.**

**B)** Index of the first block: `0x7A3F5E00` >> 6 = ...`0x178`, low 4 bits = `1000` = 8. Consecutive blocks go to sets 8, 9, ..., 15, 0, ..., 7, 8, ... Set 8 always gets a block first. **Set 8.**

**C)** Each block is written, so each line is dirty. The cache holds 128 lines. Each miss after the first 128 replaces a dirty line. Write-backs = 193 − 128 = **65**.

**D)** The scan is sequential, so LRU replaces the blocks in the order they came in. The last write-back is the 65th block: `0x7A3F5E00` + 64 × `0x40` = `0x7A3F5E00` + `0x1000` = `0x7A3F6E00`. Tag = address >> 10 = **0x1E8FDB**.

(If the array started at `0x7A3F5E00`, the answers would be 192 misses and 64 write-backs.)

### B6

**A)**

- Design A: 3 + 0.06 × 120 = **10.2 cycles**.
- Design B: miss penalty L1 = 9 + 0.20 × 120 = 33. AMAT = 1 + 0.14 × 33 = **5.62 cycles**.
- Design C: miss penalty L2 = 25 + 0.30 × 120 = 61. Miss penalty L1 = 9 + 0.20 × 61 = 21.2. AMAT = 1 + 0.14 × 21.2 = **3.968 cycles** (about 3.97).

**B)** Global L2 miss rate = 0.14 × 0.20 = **2.8%**. Global L3 miss rate = 0.14 × 0.20 × 0.30 = **0.84%**.

**C)** Each access pays the hit time. 86% of the accesses complete in 1 cycle and not 3. An L1 miss costs 33 cycles on average, not 120, because L2 catches 80% of the L1 misses. [s31]

## Part C

### C1

**A)** Condition: 64 KB / associativity ≤ 4 KB. **Minimum associativity = 16.**

**B)** Lines = 65536 / 64 = 1024. Sets = 1024 / 16 = 64. Offset = bits 5-0. Index = bits 11-6. Tag = physical bits 35-12 (24 bits). Metadata for each line = 1 + 1 + log2(16) + 24 = 30 bits. Total = 30 × 1024 = **30,720 bits**.

**C)** With 8 ways there are 128 sets and 7 index bits: bits 12-6. **Bit 12** is part of the virtual page number. Two virtual pages that map to the same physical page can have different values of bit 12. Then the same physical block can be in two different sets (aliasing). A write through one virtual address does not change the copy in the other set, and a later read through the other address gets old data. [s24-s25]

### C2

**A)** A miss, B miss, C miss (replaces A), A miss (replaces B), B miss (replaces C), ... **100%.** [s19]

**B)** Each block replaces the previous one. **100%.**

**C)** All three blocks fit. **0%.**

**D)** A miss, A hit, B miss, B hit, C miss (replaces A), C hit, A miss (replaces B), A hit, ... **50%.**
