# Practice Final B: key

> Exam: `exams/practice-final-B.md`. Rules: `01-CONVENTIONS.md`.
> All numeric answers, the timing table, the trace, the access sequences and the interleaving were checked with scripts (Tomasulo/ROB simulator, cache and TLB simulator, MESI state search, exhaustive interleaving search).

**How to grade.** Give yourself the points of a part only if the answer and the method are correct. Write each lost point in your error log with the cause.

---

## Problem 1 [20 points]

**A)**

| | Instruction | Issue | Execute | Write Result | Commit | Why |
|---|---|---|---|---|---|---|
| I1 | ADD R5, R1, R1 | 3 | 4 | 5 | 6 | no wait |
| I2 | MUL R1, R2, R4 | 4 | 5 | 10 | 11 | 5 + 5 = 10 |
| I3 | ADD R4, R1, R3 | 5 | 11 | 12 | 13 | waits for R1 from I2 (written in 10) |
| I4 | MUL R2, R1, R5 | 6 | 11 | **17** | 18 | waits for R1 from I2. Multiplier is free from 10. Wants the CDB in 16, loses to I7 |
| I5 | ADD R5, R4, R3 | 7 | 13 | 14 | 19 | waits for R4 from I3 (written in 12). Commit waits for I4 |
| I6 | MUL R2, R3, R5 | **11** | 16 | 21 | 22 | no free multiplier RS until I2 writes in 10. R5 from I5 is ready after 14, but the multiplier is busy with I4 in 11-15 |
| I7 | ADD R1, R5, R4 | **13** | 15 | 16 | 23 | no free adder RS until I3 writes in 12. Waits for R5 from I5 (written in 14). Has CDB priority in 16 |

Grading: 2 points for each row. Take 1 point off for each wrong cell (not below 0 for a row). If one error moves later rows, count only the first error.

Checks of the ROB (4 entries): the ROB never delays an instruction here.

- I5 issues in 7: the ROB holds I2, I3, I4 (I1 committed in 6). I5 gets the fourth entry.
- I6 issues in 11: I2 commits in 11 and its entry is free in the same cycle (rule R4).
- I7 issues in 13: I3 commits in 13.

**B)** I6 waits for a multiplier RS. I2 and I4 hold the two stations. I2 frees its station when it writes in 10, and I6 issues in 11. I7 waits for an adder RS. I3 and I5 hold the two stations. I3 frees its station when it writes in 12, and I7 issues in 13.

**C)** I4. It begins in 11 and wants the CDB in 16. I7 (ADD) also wants the CDB in 16 and has priority. I4 writes in 17.

**D)** I4 is before I5 in program order and has not committed. Instructions commit in program order. In-order commit makes these possible (one is sufficient): precise exceptions, recovery from a branch misprediction, and a flush of all instructions after a faulting instruction with no change to the architectural registers. [L06, L07]

## Problem 2 [20 points]

**A)** Lines = 2048 / 128 = 16. Sets = 16 / 2 = 8. Offset = 7 bits. Index = 3 bits. Page = 4 KB = 2^12.

| Cache: name of the part | Tag | Index | Block offset |
|---|---|---|---|
| Bits used | 31 through 10 | 9 through 7 | 6 through 0 |

| TLB: name of the part | Virtual page number | Page offset |
|---|---|---|
| Bits used | 31 through 12 | 11 through 0 |

**B)** Method for `0x00023314`: the low 12 bits are `0011 0001 0100`. Offset = low 7 bits = `001 0100` = 0x14. Index = bits 9-7 = `110` = 6. Tag = address >> 10 = 0x8C. Page number = 0x23. Page offset = 0x314.

