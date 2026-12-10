# S14 - Cache Coherence: solutions

Numeric answers checked with a script: A5, A7, A9, B1, B2, B3, B4, B5, B6, C1, C2

> Problems: `problems/P14-coherence.md`. Rules: `01-CONVENTIONS.md`, section 9. Lesson: `lessons/L14-coherence.md`.
> In the tables, "S 3A" means state S with tag 0x3A.

## Part A: quick checks

**A1.** [s4, s5]

1. Program order: a processor reads the value of its own most recent write, if no other processor wrote between them.
2. Writes become visible: after a sufficient time, each other processor reads the value that was written.
3. Serialization: all processors see the writes to one location in the same order.

**A2.** **False.** The cache has the data, but state S means that other caches can have copies. The cache must send an upgrade request. The request makes the other copies invalid. Then the cache goes to M and writes. [s9]

**A3.** **No bus broadcast. The new state is M.** E means that no other cache has a copy, so there is nothing to invalidate. [s22-s24]

**A4.** [s26]

- The new state is **E** if no other cache has the block.
- The new state is **S** if one or more other caches have the block.
- The "Share" bus signal decides. It is 0 unless a cache pulls it to 1 (hardwired OR). A cache that has the block and snoops the read request pulls "Share" to 1. The requester goes to S if "Share" is 1 and to E if "Share" is 0.

**A5.** [s8]

- Write-update: each write sends an update. **6 messages.**
- Write-invalidate: the first write sends an invalidation. After that, P0 has the only copy and writes locally. **1 message.**

**A6.** Possible: **M + I, E + I, S + S, S + I, I + I.** Never possible: **M + M, M + E, M + S, E + E, E + S.** M and E mean "only copy". (S + I can be in a given table. It cannot be reached from the all-Invalid start with two processors. See lesson section 2.11.)

**A7.** Method:

1. Offset = log2(32) = 5 bits: bits 4-0.
2. Index = log2(8) = 3 bits: bits 7-5.
3. Tag = bits 15-8.
4. `0x4D6C` = `0100 1101 0110 1100`.
5. Tag = `0100 1101` = 0x4D. Index = `011` = 3. Offset = `0 1100` = 0x0C.

**Tag 0x4D, row 3, offset 0x0C.**

**A8.** O means: "I have the most up-to-date copy. Other caches can have copies too." The two responsibilities: **the cache in O supplies the data** when another cache requests the block, and **it updates memory**. [s28]

**A9.** Method (read miss with D = 1) [s31]:

1. P3 sends the read request to the home node.
2. D = 1, so the directory requests the block from the processor whose P bit is 1. That is P1.
3. The block arrives. The directory updates memory and clears D.
4. The directory sends the block to P3 and sets P[3].

**D = 0, P = 0101.** P1 supplies the data (through the home node).

**A10.** It is a **false sharing** miss (a type of coherence miss). The two processors use different data items in the same block. To remove it, put `u` and `v` in different blocks, for example with padding between them. [s33] (The fix is not in the slides.)

## Part B: exam-style problems

### B1. MESI table trace

**Breakdown.** Block size 4096 = 2^12. Offset = 12 bits = the last three hex digits. Sixteen rows: index = 4 bits = the next hex digit (bits 15-12). Tag = the first four hex digits (bits 31-16).

Example: `0x12011F00` has tag 0x1201, row 1, offset 0xF00.

**Method for each access:** find the row and the tag. Read the row in the cache that makes the access (hit or miss). Read the same row in the other cache (does it have the same tag in a state that is not I?). Use the MESI table.

| Part | Access | Tag, row | Row before (P0 / P1) | Bus broadcast? | Row after: P0 | Row after: P1 |
|---|---|---|---|---|---|---|
| A | P0 SB 0x12011F00 | 0x1201, row 1 | E 1201 / I 1201 | **No** | **M 0x1201** | **I 0x1201** |
| B | P1 LB 0x12003008 | 0x1200, row 3 | M 12FF / I 1200 | **Yes** | **M 0x12FF** | **E 0x1200** |
| C | P0 SB 0x12003010 | 0x1200, row 3 | M 12FF / E 1200 | **Yes** | **M 0x1200** | **I 0x1200** |
| D | P1 SB 0x1200A123 | 0x1200, row A | S 1200 / S 1200 | **Yes** | **I 0x1200** | **M 0x1200** |
| E | P0 LB 0x12FFF800 | 0x12FF, row F | I 12FF / M 12FF | **Yes** | **S 0x12FF** | **S 0x12FF** |
| F | P1 SB 0x1201C040 | 0x1201, row C | I 1201 / S 1201 | **Yes** | **I 0x1201** | **M 0x1201** |
| G | P0 LB 0x1201B000 | 0x1201, row B | E 12FF / M 1201 | **Yes** | **S 0x1201** | **S 0x1201** |

