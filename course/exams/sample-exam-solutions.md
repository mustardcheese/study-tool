# Worked solutions to the instructor's sample exams

> Do each sample exam on paper with a timer **before** you read its solution here.
> Exam files: `SampleExams/Exams/SampleMidterm.pdf`, `SampleFinal1.pdf`, `Sample_Final_2.pdf`.

**Where each answer comes from. Read this.**

| Exam | Source of the answers in this file |
|---|---|
| Sample Midterm | The instructor's handwritten key (`SampleExams/Exam Solutions/SampleMidtermSolutions.pdf`). I typed it and added the reasons. One row of P6C is different from the key and is marked. |
| Sample Final 1 | **No instructor key exists in the folder.** All answers are mine (Claude). I checked the numeric answers with scripts. Treat the wording of the explanations as a guide, not as the official answer. |
| Sample Final 2 | The instructor's typed key (`Sample_Final_2_Solutions.pdf`), with its typing errors corrected and marked. P6C has no answer in the key. That answer is mine. |

---

# Sample Midterm

## Problem 1 [10 points] Speedup

Use Amdahl's Law with three parts. The fractions are fractions of the old time.

Speedup = 1 / (0.5 / 10 + 0.3 / 6 + 0.2 / 2) = 1 / (0.05 + 0.05 + 0.10) = 1 / 0.2 = **5**.

Second method: T_new = 0.5 T_old / 10 + 0.3 T_old / 6 + 0.2 T_old / 2 = 0.2 T_old. Speedup = 5.

## Problem 2 [15 points] Performance

**A)** Iron Law with instruction classes. Time = (sum of count × CPI) × cycle time.
Cycles = 50 × 10^9 × 1 + 10 × 10^9 × 3 + 40 × 10^9 × 2 = 160 × 10^9. Time = 160 × 10^9 / (2 × 10^9 per second) = **80 s**.

**B)** Techium 5: ALU instructions = 50 × 1.1 = 55 billion. Memory instructions = 10 × 0.5 = 5 billion. Other = 40 billion.
Cycles = 55 + 15 + 80 = 150 billion. Time = 150 × 10^9 / (3 × 10^9) = **50 s**.

**C)** Speedup = 80 / 50 = **1.6**.

## Problem 3 [15 points] Branch prediction

Pattern: N T N T T N T T. Train on the first occurrence. Count in the second.

**A) 1-bit predictor.** The last outcome of the first occurrence is T. The predictor predicts the previous outcome.

| Outcome | N | T | N | T | T | N | T | T |
|---|---|---|---|---|---|---|---|---|
| Prediction | T | N | T | N | T | T | N | T |
| Correct? | no | no | no | no | yes | no | no | yes |

**6 mispredictions.**

**B) 2-bit counter.** In the first occurrence the counter goes 0, 0, 1, 0, 1, 2, 1, 2, 3. It starts the second occurrence at 3.

| Outcome | N | T | N | T | T | N | T | T |
|---|---|---|---|---|---|---|---|---|
| Counter before | 3 | 2 | 3 | 2 | 3 | 3 | 2 | 3 |
| Prediction | T | T | T | T | T | T | T | T |
| Correct? | no | yes | no | yes | yes | no | yes | yes |

3 mispredictions. Misprediction rate = 3 / 8 = **37.5%**.

**C) Local history, 1 history bit, two 2-bit counters.** State = (history, counter for history 0, counter for history 1). After the first occurrence the state is (1, 3, 1).

| Outcome | History | Counter used | Prediction | Correct? | Counter after |
|---|---|---|---|---|---|
| N | 1 | c1 = 1 | N | yes | c1 = 0 |
| T | 0 | c0 = 3 | T | yes | c0 = 3 |
| N | 1 | c1 = 0 | N | yes | c1 = 0 |
| T | 0 | c0 = 3 | T | yes | c0 = 3 |
| T | 1 | c1 = 0 | N | **no** | c1 = 1 |
| N | 1 | c1 = 1 | N | yes | c1 = 0 |
| T | 0 | c0 = 3 | T | yes | c0 = 3 |
| T | 1 | c1 = 0 | N | **no** | c1 = 1 |

2 mispredictions. Misprediction rate = 2 / 8 = **25%**.

Why: after N the next outcome is always T (counter 0 learns T). After T the next outcome is N two times and T two times, so counter 1 cannot learn it.

