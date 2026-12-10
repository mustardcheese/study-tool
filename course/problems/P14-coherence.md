# P14 - Cache Coherence: practice problems
> Solutions: `solutions/S14-coherence.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

In all problems: LB = load byte, SB = store byte, LD = load, ST = store. All addresses are physical addresses. All caches are physically indexed and tagged. A line in state I keeps its tag.

## Part A: quick checks (about 1-2 minutes each)

A1. Give the three properties of a coherent memory system. Use one short sentence for each.

A2. True or false, with a reason: "In MSI, a store to a block in state S needs no bus request, because the cache already has the data."

A3. MESI. A cache has block B in state E. Its processor stores to B. Is there a bus broadcast? What is the new state?

A4. MESI. A processor has a load miss on block B. In which case is the new state E? In which case is it S? Which bus signal decides, and how does it operate?

A5. P0 and P1 each have a copy of one block. P0 writes 6 times to the same word of the block. P1 does not access the block. How many bus messages does a write-update protocol send? How many does a write-invalidate protocol send?

A6. MESI, two caches, one block. Give each pair of states that is possible. Give each pair that is never possible.

A7. A direct-mapped cache has eight 32-byte blocks. Addresses are 16 bits. Give the tag, the row (index) and the offset of address `0x4D6C`.

A8. MOESI. What does state O mean? Give two responsibilities of the cache that has a block in O.

A9. Directory. A system has four nodes, P0 to P3. The entry of block B has D = 1 and P = 0100 (the bits are P[0] P[1] P[2] P[3]). P3 has a read miss on B. Give D and P after the access. Who supplies the data?

A10. P0 has a miss on variable `u`. P0 had the block in its cache before. The block became invalid because P1 wrote variable `v`, which is in the same block. P1 never wrote `u`. Give the name of this type of miss. Give one method to remove it.

## Part B: exam-style problems

### B1. [14 points, 12 minutes] MESI table trace

A shared-memory bus-based multiprocessor has two processors. Each processor has a direct-mapped L1 cache with sixteen 4096-byte blocks. Addresses are 32-bit physical addresses. The MESI coherence protocol is used. The current state of the two caches is:

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | S | 0x1200 | S | 0x1200 |
| 1 | E | 0x1201 | I | 0x1201 |
| 2 | I | 0x1200 | M | 0x1200 |
| 3 | M | 0x12FF | I | 0x1200 |
| 4 | S | 0x1201 | S | 0x1201 |
| 5 | I | 0x12FF | E | 0x12FF |
| 6 | E | 0x1200 | S | 0x1201 |
| 7 | S | 0x12FF | I | 0x12FF |
| 8 | M | 0x1201 | I | 0x1201 |
| 9 | I | 0x1200 | I | 0x12FF |
| A | S | 0x1200 | S | 0x1200 |
| B | E | 0x12FF | M | 0x1201 |
| C | I | 0x1201 | S | 0x1201 |
| D | M | 0x1200 | E | 0x1201 |
| E | S | 0x12FF | S | 0x12FF |
| F | I | 0x12FF | M | 0x12FF |

The accesses occur in the given order. Each access starts from the state that the previous accesses left.

A) The next access is on P0, which executes SB to address `0x12011F00`.

- [1 point] Does this access result in a bus broadcast? (Yes or No) ______
- [1 point] What is the new content of row 1 in P0's and P1's caches? P0: ______ P1: ______

B) The next access is on P1, which executes LB to address `0x12003008`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row 3 in P0's and P1's caches? P0: ______ P1: ______

C) The next access is on P0, which executes SB to address `0x12003010`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row 3 in P0's and P1's caches? P0: ______ P1: ______

D) The next access is on P1, which executes SB to address `0x1200A123`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row A in P0's and P1's caches? P0: ______ P1: ______

E) The next access is on P0, which executes LB to address `0x12FFF800`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row F in P0's and P1's caches? P0: ______ P1: ______

F) The next access is on P1, which executes SB to address `0x1201C040`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row C in P0's and P1's caches? P0: ______ P1: ______

G) The next access is on P0, which executes LB to address `0x1201B000`.

- [1 point] Does this access result in a bus broadcast? ______
- [1 point] What is the new content of row B in P0's and P1's caches? P0: ______ P1: ______

### B2. [18 points, 15 minutes] MESI table trace, fields not on hex digit borders

A shared-memory bus-based multiprocessor has two processors. Each processor has a direct-mapped L1 cache with eight 64-byte blocks. Addresses are 16-bit physical addresses. The MESI coherence protocol is used. The current state of the two caches is:

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | E | 0x5A | I | 0x5A |
| 1 | S | 0x13 | S | 0x13 |
| 2 | M | 0x5B | I | 0x13 |
| 3 | I | 0x13 | E | 0x13 |
| 4 | S | 0x5A | S | 0x5B |
| 5 | I | 0x5B | M | 0x5B |
| 6 | E | 0x13 | M | 0x5A |
| 7 | I | 0x5A | I | 0x5A |

A) [2 points] Which bits of the address are the tag, the index and the offset?

B) [14 points] The accesses below occur in the given order. For each access, give the row, say if there is a bus broadcast, and give the new content of that row in the two caches.

| # | Access | Row | Bus broadcast? | P0 row after (State, Tag) | P1 row after (State, Tag) |
|---|---|---|---|---|---|
| 1 | P0 SB `0xB42C` | | | | |
| 2 | P1 LB `0xB405` | | | | |
| 3 | P1 SB `0xB691` | | | | |
| 4 | P0 LB `0x2648` | | | | |
| 5 | P0 LB `0x26FF` | | | | |
| 6 | P0 SB `0xB700` | | | | |
| 7 | P1 LB `0x27A0` | | | | |

C) [2 points] In which of the seven accesses does a cache write a block back to memory because the access replaces the block? Give the access number, the processor, and the tag of the block.

### B3. [25 points, 20 minutes] Shortest sequences

A shared-memory bus-based multiprocessor has two processors. Each processor has a small direct-mapped L1 cache with only two 16-byte blocks. Addresses are 12-bit physical addresses. The MESI coherence protocol is used. The initial state of the two caches is: all lines in state I with tag 0.

For parts A to D, give the shortest sequence of accesses that results in the given cache state, from the initial state. The minimum number of accesses is fewer than five in each part. Use this table for each answer:

| Access # | Processor 0 or 1? | Load or Store? | Address? |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |

A) [3 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | I | 0 | I | 0 |
| 1 | M | 3 | I | 3 |

B) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | S | 2 | E | 1 |
| 1 | I | 0 | I | 0 |

C) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | I | 0 | I | 0 |
| 1 | E | 3 | I | 3 |

D) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | S | 1 | S | 1 |
| 1 | M | 3 | I | 3 |

E) [5 points] The following state cannot happen. Explain why:

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | M | 2 | S | 2 |
| 1 | I | 0 | I | 0 |

F) [5 points] The following state cannot happen. Explain why:

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | I | 1 | I | 2 |
| 1 | I | 0 | I | 0 |

### B4. [25 points, 20 minutes] Shortest sequences, four rows

A shared-memory bus-based multiprocessor has two processors. Each processor has a small direct-mapped L1 cache with only four 4-byte blocks. Addresses are 8-bit physical addresses. The MESI coherence protocol is used. The initial state of the two caches is: all lines in state I with tag 0.

In each part, the table shows only the rows that are different from the initial state. Each row that is not shown is "I, tag 0" in the two caches. Tags are in hex.

For parts A to D, give the shortest sequence of accesses (processor, load or store, address) that results in the given cache state, from the initial state. The minimum number of accesses is fewer than five in each part.

A) [3 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 1 | S | A | S | A |
| 3 | I | 0 | E | 2 |

B) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | E | 6 | I | 4 |

C) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 2 | S | 3 | M | 9 |

D) [4 points]

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | I | 8 | M | 8 |
| 3 | M | 1 | I | 1 |

E) [5 points] The following state cannot happen. Explain why. Then change one state in the table so that the state can happen, and give the shortest sequence for the changed state.

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 1 | S | 4 | S | 7 |

F) [5 points] The following state cannot happen. Explain why:

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 0 | S | 2 | I | 0 |

### B5. [14 points, 12 minutes] Bus requests of MSI and MESI

A bus-based multiprocessor has three processors, P0, P1 and P2. The program uses two blocks, X and Y. X and Y use different lines of each cache, so no access replaces a block. All caches start with X and Y in state I.

A **bus request** is a read request, a read-exclusive request or an upgrade request. Each one counts as one bus request.

The accesses occur in this order:

| # | Access | # | Access |
|---|---|---|---|
| 1 | P0 LD X | 7 | P0 LD X |
| 2 | P0 ST X | 8 | P2 ST Y |
| 3 | P1 LD X | 9 | P2 LD X |
| 4 | P1 ST X | 10 | P0 ST X |
| 5 | P2 LD Y | 11 | P1 LD Y |
| 6 | P2 ST Y | 12 | P1 ST Y |

A) [8 points] For each access, give the bus request (read, read-exclusive, upgrade or none) and the states of the accessed block in P0, P1 and P2 after the access. Do this for MSI and for MESI.

| # | Access | MSI request | MSI states of the block (P0 P1 P2) | MESI request | MESI states of the block (P0 P1 P2) |
|---|---|---|---|---|---|
| 1 | P0 LD X | | | | |
| 2 | P0 ST X | | | | |
| 3 | P1 LD X | | | | |
| 4 | P1 ST X | | | | |
| 5 | P2 LD Y | | | | |
| 6 | P2 ST Y | | | | |
| 7 | P0 LD X | | | | |
| 8 | P2 ST Y | | | | |
| 9 | P2 LD X | | | | |
| 10 | P0 ST X | | | | |
| 11 | P1 LD Y | | | | |
| 12 | P1 ST Y | | | | |

B) [2 points] How many bus requests does MSI need? How many does MESI need?

C) [2 points] Which accesses are different in the two protocols? Explain why in one sentence.

D) [2 points] In access 7, P0 loads X while P1 has X in state M. Describe how P0 gets the correct data with intervention. Why is abort and retry slower?

### B6. [12 points, 12 minutes] True sharing and false sharing

Two processors, P0 and P1, use MESI. The block size is 16 bytes. Block addresses are multiples of 16. The caches start empty. An `int` is 4 bytes. The program has this shared structure:

```c
struct stats {
    int count0;     // address 0x200
    int count1;     // address 0x204
    int total;      // address 0x208
};
struct stats s;
```

The two threads execute this code. The local variables `a` and `b` are in registers. The comment shows the memory accesses of each statement.

```c
// Thread 0, on P0                      // Thread 1, on P1
a = s.count0;        // LD count0       a = s.count1;             // LD count1
b = s.total;         // LD total        b = s.total;              // LD total
s.count0 = a + 1;    // ST count0       s.count1 = s.count1 + b;  // LD count1, ST count1
a = s.count0;        // LD count0       s.total = s.total + 1;    // LD total, ST total
b = s.total;         // LD total
s.total = a + b;     // ST total
a = s.count0;        // LD count0
```

The accesses of the two threads occur in this global order:

| # | Access | # | Access | # | Access |
|---|---|---|---|---|---|
| 1 | P0 LD count0 | 6 | P1 LD count1 | 11 | P1 LD total |
| 2 | P0 LD total | 7 | P1 ST count1 | 12 | P1 ST total |
| 3 | P1 LD count1 | 8 | P0 LD count0 | 13 | P0 LD count0 |
| 4 | P1 LD total | 9 | P0 LD total | | |
| 5 | P0 ST count0 | 10 | P0 ST total | | |

In this problem, a store that finds the block in state S is a hit. It needs an upgrade request, but it is not a miss.

A) [1 point] Show that the three variables are in the same block.

B) [7 points] For each access, say if it is a hit or a miss. For each miss, give the type: first access (compulsory), true sharing, or false sharing. Give the states of the block in P0 and P1 after the access.

| # | Access | Hit or miss | Type of miss | States after (P0 P1) |
|---|---|---|---|---|
| 1 | P0 LD count0 | | | |
| 2 | P0 LD total | | | |
| 3 | P1 LD count1 | | | |
| 4 | P1 LD total | | | |
| 5 | P0 ST count0 | | | |
| 6 | P1 LD count1 | | | |
| 7 | P1 ST count1 | | | |
| 8 | P0 LD count0 | | | |
| 9 | P0 LD total | | | |
| 10 | P0 ST total | | | |
| 11 | P1 LD total | | | |
| 12 | P1 ST total | | | |
| 13 | P0 LD count0 | | | |

C) [2 points] How many misses of each type are there? How many of the 13 accesses need a bus broadcast?

D) [2 points] The programmer adds padding. Now `count0` is at `0x200`, `count1` is at `0x210` and `total` is at `0x220`. The order of the accesses does not change. How many false sharing misses and how many true sharing misses are there now? Explain why one coherence miss stays.

## Part C: challenge

### C1. Directory trace

A distributed shared-memory system has four nodes, N0 to N3. N0 is the home node of block B. N0 does not access B in this problem. The directory entry of B has a dirty bit D and a presence vector P. Write P as four bits in the order P[0] P[1] P[2] P[3]. At the start, D = 0 and P = 0000. No cache has B.

Use the read-miss steps of slide 31. The slides do not give the write steps. Use these rules for them:

- The caches use the states M, S and I. A load that finds M or S, and a store that finds M, send no message.
- Write request with D = 0 (the requester has the block in I, or in S for an upgrade): the home node sends an invalidation to each other node whose P bit is 1. Each of these nodes sends an acknowledgement. The home node clears their P bits. Then it sends the data (or only the permission, for an upgrade) to the requester. It sets the P bit of the requester and sets D = 1.
- Write request with D = 1: the home node requests the block from the owner. The owner sends the block and makes its copy invalid. The home node clears the P bit of the owner, sends the data to the requester, and sets the P bit of the requester. D stays 1.
- After a read miss with D = 1, the old owner keeps a copy in S and its P bit stays 1.

The accesses occur in this order: (1) N1 LD B, (2) N2 LD B, (3) N3 ST B, (4) N1 LD B, (5) N1 ST B, (6) N2 ST B, (7) N2 LD B, (8) N3 LD B.

A) For each access, list the messages (from, to, content). Give D and P after the access.

| # | Access | Messages | D after | P after |
|---|---|---|---|---|
| 1 | N1 LD B | | | |
| 2 | N2 LD B | | | |
| 3 | N3 ST B | | | |
| 4 | N1 LD B | | | |
| 5 | N1 ST B | | | |
| 6 | N2 ST B | | | |
| 7 | N2 LD B | | | |
| 8 | N3 LD B | | | |

B) How many messages are there in total? Which access sends no message, and why?

C) The read request of access 4 arrives at the home node. Before the home node completes it, a write request for block B arrives from a different node. What does the simplest scheme of the slides do with the second request?

D) After access 8, N3 replaces its copy of B with a different block. N3 does not tell the home node. What is P now? Which word of slide 30 permits this? What is the cost?

### C2. MESI trace with three processors

A shared-memory bus-based multiprocessor has three processors, P0, P1 and P2. Each processor has a direct-mapped cache with four 16-byte blocks. Addresses are 8-bit physical addresses. The MESI coherence protocol is used. All lines start in state I with tag 0.

A) Which bits of the address are the tag, the index and the offset?

B) Complete the table. The column "Row after" is the content (State, Tag) of the accessed row in each cache after the access.

| # | Access | Row | Bus broadcast? | P0 row after | P1 row after | P2 row after |
|---|---|---|---|---|---|---|
| 1 | P0 LB `0x44` | | | | | |
| 2 | P1 LB `0x48` | | | | | |
| 3 | P2 LB `0x40` | | | | | |
| 4 | P1 SB `0x4C` | | | | | |
| 5 | P2 LB `0x84` | | | | | |
| 6 | P0 LB `0x40` | | | | | |
| 7 | P0 SB `0x88` | | | | | |
| 8 | P1 SB `0x40` | | | | | |
| 9 | P2 SB `0x80` | | | | | |
| 10 | P1 LB `0x80` | | | | | |
| 11 | P0 LB `0x8F` | | | | | |
| 12 | P0 LB `0x54` | | | | | |
| 13 | P0 SB `0x54` | | | | | |

C) How many of the 13 accesses result in a bus broadcast?

D) In which accesses does a cache that has the block in M supply the data to a different cache?

E) In which access does a cache write a block back to memory because the access replaces the block?

F) After access 7, P1 is the only cache that has the block with tag 1. Which state does P1 have for it? What does P1 need for access 8? Would a "perfect" protocol need that?
