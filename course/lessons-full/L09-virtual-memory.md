# L09 - Virtual Memory and Memory Protection

> **Source:** Lecture 9 slides, "Virtual Memory and Memory Protection". Slide references look like `[s12]`.
> **Exam weight: medium.** Sample Midterm P6 (25 points) asks for the TLB address breakdown and a TLB hit/miss trace together with a cache trace. Sample Final 1 P2 and Sample Final 2 P1 (VIPT caches) need pages and the TLB.
> **Rules for traces and address breakdowns:** `01-CONVENTIONS.md`, section 6.
> **After this lesson:** L10 (caches). L10 uses the TLB of this lesson.

## 1. What you must be able to do

1. Explain the difference between a virtual address and a physical address.
2. Divide a virtual address into virtual page number and page offset. Translate it with a page table.
3. Calculate the size of a flat page table and of a multi-level page table.
4. Give the 6 steps of a memory access. Explain why translation is slow.
5. Explain what a TLB is. Trace a fully associative TLB with LRU replacement. Calculate how much memory a TLB covers.
6. Compare hardware and software handling of a TLB miss.
7. Explain process IDs in the TLB, permission bits, system mode and user mode.
8. Answer the two "trick questions" of the lecture.

## 2. The ideas, one step at a time

### 2.1 Two views of memory

A real computer has a limited quantity of memory. Different computers have different quantities. A programmer does not want to write a different program for each quantity. [s2]

**The view of the program.** [s3-s4]

- Each program (each **process**: a program that is running) gets its own address space.
- With 32-bit addresses, the space is 2^32 bytes = 4 GB. With 64-bit addresses it is much larger.
- The program does not know how much real memory the computer has. If the program uses much memory, the system can move some of it to the disk ("paged to disk").
- The addresses that the program uses are **virtual addresses**.
- The slide draws the space of one 32-bit program: a kernel area, then text (the code), data, heap and stack.

**The view of the processor.** [s5]

- To do a load or a store, the processor must use the real memory. The real memory is the **physical memory**. Its addresses are **physical addresses**.
- Physical memory is frequently smaller than 4 GB. It is almost never 4 GB for each process. It is never 2^64 bytes (16 exabytes) for each process.

Thus the system must **translate** each virtual address to a physical address. The mechanism that does this is **virtual memory**.

**Check 1.** A process has 32-bit virtual addresses. The computer has 1 GB of physical memory. How large is the virtual address space of the process?

### 2.2 Pages

Memory is divided into **pages**. A page is a region of memory with a fixed size. All pages are aligned: each page starts at a multiple of the page size. A typical page size is 4 KB. [s6]

| Addresses | Page |
|---|---|
| 0 to 4095 | page 0 |
| 4096 to 8191 | page 1 |
| 8192 to 12287 | page 2 |
| 12288 to 16383 | page 3 |

Virtual memory and physical memory use the same page size. The system translates full pages, not single bytes.

**Check 2.** The page size is 4 KB. Which page holds address 10000 (decimal)?

### 2.3 The page table

The **page table** is a table that maps virtual pages to physical locations. [s7]

- Each **entry** of the table is for one virtual page.
- The entry tells where the page is. The physical location can be a page of physical memory. It can also be a place on the hard disk.
- The entry also holds permissions (for example read-only). See 2.13.

Each process has its own page table. [s8] The slide shows two processes. Each one has virtual pages at 0K, 4K, 8K and 12K. The two page tables send these pages to different physical pages, or to the disk. Thus the same virtual address in two processes is not the same data.

**Check 3.** True or false: if two processes read virtual address `0x1000`, they read the same physical memory location. Give the reason.

### 2.4 Translation of one address

The system divides a virtual address into two parts. [s9]

- **Page offset:** the position of the byte in its page. It is the lowest log2(page size) bits. For 4 KB pages it is 12 bits.
- **Virtual page number (VPN):** all the bits above the page offset. It tells which virtual page the address is in.

