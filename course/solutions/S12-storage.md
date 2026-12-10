# S12 - Storage and Reliability: solutions
> Problems: `problems/P12-storage.md`. Lesson: `lessons/L12-storage.md`. Rules: `01-CONVENTIONS.md`, section 12.

Numeric answers checked with a script: A1, A3, A7, A9, A10, B1, B2, B3, B4, B5, B6, C1, C2

All times are in microseconds (µs). The instructor key writes "ms" for the same unit.

## Part A: quick checks

**A1.**

1. Surfaces = 2 × platters = 2 × 3 = 6.
2. One head for each surface: 6 heads.
3. Cylinders = tracks per surface = 25,000.

**6 surfaces, 6 heads, 25,000 cylinders.** [s3, F2 P6A]

**A2.** **Queuing delay, seek time, rotational latency, data transfer time, controller time.** [s4]

- Controller time is zero: "The disk controller is very fast (assume zero latency for everything it does)".
- Queuing delay is zero: "the disk controller and the drive itself are not servicing any other requests".

**A3.**

1. Rotation time = 60,000,000 / 20,000 = 3,000 µs.
2. Average rotational latency = half a rotation = 3,000 / 2 = 1,500 µs. [s5]

**Rotation time 3,000 µs. Average rotational latency 1,500 µs.**

**A4.** **False.** In the worst case, the start of the sector went past the head immediately before the seek ended. The disk makes one **full** rotation. Half a rotation is the **average** rotational latency. [s5, F2 P6B]

**A5.** **False.** Flash is much faster than disks but slower than DRAM. [s6] Disadvantage: a flash cell can only be written a limited number of times. (Smaller capacity than disks is also a correct answer.) [s6]

**A6.** [s9]

- (a) **failure**: the behavior deviates from the specification.
- (b) **fault**: the cause.
- (c) **effective error**: the fault is activated.
- (d) **latent error**: the defect is there but is not activated.

**A7.** Availability = MTTF / (MTTF + MTTR) = 99 / (99 + 1) = **0.99 = 99%**. [s10]

**A8.** (a) **transient**. (b) **intermittent**. (c) **permanent**. [s12] (d) **design fault**. (e) **environmental fault**. [s11]

**A9.**

(a) RAID 0: 4 disks = **4 TB**. RAID 1: 4 / 2 = 2 disks = **2 TB**. RAID 5: 4 − 1 = 3 disks = **3 TB**. RAID 6: 4 − 2 = 2 disks = **2 TB**. [s15, s17, s19, s21, s23]

(b) **False.** RAID 0 has no redundancy. If any one disk of the array fails, data is lost. More disks give more possible failures, so the reliability is lower than with one disk. [s15, s16]

**A10.**

```
1101
0111
----  XOR
1010
```

**1101 XOR 0111 = 1010.**

**new parity = old parity XOR old data XOR new data.** [s20]

## Part B: exam-style problems

### B1. Disk geometry and timing

Basic times first:

- Rotation time = 60,000,000 / 10,000 = 6,000 µs.
- Sector time = 6,000 / 600 = 10 µs.
- Time for one cylinder = 2 µs.
- Full seek = (60,000 − 1) × 2 = 59,999 × 2 = 119,998 µs.

**A)** 4 platters × 2 surfaces for each platter = **8 heads** (one head for each surface).

**B)**

1. Sectors on the disk = 8 surfaces × 60,000 tracks × 600 sectors = 288,000,000 sectors.
2. Capacity = 288,000,000 × 4,096 bytes.
3. The 64-bit error detection code is not data. Do not count it.

**1,179,648,000,000 bytes.**

**C)** Worst case = full seek + full rotation + one sector.

1. Seek across 59,999 cylinders: 119,998 µs.
2. Full rotation to get to the start of the sector: 6,000 µs.
3. Read the sector (1/600 of a rotation): 10 µs.
4. Total = 119,998 + 6,000 + 10.

**126,008 microseconds.**

