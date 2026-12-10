# S09 - Virtual Memory and Memory Protection: solutions

Numeric answers checked with a script: A2, A3, A4, A5, B1, B2, B3, B4, B5, C1, C2

> Problems: `problems/P09-virtual-memory.md`. Lesson: `lessons/L09-virtual-memory.md`. Rules: `01-CONVENTIONS.md`.
> Slide references such as `[s19]` are to the Lecture 9 slides.

## Part A

**A1.** A virtual address is an address in the address space of one process. The program uses virtual addresses. A physical address is an address in the real memory of the computer. The processor must translate each virtual address to a physical address. [s3, s5]

**A2.**

1. Page offset bits = log2(16 KB) = log2(2^14) = 14.
2. VPN bits = 32 − 14 = 18.

**Page offset: 14 bits. VPN: 18 bits.**

**A3.**

1. 4 KB pages give a 12-bit offset = 3 hex digits. VPN = `0x12345`, offset = `0xABC`.
2. Replace the VPN with the PPN `0x00777`. Keep the offset.

**Physical address = `0x00777ABC`.**

**A4.**

1. Entries = 2^(32−12) = 2^20.
2. Size = 2^20 × 8 bytes = 8 MB.

**8 MB. The size does not change.** A flat table has one entry for each virtual page of the address space, used or not used. [s10, s11]

**A5.** 64 × 4 KB = **256 KB**. [s20]

**A6.** **False.** The TLB caches translations, not data. A TLB hit gives the physical page number. The data comes from the cache or from memory. [s18]

**A7.** Hardware TLB miss handling and software TLB miss handling. **Software handling** can use any page table structure, because the OS handler finds the translation. [s19]

**A8.** **False.** If each TLB entry has a process ID, the entries of other processes cannot give a hit. The system flushes the TLB only when it recycles PIDs. [s22]

**A9.** The permission bits are in each page table entry and in each TLB entry. The processor checks them during translation. A wrong type of access raises an exception. [s23]

**A10.** The system does not map the page table into the address space of the process. The process has no virtual address for the page table, so it cannot access it. Permission bits are not the answer of the lecture. [s26]

## Part B

### B1. Flat page table

**A)**

1. Page offset bits = log2(16 KB) = 14: bits 13 through 0.
2. VPN = the remaining bits: bits 39 through 14 (26 bits).

| Name of the part | **virtual page number** | **page offset** |
|---|---|---|
| Bits used | 39 through **14** | **13** through 0 |

**B)**

1. Entries = 2^26.
2. Size = 2^26 × 8 bytes = 2^29 bytes.

**512 MB.**

**C)** The flat table has one entry for each virtual page. **The table is still 512 MB.** The process uses 64 MB / 16 KB = **4096 entries** of the 2^26 = 67,108,864 entries.

**D)**

1. Page offset bits = log2(4 MB) = 22.
2. VPN bits = 40 − 22 = 18. Entries = 2^18.
3. Size = 2^18 × 8 bytes = 2^21 bytes.

**2 MB.**

**E)** **More fragmentation.** A large page probably has more unused bytes. A program that needs a few KB gets a full 4 MB page. [s15]

### B2. Multi-level page table

**A)** Each level has 10 index bits. Each table has 2^10 = 1024 entries × 8 bytes = 8192 bytes.

**Level-1 table: 8 KB. One level-2 table: 8 KB.**

**B)** One level-2 table has 1024 entries. Each entry is for one 4 KB page. 1024 × 4 KB = **4 MB**.

**C)**

1. Low region: 8 MB from address 0. It covers the first two 4 MB ranges exactly. It needs 2 level-2 tables.
2. High region: `0xFF800000` to `0xFFFFFFFF`. It covers the last two 4 MB ranges exactly. It needs 2 level-2 tables.
3. Level-2 tables = 4. There is 1 level-1 table.
4. Size = 8 KB + 4 × 8 KB.

**4 level-2 tables. Full page table = 40 KB.**

**D)**

1. Flat: 2^20 entries × 8 bytes = 8 MB = 8192 KB.
2. Ratio = 8192 KB / 40 KB = 204.8.

**8 MB. It is about 205 times larger.**

**E)** One access for the level-1 entry, one for the level-2 entry, one for the data. **3 memory accesses.** [s16]

**F)**

1. All 1024 level-2 tables exist.
2. Size = 8 KB + 1024 × 8 KB = 8200 KB.

**8200 KB. This is 8 KB more than the flat table (8192 KB).** A multi-level table saves memory only if the program uses a small part of the address space.

### B3. Translation with a page table

**A)** Page offset = 12 bits (bits 11 through 0). VPN = bits 15 through 12 = 4 bits. **A flat table has 2^4 = 16 entries.**