## Problem 4 [20 points] Tomasulo's algorithm

The table and the rules are in `01-CONVENTIONS.md`, section 4.

**A) Latency of the multiplier: 4.** I1 begins to execute in cycle 4. It executes in 4, 5, 6, 7 and broadcasts in 8.

**B) Pipelined: no.** I3 has no dependence on earlier instructions. It could begin in cycle 6 (one cycle after issue). It begins in cycle 8, when I1 leaves the multiplier.

**C) Adder reservation stations: 2.** I6 is decoded in 7 and could issue in 8. It issues in 11. It waited for an RS. In that time I2 and I4 held adder RS. I2 writes in 10 and frees its RS.

**D) I6 begins to execute in cycle 13.** It uses R3 from I4. I4 broadcasts in 12. No other instruction wants the adder.

**E) "??" is R1.** I7 issues in 13 but executes in 17. It waits for an operand that is broadcast in 16. I5 (which writes R1) broadcasts in 16.

**F) ADD has priority.** I3 executes in 8, 9, 10, 11 and wants the CDB in 12. I4 executes in 11 and wants the CDB in 12. I4 gets cycle 12. I3 is delayed to 13.

## Problem 5 [15 points] ROB

**A)** Commit is one cycle after Write Result or later, in program order, one in each cycle.

| | I1 | I2 | I3 | I4 | I5 | I6 | I7 |
|---|---|---|---|---|---|---|---|
| Write Result | 8 | 10 | 13 | 12 | 16 | 14 | 18 |
| Commit | **9** | **11** | **14** | **15** | **17** | 18 | 19 |

**B) ROB size: 5 entries.** With 8 RS, I6 does not wait for an RS. It could issue in 8 but issues in 9. The only other resource is a ROB entry. In cycle 8 the ROB holds I1 to I5. I1 commits in 9 and frees an entry.

**C)**

- Cycle 12: I4 writes its result as usual. The result is "overflow", not a value.
- Cycle 13: the same as without the overflow. I6 begins to execute with "overflow" as its R3 operand.
- Cycle 14: the same as without the overflow.
- Cycle 15: I4 tries to commit. The processor now acts on the overflow. I4 does not commit. The flush starts: I4, I5, I6, I7 are flushed.
- Cycle 16: the processor fetches the first instruction of the overflow handler. All RS and the ROB are empty.

## Problem 6 [25 points] TLBs and caches

**A) No.** The cache is physically indexed. (The key adds: it could be virtually indexed if we wanted. Reason: 4 KB / 1 = 4 KB = page size.)

**B)** Lines = 4096 / 256 = 16. Offset 8 bits, index 4 bits.

| Cache | Tag | Index | Block offset |
|---|---|---|---|
| Bits | 31 through 12 | 11 through 8 | 7 through 0 |

| TLB | Page number | Page offset |
|---|---|---|
| Bits | 31 through 12 | 11 through 0 |

**C)**

| Access | Tag | Index | Offset | Cache hit? | Page number | Page offset | TLB hit? |
|---|---|---|---|---|---|---|---|
| LD 0x0000ABFD | 0000A | B | FD | N | 0000A | BFD | N |
| ST 0x0000ABFC | 0000A | B | FC | Y | 0000A | BFC | Y |
| ST 0x0000AB7C | 0000A | B | 7C | Y | 0000A | B7C | Y |
| LD 0x0000BBEC | 0000B | B | EC | N (tag) | 0000B | BEC | N |
| LD 0x0000BCEC | 0000B | C | EC | N (set C empty) | 0000B | CEC | Y |
| LD 0x0000ACEC | 0000A | C | EC | N (tag) | 0000A | CEC | Y |
| ST 0x0000BCEC | 0000B | C | EC | **N (my answer). The key says Y.** | 0000B | CEC | Y |
| LD 0x0000ACEC | 0000A | C | EC | N (my answer) | 0000A | CEC | Y |
| ST 0x0000BCEC | 0000B | C | EC | N (my answer) | 0000B | CEC | Y |

**Row 7 is different from the key.** The handwritten key marks `ST 0x0000BCEC` as a hit with the note "tag B in set C still there". With the rules of lecture 10 for a direct-mapped cache, `LD 0x0000ACEC` (row 6) is a miss and replaces the block with tag 0000B in line C. Then row 7 is a miss. My script gives a miss. I think the key has an error here, but I am not the instructor. If this type of question decides your grade, ask a TA which answer they expect. The key does not show rows 8 and 9.