The page table translates the VPN to a **physical page number (PPN)**. The page offset does not change.

Procedure:

1. Divide the virtual address into VPN and page offset.
2. Read the page table entry for this VPN. It gives the PPN.
3. Put the PPN in front of the page offset. The result is the physical address.

Slide example [s9]: 32-bit addresses, 4 KB pages.

```
virtual address   0xFC51908B
                  VPN = 0xFC519 (bits 31-12)     page offset = 0x08B (bits 11-0)
page table        VPN 0xFC519  ->  PPN 0x00152
physical address  0x00152 followed by 0x08B  =  0x0015208B
```

With 4 KB pages, the offset is exactly 3 hex digits. Thus the last 3 hex digits of the address stay the same. If the page size does not give a multiple of 4 offset bits, write the address in binary first (see Example C).

**Check 4.** Pages are 4 KB. The page table maps VPN `0x00403` to PPN `0x7C001`. What is the physical address of virtual address `0x00403A10`?

### 2.5 The flat page table and its size

The simplest page table has a **flat organization**. [s10]

- It is one array. The VPN is the index into the array.
- It has one entry for each virtual page of the address space.
- An entry holds the PPN, or it tells that the page is on the disk, or that the page is invalid.
- An entry also holds meta-data: permissions, dirtiness (the page was written), and so on.

**Size of a flat page table:**

```
number of entries = 2^(virtual address bits - page offset bits)
size              = number of entries x size of one entry
```

Slide 11 asks four questions and gives no answers. The answers below are derived with these two equations. (Not in the slides.)

| Question [s11] | Calculation | Answer |
|---|---|---|
| 32-bit space, 4 KB pages, 8-byte entries | 2^(32−12) = 2^20 entries. 2^20 × 8 bytes | **8 MB** |
| The program uses only 4 MB | The array needs one entry for each virtual page, used or not used | **still 8 MB** |
| The page size is 1 MB | 2^(32−20) = 2^12 = 4096 entries. 4096 × 8 bytes | **32 KB** |
| 64-bit space (4 KB pages) | 2^(64−12) = 2^52 entries. 2^52 × 8 bytes = 2^55 bytes | about 33 million GB. **Not possible** |

What the answers show:

- Each process has its own table. An 8 MB table for a program that uses 4 MB is a bad design: the table is larger than the program.
- A larger page makes the table much smaller. It has other disadvantages (see 2.7).
- A flat table cannot work for a 64-bit address space.

**Check 5.** A system has 32-bit virtual addresses, 8 KB pages and 4-byte page table entries. How large is the flat page table?

### 2.6 Multi-level page tables

A **multi-level page table** divides the VPN into parts. Each part is the index for one level. [s12]

For two levels:

1. The **level 1** part of the VPN selects one entry in the level-1 table. This entry points to one level-2 table.
2. The **level 2** part of the VPN selects one entry in that level-2 table. This entry gives the PPN.

Why this saves memory: a level-2 table is necessary only if the program uses at least one page in its range. If the program uses no page in a range, the level-1 entry is marked "no table" and the level-2 table does not exist. (The slides show only the picture. This explanation is the usual one, and the questions on s13 and s14 need it.)

**How to calculate the size:**

1. For each level, calculate the size of one table: 2^(index bits of this level) × entry size.
2. Calculate how much virtual memory one table of the last level covers: 2^(index bits of the last level) × page size.
3. Count how many tables of the last level the program touches.
4. Do the same for each level above. There is always exactly one level-1 table.
5. Add the sizes of all tables that exist.

Slides 13 and 14 ask for the size and give no answer. The two calculations below are derived. (Not in the slides.)

**Configuration 1 [s13]: 32-bit space, 4 KB pages, 8-byte entries, 8 bits for level 1, 12 bits for level 2. The program uses 4 MB.**