**B)** Method for each access:

1. The first hex digit is the VPN. The last three hex digits are the page offset.
2. Find the entry for the VPN.
3. If the page is invalid or on the disk, there is no physical address now. The processor raises an exception.
4. If the entry does not permit this type of access, the processor raises an exception. [s23]
5. If not, physical address = PPN (2 hex digits) followed by the offset (3 hex digits).

| Access | VPN | Page offset | Physical address, or what occurs |
|---|---|---|---|
| Load from 0x3A7C | 0x3 | 0xA7C | **0xA1A7C** (R is permitted) |
| Store to 0x2010 | 0x2 | 0x010 | **exception**: the page is read-only |
| Fetch the instruction at 0x1FFC | 0x1 | 0xFFC | **0x3DFFC** (X is permitted) |
| Store to 0x0444 | 0x0 | 0x444 | **exception**: the page has R and X, no W |
| Load from 0x4ABC | 0x4 | 0xABC | **exception**: the page is on the disk. The OS must bring it into memory first |
| Store to 0xF008 | 0xF | 0x008 | **0x10008** (W is permitted) |
| Load from 0x5000 | 0x5 | 0x000 | **exception**: the page is invalid |
| Fetch the instruction at 0xE100 | 0xE | 0x100 | **exception**: the page has R and W, no X |

Note: the slides say that an entry can show "page is on disk or invalid" [s10] and that a wrong type of access raises an exception [s23]. The slides do not describe what the OS does next. (Not in the slides: the OS loads the page from the disk and the processor tries the instruction again.)

### B4. TLB coverage and a TLB trace

**A)** 48 × 4 KB = **192 KB**. [s20]

**B)**

1. Pages = 1 MB / 4 KB = 256.
2. The TLB holds 48 translations. The array needs 256.

**256 pages. Yes, the program has TLB misses on each pass.** When the scan comes back to the first page, that translation was replaced a long time before. With LRU, each of the 256 pages gives one TLB miss on each pass.

**C)** [s20]

- Increase the TLB size. Problem: latency (a fully associative TLB checks all entries on each access).
- Increase the page size. Problem: fragmentation.

Smallest page size:

1. Necessary page size ≥ 1 MB / 48 = 21.3 KB.
2. The next power of two is 32 KB. Check: 48 × 32 KB = 1536 KB ≥ 1024 KB. With 16 KB pages: 48 × 16 KB = 768 KB, which is too small.

**32 KB pages.** (The array then uses 32 pages.)

**D)**

1. Sets = 64 / 4 = 16.
2. Set bits = log2(16) = 4. They are the lowest 4 bits of the VPN. [s21]
3. The VPN starts at bit 12.

**16 sets. Bits 15 through 12 of the virtual address select the set.**

**E)** Method: VPN = the address without its last 3 hex digits. Keep the list in LRU order. On a hit, move the VPN to the end. On a miss with a full TLB, remove the first VPN.

| Access | VPN | Page offset | TLB hit? | TLB content after the access (LRU first) |
|---|---|---|---|---|
| 0x00007123 | 0x00007 | 0x123 | miss | 7 |
| 0x00008FF0 | 0x00008 | 0xFF0 | miss | 7, 8 |
| 0x00007FFC | 0x00007 | 0xFFC | **hit** | 8, 7 |
| 0x00009000 | 0x00009 | 0x000 | miss | 8, 7, 9 |
| 0x0000A010 | 0x0000A | 0x010 | miss (replaces 8) | 7, 9, A |
| 0x00007800 | 0x00007 | 0x800 | **hit** | 9, A, 7 |
| 0x00008004 | 0x00008 | 0x004 | miss (replaces 9) | A, 7, 8 |
| 0x00009ABC | 0x00009 | 0xABC | miss (replaces A) | 7, 8, 9 |
| 0x0000A000 | 0x0000A | 0x000 | miss (replaces 7) | 8, 9, A |
| 0x00008888 | 0x00008 | 0x888 | **hit** | 9, A, 8 |

**3 hits, 7 misses.**

Points to see: `0x00008FF0` and `0x00009000` are 16 bytes apart, but they are in different pages. `0x00007123` and `0x00007FFC` are far apart, but they are in the same page.

### B5. TLBs and caches

**A)** **No.** The cache is physically indexed and physically tagged. It needs the physical address to select the set. The TLB must give the physical address first. Thus the TLB access and the cache access are in series. [L10 s22-s23]

Note: in this cache, offset bits + index bits = 12 = the page offset bits. A cache with this shape can be virtually indexed and can then overlap with the TLB (L10, VIPT). But the statement says that this cache is physically indexed. Answer the question for the cache as it is given.