Why:

- **A)** Store hit in E. The upgrade to M is silent. P1 does not change.
- **B)** P1 has the correct tag but state I: a miss. P0 has a block in M in row 3, but its tag is 0x12FF. That is a different block. P0 does not react. No other cache has block 0x1200, so P1 gets **E**. This is the trap of this part.
- **C)** Row 3 of P0 holds tag 0x12FF, and the address has tag 0x1200: a miss. P0 replaces a block in M, so P0 writes block 0x12FF back to memory. P0 sends a read-exclusive request. P1 has block 0x1200 in E (from part B) and makes it invalid. P0 gets M.
- **D)** Store hit in S: upgrade request. The copy of P0 becomes invalid and keeps its tag.
- **E)** Load miss. P1 has the block in M. P1 supplies the data, memory gets the new data, and the two caches are in S.
- **F)** Store hit in S. P0 does not have the block (state I), but P1 does not know that. S always needs the upgrade request. P0 stays "I, 0x1201".
- **G)** Row B of P0 holds tag 0x12FF: a miss. The old block is in E (clean), so there is no write-back. P1 has block 0x1201 in M. P1 supplies the data and goes to S. P0 gets S.

### B2. MESI table trace, fields not on hex digit borders

**A)** Block size 64 = 2^6. Eight rows = 2^3.

**Offset: bits 5 through 0. Index: bits 8 through 6. Tag: bits 15 through 9 (7 bits).**

**B)** Write each address in binary. Divide it as `ttttttt iii oooooo`.

| # | Address | Binary (tag, index, offset) | Tag | Row |
|---|---|---|---|---|
| 1 | 0xB42C | `1011010 000 101100` | 0x5A | 0 |
| 2 | 0xB405 | `1011010 000 000101` | 0x5A | 0 |
| 3 | 0xB691 | `1011011 010 010001` | 0x5B | 2 |
| 4 | 0x2648 | `0010011 001 001000` | 0x13 | 1 |
| 5 | 0x26FF | `0010011 011 111111` | 0x13 | 3 |
| 6 | 0xB700 | `1011011 100 000000` | 0x5B | 4 |
| 7 | 0x27A0 | `0010011 110 100000` | 0x13 | 6 |

| # | Access | Row | Row before (P0 / P1) | Bus broadcast? | P0 row after | P1 row after |
|---|---|---|---|---|---|---|
| 1 | P0 SB 0xB42C | 0 | E 5A / I 5A | **No** | **M 0x5A** | **I 0x5A** |
| 2 | P1 LB 0xB405 | 0 | M 5A / I 5A | **Yes** | **S 0x5A** | **S 0x5A** |
| 3 | P1 SB 0xB691 | 2 | M 5B / I 13 | **Yes** | **I 0x5B** | **M 0x5B** |
| 4 | P0 LB 0x2648 | 1 | S 13 / S 13 | **No** | **S 0x13** | **S 0x13** |
| 5 | P0 LB 0x26FF | 3 | I 13 / E 13 | **Yes** | **S 0x13** | **S 0x13** |
| 6 | P0 SB 0xB700 | 4 | S 5A / S 5B | **Yes** | **M 0x5B** | **I 0x5B** |
| 7 | P1 LB 0x27A0 | 6 | E 13 / M 5A | **Yes** | **S 0x13** | **S 0x13** |

Why:

1. Store hit in E: silent upgrade to M.
2. Load miss in P1. P0 has the block in M (from access 1). P0 supplies the data and goes to S. P1 gets S.
3. Row 2 of P1 holds tag 0x13 in state I: a miss. P1 sends a read-exclusive request. P0 has block 0x5B in M. P0 supplies the data and goes to I. P1 gets M.
4. Load hit in S. Nothing changes. Write the old content as the answer.
5. Load miss in P0 (state I). P1 has the block in E and goes to S. P0 gets S.
6. Row 4 of P0 holds tag 0x5A, not 0x5B: a miss. P0 drops its old block (S, clean). P0 sends a read-exclusive request. P1 has block 0x5B in S and makes it invalid. P0 gets M.
7. Row 6 of P1 holds tag 0x5A in M, not 0x13: a miss. P1 writes block 0x5A back to memory. P1 sends a read request. P0 has block 0x13 in E and goes to S. P1 gets S.