- Level-1 table: 2^8 = 256 entries × 8 bytes = 2048 bytes = 2 KB.
- One level-2 table: 2^12 = 4096 entries × 8 bytes = 32 KB.
- One level-2 table covers 4096 pages × 4 KB = 16 MB of virtual addresses.
- Assumption: the 4 MB is one contiguous region, and all of it is inside one 16 MB range. (The ranges start at multiples of 16 MB.)
- Then the program needs 1 level-2 table.
- Total = 2 KB + 32 KB = **34 KB**. The flat table is 8 MB = 8192 KB. The flat table is about 241 times larger.

What changes if the 4 MB is divided: if the code is at low addresses and the stack is at high addresses, the two regions are in two different 16 MB ranges. Then there are 2 level-2 tables. Total = 2 KB + 2 × 32 KB = **66 KB**.

General rule for this configuration: total = 2 KB + 32 KB × (number of 16 MB ranges that the program touches). If the program touches all 256 ranges, the total is 2 KB + 256 × 32 KB = 8194 KB. That is a little more than the flat table.

**Configuration 2 [s14]: 32-bit space, 4 KB pages, 8-byte entries, 5 bits for level 1, 6 bits for level 2, 9 bits for level 3. The program uses 4 MB.**

- Level-1 table: 2^5 = 32 entries × 8 bytes = 256 bytes.
- One level-2 table: 2^6 = 64 entries × 8 bytes = 512 bytes.
- One level-3 table: 2^9 = 512 entries × 8 bytes = 4096 bytes = 4 KB.
- One level-3 table covers 512 pages × 4 KB = 2 MB. One level-2 table covers 64 × 2 MB = 128 MB.
- Assumption: the 4 MB is one contiguous region. It starts at a multiple of 2 MB. All of it is inside one 128 MB range.
- Then the program needs 2 level-3 tables (4 MB / 2 MB), 1 level-2 table and 1 level-1 table.
- Total = 256 + 512 + 2 × 4096 = **8960 bytes** = 8.75 KB.

What changes with a different layout:

- The region does not start at a multiple of 2 MB: it touches 3 level-3 tables. Total = 256 + 512 + 3 × 4096 = 13,056 bytes.
- The region is divided, 2 MB at low addresses and 2 MB at high addresses (each part aligned to 2 MB): 2 level-3 tables and 2 level-2 tables. Total = 256 + 2 × 512 + 2 × 4096 = 9472 bytes.

Comparison for a program that uses 4 MB: flat 8 MB, two levels 34 KB, three levels 8.75 KB. More levels give a smaller table for a program that uses a small part of its address space. The cost is in 2.8: each level adds one memory access to a translation.

**Check 6.** 32-bit space, 4 KB pages, 4-byte entries, 10 bits for level 1, 10 bits for level 2. (a) How large is one table? (b) How much virtual memory does one level-2 table cover? (c) A program uses one contiguous 4 MB region that starts at address 0. How large is its page table?

### 2.7 Choosing a page size

[s15]

- **Small pages** give more page table overhead. There are more pages, so there are more entries.
- **Large pages** permit efficient transfer to and from the disk. One large transfer is better than many small transfers. The slide compares it to a download from the Internet.
- **Small pages** give less **fragmentation**. Fragmentation here is memory inside a page that the program does not use. A large page probably has more unused bytes.

**Check 7.** Give one advantage and one disadvantage of a large page size.

### 2.8 The steps of a memory access

The program uses virtual addresses, for example `Load R1 = 0[R2]`. For each memory instruction the processor does these steps: [s16]

1. Compute the virtual address (`0[R2]`).
2. Compute the virtual page number.
3. Compute the physical address of the page table entry for this VPN.
4. Load the mapping (read the page table entry from memory).
5. Compute the physical address.
6. Do the actual load from memory.