---

# Sample Final 1 (all answers are mine)

## Problem 1 [10 points] Tomasulo's algorithm

State: RS0 = MUL, waits for RS1 and RS2. RS1 = ADD, has the value 3, waits for RS2. RS2 = SUB, has the values 10 and 7.

**1. Issue order: SUB, then ADD, then MUL.** ADD waits for the result of RS2, so SUB was issued before ADD. MUL waits for RS1 and RS2, so it was issued after ADD and SUB. (An instruction can only wait for an instruction that was issued earlier.)

**2. X is 0 or 1.** ADD and MUL wait for operands, so they do not execute. SUB has its two operands. It executes now, or it will begin soon. We cannot know which.

**3. MUL broadcasts the value 18 with the tag RS0.** SUB = 10 − 7 = 3. ADD = 3 + 3 = 6. MUL = 6 × 3 = 18. The tag is the name of its RS.

**4. ADD broadcasts the value 6 with the tag RS1.**

**5. True.** All three RS are busy. MUL was issued last of the three. From that time all three RS were busy, so no later instruction could issue. MUL is the last instruction issued.

**6. True.** Example: SUB issues into RS2. Then a different instruction X issues into RS1. X executes fast, broadcasts and frees RS1, while SUB (long latency) still executes. Then ADD issues into RS1 and MUL into RS0. The issue order is SUB, X, ADD, MUL. The last three issued instructions are X, ADD and MUL, not SUB, ADD and MUL.

Short form for the exam: "True. Another instruction could issue after SUB, complete and free its RS before ADD was issued. We do not know the latencies."

## Problem 2 [10 points] Caches

32 KB, 32-way, 64-byte blocks: lines = 32768 / 64 = 512. Sets = 512 / 32 = 16. Offset = 6 bits (5-0). Index = 4 bits (9-6). Tag = physical bits 31-10.

**(A) Yes.** The cache is virtually indexed. The index and offset use bits 9-0, which are in the 12-bit page offset. The cache reads the set while the TLB translates. The physical tag from the TLB is necessary only for the comparison at the end.

**(B) 32 comparisons.** One for each line of the set.

**(C) Index = 8.** `0x234` = `0010 0011 0100`. Bits 9-6 = `1000` = 8. (Virtual and physical give the same index, because these bits are in the page offset.)

**(D) Tag = 0x3FFFC4.** Physical address `0xFFFF1234` >> 10. In binary: `1111 1111 1111 1111 0001 00` (22 bits).

**(E)** With a virtual tag, a hit does not need the TLB at all. The hit latency is lower (and a TLB miss does not delay a cache hit). [L10 s24]

## Problem 3 [10 points] Cache coherence

Sixteen 256-byte blocks: offset = 8 bits, index = 4 bits, tag = upper 20 bits. Address `0xFFFFFCFF` = tag FFFFF, row C, offset FF. Rules: `01-CONVENTIONS.md`, section 9.

| # | Access | Row before (P0 / P1) | Bus broadcast? | Row after (P0 / P1) | Reason |
|---|---|---|---|---|---|
| 1 | P0 SB 0xFFFFFCFF | C: S FFFFF / I FFFFF | **Yes** | C: **M FFFFF / I FFFFF** | P0 has the block in S. A store in S needs an upgrade (invalidate) on the bus. P1 is already I. |
| 2 | P1 SB 0xFFFFF5FF | 5: M FFFF0 / M FFFF1 | **Yes** | 5: **M FFFF0 / M FFFFF** | P1 has a different tag (FFFF1): a miss. P1 writes its old M block back and sends a read-for-ownership. P0 has tag FFFF0 in this row, a different block. P0 does not change. |
| 3 | P1 LB 0xFFFFF3FF | 3: S FFFFF / S FFFFF | **No** | 3: **S FFFFF / S FFFFF** | Load hit in S. |
| 4 | P0 SB 0xFFFFFD00 | D: E FFFFF / I FFFF1 | **No** | D: **M FFFFF / I FFFF1** | Store hit in E. E to M is silent. |
| 5 | P0 SB 0xFFFFF700 | 7: S FFFFF / S FFFFF | **Yes** | 7: **M FFFFF / I FFFFF** | Store in S: upgrade on the bus. P1's copy becomes I. The tag stays. |

