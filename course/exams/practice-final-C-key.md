# Practice Final C: key

> Exam: `exams/practice-final-C.md`. Rules: `01-CONVENTIONS.md`.
> All numeric answers, the cache counts, the coherence trace and the interleavings were checked with scripts (cache simulator, MESI simulator, exhaustive interleaving search).

**How to grade.** Give yourself the points of a part only if the answer and the method are correct. Write each lost point in your error log with the cause.

---

## Problem 1 [10 points]

**A)** Speedup = 1 / (0.2 + 0.8 / 16) = 1 / (0.2 + 0.05) = 1 / 0.25 = **4**.

**B)** With an infinite number of cores the parallel part takes zero time. Speedup = 1 / 0.2 = **5**.

**C)** Time = instruction count × CPI × cycle time. Old: CPI × cycle time = 1.2 × 0.5 ns = 0.6 ns for each instruction. New: 1.6 × 0.4 ns = 0.64 ns. Speedup = 0.6 / 0.64 = **0.9375**. The new design is slower (about 6%). A higher clock frequency alone does not show that a design is faster.

## Problem 2 [15 points]

**A) SUB, then ADD, then MUL.** An instruction can wait only for an instruction that was issued before it. ADD waits for RS2 (SUB), so SUB was issued before ADD. MUL waits for RS0 (ADD), so ADD was issued before MUL.

**B)**

- SUB: 9 − 4 = **5, tag RS2**.
- ADD: 5 + 5 = **10, tag RS0**.
- MUL: 10 × 10 = **100, tag RS1**.

The tag is the name of the reservation station of the instruction.

**C) 0 or 1.** Only SUB has its two operands. It executes now, or it has not started. ADD and MUL wait for operands.

**D)** It gets **RS3**, the only free station. The processor reads the RAT for each source: R2 is renamed to RS0, and R4 is renamed to RS2. Thus operand 1 = "waits for RS0" and operand 2 = "waits for RS2". Then the RAT entry of the destination changes: **R4 is now renamed to RS3**. (Read the sources first, then change the destination. The source R4 is the old R4 from SUB.)

**E)** SUB broadcasts the value 5 with the tag RS2. Each waiting field with the tag RS2 captures it:

- RS0 (ADD), operand 2.
- RS3 (the new ADD), operand 2.

RS2 becomes free. **The register file does not write 5 into R4.** The RAT says that R4 is renamed to RS3, not to RS2. A newer instruction will give R4 its value. This is correct, because each instruction that needs the SUB result already has it.

## Problem 3 [15 points]

Lines = 1024 / 32 = 32. Sets = 32 / 2 = 16. The array is `0x600` / `0x20` = 48 blocks. It starts at a block boundary.

**A) 48 misses.** One miss for the first access to each block.

**B) 48 misses.** The cache holds 32 blocks and the array has 48 blocks. The 48 consecutive blocks go to the 16 sets in turn, 3 blocks to each set. Each set holds 2. When pass 1 ends, the cache holds the last 32 blocks (blocks 16 to 47). Pass 2 starts with block 0, which is not in the cache. It replaces the least recently used block of its set, which is block 16. When pass 2 gets to block 16, that block is gone. This continues: each block is replaced before the program comes back to it.

**C) 16 write-backs.** Pass 1 only reads, so no line is dirty. Pass 2 makes all 48 blocks dirty. In pass 2 the first 32 misses replace clean lines of pass 1. The last 16 misses replace dirty lines of pass 2. (When the program ends, 32 dirty lines are still in the cache.)

**D) Capacity misses.** They do not occur in a larger cache. A fully associative cache of the same size has them also. [L11 s3]

**E) 2 KB.** The array is 48 × 32 = 1,536 bytes, so the cache must hold 1,536 bytes or more. The next power of 2 is 2 KB. Check: 2 KB = 64 lines = 32 sets of 2. The 48 consecutive blocks go to 32 sets in turn. 16 sets get 2 blocks and 16 sets get 1 block. No set gets more than 2 blocks, so no block is replaced. Pass 2 has zero misses.