**B)**

1. Lines = 8192 / 16 = 512. Sets = 512 / 2 = 256.
2. Offset = log2(16) = 4 bits. Index = log2(256) = 8 bits. Tag = 32 − 12 = 20 bits.
3. Page offset = log2(4096) = 12 bits. VPN = 20 bits.

| Cache: name of the part | **tag** | **index** | **offset** |
|---|---|---|---|
| Bits used | 31 through **12** | **11** through **4** | **3** through 0 |

| TLB: name of the part | **virtual page number** | **page offset** |
|---|---|---|
| Bits used | 31 through **12** | **11** through 0 |

**C)** All field borders are on hex digit borders. For the cache: tag = first 5 hex digits, index = next 2 digits, offset = last digit. For the TLB: VPN = first 5 digits, offset = last 3 digits.

| Access | Cache: tag / index / offset | Cache hit? | TLB: VPN / offset | TLB hit? |
|---|---|---|---|---|
| LD 0x00012344 | 00012 / 34 / 4 | miss | 00012 / 344 | miss |
| ST 0x00012348 | 00012 / 34 / 8 | **hit** | 00012 / 348 | **hit** |
| LD 0x00013340 | 00013 / 34 / 0 | miss | 00013 / 340 | miss |
| ST 0x00014348 | 00014 / 34 / 8 | miss | 00014 / 348 | miss |
| LD 0x00012350 | 00012 / 35 / 0 | miss | 00012 / 350 | miss |
| LD 0x00013344 | 00013 / 34 / 4 | **hit** | 00013 / 344 | miss |
| ST 0x00012340 | 00012 / 34 / 0 | miss | 00012 / 340 | **hit** |
| LD 0x00014340 | 00014 / 34 / 0 | miss | 00014 / 340 | miss |

**Cache: 2 hits, 6 misses. TLB: 2 hits, 6 misses.**

State after each access (LRU first, `d` = dirty):

| Access | Set 0x34 of the cache | TLB |
|---|---|---|
| 1 | 12 | 12 |
| 2 | 12d | 12 |
| 3 | 12d, 13 | 12, 13 |
| 4 | 13, 14d (12d goes out) | 13, 14 (12 goes out) |
| 5 | 13, 14d (set 0x35 gets tag 12) | 14, 12 (13 goes out) |
| 6 | 14d, 13 | 12, 13 (14 goes out) |
| 7 | 13, 12d (14d goes out) | 13, 12 |
| 8 | 12d, 14 (13 goes out) | 12, 14 (13 goes out) |

Points to see:

- Access 5 goes to set `0x35`, not set `0x34`. It is a miss although tag `0x00012` was in the cache before.
- Access 6 is a cache hit and a TLB miss. Access 7 is a cache miss and a TLB hit. The two structures are independent.
- Access 6 makes tag 13 the most recently used line of set `0x34`. Thus access 7 replaces tag 14.

**D)** **2 write-backs.**

- Access 4 (`ST 0x00014348`) replaces the block with tag `0x00012`. That block is dirty because of the store of access 2.
- Access 7 (`ST 0x00012340`) replaces the block with tag `0x00014`. That block is dirty because of the store of access 4.
- Access 8 replaces the block with tag `0x00013`. That block is clean. No write-back.

### B6. Protection and privilege

**A)** [s23]

| Page | Permissions | An access that raises an exception |
|---|---|---|
| Code | R X (or X only) | a store to the page |
| Constants | R | a store to the page (or a jump into it) |
| Data | R W | a jump into the page (execution) |

**B)** In user mode, a privileged instruction causes an **"unknown instruction" exception**. The processor saves the mode, changes to system mode and runs the handler of the OS. The TLB does not change. [s24, s25]

The instruction must be privileged because a TLB entry decides which physical page a virtual page gets to. An application that can write the TLB can map any physical page. Then it can read and write the memory of the OS and of all other processes. (The reason is not written on the slides. The slide asks the question on s24.)

**C)** [s24]

1. The interrupt saves the current mode (user mode).
2. The processor changes to system mode.
3. The interrupt handler of the OS runs in system mode. It can access physical memory and use privileged instructions.
4. The return from the interrupt (`RETI` in x86) sets the mode back to what it was: user mode.

**D)** **No.** This is trick question 2 of the lecture. The system does not map the device pages into the address space of the process. For the user process, all its pages are normal memory. It cannot address the device registers, so it cannot access them. The application must use system calls (read, write, seek). [s27]

## Part C

### C1. A TLB and a cache with a real page table

**A)**