(The exam text says "SB (load byte)" for accesses 4 and 5. SB is store byte. The table above uses store. If the two accesses are loads (LB), the answers are: access 4 is a load hit in E, no bus broadcast, row D stays E FFFFF / I FFFF1. Access 5 is a load hit in S, no bus broadcast, row 7 stays S FFFFF / S FFFFF. On an exam with this type of misprint, write which reading you use.)

## Problem 4 [10 points] Parallel processing

```
P0: A=10;  Atmp=A;  B=Atmp-2;  while(C==0);  C=6;  printf(A,B,C);
P1: Btmp=B;  C=Btmp;  if(C==0) C=3;  A=3;
```

Useful facts first. Only P1 can make C non-zero before P0 leaves the loop. Btmp is 0 (P1 reads B before P0 writes it) or 8 or 1 (after P0 writes it).

**(A) Yes.** P0: `A=10`, `Atmp=A` (10), `B=Atmp-2` (8). P1: `Btmp=B` (8), `C=Btmp` (8), `if(C==0)` false. P0: `while` ends, `C=6`, `printf` gives "10 8 6". P1: `A=3`.

**(B) No.** P0 is stuck only if C stays 0 for all time. P1 always completes. If Btmp is not 0, `C=Btmp` makes C non-zero. If Btmp is 0, then C is 0 at the `if`, and P1 does `C=3`. In the two cases C becomes non-zero, and P0 has not written C before that (it is still in the loop).

**(C) No.** P0 prints C after its own `C=6`. To print 3, P1's `C=3` must come after P0's `C=6`. P0 gets to `C=6` only after C is non-zero. Before that only P1 writes C. If P1's `C=Btmp` wrote a non-zero value, then P1's `if(C==0)` is false at that time or later (C is 8 or 6), and `C=3` does not run. If `C=Btmp` wrote 0, P0 stays in the loop until P1 does `C=3`, so `C=3` comes before `C=6`.

**(D) No.** The same argument: all writes of P1 to C that occur come before P0's `C=6`. P0 always prints C = 6.

**(E) Yes.** P0: `A=10`. P1: `Btmp=B` (0), `C=Btmp` (0), `if(C==0) C=3`, `A=3`. P0: `Atmp=A` (3), `B=Atmp-2` (1), `while` ends (C is 3), `C=6`, `printf` gives "3 1 6".

## Problem 5 [10 points] Disks and RAID

6,000 RPM: one rotation = 60 s / 6000 = 10,000 µs. One sector = 10,000 / 1,000 = 10 µs. One cylinder move = 1 µs.

**(A) 10 heads.** 5 platters × 2 surfaces.

**(B) Worst case = 110,009 µs.** Seek across 99,999 cylinders = 99,999 µs. Full rotation = 10,000 µs. Read the sector = 10 µs.

**(C) Best case to read the full disk = 1,000,099,999 µs (about 1000.1 s).** All 10 heads read at the same time, so one rotation reads one cylinder: 100,000 × 10,000 µs = 1,000,000,000 µs. Plus 99,999 moves of 1 µs. (This uses the method of the Sample Final 2 key, problem 6D.)

**(D) 1,024,000,000,000 bytes.** One disk = 10 × 100,000 × 1,000 × 512 = 512,000,000,000 bytes. RAID 0 has no redundancy: 2 disks of data.

**(E) No.** RAID 0 has no redundancy. The error-detection code finds the error but cannot correct it. The data of that sector is lost.

**(F) Yes.** RAID 1 keeps a full copy on the other disk.

**(F, second) 2,048,000,000,000 bytes.** RAID 5 with 5 disks holds 4 disks of data.

**(G) Yes.** Damage two sectors that are in the same stripe (the same position on two different disks). Parity can rebuild only one missing block of a stripe.

---

# Sample Final 2 (instructor key, corrected)

## Problem 1 [10 points] Caches

The block size is 32 bytes (given in part B). Lines = 32768 / 32 = 1024. Sets = 1024 / 8 = 128. Offset = 5 bits, index = 7 bits.

**A)** First, we use the **index** (bits **5** through **11**) from the **virtual** address to **find which set to look at**. Second, we use the **tag** (bits **12** through **55**) from the **physical** address to **check if a block in the set has a matching tag**. Finally, we use the **offset** (bits **0** through **4**) from the physical address to **get the right byte in the block**.