**D)** Best case: the head is already on the correct track (seek = 0), and the sector starts under the head immediately (rotational latency = 0). Only the transfer stays.

**10 microseconds.**

**E)**

1. Seek distance = 42,000 − 12,000 = 30,000 cylinders.
2. Seek time = 30,000 × 2 = 60,000 µs.
3. The sector position is random. Average rotational latency = half a rotation = 6,000 / 2 = 3,000 µs. [s5]
4. Transfer = 10 µs.
5. Total = 60,000 + 3,000 + 10.

**63,010 microseconds.**

**F)** All heads read at the same time. One rotation reads one full cylinder. No rotational wait is added.

1. Read time = 60,000 cylinders × 6,000 µs = 360,000,000 µs.
2. Seek time = 59,999 moves × 2 µs = 119,998 µs.
3. Total = 360,000,000 + 119,998.

**360,119,998 microseconds.**

### B2. Disk timing with a head speed in cylinders per second

Basic times first:

- Rotation time = 60,000,000 / 15,000 = 4,000 µs.
- Sector time = 4,000 / 800 = 5 µs.
- Time for one cylinder = 1,000,000 / 50,000 = 20 µs.
- Full seek = (50,000 − 1) × 20 = 49,999 × 20 = 999,980 µs.

**A)** 3 platters × 2 surfaces = **6 heads**.

**B)**

1. 49,999 cylinders to cross: 999,980 µs.
2. Full rotation: 4,000 µs.
3. Read the sector (1/800 of a rotation): 5 µs.
4. Total = 999,980 + 4,000 + 5.

**1,003,985 microseconds.**

**C)** **5 microseconds.** Conditions:

1. The head is already on the track of the sector. Seek time = 0.
2. The start of the sector is immediately under the head. Rotational latency = 0.

**D)** Average = average seek time + half a rotation + sector time.

1. Seek = 250,000 µs (given).
2. Average rotational latency = 4,000 / 2 = 2,000 µs.
3. Transfer = 5 µs.
4. Total = 250,000 + 2,000 + 5.

**252,005 microseconds.**

**E)** Access time = queuing delay + seek time + rotational latency + transfer time + controller time. [s4]

1. Queuing delay = 1,200 µs.
2. Seek + rotational latency + transfer = 252,005 µs (part D).
3. Controller time = 50 µs.
4. Total = 1,200 + 252,005 + 50.

**253,255 microseconds.**

**F)**

1. Read time = 50,000 cylinders × 4,000 µs = 200,000,000 µs.
2. Seek time = 49,999 moves × 20 µs = 999,980 µs.
3. Total = 200,000,000 + 999,980.

**200,999,980 microseconds.**

**G)**

1. Sectors = 6 surfaces × 50,000 tracks × 800 sectors = 240,000,000 sectors.
2. Capacity = 240,000,000 × 2,048 bytes. The 256-bit error detection code is not data.

**240,000,000 sectors. 491,520,000,000 bytes.**

The number of platters and the bytes for each sector do not change any time in this problem.

### B3. RAID capacity and recovery

One drive first:

- Surfaces = 2 × 2 = 4.
- Sectors on one drive = 4 × 20,000 × 500 = 40,000,000.
- Capacity of one drive = 40,000,000 × 1,024 = 40,960,000,000 bytes. Call it C.

**A)**

| Array | Calculation | Data capacity (bytes) |
|---|---|---|
| RAID 0 with 3 drives | 3 × C | **122,880,000,000** |
| RAID 1 with 2 drives | (2 / 2) × C | **40,960,000,000** |
| RAID 5 with 4 drives | (4 − 1) × C | **122,880,000,000** |
| RAID 6 with 6 drives | (6 − 2) × C | **163,840,000,000** |

**B)** The error detection code tells the array which sectors are bad. The question is then: does each protection group still have sufficient good blocks?