| # | Access | Tag | Index | Offset | Cache hit? | Page number | Page offset | TLB hit? |
|---|---|---|---|---|---|---|---|---|
| 1 | LD 0x00023314 | 8C | 6 | 14 | miss | 23 | 314 | miss |
| 2 | ST 0x00023358 | 8C | 6 | 58 | **hit** | 23 | 358 | **hit** |
| 3 | LD 0x00027300 | 9C | 6 | 00 | miss | 27 | 300 | miss |
| 4 | LD 0x00023B90 | 8E | 7 | 10 | miss | 23 | B90 | **hit** |
| 5 | ST 0x0002B33C | AC | 6 | 3C | miss (write-back of 8C) | 2B | 33C | miss |
| 6 | LD 0x00023BA4 | 8E | 7 | 24 | **hit** | 23 | BA4 | **hit** |
| 7 | LD 0x00027340 | 9C | 6 | 40 | **hit** | 27 | 340 | **hit** |
| 8 | ST 0x0002F308 | BC | 6 | 08 | miss (write-back of AC) | 2F | 308 | miss |
| 9 | LD 0x00023310 | 8C | 6 | 10 | miss | 23 | 310 | **hit** |
| 10 | LD 0x00033B80 | CE | 7 | 00 | miss | 33 | B80 | miss |
| 11 | ST 0x0002B300 | AC | 6 | 00 | miss (write-back of BC) | 2B | 300 | miss |
| 12 | LD 0x00027B84 | 9E | 7 | 04 | miss | 27 | B84 | miss |

Cache: 3 hits, 9 misses. TLB: 5 hits, 7 misses.

Set 6 (least recently used line first):

- After 3: 8C dirty, 9C.
- Access 5 replaces 8C (dirty): 9C, AC dirty.
- Access 7 hits 9C: AC dirty, 9C.
- Access 8 replaces AC (dirty): 9C, BC dirty.
- Access 9 replaces 9C (clean): BC dirty, 8C. Tag 8C was in the cache before, but it was replaced in access 5.
- Access 11 replaces BC (dirty): 8C, AC dirty.

Set 7: access 4 loads 8E. Access 6 hits. Access 10 adds CE. Access 12 replaces 8E (clean).

TLB (4 entries, least recently used first):

- After access 8 the TLB is full: 2B, 23, 27, 2F.
- Access 9 (page 23) is a hit: 2B, 27, 2F, 23.
- Access 10 (page 33) replaces 2B.
- Access 11 (page 2B) is a miss. It replaces 27.
- Access 12 (page 27) is a miss. It replaces 2F.

Note the difference: the page 23 is always in the TLB, but its cache blocks are not always in the cache (access 9).

**C) 3 write-backs:** accesses 5, 8 and 11.

**D) Yes.** Cache size / associativity = 2 KB / 2 = 1 KB, which is not larger than the 4 KB page. All index and offset bits (bits 9-0) are in the page offset (bits 11-0).

## Problem 3 [10 points]

Page offset = log2(16 KB) = 14 bits. Virtual page number = 36 − 14 = 22 bits.

**A)** 2^22 entries × 8 bytes = **32 MB**.

**B)** Level 1 table: 2^10 entries × 8 bytes = 8 KB. One level 2 table: 2^12 entries × 8 bytes = 32 KB. One level 2 table maps 2^12 pages × 16 KB = 64 MB. The region is 64 MB and starts at 0, so it uses exactly one level 2 table. Total = 8 KB + 32 KB = **40 KB**.

**C)** The two regions are in different 64 MB ranges, so each needs its own level 2 table. Total = 8 KB + 2 × 32 KB = **72 KB**.

**D)** 64 entries × 16 KB = **1 MB**. [L09 s20]

**E)** The TLB flush. Entries of different processes can stay in the TLB together. The TLB must be flushed only when a process ID is used again for a new process. [L09 s22]

## Problem 4 [20 points]

Block = 16 bytes: offset = bits 3-0. Four lines: index = bits 5-4. Tag = address >> 6. Address `0x40` is tag 1, row 0. Address `0x80` is tag 2, row 0. Other addresses of the same blocks (for example `0x44`) are also correct.

**A) P1 Load 0x40. P0 Store 0x40.** P1 must first have the block, so that its row shows tag 1. P0's store then makes P0's copy M and P1's copy I. (P1 Store 0x40 first is also correct.)

**B) P0 Load 0x40. P1 Load 0x40. P0 Load 0x80.** After two loads the two copies are S. P0 then loads a different block into row 0. No other cache has block 2, so P0 gets E. P1 stays in S: a cache does not learn that the other copy is gone.