## Problem 4 [20 points]

**A)** Block = 64 bytes: offset = bits 5-0. Four lines: index = bits 7-6. Tag = bits 15-8 (the two upper hex digits).

All addresses have index `01` = row 1. Tags: `0x24..` is tag 24, `0x31..` is tag 31.

**B)** "-" = the line was never used.

| # | Access | Bus request? | P0 | P1 | P2 | Reason |
|---|---|---|---|---|---|---|
| 1 | P0: LB 0x2440 | **Yes** | E 24 | I - | I - | Miss. No other cache has the block. |
| 2 | P1: LB 0x2444 | **Yes** | S 24 | S 24 | I - | Miss. P0 has the block. The two copies are S. |
| 3 | P2: LB 0x2478 | **Yes** | S 24 | S 24 | S 24 | Miss. Others have the block. |
| 4 | P1: SB 0x2450 | **Yes** | I 24 | M 24 | I 24 | Store hit in S. Upgrade on the bus. All other copies become I. |
| 5 | P0: LB 0x2440 | **Yes** | S 24 | S 24 | I 24 | Miss (state I). P1 has M. P1 supplies the data and goes to S. |
| 6 | P2: LB 0x3140 | **Yes** | S 24 | S 24 | E 31 | Miss. No other cache has block 31. P2's old line was I. |
| 7 | P2: SB 0x2460 | **Yes** | I 24 | I 24 | M 24 | Miss (P2 has tag 31). Read for ownership. The replaced line was E (clean): no write-back. |
| 8 | P1: LB 0x3148 | **Yes** | I 24 | E 31 | M 24 | Miss. No cache has block 31 now (P2 replaced it in access 7). |
| 9 | P1: SB 0x3150 | **No** | I 24 | M 31 | M 24 | Store hit in E. E to M is silent. |
| 10 | P1: LB 0x2440 | **Yes** | I 24 | S 24 | S 24 | Miss. P1 replaces block 31 (M) and writes it back. P2 has block 24 in M, supplies it and goes to S. |
| 11 | P0: SB 0x3170 | **Yes** | M 31 | S 24 | S 24 | Miss (P0 has tag 24 in I). Read for ownership. No cache has block 31. |
| 12 | P2: LB 0x2440 | **No** | M 31 | S 24 | S 24 | Load hit in S. |
| 13 | P0: LB 0x2440 | **Yes** | S 24 | S 24 | S 24 | Miss. P0 replaces block 31 (M) and writes it back. Others have block 24. |

Grading: 16 points for 13 rows. Take 1 point off for each wrong bus answer and 1 point off for each row with a wrong state, to a minimum of 0.

Two M states in one row of the table (rows 9 to 10) are correct here, because they are for two different blocks (tag 31 and tag 24).

**C) Accesses 10 and 13.** In each, the processor replaces a line in state M.

## Problem 5 [15 points]

**Part 1.** Facts first:

- t is 0 (P1.1 before P0.1) or 1.
- P1.2 writes Y = 1 or 2. P1.3 writes X = Y + 1 = 2 or 3. P1.4 writes Y = 0.
- P0 leaves the loop only if it tests Y after P1.2 and before P1.4.

An exhaustive search gives 12 different printouts. The third number is always 1, 2, 3 or 5.

**A) Yes.** P1.1, P1.2, P1.3, P1.4 (Y is 0 again), P0.1, P0.2, P0.2, ... No statement makes Y non-zero after this.

**B) Yes.** P0.1 (X = 1), P1.1 (t = 1), P1.2 (Y = 2), P1.3 (X = 3), P0.2 (ends), P0.3 (Z = 3 + 2), P0.4 prints "3 2 5", P1.4.

**C) Yes.** P1.1 (t = 0), P1.2 (Y = 1), P1.3 (X = 2), P0.1 (X = 1), P0.2 (ends), P0.3 (Z = 1 + 1), P0.4 prints "1 1 2", P1.4.