Steps 4 and 6 are both memory accesses. The slide puts a box around steps 3 to 6 and says that they "could be repeated depending on page table organization". With a multi-level page table, the processor computes an entry address and loads an entry one time for each level.

Number of memory accesses for one load, without a TLB:

- Flat page table: 1 (page table) + 1 (data) = 2.
- Page table with N levels: N + 1.

**Effect on performance.** [s17]

- Each load or store needs two or more memory accesses.
- It is worse than that: each instruction fetch needs a translation of the PC (program counter).
- Observation: after a virtual page is mapped to a physical page, the mapping stays the same for a long time. Thus the processor can remember it.

**Check 8.** A system has a 3-level page table and no TLB. How many memory accesses does one load instruction need for its data access?

### 2.9 The TLB

The **TLB (translation look-aside buffer)** is a small cache that holds recent translations. [s18]

- It does not hold data. It holds translations: VPN to PPN.
- One TLB entry is for one page.
- **TLB hit:** the VPN of the access is in the TLB. The processor gets the PPN immediately. It does not read the page table.
- **TLB miss:** the VPN is not in the TLB. The processor must get the translation from the page table (see 2.10).

Slide example [s18]. The picture names each page by its start address in K. "VPN 8" is the virtual page that starts at 8K. It is not page number 8.

| VPN in the TLB | PPN |
|---|---|
| 0 | 20 |
| 4 | 4 |
| 12 | X |
| 8 | 16 |

An access to the virtual page at 8K finds the entry "8" and gets "PPN 16": the physical page at 16K. The slide does not explain the "X". In the picture of s7, the virtual page at 12K is on the hard disk. I read the X as "not in physical memory".

**Check 9.** What does one TLB entry hold? Does a TLB hit give the data of the load?

### 2.10 What occurs on a TLB miss

There are two options. [s19]

**Option 1: hardware TLB miss handling (x86).**

- A hardware register keeps the location of the page table.
- The hardware knows how to read the page table. This can be complex, for example with a hierarchical (multi-level) page table.
- The TLB miss stalls the instruction until the hardware finds the translation.

**Option 2: software TLB miss handling.**

1. The TLB miss raises an exception.
2. The TLB miss handler of the operating system (OS) finds the translation. The OS can use any page table structure.
3. The handler writes the translation into the TLB. This needs a special privileged instruction (see 2.14).
4. The processor tries the instruction again. It is now probably a TLB hit.

| | Hardware handling | Software handling |
|---|---|---|
| Who reads the page table | the hardware | the OS handler |
| Page table structure | fixed by the hardware | any structure |
| How the instruction waits | it stalls | exception, then retry |

**Check 10.** Which option needs a privileged instruction that writes the TLB? Which option permits the OS to select the page table structure?

### 2.11 TLB design

**Fully associative TLB.** [s20]

- TLBs were fully associative in the past. A mapping can be in any TLB entry.
- Thus the TLB must check all entries on each access.
- For low latency, the TLB has few entries.
- But each entry is for a full page, so few entries cover much memory.

The slide asks: a 32-entry TLB with 4 KB pages covers how large a working set with no TLB misses? Answer: 32 × 4 KB = **128 KB**. (The slide gives no answer. This quantity is frequently called "TLB reach". That name is not in the slides.)

```
memory that the TLB covers = number of entries x page size
```

If there are many TLB misses, there are two options, and each has a problem: [s20]

- Increase the TLB size. Problem: latency.
- Increase the page size. Problem: fragmentation.

**Set-associative TLB.** [s21]

- Programs get larger. A larger working set means more active pages. The TLB must remember more mappings.
- New processors have larger TLBs that are set-associative. A mapping can go only into a specific part of the TLB (one set).
- The lowest bits of the VPN select the set. This is the same idea as the index of a cache (L10).

**Multi-level TLBs (L1 and L2).** [s21]