1. Page offset = log2(1024) = 10 bits: bits 9 through 0. VPN = bits 15 through 10 (6 bits).
2. Cache lines = 256 / 16 = 16. Direct-mapped: 16 sets.
3. Cache offset = 4 bits: bits 3 through 0. Index = 4 bits: bits 7 through 4. Tag = bits 15 through 8 of the **physical** address.

**B)** The page offset is 10 bits. This is not a multiple of 4. Write each virtual address in binary.

Method for each access:

1. Write the virtual address in binary. The top 6 bits are the VPN. The low 10 bits are the page offset.
2. Find the PPN in the page table.
3. Physical address = PPN × 1024 + page offset.
4. Divide the physical address for the cache: 2 hex digits tag, 1 digit index, 1 digit offset.

Access 1 in full: `0x1234` = `0001 0010 0011 0100`. VPN = `000100` = `0x04`. Offset = `10 0011 0100` = `0x234`. PPN = `0x21`. Physical address = `0x21` × `0x400` + `0x234` = `0x8400` + `0x234` = `0x8634`.

Access 2 in full: `0x4A38` = `0100 1010 0011 1000`. VPN = `010010` = `0x12`. Offset = `10 0011 1000` = `0x238`. PPN = `0x21`. Physical address = `0x8400` + `0x238` = `0x8638`.

| Access | VPN | Page offset | TLB hit? | Physical address | Cache tag / index / offset | Cache hit? |
|---|---|---|---|---|---|---|
| LD 0x1234 | 0x04 | 0x234 | miss | 0x8634 | 86 / 3 / 4 | miss |
| ST 0x4A38 | 0x12 | 0x238 | miss | 0x8638 | 86 / 3 / 8 | **hit** |
| LD 0x1634 | 0x05 | 0x234 | miss (replaces 04) | 0x2234 | 22 / 3 / 4 | miss |
| LD 0x4A30 | 0x12 | 0x230 | **hit** | 0x8630 | 86 / 3 / 0 | miss |
| LD 0x1230 | 0x04 | 0x230 | miss (replaces 05) | 0x8630 | 86 / 3 / 0 | **hit** |
| ST 0xFE34 | 0x3F | 0x234 | miss (replaces 12) | 0x2634 | 26 / 3 / 4 | miss |

**TLB: 1 hit, 5 misses. Cache: 2 hits, 4 misses.**

TLB content after each access (LRU first): `04` / `04, 12` / `12, 05` / `05, 12` / `12, 04` / `04, 3F`.

**C)** **1 write-back.** Access 3 replaces the block with tag `0x86`, which is dirty from the store of access 2. Access 4 replaces tag `0x22` (clean). Access 6 replaces tag `0x86`, which access 4 loaded again and no store wrote after that (clean).

**D)** **It is a cache hit.** Virtual pages `0x04` and `0x12` map to the same physical page `0x21`. The two accesses go to the same physical block `0x8630`. The cache uses physical addresses, so it sees one block.

This situation is **aliasing**: two virtual pages map to one physical page. A cache that uses virtual tags (VIVT) would see two different blocks here and could hold two copies of the same data. A physically tagged cache does not have this problem. Also see that access 2 is a TLB miss and a cache hit: the two structures are independent.

### C2. A four-level page table

**A)**

1. One table: 2^9 = 512 entries × 8 bytes = 4096 bytes = **4 KB** (exactly one page).
2. One level-4 table covers 512 pages × 4 KB = **2 MB**.
3. One level-3 table covers 512 × 2 MB = **1 GB**.
4. One level-2 table covers 512 × 1 GB = **512 GB**.

Check: the level-1 table covers 512 × 512 GB = 2^48 bytes. This is the full address space.

**B)**

1. Low region, 1 GB from address 0: 1 GB / 2 MB = 512 level-4 tables. They are exactly one level-3 range: 1 level-3 table. 1 level-2 table.
2. High region, 8 MB at the top: 8 MB / 2 MB = 4 level-4 tables. They are in the last 1 GB range: 1 more level-3 table. That range is in the last 512 GB range: 1 more level-2 table.
3. Level 1: 1 table.

| Level | Tables |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 3 | 2 |
| 4 | 516 |
| Total | 521 |

Size = 521 × 4 KB = **2084 KB** (about 2 MB).

**C)** Entries = 2^(48−12) = 2^36. Size = 2^36 × 8 bytes = 2^39 bytes = **512 GB**.

**D)** 4 accesses for the four levels + 1 for the data = **5 memory accesses**. [s16]

Without a TLB, each load, each store and each instruction fetch does 4 more memory accesses for the translation. A TLB hit removes all 4. A mapping stays the same for a long time, so most accesses are TLB hits. [s17, s18]