| Array | Maximum damaged sectors, all data recovered | Minimum damaged sectors that can lose data |
|---|---|---|
| RAID 0 with 3 drives | **0** | **1** |
| RAID 1 with 2 drives | **40,000,000** | **2** |
| RAID 5 with 4 drives | **40,000,000** | **2** |
| RAID 6 with 6 drives | **80,000,000** | **3** |

The method for each row:

- RAID 0: no redundancy. Each damaged sector loses data. [s15]
- RAID 1: the array needs one good copy of each sector. Maximum: all sectors of one drive (40,000,000). Minimum: the two copies of one sector, which are at the same position on the two drives. [s17]
- RAID 5: parity rebuilds one bad block in each protection group. Maximum: one bad sector in each group, for example all sectors of one drive (40,000,000). [F2 P6E] Minimum: two sectors at the same position on two different drives. [F1 P5G]
- RAID 6: P and Q rebuild two bad blocks in each group. Maximum: all sectors of two drives (2 × 40,000,000). Minimum: three sectors at the same position on three different drives. [s23]

The RAID 1 and RAID 6 rows follow from the slides. The sample exams ask this only for RAID 0 and RAID 5.

**C)** **No.** RAID 0 has no redundancy. The code detects that the sector is bad, but it cannot correct it, and there is no copy and no parity. [s15]

**D)** **Yes.** The other drive is the mirror. It holds an identical copy of all data. [s17]

**E)** **Yes.** Each protection group has only one block on each drive. Thus the two sectors are in two different groups. Each group has one bad block. The array rebuilds each one from the parity and the other blocks of its group. [s19, s21]

**F)** **Not always.** If the two sectors are at different positions, they are in different groups, and the array rebuilds the two. If the two sectors are at the same position on the two drives, they are in the same group. One parity equation cannot give two unknown blocks. That data is lost. [F1 P5G]

**G)** **No.** In the group of the damaged sector, three blocks are lost: one on each destroyed drive and the damaged one. RAID 6 rebuilds only two blocks in each group. [s23] (All other groups have two lost blocks, and the array rebuilds them.)

### B4. Best-case time to read a full array

Basic times first:

- Rotation time = 60,000,000 / 5,000 = 12,000 µs.
- Time for one cylinder = 1,000,000 / 200,000 = 5 µs.
- Full seek = (30,000 − 1) × 5 = 29,999 × 5 = 149,995 µs.

The sectors for each track, the platters and the bytes for each sector are not necessary.

**A)**

1. Read time = 30,000 cylinders × 12,000 µs = 360,000,000 µs.
2. Seek time = 149,995 µs.
3. Total = 360,000,000 + 149,995.

**360,149,995 microseconds.**

**B)** The three drives read at the same time. Each drive holds only data and reads all its cylinders. The time for the array is the time for one drive.

**360,149,995 microseconds.**

**C)** Read only the data. Best case: one stripe unit is one full cylinder, so the heads do not read the cylinders that hold parity.

1. Data fraction = (6 − 1) / 6 = 5/6.
2. Data cylinders on each drive = 30,000 × 5 / 6 = 25,000.
3. Read time = 25,000 × 12,000 = 300,000,000 µs. The six drives read at the same time.
4. Seek time = 149,995 µs. The heads still cross all 30,000 cylinders.
5. Total = 300,000,000 + 149,995.

**300,149,995 microseconds.**

**D)**

1. Data fraction = (3 − 1) / 3 = 2/3.
2. Data cylinders on each drive = 30,000 × 2 / 3 = 20,000.
3. Read time = 20,000 × 12,000 = 240,000,000 µs.
4. Seek time = 149,995 µs.
5. Total = 240,000,000 + 149,995.

**240,149,995 microseconds.**

**E)** The parity cylinders are between the data cylinders on each drive. The heads do not stop to read a parity cylinder, but they must move across it to get to the next data cylinder. Thus the heads still travel from the first cylinder to the last one: 29,999 moves. Only the read time decreases. [F2 P6D]

### B5. MTTF and availability