**C)** **Access 7 only. P1 writes back the block with tag 0x5A** (row 6), because the load replaces a block in M.

In accesses 2 and 3, a cache in M supplies its block to the other cache. That is a cache-to-cache transfer, not a replacement. In access 6, the replaced block is in S (clean), so there is no write-back.

### B3. Shortest sequences

**Breakdown.** Block size 16: offset = 4 bits (bits 3-0). Two rows: index = 1 bit (bit 4). Tag = bits 11-5.

The address of the block with tag t in row r is t × 32 + r × 16.

| Block | Address |
|---|---|
| tag 1, row 0 | 0x20 |
| tag 2, row 0 | 0x40 |
| tag 0, row 1 | 0x10 |
| tag 3, row 1 | 0x70 |

Each address in the same block is also correct (for example `0x74` in place of `0x70`).

**A)** Row 0 is not changed, so no access uses row 0. In row 1, P1 shows "I, tag 3": P1 accessed block 3, and then P0 stored to it. P0 shows M: it stored.

| Access # | Processor | Load or Store | Address |
|---|---|---|---|
| 1 | 1 | L | 0x70 |
| 2 | 0 | S | 0x70 |

**2 accesses.** After access 1: P1 = E 3. After access 2: P0 = M 3, P1 = I 3. One access is not sufficient, because a store by P0 alone leaves tag 0 in P1. (Access 1 can also be a store by P1.)

**B)** P0 shows S with tag 2. Thus P1 had block 2 when one of the two caches loaded it. P1 now holds tag 1 in E: P1 replaced block 2 later with a load of block 1, and P0 did not have block 1.

| Access # | Processor | Load or Store | Address |
|---|---|---|---|
| 1 | 0 | L | 0x40 |
| 2 | 1 | L | 0x40 |
| 3 | 1 | L | 0x20 |

**3 accesses.** States of row 0 (P0 / P1): after 1: E 2 / I 0. After 2: S 2 / S 2. After 3: S 2 / E 1. P0 stays in S, although P1 no longer has block 2. (Accesses 1 and 2 can be exchanged.)

**C)** P1 shows "I, tag 3": P1 accessed block 3, then P0 stored to it. That store puts P0 in M. But the target for P0 is E: a clean, exclusive copy. P0 must lose the block and load it again.

| Access # | Processor | Load or Store | Address | Row 1 after (P0 / P1) |
|---|---|---|---|---|
| 1 | 1 | L | 0x70 | I 0 / E 3 |
| 2 | 0 | S | 0x70 | M 3 / I 3 |
| 3 | 0 | L | 0x10 | E 0 / I 3 |
| 4 | 0 | L | 0x70 | E 3 / I 3 |

**4 accesses.** Access 3 loads a different block of row 1 (tag 0). It replaces block 3, and P0 writes block 3 back to memory. Access 4 loads block 3 again. P1 does not have it (state I), so P0 gets E. (Access 3 can use each other block of row 1, for example `0x30` or `0x50`.)

Why not fewer: accesses 1 and 2 are necessary to make "I, tag 3" in P1. After them P0 is in M. No single access changes M to E.

**D)** The rows are independent. Solve each row alone.

- Row 0, "S 1 / S 1": the two processors load block 1. 2 accesses.
- Row 1, "M 3 / I 3": P1 accesses block 3, then P0 stores to it. 2 accesses.

| Access # | Processor | Load or Store | Address |
|---|---|---|---|
| 1 | 0 | L | 0x20 |
| 2 | 1 | L | 0x20 |
| 3 | 1 | L | 0x70 |
| 4 | 0 | S | 0x70 |

**4 accesses.** The accesses of row 0 and the accesses of row 1 can be mixed in each order, if `P1 L 0x70` is before `P0 S 0x70`.

**E)** State M means that P0 has the only copy. P0 gets M with a store, and the store (upgrade or read-exclusive request) makes the copy of P1 invalid. If P1 loads the block after that, P0 sees the read request and goes from M to S. Thus M in one cache and S in the other cache, for the same block, never exist together.