**B)** Valid 1 bit. Dirty 1 bit. LRU 3 bits (log2 of 8). Tag 44 bits. Total **49 bits for each line**. 49 × 1024 = **50,176 bits**.

## Problem 2 [15 points] More caches

4 KB, 16-way, 16-byte lines: lines = 256, sets = 16. Offset = 4 bits, index = 4 bits, tag = address >> 8.

**A) 1025 misses.** `0x4000` bytes = `0x400` blocks. The array starts at offset 8 of its first block, so it uses one more block at the end. `0x401` = 1025 blocks, each accessed for the first time one time.

**B) Set 10 (0xA).** The first block is `0x40fbfca0`: index = `0xa`. The blocks go to sets A, B, ..., F, 0, ..., 9, A, ... Set A gets each of its 16 blocks first.

**C) 769 write-backs.** All 1025 blocks are written. At the end 256 dirty blocks are still in the cache. 1025 − 256 = 769. (The key prints "1025 − 250". The result 769 is correct.)

**D) Tag = 0x40fc2c.** The last block written back is the 769th block: `0x40fbfca0` + 768 × `0x10` = `0x40fbfca0` + `0x3000` = `0x40fc2ca0`. Tag = `0x40fc2c`.

## Problem 3 [20 points] Compiler optimizations for ILP

**Answer: 280 cycles** (14 rows × 20 iterations). Rules: `01-CONVENTIONS.md`, section 8.

| Row | Branch unit | LD/ST unit | Arith. unit 1 | Arith. unit 2 |
|---|---|---|---|---|
| 1 (Loop:) | | LW R4, 0(R0) | ADDI R2, R2, 12 | |
| 2 | | LW R5, 0(R1) | | |
| 3 | | LW R7, 4(R0) | | |
| 4 | | LW R8, 4(R1) | | |
| 5 | | LW R10, 8(R0) | ADDI R0, R0, 12 | |
| 6 | | LW R11, 8(R1) | ADDI R1, R1, 12 | |
| 7 | | | | |
| 8 | | | ADD R6, R4, R5 | |
| 9 | | | | |
| 10 | | SW R6, -12(R2) | ADD R9, R7, R8 | |
| 11 | | | | |
| 12 | | SW R9, -8(R2) | ADD R12, R10, R11 | |
| 13 | | | | |
| 14 | BNE R2, R3, Loop | SW R12, -4(R2) | | |

Corrections to the key: row 5 is `LW R10, 8(R0)` (the key prints `8(R1)`). Row 10 is `SW R6, -12(R2)` (the key prints `12(R2)`).

Why it works:

- A load in row r gives its value to an operation in row r + 6. R5 (row 2) is ready in row 8. R8 (row 4) is ready in row 10. R11 (row 6) is ready in row 12.
- An ADD in row r gives its result in row r + 2. The stores are in rows 10, 12 and 14.
- `ADDI R0` is in row 5, the same row as the last load that uses R0. The load reads the old R0 in its first cycle. The same is true for R1 in row 6.
- `ADDI R2` is in row 1. All stores use the new R2 with negative offsets.

Why 14 rows is the minimum: there is one LD/ST unit and six loads. The last load starts in row 6 or later. Its value is ready in row 12. The ADD result is ready in row 14. The last store is in row 14.

## Problem 4 [25 points] Cache coherence

Two 8-byte blocks: offset = 3 bits, index = 1 bit, tag = address >> 4. Address `0x10` is tag 1, row 0. Address `0x20` is tag 2, row 0.

**A)** Target: P0 = S tag 1, P1 = S tag 1. **P0 Load 0x10. P1 Load 0x10.** (P0 gets E. Then P1's load makes the two copies S.)

**B)** Target: P0 = I tag 1, P1 = M tag 1. **P0 Load 0x10. P1 Store 0x10.** (P0 must first have the block so that its row shows tag 1. P1's store invalidates it.)

**C)** Target: P0 = I tag 1, P1 = E tag 1. **P0 Load 0x10. P1 Store 0x10. P1 Load 0x20. P1 Load 0x10.** (After two accesses P1 has M. To get E, P1 must lose the block and read it again alone. `Load 0x20` replaces it. `Load 0x10` brings it back in E, because P0 has it in I.)