Method: write the probability that the system fails during one hour. MTTF = 1 / that probability. [s16]

**A)** MTTF = 1 / P = 1 / 0.02 = **50.00 hours**. [s16]

**B)** The array fails if any drive fails. [s16]

1. All three drives survive: (1 − 0.02)^3 = 0.98^3 = 0.941192.
2. The array fails: 1 − 0.941192 = 0.058808.
3. MTTF = 1 / 0.058808.

**17.00 hours** (17.0045).

**C)** The array fails only if the two drives fail during the same hour. [s18]

1. Both fail: 0.02 × 0.02 = 0.0004.
2. MTTF = 1 / 0.0004.

**2,500.00 hours.** Condition: a failed drive is replaced in the same hour. [s18]

**D)** The array survives no failure or exactly one failure. [s22]

1. No drive fails: 0.98^5 = 0.9039207968.
2. Exactly one drive fails: 5 × 0.02 × 0.98^4 = 5 × 0.02 × 0.92236816 = 0.092236816.
3. Two or more drives fail: 1 − (0.9039207968 + 0.092236816) = 1 − 0.9961576128 = 0.0038423872.
4. MTTF = 1 / 0.0038423872.

**260.25 hours.** (The same condition as in part C applies.)

**E)** Availability = MTTF / (MTTF + MTTR) = 2,500 / (2,500 + 4) = 2,500 / 2,504. [s10]

**0.9984 = 99.84%.**

**F)**

1. 2,500 / (2,500 + MTTR) ≥ 0.999.
2. 2,500 + MTTR ≤ 2,500 / 0.999 = 2,502.5025.
3. MTTR ≤ 2.5025 hours.

**Maximum MTTR = 2.50 hours** (2.5025 hours, approximately 2 hours and 30 minutes).

### B6. Parity update

**A)** Block 10 is on Disk2. Its parity block P2 is on Disk4. [s20]

1. Read the old block 10 from Disk2.
2. Read the old P2 from Disk4.
3. Write the new block 10 to Disk2.
4. Write the new P2 to Disk4.

Between steps 2 and 4, the array calculates new P2 = old P2 XOR old block 10 XOR new block 10. The disks 0, 1 and 3 are not accessed.

**2 disk reads and 2 disk writes (4 accesses).**

**B)** New P2 = old P2 XOR old data XOR new data.

```
old data    11001010
new data    01101100
            --------  XOR
changed     10100110
old P2      10010110
            --------  XOR
new P2      00110000
```

**New P2 = 00110000.**

**C)** RAID 4:

- Block 1: Disk1 (data) and Disk4 (P0).
- Block 6: Disk2 (data) and Disk4 (P1).

**No.** The two writes need Disk4. Each write must read and then write the parity disk, and one disk does one operation at a time. The accesses to Disk1 and Disk2 can overlap, but the accesses to Disk4 go one after the other. [s19]

**D)** RAID 5:

- Block 1: Disk1 (data) and Disk4 (P0).
- Block 6: Disk2 (data) and Disk3 (P1).

**Yes.** The two writes use four different disks. [s21]

**E)** Each small write costs 2 reads + 2 writes = 4 accesses: 2 on the data disk and 2 on the disk with the parity.

RAID 4:

1. Total = 100 × 4 = 400 accesses.
2. Each write accesses the parity disk 2 times: 100 × 2 = 200 accesses on Disk4.
3. The 100 writes are spread evenly over 4 data disks: 25 writes for each data disk. 25 × 2 = 50 accesses on each data disk.
4. Check: 200 + 4 × 50 = 400.

RAID 5:

1. Total = 100 × 4 = 400 accesses.
2. Data and parity are spread evenly over the 5 disks: 400 / 5 = 80 accesses on each disk on average.
3. Check for one disk: it holds 1/5 of the data blocks (20 writes, 40 accesses) and 1/5 of the parity blocks (20 writes, 40 accesses). 40 + 40 = 80.