**F)** P0 shows "I, tag 1". A line becomes invalid only when the other processor stores to its block. Thus P1 stored to block 1 after the last access of P0 to row 0. After that store, row 0 of P1 holds tag 1 in M. P1 shows tag 2, so P1 accessed block 2 later. That access is the last access to row 0 by the two processors (P0 made no access after the store of P1). An access always leaves its own line valid (M, E or S). Thus P1 cannot be in I. To invalidate the line of P1, P0 must store to block 2, and then row 0 of P0 holds tag 2, not tag 1.

Short form: the processor that made the most recent access to a row has a valid line in that row. Two invalid lines with changed tags need a third processor.

### B4. Shortest sequences, four rows

**Breakdown.** Block size 4: offset = 2 bits (bits 1-0). Four rows: index = 2 bits (bits 3-2). Tag = bits 7-4 = the first hex digit.

The address of the block with tag t in row r is t × 16 + r × 4. The second hex digit is 0, 4, 8 or C for rows 0, 1, 2, 3.

**A)** Row 1, "S A / S A": the two processors load block A of row 1 (`0xA4`). Row 3, "I 0 / E 2": P1 loads block 2 of row 3 (`0x2C`). P0 never accesses row 3.

| Access # | Processor | Load or Store | Address |
|---|---|---|---|
| 1 | 0 | L | 0xA4 |
| 2 | 1 | L | 0xA4 |
| 3 | 1 | L | 0x2C |

**3 accesses.** The order of the three accesses is free.

**B)** P1 shows "I, tag 4": P1 accessed block 4, then P0 stored to block 4. P0 now shows tag 6 in E: P0 loaded block 6 later, and P1 did not have block 6.

| Access # | Processor | Load or Store | Address | Row 0 after (P0 / P1) |
|---|---|---|---|---|
| 1 | 1 | L | 0x40 | I 0 / E 4 |
| 2 | 0 | S | 0x40 | M 4 / I 4 |
| 3 | 0 | L | 0x60 | E 6 / I 4 |

**3 accesses.** In access 3, P0 replaces block 4 (in M) and writes it back to memory. P1 keeps "I, tag 4".

**C)** P0 shows S with tag 3: P1 had block 3 when one of the two loaded it. P1 now shows tag 9 in M: P1 stored to block 9 later.

| Access # | Processor | Load or Store | Address | Row 2 after (P0 / P1) |
|---|---|---|---|---|
| 1 | 0 | L | 0x38 | E 3 / I 0 |
| 2 | 1 | L | 0x38 | S 3 / S 3 |
| 3 | 1 | S | 0x98 | S 3 / M 9 |

**3 accesses.** Access 3 is a miss in P1 (different tag). P1 drops its clean copy of block 3. P0 does not have block 9 and does not change. P0 stays in S.

**D)** Two independent rows. Each is the pattern "one cache M, the other cache I with the same tag": the cache that ends in I accesses the block first, then the other cache stores.

| Access # | Processor | Load or Store | Address |
|---|---|---|---|
| 1 | 0 | L | 0x80 |
| 2 | 1 | S | 0x80 |
| 3 | 1 | L | 0x1C |
| 4 | 0 | S | 0x1C |

**4 accesses.** After 1 and 2, row 0 is "I 8 / M 8". After 3 and 4, row 3 is "M 1 / I 1".

**E)** One of the two caches loaded its block last. Assume that it is P1, with block 7. At that time P0 already held block 4 in row 1, not block 7. Thus no cache pulled "Share", and P1 got E, not S. P1 can change from E to S only if P0 loads block 7 later, but then P0 does not hold block 4. The same argument applies if P0 loaded last. Thus the two caches cannot be in S with different tags in the same row.

A state that can happen: change P1 to **E** (row 1: "S 4 / E 7").

| Access # | Processor | Load or Store | Address | Row 1 after (P0 / P1) |
|---|---|---|---|---|
| 1 | 0 | L | 0x44 | E 4 / I 0 |
| 2 | 1 | L | 0x44 | S 4 / S 4 |
| 3 | 1 | L | 0x74 | S 4 / E 7 |

**3 accesses.** (The other correct change is P0 to E, "E 4 / S 7": `P0 L 0x74`, `P1 L 0x74`, `P0 L 0x44`.)