- If the mapping is not in the L1 TLB, the processor checks the L2 TLB. If it is not there, the processor reads the page table in memory.
- The L1 TLB is small for speed. The L2 TLB is larger to get a better hit rate.

**How to trace a TLB on an exam.** The exam TLB is fully associative with LRU replacement (Sample Midterm P6).

1. Calculate the VPN of the address. For 4 KB pages, remove the last 3 hex digits.
2. If the VPN is in the TLB, it is a hit. If not, it is a miss.
3. On a miss, add the VPN. If the TLB is full, replace the least recently used VPN.
4. On each access (hit or miss), the VPN becomes the most recently used one.

Keep the TLB content as a list in order of last use. The first item is the next one to replace. Loads and stores are the same for the TLB.

**Check 11.** A TLB has 64 entries. Pages are 8 KB. How much memory does the TLB cover?

### 2.12 Process changes

A **context switch** is the change from one running process to a different process. After a context switch, the content of the TLB is not valid. The same VPN in the new process maps to a different PPN. [s22]

Without a different mechanism, the system must flush (empty) the TLB on each context switch. The slide gives a better method:

- Add a **process ID (PID)** to each TLB entry.
- An entry is a hit only if its PID and its VPN are both equal to those of the access.
- The system flushes the TLB only when it recycles PIDs (gives an old PID to a new process).

Slide example [s22]. Each entry is PID, VPN, PPN.

| PID | VPN | PPN |
|---|---|---|
| 0 | 4 | 20 |
| 1 | 0 | 32 |
| 1 | 12 | 36 |
| 0 | 8 | 28 |
| 0 | 0 | 16 |
| 0 | 12 | 8 |
| 1 | 8 | 44 |
| 1 | 4 | 52 |

Process 0 accesses VPN 8: the entry (0, 8) gives PPN 28. Process 1 accesses VPN 8: the entry (1, 8) gives PPN 44. The same VPN gives two different results, and the two entries can be in the TLB together.

**Check 12.** Use the table above. Which PPN does process 1 get for VPN 4? Which PPN does process 0 get for VPN 4?

### 2.13 Memory protection

Not all memory locations are the same. [s23]

- Some are only for execution (code). An accidental write can change the code and cause a crash or worse.
- Some are only for reading. Example: constants of the program, such as `const pi=3.1415;`.
- Some are for reading and writing. Most data of a program is in this group.

Thus each page has **permission bits**:

- Separate bits R (read), W (write), X (execute), or codes such as RO, RW, RX.
- They are in each page table entry and in each TLB entry.
- The processor checks the permission during translation.
- If the access is of the wrong type, the processor raises an exception.

**Check 13.** A page has the permissions R and X. The program does a store to this page. What occurs?

### 2.14 System mode and user mode

The OS must be able to do many things that applications cannot do. [s24]

- The OS must read and write any memory.
- The OS must access physical memory directly, with no translation.
- The OS must use instructions that applications cannot use.

The slide asks three questions and gives no answers. These answers are mine. (Not in the slides.)

| Question [s24] | Answer |
|---|---|
| How does the OS load a program? | It writes the code and the data of the program into physical pages. It makes the page table of the new process. It must write to pages that the program itself cannot write (code pages). Thus the OS needs access to any memory. |
| Can the page table address be a virtual address? | No. To translate a virtual address, the processor needs the page table. If the address of the page table is virtual, the translation needs the page table again, with no end. The page table pointer holds a physical address. This is one reason for direct physical access. |
| Can applications change the page table pointer or write to the TLB? | No. An application that can do this can map any physical page into its space. Then it can read and write the memory of all other processes. |

**Two modes.** The processor always knows its current mode. [s24]

- **User mode:** for applications.
- **System mode** (privileged mode): for the OS.
- An exception or an interrupt saves the current mode and changes to system mode.
- The return from an interrupt (`RETI` in x86) sets the mode back to what it was.

**What system mode permits.** [s25]