| | RAID 4 | RAID 5 |
|---|---|---|
| Total accesses on all disks | **400** | **400** |
| Accesses on the parity disk (Disk4) | **200** | (no parity disk) |
| Accesses on each data disk (RAID 4) / on each disk on average (RAID 5) | **50** | **80** |

**The parity disk (Disk4) is the bottleneck in RAID 4.** It gets 4 times the load of a data disk. In RAID 5 all disks share the parity update load. [s19, s21]

## Part C: challenge

### C1. RAID 1+0 and RAID 0+1

(Not in the slides. Assumption from the problem statement: a stripe set with one failed disk is fully out of service.)

**A)**

1. Number of pairs = 8 × 7 / 2 = **28**.
2. RAID 1+0: data is lost only if the two failed disks are the two disks of one mirror pair. There are 4 mirror pairs. **4 pairs lose data.**
3. RAID 0+1: one failed disk puts its stripe set out of service. Data is lost if the two stripe sets are out of service, that is, if one failed disk is in each set. 4 × 4 = 16. **16 pairs lose data.**
4. Check: the other pairs have the two failed disks in the same stripe set. 6 + 6 = 12 pairs. 16 + 12 = 28.

RAID 1+0 survives 24 of the 28 pairs. RAID 0+1 survives 12 of the 28 pairs. The two have the same data capacity (4 disks).

**B)** RAID 1+0 with two mirror pairs:

1. One mirror pair fails during one hour if its two disks fail: P^2 = 0.0001.
2. The array survives if the two pairs survive: (1 − 0.0001)^2 = 0.99980001.
3. The array fails: 1 − 0.99980001 = 0.00019999.
4. MTTF = 1 / 0.00019999 = **5,000.25 hours**.

RAID 0+1 with two stripe sets of two disks:

1. One stripe set is out of service if one of its two disks fails: 1 − 0.99^2 = 0.0199.
2. The array fails if the two sets are out of service: 0.0199^2 = 0.00039601.
3. MTTF = 1 / 0.00039601 = **2,525.19 hours**.

**C)** The value is 1 / P^4 = 1 / 0.01^4 = 1 / 0.00000001 = 100,000,000. P^4 is the probability that all four drives fail during the same hour. **The four drives hold four copies of the same data.** The array has the data capacity of one drive. With two mirror pairs (part B) the result is 5,000.25 hours, not 100,000,000 hours.

### C2. Full-array read time for RAID 1 and RAID 6

(Not in the slides and not in the sample exams.)

Basic times, as in B4: rotation time = 12,000 µs. Time for one cylinder = 5 µs.

**A)** One drive reads all its cylinders. This is the result of B4 part A.

1. Read time = 30,000 × 12,000 = 360,000,000 µs.
2. Seek time = 29,999 × 5 = 149,995 µs.

**360,149,995 microseconds.**

**B)** Slide 17 says: "A read can read any of the two copies". Thus drive 1 can read the cylinders 0 to 14,999 while drive 2 reads the cylinders 15,000 to 29,999.

Assumptions: the two drives hold the data at the same positions. Each head starts on the first cylinder of its half (best case).

1. Cylinders for each drive = 30,000 / 2 = 15,000.
2. Read time = 15,000 × 12,000 = 180,000,000 µs.
3. Seek time = (15,000 − 1) × 5 = 14,999 × 5 = 74,995 µs.
4. Total = 180,000,000 + 74,995.

**180,074,995 microseconds.**

On an exam, write which of the two cases (A or B) you use.

**C)** Each protection group has N − 2 data blocks, P and Q. [s23]

1. Data fraction = (6 − 2) / 6 = 4/6.
2. Data cylinders on each drive = 30,000 × 4 / 6 = 20,000.
3. Read time = 20,000 × 12,000 = 240,000,000 µs.
4. Seek time = 149,995 µs. The heads still cross all cylinders.
5. Total = 240,000,000 + 149,995.

**240,149,995 microseconds.**