Note for the exam: the instructor key of Sample Final 2, part 4D, gives a state of this type as the result of this three-access sequence. See `01-CONVENTIONS.md`, section 13. If the exam asks for a shortest sequence to "S t / S u", write this sequence and add: "With strict MESI the last load gives E, because the other cache does not have that block."

**F)** P0 can be in S with tag 2 only if P1 had block 2 (in a state that is not I) when one of the two caches loaded it. Thus P1 accessed row 0, and its tag became 2. The target shows "I, tag 0" in P1. To get tag 0 again, P1 must access the block with tag 0 of row 0. To make that line invalid, P0 must then store to that block. But then row 0 of P0 holds tag 0. To return to "S, tag 2", P0 must load block 2 while P1 has block 2. P1 cannot have block 2 and also show tag 0.

Short form: S in P0 needs a copy in P1 at the time of the load. The row of P1 shows that P1 has no trace of block 2.

### B5. Bus requests of MSI and MESI

**Method.** X and Y are independent blocks. Keep one state list for each block. MSI: a load miss always gives S. A store in S needs an upgrade. MESI: a load miss gives E if no other cache has the block. A store in E needs nothing.

**A)**

| # | Access | MSI request | MSI states (P0 P1 P2) | MESI request | MESI states (P0 P1 P2) |
|---|---|---|---|---|---|
| 1 | P0 LD X | read | X: S I I | read | X: E I I |
| 2 | P0 ST X | upgrade | X: M I I | **none** | X: M I I |
| 3 | P1 LD X | read | X: S S I | read | X: S S I |
| 4 | P1 ST X | upgrade | X: I M I | upgrade | X: I M I |
| 5 | P2 LD Y | read | Y: I I S | read | Y: I I E |
| 6 | P2 ST Y | upgrade | Y: I I M | **none** | Y: I I M |
| 7 | P0 LD X | read | X: S S I | read | X: S S I |
| 8 | P2 ST Y | none | Y: I I M | none | Y: I I M |
| 9 | P2 LD X | read | X: S S S | read | X: S S S |
| 10 | P0 ST X | upgrade | X: M I I | upgrade | X: M I I |
| 11 | P1 LD Y | read | Y: I S S | read | Y: I S S |
| 12 | P1 ST Y | upgrade | Y: I M I | upgrade | Y: I M I |

**B)** **MSI: 11 bus requests. MESI: 9 bus requests.**

**C)** **Accesses 2 and 6.** In each of them, a processor stores to a block that it loaded when no other cache had the block. MESI gave that block state E, so the store is silent. MSI gave state S, so the store needs an upgrade request.

In accesses 4, 10 and 12 the block is in S in the two protocols, because another cache had it at the time of the load. E gives no benefit there.

**D)** [s11] Intervention:

1. P0 puts the read request on the bus.
2. P1 has X in M. P1 sets the "intervention" signal: it will supply the data.
3. Memory does not supply the data. It waits for the data of P1.
4. P1 sends the block on the bus. Memory is updated. P0 snoops the transfer and takes the data.
5. P1 goes to S. P0 gets S.

Abort and retry is slower because P1 first cancels the request and writes the block to memory, and then P0 tries again and reads the block from memory. The data moves two times through memory (two memory latencies).

### B6. True sharing and false sharing

**A)** A block is 16 bytes. The block of an address is the address with the low 4 bits set to zero. `0x200`, `0x204` and `0x208` all give `0x200`. The block is `0x200` to `0x20F`. **All three variables are in block 0x200.**

**B)** Method: trace MESI for the one block. For each miss, ask: "Did this cache have the block before?" If no, it is a first access. If yes, find the stores of the other processor from the time this cache lost the block. If one of them wrote the variable of this access, it is true sharing. If not, it is false sharing.