- Access to physical memory: the processor skips the address translation and the permission checks.
- Execution of special instructions (**privileged instructions**).
- In user mode, a privileged instruction causes an "unknown instruction" exception.
- Most privileged instructions give access to privileged registers. Examples: the page table pointer (TLB misses use it) and the interrupt vector table (the processor uses it to handle interrupts and exceptions).

**Check 14.** A user program executes the instruction that writes the page table pointer. What occurs?

### 2.15 The two trick questions

**Trick question 1: how does the system prevent a user application from modifying its own page table?** [s26]

- The page table is stored in memory.
- The wrong answer: use permission bits to prevent writes to those pages.
- The answer of the lecture: **the system does not map the page table into the address space of the process.** For the user process, the page table does not exist. The process cannot give an address for it. If it cannot address the page table, it cannot access it.

**Trick question 2: how does the system prevent a user application from directly accessing I/O devices?** [s27]

- Applications must use system calls (for example read, write, seek).
- Device control registers and data registers are memory-mapped. They look like memory locations.
- The wrong answer: use permission bits to prevent writes to those pages.
- The answer of the lecture: **the system does not map those pages into the address space of the process.** For the user process, all its pages are normal memory. If it cannot address the device, it cannot access it.

The two answers use one idea: a user process can only name virtual addresses. The page table decides which physical locations those addresses can get to. A physical location with no virtual address is not accessible.

**Check 15.** Why are permission bits not necessary to protect the page table from a user process?

## 3. Worked examples (exam style)

### Example A: TLB and cache together

A processor has a 4 KB, direct-mapped, write-back, write-allocate, physically indexed, physically tagged (PIPT) data cache with 16-byte blocks. It has a fully associative data TLB with 2 entries and LRU replacement. Virtual and physical addresses are 32 bits. Pages are 4 KB. In this example, each physical address is equal to its virtual address. The cache and the TLB start empty.

Trace: `LD 0x00401A30`, `ST 0x00401A38`, `LD 0x00402A34`, `LD 0x00403110`, `LD 0x00402A3C`, `ST 0x00401A30`.

**Step 1: can the TLB access and the cache access overlap?** No. The cache is physically indexed. It needs the physical address before it can select a line. The TLB must complete first. (L10, section 2.7.)

**Step 2: breakdown for the cache** (method of L10).

- Lines = 4096 / 16 = 256. Direct-mapped, so 256 sets.
- Offset = log2(16) = 4 bits: bits 3 through 0.
- Index = log2(256) = 8 bits: bits 11 through 4.
- Tag = bits 31 through 12.

**Step 3: breakdown for the TLB.**

- Page offset = log2(4096) = 12 bits: bits 11 through 0.
- Virtual page number = bits 31 through 12.

**Step 4: trace.** `0x00401A30`: for the cache, tag `0x00401`, index `0xA3`, offset `0x0`. For the TLB, VPN `0x00401`, page offset `0xA30`.

| Access | Cache: tag / index / offset | Cache hit? | TLB: VPN / offset | TLB hit? | TLB after the access (LRU first) |
|---|---|---|---|---|---|
| LD 0x00401A30 | 00401 / A3 / 0 | miss | 00401 / A30 | miss | 401 |
| ST 0x00401A38 | 00401 / A3 / 8 | **hit** | 00401 / A38 | **hit** | 401 |
| LD 0x00402A34 | 00402 / A3 / 4 | miss, write-back | 00402 / A34 | miss | 401, 402 |
| LD 0x00403110 | 00403 / 11 / 0 | miss | 00403 / 110 | miss | 402, 403 |
| LD 0x00402A3C | 00402 / A3 / C | **hit** | 00402 / A3C | **hit** | 403, 402 |
| ST 0x00401A30 | 00401 / A3 / 0 | miss | 00401 / A30 | miss | 402, 401 |

**Result:** cache: 2 hits, 4 misses, 1 write-back. TLB: 2 hits, 4 misses.