**D)** Target: P0 = S tag 1, P1 = S tag 2. The key gives **P0 Load 0x10. P1 Load 0x10. P1 Load 0x20.**
My note: after the third access, P0 = S tag 1 is correct. But P1 loads block `0x20` while no other cache has it, so by the MESI rules P1 gets it in **E**, not S (compare with part C, where the key itself uses this rule). I searched all access sequences with a script: with two processors and strict MESI, the state "P0 = S tag 1, P1 = S tag 2" in row 0 cannot occur. I think the target table or the key has an error. On the real exam, write the sequence of the key and add one sentence about the E state.

**E)** (The exam PDF does not show the state. From the key: P0 = S tag 1, P1 = I tag 1.) It cannot occur. For P1 to have the block in I, P0 must write it after P1's last access. Then P0 has it in M (or E after a reload), not S. P0 can have S only if P1 has the block in a non-I state when P0 loads it.

**F)** (From the key: the two caches have tag 1 in I.) It cannot occur. A copy becomes I only when a different cache invalidates it. With two processors, the cache that invalidates then has the block in M. Its row can change only if it replaces the block (then the row shows a different tag) or if the other processor accesses the block (then the other processor has a valid copy). Thus the two rows cannot show tag 1 in I at the same time. The key says it in one sentence: "some other core had to invalidate them, but there is no other core."

(I checked parts A to F with a script that searches all access sequences. A, B and C: the key's sequences have the minimum length. D, E and F: the states cannot be reached.)

## Problem 5 [15 points] Barriers

Implementation 2 sets `rel` (line 6) before it resets `cnt` (line 7). A fast thread can leave the barrier and come back before `cnt` is reset.

Interleaving (tot = 2):

1. `[C1: L1] [C1: L2,L3,L4] [C1: L5] [C1: L9]` : C1 arrives. cnt = 1. C1 waits.
2. `[C2: L1] [C2: L2,L3,L4] [C2: L5] [C2: L6]` : C2 arrives. cnt = 2. C2 sets `rel`. It has not reset `cnt`.
3. `[C1: L9] [C1: Work] [C1: L1] [C1: L2,L3,L4]` : C1 is released, does its work and arrives at the barrier again. cnt = 3.
4. `[C1: L5] [C1: L9]` : cnt is 3, not 2. C1 waits for `rel`.
5. `[C2: L7] [C2: Work] [C2: L1] [C2: L2,L3,L4] [C2: L5] [C2: L9]` : C2 resets cnt to 0, works, arrives again. cnt = 1, not 2. C2 waits.

The two threads wait at L9 for all time. No thread will set `rel`.

My note (not in the key): the exam says Implementation 1 is correct, and the answer above is the expected one. But line 5 (`if (cnt == tot)`) is outside the lock in the two implementations. An exhaustive search with a script shows that Implementation 1, as printed, also has one rare failing order: the two threads do L2-L4, then the two threads see `cnt == tot` at L5. One thread completes L6-L7, comes back and increments `cnt`. Then the other thread does its L6 and sets `cnt` to 0 again. One arrival is lost and the two threads wait for all time at the second barrier. The barrier of lecture 15, slide 12, does the test inside the lock and does not have this problem.

## Problem 6 [15 points] Storage

12,000 RPM: one rotation = 5,000 µs. One sector = 5 µs. One cylinder move = 10 µs.

**A) 4 heads.** 2 platters × 2 surfaces.

**B) 1,004,995 µs.** Seek across 99,999 cylinders = 999,990 µs. Full rotation = 5,000 µs. Read the sector = 5 µs.

**C) 500,999,990 µs (my answer. The key has no answer).** The two disks work in parallel, so the time is the time for one disk. All 4 heads read at the same time: 100,000 cylinders × 5,000 µs = 500,000,000 µs. Seek = 99,999 × 10 = 999,990 µs.

**D) 400,999,990 µs.** Best case: one stripe unit is one full cylinder. Each disk reads only its data cylinders: 4/5 of 100,000 = 80,000 cylinders × 5,000 µs = 400,000,000 µs. The heads must still move across all cylinders: 999,990 µs. All 5 disks work in parallel.

**E) 400,000,000 sectors.** One full disk: 4 × 100,000 × 1,000 sectors. RAID 5 rebuilds each stripe from the other two disks.