| # | Access | Hit or miss | Type of miss | States after (P0 P1) | Bus broadcast? |
|---|---|---|---|---|---|
| 1 | P0 LD count0 | miss | first access | E I | Yes |
| 2 | P0 LD total | hit | | E I | No |
| 3 | P1 LD count1 | miss | first access | S S | Yes |
| 4 | P1 LD total | hit | | S S | No |
| 5 | P0 ST count0 | hit (upgrade) | | M I | Yes |
| 6 | P1 LD count1 | miss | **false sharing** | S S | Yes |
| 7 | P1 ST count1 | hit (upgrade) | | I M | Yes |
| 8 | P0 LD count0 | miss | **false sharing** | S S | Yes |
| 9 | P0 LD total | hit | | S S | No |
| 10 | P0 ST total | hit (upgrade) | | M I | Yes |
| 11 | P1 LD total | miss | **true sharing** | S S | Yes |
| 12 | P1 ST total | hit (upgrade) | | I M | Yes |
| 13 | P0 LD count0 | miss | **false sharing** | S S | Yes |

Why:

- Access 6: P1 lost the block in access 5, when P0 wrote `count0`. P1 reads `count1`. P0 never writes `count1`. False sharing.
- Access 8: P0 lost the block in access 7, when P1 wrote `count1`. P0 reads `count0`. False sharing.
- Access 11: P1 lost the block in access 10, when P0 wrote `total`. P1 reads `total`. P1 needs the new value. True sharing.
- Access 13: P0 lost the block in access 12, when P1 wrote `total`. P0 reads `count0`. False sharing.

**C)** **2 first-access misses, 3 false sharing misses, 1 true sharing miss** (6 misses, 7 hits). **10 accesses need a bus broadcast:** the 6 misses and the 4 stores that find the block in S (accesses 5, 7, 10 and 12).

**D)** Now each variable is in its own block: `count0` in block 0x200, `count1` in block 0x210, `total` in block 0x220.

| # | Access | Result with padding |
|---|---|---|
| 1 | P0 LD count0 | miss, first access. E |
| 2 | P0 LD total | miss, first access. E |
| 3 | P1 LD count1 | miss, first access. E |
| 4 | P1 LD total | miss, first access. S in the two caches |
| 5 | P0 ST count0 | hit, E to M, no broadcast |
| 6, 7 | P1 LD count1, P1 ST count1 | hits, E to M, no broadcast |
| 8, 9 | P0 LD count0, P0 LD total | hits |
| 10 | P0 ST total | hit in S, upgrade. P1 loses `total` |
| 11 | P1 LD total | miss, **true sharing** |
| 12 | P1 ST total | hit in S, upgrade |
| 13 | P0 LD count0 | hit |

**0 false sharing misses and 1 true sharing miss** (access 11). The miss of access 11 stays because the two processors really use the same data item: P0 wrote `total` and P1 must read the new value. Padding cannot remove true sharing.

Note: there are now 4 first-access misses, because there are 3 blocks and not 1. In this short trace the total number of misses changes only from 6 to 5. In a long loop, the false sharing misses occur again and again, and the first-access misses occur one time. The number of bus broadcasts decreases from 10 to 7.

## Part C: challenge

### C1. Directory trace

**A)** Method: for a load, use slide 31 (check D). For a store, use the rules of the problem statement.

| # | Access | Messages | D after | P after |
|---|---|---|---|---|
| 1 | N1 LD B | N1 to home: read request. (D = 0: home reads memory.) Home to N1: data. | 0 | 0100 |
| 2 | N2 LD B | N2 to home: read request. Home to N2: data. | 0 | 0110 |
| 3 | N3 ST B | N3 to home: write request. Home to N1: invalidate. N1 to home: acknowledge. Home to N2: invalidate. N2 to home: acknowledge. Home to N3: data. | 1 | 0001 |
| 4 | N1 LD B | N1 to home: read request. (D = 1.) Home to N3: send the block. N3 to home: data. (Home updates memory, clears D.) Home to N1: data. | 0 | 0101 |
| 5 | N1 ST B | N1 to home: upgrade request. Home to N3: invalidate. N3 to home: acknowledge. Home to N1: permission. | 1 | 0100 |
| 6 | N2 ST B | N2 to home: write request. (D = 1.) Home to N1: send the block and invalidate. N1 to home: data. Home to N2: data. | 1 | 0010 |
| 7 | N2 LD B | none (N2 has B in M) | 1 | 0010 |
| 8 | N3 LD B | N3 to home: read request. (D = 1.) Home to N2: send the block. N2 to home: data. (Home updates memory, clears D.) Home to N3: data. | 0 | 0011 |

Cache states after access 8: N2 = S, N3 = S, N1 = I.

Accesses 1, 2, 4 and 8 follow slide 31. Accesses 3, 5 and 6 use the write rules, which are not in the slides.