Points to see:

- Access 3 replaces the line of access 2 in set `0xA3`. That line is dirty (the store of access 2), so there is one write-back.
- Access 4 fills the TLB: the TLB has only 2 entries. Page `0x401` is the least recently used, so it goes out.
- Access 5 makes page `0x402` the most recently used. Thus access 6 replaces page `0x403`, not page `0x402`.
- Access 6 replaces the clean block with tag `0x00402`. There is no write-back.

### Example B: size of a three-level page table

A system has 36-bit virtual addresses, 4 KB pages and 8-byte entries. The page table has three levels with 8 index bits each. A program uses 6 MB that starts at address 0, and 1 MB at the top of the address space.

1. Check the bits: 36 − 12 = 24 VPN bits = 8 + 8 + 8. Correct.
2. Each table has 2^8 = 256 entries × 8 bytes = 2 KB.
3. One level-3 table covers 256 pages × 4 KB = 1 MB. One level-2 table covers 256 × 1 MB = 256 MB.
4. Low region: 6 MB from address 0 = 6 level-3 tables. All are in the first 256 MB: 1 level-2 table.
5. High region: 1 MB = 1 level-3 table. It is in the last 256 MB: 1 more level-2 table.
6. Tables: 1 (level 1) + 2 (level 2) + 7 (level 3) = 10 tables.
7. Size = 10 × 2 KB = **20 KB**.

Flat table for the same system: 2^24 entries × 8 bytes = 128 MB.

### Example C: translation when the page size is not 4 KB

Pages are 16 KB. The page table maps VPN 2 to PPN 5. Translate the virtual address `0xABCD`.

1. Offset bits = log2(16 KB) = 14. This is not a multiple of 4. Write the binary.
2. `0xABCD` = `1010 1011 1100 1101`.
3. Page offset = the low 14 bits = `10 1011 1100 1101` = `0x2BCD`.
4. VPN = the remaining upper bits = `10` = 2.
5. PPN = 5 = `101`.
6. Physical address = `101` followed by the 14 offset bits = `1 0110 1011 1100 1101` = **`0x16BCD`**.

Check with arithmetic: 5 × 16384 + `0x2BCD` = `0x14000` + `0x2BCD` = `0x16BCD`.

### Example D: memory that a TLB covers

A fully associative TLB has 64 entries.

- With 4 KB pages: 64 × 4 KB = **256 KB**.
- A program scans a 1 MB array again and again. The array has 1 MB / 4 KB = 256 pages. The TLB holds 64. The scan has TLB misses on each pass.
- With 2 MB pages: 64 × 2 MB = **128 MB**. The array is in one page. After the first access there are no TLB misses.
- The cost of 2 MB pages is fragmentation: a program that needs 10 KB gets a 2 MB page.

## 4. Common mistakes

- You use the page table entry size in place of the page size when you count the offset bits. Offset bits = log2(page size).
- You make the flat table smaller because the program is small. The flat table always has one entry for each virtual page of the address space.
- You count only the tables of the last level in a multi-level table. Add the tables of all levels.
- You assume that a small program always needs one last-level table. Check where its regions are. Two regions that are far apart need separate tables.
- You change the page offset in a translation. Only the VPN changes.
- You say that the TLB holds data. It holds translations.
- You make one TLB entry for each cache block. One TLB entry is for one full page.
- You do not update the LRU order of the TLB on a hit.
- You say that a TLB miss means that the page is on the disk. A TLB miss means only that the translation is not in the TLB. The page table has it.
- You answer the trick questions with "permission bits". The answer is: the pages are not mapped into the address space of the process.

## 5. Summary sheet