**C) P0 Load 0x40. P1 Store 0x40. P1 Load 0x80.** After two accesses P0 has I, tag 1, and P1 has M, tag 1. P1 then loads block 2 into row 0 (it writes block 1 back) and gets E, because P0 does not have block 2.

**D) P1 Load 0x40. P0 Store 0x40. P0 Load 0x80. P0 Load 0x40.** After two accesses P0 has M and P1 has I, tag 1. To get E, P0 must lose the block and load it again while no other cache has a valid copy. `Load 0x80` replaces it. `Load 0x40` brings it back in E.

**E)** E means that no other cache has a valid copy. If P1 has the block in S when P0 loads it, P0 gets S, not E. If P0 has the block in E and P1 then loads it, P0 goes to S. Thus E and S for the same block cannot occur together.

**F)** A line becomes I only when the other processor stores to that block. For P1 to have tag 2 in I, P0 stored to block 2, and P0's row 0 then held tag 2 in M. P0's row 0 can change to tag 1 only by an access of P0 to block 1, which leaves it valid. It can then become I only by a store of P1 to block 1, which puts tag 1 in M in P1's row 0. Thus when P0 shows "I, tag 1", P1 shows tag 1 (valid), not "I, tag 2". The same argument applies with the roles exchanged.

(A script searched all access sequences. A to D: these lengths are the minimum. E and F: no sequence gives the state.)

## Problem 5 [15 points]

**A)**

`[C1: L1] [C1: L2] [C2: L1] [C2: L2] [C1: L3] [C2: L3] [C1: L4,L5,L9] [C2: L4,L5,L9] [C1: L10] [C2: L10] ...`

- After `[C1: L2]` and `[C2: L2]`, the two threads have `tmp` = 0.
- After `[C1: L3]` and `[C2: L3]`, `cnt` is 1, not 2.
- Each thread finds `cnt == tot` false at line 5.
- The two threads wait at line 10 for all time.

**B)** Lines 2 and 3 read and write `cnt` with no lock. The two lines are not atomic. The two threads read the same old value and one increment is lost (a data race). The counter never gets to `tot`, so no thread sets `rel`. All threads wait forever.

**C)** The "atomic add to a shared variable" sequence [L15 s7]:

```
upd: ll   R2, 0(R1)     ; load cnt, remember the address
     addi R3, R2, 1     ; add 1
     sc   R3, 0(R1)     ; store only if no other write occurred. R3 = 1 if the store was done
     beqz R3, upd       ; if the store failed, try again
```

(Another correct fix moves the increment inside the lock, as in the barrier of lecture 15, slide 12.)

## Problem 6 [15 points]

One rotation = 60 s / 10,000 = 6,000 µs. One sector = 6,000 / 600 = 10 µs. One cylinder move = 1 s / 200,000 = 5 µs.

**A) 1,006,005 µs.** Seek across 199,999 cylinders = 999,995 µs. Full rotation = 6,000 µs. Read the sector = 10 µs.

**B) 3,000 µs.** Half a rotation.

**C) 1,200,999,995 µs.** The three disks work in parallel, so the time is the time for one full disk. All 8 heads read at the same time: 200,000 cylinders × 6,000 µs = 1,200,000,000 µs. Seek = 199,999 × 5 = 999,995 µs.

**D) 900,999,995 µs.** Best case: one stripe unit is one cylinder. Each disk reads only its data cylinders: 3/4 × 200,000 = 150,000 cylinders × 6,000 µs = 900,000,000 µs. The heads still move across all cylinders: 999,995 µs.

**E) 1,966,080,000,000 bytes.** One disk = 8 × 200,000 × 600 × 512 = 491,520,000,000 bytes. RAID 6 with 6 disks holds 4 disks of data.

**F) 2 reads and 2 writes.** Read the old data block and the old parity block. Write the new data block and the new parity block. New parity = old parity XOR old data XOR new data. In RAID 4 all parity blocks are on one disk, so each small write uses that disk and it becomes the bottleneck. RAID 5 puts the parity blocks on all disks, so small writes to different stripes can use different disks at the same time. [L12 s19-s21]