**D) Yes.** P1.1 (t = 0), P1.2 (Y = 1), P1.3 (X = 2), P0.1 (X = 1), P0.2 (ends, Y is 1), P1.4 (Y = 0), P0.3 (Z = 1 + 0), P0.4 prints "1 0 1". The loop test and line 3 are different statements. Y can change between them.

**E) No.** Z = X + Y at line 3. Y is 0, 1 or 2 there.

- Y = 2 needs t = 1. Then X is 1 (before P1.3) or 3 (after P1.3). Z = 3 or 5.
- Y = 1 needs t = 0, so P1.1 is before P0.1. Then X is 1 or 2. Z = 2 or 3.
- Y = 0: X is 3 or less. Z is 3 or less.

No case gives 4.

**Part 2.**

**F)** `[C1: L1] [C2: L1] [C1: L2] [C2: L2]`. The two cores read `lockvar` = 0 at L1 and leave the loop. Then the two cores set `lockvar` to 1 and enter the critical section.

**G)** The hardware must supply an **atomic** read-and-update: no other write can occur between the test of the lock variable and the write to it. From the lecture (two are sufficient): atomic exchange (`EXCH`), test-and-set, or the pair load-linked / store-conditional (LL and SC). [L15 s4-s7]

## Problem 6 [15 points]

**A)** MTTF = 1 / P = 1 / 0.02 = **50 hours**.

**B)** The array fails if one or more of the drives fail. Probability = 1 − (1 − 0.02)³ = 1 − 0.941192 = 0.058808. MTTF = 1 / 0.058808 = **17.0 hours**.

**C)** The array fails only if the two drives fail in the same hour. Probability = 0.02² = 0.0004. MTTF = 1 / 0.0004 = **2,500 hours**.

**D)** Availability = MTTF / (MTTF + MTTR) = 2,500 / 2,600 = **0.9615 (96.15%)**.

**E)**

1. Parity = D0 XOR D1 XOR D2. `0xA7` XOR `0x3C` = `0x9B`. `0x9B` XOR `0x5F` = **`0xC4`**.

   ```
   A7 = 1010 0111
   3C = 0011 1100
   5F = 0101 1111
   --------------
   C4 = 1100 0100
   ```

2. D1 = D0 XOR D2 XOR parity = `0xA7` XOR `0x5F` XOR `0xC4`. `0xA7` XOR `0x5F` = `0xF8`. `0xF8` XOR `0xC4` = **`0x3C`**.

3. New parity = old parity XOR old D0 XOR new D0 = `0xC4` XOR `0xA7` XOR `0x11`. `0xC4` XOR `0xA7` = `0x63`. `0x63` XOR `0x11` = **`0x72`**. (Check: `0x11` XOR `0x3C` XOR `0x5F` = `0x72`.)

## Problem 7 [10 points]

**A)** A **conflict miss**. Methods (one is sufficient): a victim cache, higher associativity, a pseudo-associative cache. [L11 s3-s7]

**B) Version 2.** In C the last index changes first in memory: `a[i][j]` and `a[i][j+1]` are adjacent. Version 2 has `j` in the inner loop, so it accesses memory in sequence and has good spatial locality. In Version 1, consecutive accesses are 10,000 elements apart, so almost each access uses a different block. This compiler change is loop interchange. [L11 s8]

**C)** One for each thread (two are sufficient): a program counter, a set of architectural registers, a rename table (RAT), a virtual memory space. Shared (two are sufficient): the reservation stations / scheduler, the execution units, the bypass network, the ROB, the caches. [L13 s19-s23]

**D)** Each core gets 30 W, which is 1/4 of the power. V_new / V_old = (1/4)^(1/3) ≈ 0.63. Frequency = 4.0 GHz × (1/4)^(1/3) ≈ **2.5 GHz**. [L16 s16]

**E)** Each tile has a limited number of directory entries. When a tile has no free entry, it replaces one entry and must invalidate that block in all L1 caches that have it. A core that then accesses the block has a miss, although no other core wrote the block. The miss is caused only by the directory replacement. [L16 s11]
