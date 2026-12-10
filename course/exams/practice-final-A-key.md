# Practice Final A: key

> Exam: `exams/practice-final-A.md`. Rules: `01-CONVENTIONS.md`.
> All numeric answers, the two schedules, the coherence trace and the interleavings were checked with scripts (cache simulator, VLIW simulator, MESI simulator, exhaustive interleaving search).

**How to grade.** Give yourself the points of a part only if the answer and the method are correct. Write each lost point in your error log with the cause. Then do the review that `00-START-HERE.md` describes.

---

## Problem 1 [10 points]

Lines = 16384 / 32 = 512. Sets = 512 / 2 = 256. Offset = 5 bits. Index = 8 bits. Offset + index = 13 bits = the page offset of an 8 KB page.

**A)** First, we use the **index** (bits **5** through **12**) from the **virtual** address to **select the set**. Second, we use the **tag** (bits **13** through **43**) from the **physical** address to **find which line of the set has the block**. Finally, we use the **offset** (bits **0** through **4**) to **select the byte in the block**.

**B)** Valid 1 bit. Dirty 1 bit. LRU log2(2) = 1 bit. Tag 44 − 13 = 31 bits. **34 bits for each block.** 34 × 512 = **17,408 bits**.

**C)** The low 13 bits of the two addresses are `0x1F5C` = `1 1111 0101 1100`. Index = bits 12-5 = `1111 1010` = **0xFA**. Tag = physical address >> 13 = **0x55E6F780**.

**D)** Condition: cache size / associativity ≤ page size. 32 KB / 8 KB = **4-way**.

## Problem 2 [15 points]

Lines = 2048 / 16 = 128. Sets = 128 / 4 = 32. Offset = 4 bits. Index = 5 bits. Tag = address >> 9.

**A) 257 misses, 1,791 hits.** `0x1000` / `0x10` = 256 blocks if the array started at a block boundary. It starts at offset 4 of block `0x3C0FF7F0`, so it uses one more block: 257 blocks. The first access to each block is a miss. The scan never comes back to a block, so there are no other misses. Accesses = 1,024 elements × 2 = 2,048. Hits = 2,048 − 257 = 1,791.

**B) Set 31.** The first block is `0x3C0FF7F0`. Index = bits 8-4 of `...7F0` = `1 1111` = 31. The blocks go to sets 31, 0, 1, ..., 30, 31, ... Set 31 gets each of its four blocks first.

**C) 129 write-backs.** Each block is stored to, so each line is dirty. The cache holds 128 lines. Each miss after the first 128 replaces a dirty line: 257 − 128 = 129.

**D) Tag = 0x1E07FF.** LRU replaces the blocks in the order they came in. The last write-back is the 129th block: `0x3C0FF7F0` + 128 × `0x10` = `0x3C0FFFF0`. Tag = `0x3C0FFFF0` >> 9 = `0x1E07FF`.

## Problem 3 [20 points]

**A) 9 rows. 9 × 100 = 900 cycles.**

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R0, R0, 4 | |
| 2 | | LW R5, 0(R1) | ADDI R1, R1, 4 | |
| 3 | | | ADDI R2, R2, 4 | |
| 4 | | | | |
| 5 | | | MUL R6, R4, R5 | |
| 6 | | | | |
| 7 | | | | |
| 8 | | | | |
| 9 | BNE R2, R3, Loop | SW R6, -4(R2) | | |

The second load starts in row 2. Its value is ready in row 5. The MUL result is ready in row 9. The three ADDI can be in other rows, if each offset agrees with the position of its ADDI.

**B) 11 rows. 11 × 50 = 550 cycles.**

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 | | LW R4, 0(R0) | ADDI R2, R2, 8 | |
| 2 | | LW R5, 0(R1) | | |
| 3 | | LW R7, 4(R0) | ADDI R0, R0, 8 | |
| 4 | | LW R8, 4(R1) | ADDI R1, R1, 8 | |
| 5 | | | MUL R6, R4, R5 | |
| 6 | | | | |
| 7 | | | MUL R9, R7, R8 | |
| 8 | | | | |
| 9 | | SW R6, -8(R2) | | |
| 10 | | | | |
| 11 | BNE R2, R3, Loop | SW R9, -4(R2) | | |

Check your schedule with these rules:

- A load value is used in row (load row + 3) or later. A MUL result is stored in row (MUL row + 4) or later.
- An ADDI is in the row of the last operation that uses the old pointer, or later. Operations in later rows use the new pointer with the offset decreased by 8.
- One LW or SW in each row.

Why 11 is the minimum: four loads on one unit. The last load starts in row 4 or later. Its value is ready in row 7. The MUL result is ready in row 11.

**C)** Speedup = 900 / 550 = **1.64**.

**D) 15 rows. 15 × 25 = 375 cycles.** Eight loads on one load/store unit: the last load starts in row 8. Its value is ready in row 11. Its MUL result is ready in row 15. The last store is in row 15. The other three stores fit in rows 9 to 14, where the load/store unit is free. (A script confirmed a correct 15-row schedule: loads in rows 1 to 8, MULs in rows 5, 7, 9, 11, stores in rows 9, 11, 13, 15.) Each element now takes 3.75 cycles, down from 5.5 and 9.

## Problem 4 [20 points]

