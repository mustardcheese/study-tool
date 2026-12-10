# P09 - Virtual Memory and Memory Protection: practice problems
> Solutions: `solutions/S09-virtual-memory.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

## Part A: quick checks (about 1-2 minutes each)

A1. Define "virtual address" and "physical address". Which one does a program use?

A2. A system has 32-bit virtual addresses and 16 KB pages. How many bits is the page offset? How many bits is the virtual page number (VPN)?

A3. Pages are 4 KB. The page table maps VPN `0x12345` to physical page number (PPN) `0x00777`. What is the physical address of virtual address `0x12345ABC`?

A4. A system has 32-bit virtual addresses, 4 KB pages and 8-byte page table entries. How large is the flat page table of one process? Does the size change if the process uses only 1 MB?

A5. A fully associative TLB has 64 entries. Pages are 4 KB. How much memory does the TLB cover?

A6. True or false, with a reason: "On a TLB hit, the TLB gives the data of the load."

A7. Name the two options for TLB miss handling. Which one can use any page table structure?

A8. True or false, with a reason: "The system must always flush the TLB on a context switch."

A9. Where does the system keep the permission bits of a page? When does the processor check them?

A10. How does the system prevent a user application from modifying its own page table?

## Part B: exam-style problems

### B1. [12 points, 10 minutes] Flat page table

A system has 40-bit virtual addresses and 16 KB pages. Each page table entry is 8 bytes. The page table is flat.

A) [3 points] How is a virtual address broken down for translation?

| Name of the part | ?? | ?? |
|---|---|---|
| Bits used | 39 through ?? | ?? through 0 |

B) [3 points] How large is the page table of one process?

C) [2 points] A process uses only 64 MB of memory. How large is its page table? How many of the entries does the process use?

D) [2 points] The page size changes to 4 MB. How large is the page table now?

E) [2 points] Give one disadvantage of the 4 MB page. Explain:

### B2. [15 points, 12 minutes] Multi-level page table

A system has 32-bit virtual addresses and 4 KB pages. Each page table entry is 8 bytes. The page table has two levels. Each level uses 10 bits of the virtual page number.

A program uses these two regions and no other memory:

- 8 MB of code and data that starts at virtual address `0x00000000`.
- 8 MB of stack that ends at the top of the address space (the last byte is `0xFFFFFFFF`).

A) [3 points] How large is the level-1 table? How large is one level-2 table?

B) [2 points] How much virtual memory does one level-2 table cover?

C) [4 points] How many level-2 tables does this program need? How large is the full page table of this program?

D) [2 points] How large is a flat page table for this system? How many times larger is it than your answer to C?

E) [2 points] There is no TLB. How many memory accesses does one load instruction need for its data access with this two-level table?

F) [2 points] A different program uses all 4 GB of its address space. How large is its two-level page table? Compare it with the flat table.

### B3. [12 points, 10 minutes] Translation with a page table

A small system has 16-bit virtual addresses, 20-bit physical addresses and 4 KB pages. The page table of the current process is below. A page that is not in the table is invalid.

| VPN | Location | PPN | Permissions |
|---|---|---|---|
| 0x0 | memory | 0x3C | R X |
| 0x1 | memory | 0x3D | R X |
| 0x2 | memory | 0x07 | R |
| 0x3 | memory | 0xA1 | R W |
| 0x4 | disk | none | R W |
| 0xE | memory | 0x52 | R W |
| 0xF | memory | 0x10 | R W |

A) [2 points] How many entries does a flat page table have in this system? Which bits of the virtual address are the VPN?

B) [10 points] For each access, give the VPN and the page offset. Then give the physical address, or tell what occurs.

| Access | VPN | Page offset | Physical address, or what occurs |
|---|---|---|---|
| Load from 0x3A7C | | | |
| Store to 0x2010 | | | |
| Fetch the instruction at 0x1FFC | | | |
| Store to 0x0444 | | | |
| Load from 0x4ABC | | | |
| Store to 0xF008 | | | |
| Load from 0x5000 | | | |
| Fetch the instruction at 0xE100 | | | |

### B4. [15 points, 12 minutes] TLB coverage and a TLB trace

A processor has a fully associative data TLB with LRU replacement. The system uses 32-bit virtual addresses.

A) [2 points] The TLB has 48 entries and pages are 4 KB. How much memory does the TLB cover?

B) [3 points] A program reads a 1 MB array again and again, first element to last element. How many pages does the array use (assume that it starts at a page border)? Does the program have TLB misses after the first pass? Explain:

C) [3 points] The lecture gives two changes that decrease the number of TLB misses. Name the two changes and the problem of each one. For the 48-entry TLB, what is the smallest page size (a power of two) that covers the 1 MB array?

D) [2 points] A different TLB has 64 entries and is 4-way set-associative. Pages are 4 KB. How many sets does it have? Which bits of the virtual address select the set?

E) [5 points] Now the TLB has **3 entries** and pages are 4 KB. The TLB starts empty. Fill in the table.

| Access | VPN | Page offset | TLB hit? | TLB content after the access (LRU first) |
|---|---|---|---|---|
| 0x00007123 | | | | |
| 0x00008FF0 | | | | |
| 0x00007FFC | | | | |
| 0x00009000 | | | | |
| 0x0000A010 | | | | |
| 0x00007800 | | | | |
| 0x00008004 | | | | |
| 0x00009ABC | | | | |
| 0x0000A000 | | | | |
| 0x00008888 | | | | |

### B5. [25 points, 20 minutes] TLBs and caches

The processor has an 8 KB, 2-way set-associative, write-back, write-allocate, physically indexed, physically tagged L1 data cache with 16-byte blocks and LRU replacement. It also has a fully associative, 2-entry data TLB with LRU replacement. The system uses 32-bit virtual and physical addresses, with 4 KB pages. In this problem, the physical address of each access is equal to its virtual address.

A) [4 points] Can the TLB access and the cache access be overlapped? Why?

B) [6 points] How is the address broken down for the cache access and for the TLB access?

| Cache: name of the part | ?? | ?? | ?? |
|---|---|---|---|
| Bits used | 31 through ?? | ?? through ?? | ?? through 0 |

| TLB: name of the part | ?? | ?? |
|---|---|---|
| Bits used | 31 through ?? | ?? through 0 |

C) [12 points] The cache and the TLB start empty. The processor executes the accesses below. For each access, give the address breakdown (in hex), and tell if it is a hit in the cache and in the TLB.

| Access | Cache: address breakdown | Cache hit? | TLB: address breakdown | TLB hit? |
|---|---|---|---|---|
| LD 0x00012344 | | | | |
| ST 0x00012348 | | | | |
| LD 0x00013340 | | | | |
| ST 0x00014348 | | | | |
| LD 0x00012350 | | | | |
| LD 0x00013344 | | | | |
| ST 0x00012340 | | | | |
| LD 0x00014340 | | | | |

D) [3 points] How many write-backs occur in this sequence? Which accesses cause them?

### B6. [12 points, 10 minutes] Protection and privilege

A) [3 points] A program has a code page, a page of constants and a data page. Give the correct permissions (R, W, X) for each page. For each page, give one access type that raises an exception.

B) [3 points] A user application executes the privileged instruction that writes a translation into the TLB. What does the processor do? Explain why this instruction must be privileged.

C) [3 points] The processor is in user mode and an interrupt arrives. Describe what occurs to the mode, from the interrupt to the return from the interrupt handler.

D) [3 points] Device control registers are memory-mapped. A student says: "The OS sets the permission bits of the device pages to read-only. This is how it stops applications from writing to devices." Is this the method of the lecture? Explain:

## Part C: challenge

### C1. A TLB and a cache with a real page table

A system has 16-bit virtual addresses, 16-bit physical addresses and **1 KB pages**. The fully associative TLB has 2 entries and LRU replacement. The data cache is 256 bytes, direct-mapped, write-back, write-allocate, physically indexed and physically tagged, with 16-byte blocks. The TLB and the cache start empty. The page table of the process has these entries:

| VPN | PPN |
|---|---|
| 0x04 | 0x21 |
| 0x05 | 0x08 |
| 0x12 | 0x21 |
| 0x3F | 0x09 |

A) Give the bit ranges of the VPN and the page offset. Give the bit ranges of the cache tag, index and offset (in the physical address).

B) Fill in the table.

| Access | VPN | Page offset | TLB hit? | Physical address | Cache tag / index / offset | Cache hit? |
|---|---|---|---|---|---|---|
| LD 0x1234 | | | | | | |
| ST 0x4A38 | | | | | | |
| LD 0x1634 | | | | | | |
| LD 0x4A30 | | | | | | |
| LD 0x1230 | | | | | | |
| ST 0xFE34 | | | | | | |

C) How many write-backs occur?

D) Access 2 has a different virtual address from access 1. Is it a cache hit or a cache miss? Explain why. What is the name of this situation (see L10, section 2.7)?

### C2. A four-level page table

A system has 48-bit virtual addresses, 4 KB pages and 8-byte page table entries. The page table has four levels. Each level uses 9 bits of the virtual page number.

A) How large is one table (at any level)? How much virtual memory does one table of the last level (level 4) cover? How much does one level-3 table cover? One level-2 table?

B) A program uses 1 GB that starts at virtual address 0, and an 8 MB stack that ends at the top of the address space. How many tables exist at each level? How large is the full page table?

C) How large is a flat page table for this system?

D) There is no TLB. How many memory accesses does one load need for its data access? Explain why this system must have a TLB.