```
page offset bits = log2(page size)            VPN = all bits above the offset
physical address = PPN followed by the same page offset
flat table size  = 2^(VA bits - offset bits) * entry size
one table of a level = 2^(index bits of that level) * entry size
one last-level table covers 2^(its index bits) * page size
multi-level size = sum of all tables that exist (always 1 table at level 1)
memory accesses per load, no TLB = levels + 1
memory that a TLB covers = entries * page size
TLB hit with PIDs: PID and VPN are both equal
```

| Topic | Key facts |
|---|---|
| Flat table, 32-bit, 4 KB, 8-byte entries | 8 MB for each process, used or not |
| Two levels (8 + 12), program of 4 MB | 34 KB (one contiguous region) |
| Three levels (5 + 6 + 9), program of 4 MB | 8960 bytes (one contiguous, aligned region) |
| Small pages | more table overhead, less fragmentation |
| Large pages | efficient disk transfer, more fragmentation |
| Hardware TLB miss handling | hardware reads the page table, the instruction stalls (x86) |
| Software TLB miss handling | exception, OS handler, privileged TLB write, retry |
| Context switch | add a PID to each TLB entry. Flush only when PIDs are recycled |
| Permission bits | R, W, X for each page, in page table entries and TLB entries |
| System mode | physical memory access, privileged instructions |
| User mode | privileged instruction gives an "unknown instruction" exception |
| Trick questions | page table and device pages are not mapped into the process |

## 6. Answers to the checks

1. 2^32 bytes = 4 GB. The size of the physical memory does not change it.
2. 10000 / 4096 = 2.44. The address is in page 2 (8192 to 12287).
3. False. Each process has its own page table. The same virtual address maps to different physical locations.
4. VPN `0x00403`, offset `0xA10`. Physical address = `0x7C001A10`.
5. Offset = 13 bits. Entries = 2^19. Size = 2^19 × 4 bytes = 2 MB.
6. (a) 2^10 × 4 bytes = 4 KB for each table (level 1 and level 2). (b) 1024 pages × 4 KB = 4 MB. (c) The region is exactly one level-2 range. Total = 4 KB + 4 KB = 8 KB.
7. Advantage: less page table overhead, or efficient transfer to and from the disk. Disadvantage: more fragmentation (more unused bytes in a page).
8. 3 (one for each level) + 1 (the data) = 4.
9. A TLB entry holds one translation, VPN to PPN (with permission bits, and a PID in some designs). A TLB hit gives only the PPN. The data comes from the cache or from memory.
10. Software handling needs the privileged TLB write instruction. Software handling also permits any page table structure.
11. 64 × 8 KB = 512 KB.
12. Process 1, VPN 4: PPN 52. Process 0, VPN 4: PPN 20.
13. The permission check during translation fails. The processor raises an exception. The store does not occur.
14. The instruction is privileged. In user mode it causes an "unknown instruction" exception. The processor changes to system mode and the OS handles the exception.
15. The page table is not mapped into the address space of the process. The process has no virtual address for it, so it cannot access it.

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- Start with 2.1 to 2.4 slowly. The learner must be able to divide an address into VPN and page offset without help before you go to 2.5.
- Spend most time on: page table sizes (2.5, 2.6, Example B), and the TLB trace (2.11, Example A). These are the calculation topics.
- The exam evidence is Sample Midterm P6: TLB breakdown plus a TLB hit/miss column next to a cache trace. Practise the TLB column until it is automatic. The cache column uses the method of L10. If the learner has not done L10, do only the TLB column of Example A and come back later.
- The size answers for s11, s13 and s14 are derived. The slides give only the questions. Tell the learner to state the layout assumption (contiguous, aligned) in an exam answer.
- The slides on s18 and s22 name pages by their start address in K. Tell the learner, or the numbers look wrong.
- 2.12 to 2.15 are concept topics. Ask the learner to explain each one in two sentences. The two trick questions (2.15) are probable short-answer questions.
- Do not teach PIPT, VIVT and VIPT here. They are in L10, section 2.7.
- After the lesson, send the learner to `problems/P09-virtual-memory.md`.