**B)** Messages for each access: 2, 2, 6, 4, 4, 4, 0, 4. **Total: 26 messages.** **Access 7 sends no message**, because N2 has the block in M. A hit goes only to the local cache. The directory sees only misses and upgrades.

**C)** [s32] The second request **waits in a queue** at the home node until the first access is fully processed. Then the directory processes it. This puts the accesses to one block in one order.

**D)** **P is still 0011.** The directory does not know that N3 dropped its copy. Slide 30 says that the presence vector tells which nodes **"may"** have cached copies. The cost: at the next write to B, the home node sends an invalidation to N3 that is not necessary, and waits for its acknowledgement. The result is still correct. (The cost is not in the slides.)

### C2. MESI trace with three processors

**A)** Block size 16: **offset = bits 3-0** (the last hex digit). Four rows: **index = bits 5-4**. **Tag = bits 7-6.**

| Address | Binary (tag, index, offset) | Tag | Row |
|---|---|---|---|
| 0x40, 0x44, 0x48, 0x4C | `01 00 xxxx` | 1 | 0 |
| 0x80, 0x84, 0x88, 0x8F | `10 00 xxxx` | 2 | 0 |
| 0x54 | `01 01 0100` | 1 | 1 |

**B)** The rules are the same as with two processors. A request acts on **each** other cache that has the block.

| # | Access | Row | Bus broadcast? | P0 row after | P1 row after | P2 row after | Why |
|---|---|---|---|---|---|---|---|
| 1 | P0 LB 0x44 | 0 | Yes | E 1 | I 0 | I 0 | Miss. No other copy: E. |
| 2 | P1 LB 0x48 | 0 | Yes | S 1 | S 1 | I 0 | Miss. P0 goes from E to S. |
| 3 | P2 LB 0x40 | 0 | Yes | S 1 | S 1 | S 1 | Miss. Others have it: S. |
| 4 | P1 SB 0x4C | 0 | Yes | I 1 | M 1 | I 1 | Store in S: upgrade. Two copies become invalid. |
| 5 | P2 LB 0x84 | 0 | Yes | I 1 | M 1 | E 2 | Miss on block 2. No cache has block 2: E. P1 has a different tag and does not change. |
| 6 | P0 LB 0x40 | 0 | Yes | S 1 | S 1 | E 2 | Miss. P1 supplies the data and goes from M to S. |
| 7 | P0 SB 0x88 | 0 | Yes | M 2 | S 1 | I 2 | Miss (P0 holds tag 1). P0 drops its clean copy. P2 goes from E to I. P1 stays S. |
| 8 | P1 SB 0x40 | 0 | Yes | M 2 | M 1 | I 2 | Store in S: upgrade. No cache has to react. |
| 9 | P2 SB 0x80 | 0 | Yes | I 2 | M 1 | M 2 | Miss (state I). P0 supplies the data and goes from M to I. |
| 10 | P1 LB 0x80 | 0 | Yes | I 2 | S 2 | S 2 | Miss (P1 holds tag 1 in M): P1 writes block 1 back. P2 supplies the data and goes from M to S. |
| 11 | P0 LB 0x8F | 0 | Yes | S 2 | S 2 | S 2 | Miss (state I). Others have it: S. |
| 12 | P0 LB 0x54 | 1 | Yes | E 1 | I 0 | I 0 | Miss in row 1. No other copy: E. |
| 13 | P0 SB 0x54 | 1 | **No** | M 1 | I 0 | I 0 | Store in E: silent. |

**C)** **12 accesses** result in a bus broadcast. Only access 13 does not.

**D)** **Accesses 6, 9 and 10.** In access 6, P1 (M, tag 1) supplies the data to P0. In access 9, P0 (M, tag 2) supplies the data to P2. In access 10, P2 (M, tag 2) supplies the data to P1.

**E)** **Access 10.** P1 holds block 1 in M in row 0 and loads block 2. P1 writes block 1 back to memory.

In access 7, P0 replaces a block in S: no write-back.

**F)** P1 has the block in **S**. P0 replaced its copy in access 7, but P1 does not know that: S stays S. For access 8, P1 needs an **upgrade request** on the bus. A "perfect" protocol would not need it, because no other cache has the block. But a cache in S cannot know that it has the only copy. Only state E gives that guarantee, and a cache gets E only at the time of its load miss.