**A)** Block = 16 bytes: offset = bits 3-0. Eight lines: index = bits 6-4. Tag = bits 15-7 (9 bits).

Method for `0x12F8` = `0001 0010 1111 1000`: offset = `1000`. Index = `111` = 7. Tag = `0001 0010 1` = 0x25.

**B)**

| # | Access | Tag, row | Bus request? | P0 after | P1 after | Reason |
|---|---|---|---|---|---|---|
| 1 | P1: SB 0x12F8 | 25, row 7 | **Yes** | S 24 | **M 25** | P1 has tag 3C in row 7: a miss. Read for ownership. The replaced line was E (clean): no write-back. P0 has a different block (tag 24). It does not change. |
| 2 | P0: SB 0x1A28 | 34, row 2 | **Yes** | **M 34** | **I 34** | Store hit in S. Upgrade on the bus. The other copy becomes I. The tag stays. |
| 3 | P0: SB 0x1234 | 24, row 3 | **No** | **M 24** | M 34 | Store hit in E. E to M is silent. P1 has a different block. |
| 4 | P1: LB 0x121C | 24, row 1 | **Yes** | **S 24** | **S 24** | P1 has tag 34: a miss. P0 has the block in M. P0 supplies the data and goes to S. P1 gets S. |
| 5 | P0: LB 0x1648 | 2C, row 4 | **Yes** | **E 2C** | I 24 | P0 has tag 24 in M: a miss, and P0 writes the old block back. No other cache has block 2C. P0 gets E. P1 does not change. |
| 6 | P1: SB 0x1E64 | 3C, row 6 | **Yes** | **I 3C** | **M 3C** | P1 has tag 2C in M: a miss, and P1 writes the old block back. Read for ownership. P0's E copy becomes I. |
| 7 | P1: LB 0x1203 | 24, row 0 | **No** | S 24 | S 24 | Load hit in S. |
| 8 | P0: SB 0x1E78 | 3C, row 7 | **Yes** | **M 3C** | M 25 | P0 has tag 24 in row 7: a miss. Read for ownership. The replaced line was S (clean). P1 has tag 25 in M from access 1, a different block. It does not change. |

Grading: 2 points for each access (1 for the bus answer, 1 for the two states).

**C) Accesses 5 and 6.** In each, the processor replaces a line in state M. (In access 4, P0 supplies a modified block and memory also gets the data, but no line is replaced.)

## Problem 5 [15 points]

Facts first:

- P1 never waits, so it always gets to line 4.
- t0 is 0 (P0.2 before P1.1) or 2.
- t1 is 0 only if P1.2 is before P0.1.
- Only P1.3 can write 5 to A, and only if t1 is 0.

An exhaustive search gives exactly three printouts: "1 1", "1 3" and "5 7".

**A) Yes.** P0.1 (A = 1), P0.2 (t0 = 0), P1.1, P1.2 (t1 = 1), P1.3 (false), P1.4, P0.3 (ends), P0.4 (C = 1 + 0), P0.5 prints "1 1".

**B) Yes.** P1.1 (B = 2), P1.2 (t1 = 0), P0.1 (A = 1), P1.3 (A = 5), P1.4, P0.2 (t0 = 2), P0.3, P0.4 (C = 5 + 2), P0.5 prints "5 7".

**C) No.** C = 5 needs A = 5 and t0 = 0 at line 4. A = 5 needs t1 = 0, so P1.2 is before P0.1. t0 = 0 needs P0.2 before P1.1. Program order adds P0.1 before P0.2 and P1.1 before P1.2. Together: P0.1 < P0.2 < P1.1 < P1.2 < P0.1. This is a cycle. No interleaving has it.

**D) No.** C = 7 needs A = 5 at line 4. After P0.4, no statement writes A (P0.1 is earlier in P0, and P1.3 already ran). Thus line 5 prints A = 5, not 1.

**E) No.** P1 has no wait. It always executes line 4 and sets D to 1. No statement sets D back to 0. P0 then leaves the loop.

## Problem 6 [20 points]

One rotation = 60 s / 15,000 = 4,000 µs. One sector = 4,000 / 500 = 8 µs. One cylinder move = 2 µs.

**A) 6 heads.** 3 platters × 2 surfaces.

**B) 104,006 µs.** Seek across 49,999 cylinders = 99,998 µs. Full rotation = 4,000 µs. Read the sector = 8 µs.

**C) 200,099,998 µs.** All 6 heads read at the same time, so one rotation reads one cylinder. Read = 50,000 × 4,000 = 200,000,000 µs. Seek = 49,999 × 2 = 99,998 µs.

**D) 1,843,200,000,000 bytes.** One disk = 6 × 50,000 × 500 × 4,096 = 614,400,000,000 bytes. RAID 5 with 4 disks holds 3 disks of data.

**E) 150,099,998 µs.** The four disks work in parallel. Best case: one stripe unit is one cylinder, so each disk reads only its data cylinders: 3/4 × 50,000 = 37,500 cylinders × 4,000 µs = 150,000,000 µs. The heads still move across all cylinders: 99,998 µs.

**F) 150,000,000 sectors.** All sectors of one disk: 6 × 50,000 × 500. Parity rebuilds each stripe from the other three disks.

**G) 2 sectors**, at the same stripe on two different disks. Parity rebuilds only one missing block of a stripe. For RAID 6: **3 sectors** in the same stripe on three different disks.
