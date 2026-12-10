# L12 - Storage and Reliability

> **Source:** Lecture 12 slides, "Storage and Reliability". Slide references look like `[s12]`.
> **Exam weight: high.** Sample Final 1 P5 (10 points) and Sample Final 2 P6 (15 points) are disk and RAID problems. Each final has one.
> **Rules for disk timing and RAID:** `01-CONVENTIONS.md`, section 12. Calculate all disk times in microseconds (µs). 1 s = 1,000,000 µs. 1 ms = 1,000 µs.
> **Before this lesson:** Amdahl's Law (L01). No other lesson is necessary.

## 1. What you must be able to do

1. Name the parts of a magnetic disk. Calculate the number of heads and the capacity.
2. Calculate the rotation time and the time to read one sector from the RPM.
3. Calculate the worst-case, best-case and average time to read one sector.
4. Calculate the best-case time to read a full disk.
5. Define fault, error and failure. Classify faults by cause and by duration.
6. Calculate availability from MTTF and MTTR.
7. Explain RAID 0, 1, 4, 5 and 6. For each level, give the data capacity and the damage that it survives.
8. Calculate a parity block with XOR. Rebuild a lost block. Update the parity after a small write.
9. Calculate the best-case time to read a full RAID 0 or RAID 5 array.
10. Calculate the MTTF of one disk and of a RAID 0, RAID 1 or RAID 5 array from the failure probability P.

## 2. The ideas, one step at a time

### 2.1 Why storage is important

**I/O** (input/output) is all data transfer between the processor and devices such as disks. Two numbers describe I/O performance. [s2]

- **Bandwidth:** the quantity of data that the device transfers in one second.
- **Latency:** the time from a request to its result.

The trends: [s2]

- I/O bandwidth improves, but more slowly than CPU performance.
- I/O latency improves very slowly.

Amdahl's Law tells you the result. The CPU part of a program gets faster each year. The I/O part stays almost the same. Thus the **fraction** of time that the program spends on I/O increases. [s2]

Example. (Not in the slides: the numbers. The law is from L01.) A program runs for 100 s: 90 s of CPU work and 10 s of I/O. A new CPU is 10 times faster. The I/O does not change.

- New time = 90 / 10 + 10 = 19 s.
- I/O fraction before = 10 / 100 = 10%. I/O fraction after = 10 / 19 = 52.6%.
- Speedup = 100 / 19 = 5.26, not 10.

Speed is not the only requirement. Reliability, availability and dependability are as important (sections 2.7 to 2.9). [s2]

Storage devices are very different from each other: magnetic disks, tapes, CDs, DVDs, flash. Each has its advantages, disadvantages and uses. [s2]

**Check 1.** A program runs for 100 s: 80 s of CPU work and 20 s of I/O. A new CPU is 4 times faster. Calculate the new time, the new I/O fraction and the speedup.

### 2.2 The structure of a magnetic disk

Slide 3 is a picture. It shows these parts. [s3]

- **Platter:** a flat round plate. A disk drive has a stack of platters. All platters turn together.
- **Surface:** one side of a platter. Each platter has 2 surfaces. Data is on the surfaces.
- **Track:** one circle on a surface. A surface has many tracks, one inside the other.
- **Sector:** one piece of a track. A track is divided into many sectors. A sector holds a fixed number of data bytes (512 in the exams).
- **Cylinder:** all tracks that are at the same distance from the centre, one track on each surface. In the picture, the "Cylinder" arrows point to the same track on each platter of the stack.
- **Head:** the part that reads and writes one surface. [s4]

Rules that the exams use: [F2 P6A]

- One head for each surface. Number of heads = number of surfaces = 2 × platters.
- All heads move together. When the heads are at one position, they are on the tracks of one cylinder. (Not in the slides. The exam statements give one head speed "from one cylinder to an adjacent cylinder", and the instructor key reads one full cylinder in one rotation.)
- Number of cylinders = tracks per surface.

```
          one platter, seen from the side
  head ->  ======================  <- upper surface
           ======================  <- lower surface
  head ->
```

Capacity:

> capacity = surfaces × tracks per surface × sectors per track × data bytes per sector

The exam statements also give an error detection code for each sector (for example 128 bits). These bits are not data. Do not add them to the capacity. Section 2.16 tells you what the code is for.

Example: 3 platters, 40,000 tracks per surface, 400 sectors per track, 1,024 data bytes per sector.

- Surfaces = 2 × 3 = 6. Heads = 6.
- Sectors on the disk = 6 × 40,000 × 400 = 96,000,000.
- Capacity = 96,000,000 × 1,024 = 98,304,000,000 bytes.

**Check 2.** A disk has 4 platters and 10,000 tracks per surface. Give the number of heads, the number of cylinders, the number of tracks in one cylinder, and the total number of tracks.

### 2.3 The parts of the disk access time

Magnetic disks are cheap for each MB and fairly reliable. Computers use them for primary storage and for memory swapping. [s4]

A disk can only read or write a **full sector**. Thus a program cannot address a disk byte by byte, as it addresses main memory. [s4]

The **disk access time** is the time from the request to the end of the data transfer. It has these parts. [s4]

| Part | What occurs |
|---|---|
| **Queuing delay** | The request waits until the disk can start this operation. Other requests are first. |
| **Seek time** | The head moves to the correct track. |
| **Rotational latency** | The disk turns until the correct sector is under the head. |
| **Data transfer time** | The sector moves under the head, and the head reads or writes it. |
| **Controller time** | The disk controller does its work. |

> access time = queuing delay + seek time + rotational latency + data transfer time + controller time

The exam statements remove two parts:

- "The disk controller is very fast (assume zero latency)": controller time = 0.
- "The drive is not servicing any other requests": queuing delay = 0.

Then access time = seek time + rotational latency + data transfer time.

**The two basic times.** You calculate them from the RPM (rotations per minute).

1. Rotation time = 60 s / RPM = 60,000,000 µs / RPM.
2. Time for one sector = rotation time / sectors per track.

Example: 7,500 RPM and 400 sectors per track.

- Rotation time = 60,000,000 / 7,500 = 8,000 µs.
- Time for one sector = 8,000 / 400 = 20 µs. This is the data transfer time for one sector.

**Seek time.** The exam gives the head speed. Seek time = number of cylinders to cross × time for one cylinder. If the statement gives "N cylinders per second", the time for one cylinder is 1,000,000 / N µs.

**Average rotational latency** = half a rotation. [s5] The reason: when the seek ends, the correct sector can be at any position of the circle. The wait is between 0 and one full rotation. The mean is one half.

**Check 3.** A disk turns at 3,000 RPM and has 400 sectors per track. Calculate the rotation time, the time for one sector and the average rotational latency.

### 2.4 Worst case, best case and average for one sector

These rules come from the instructor key. [F2 P6B, conventions section 12]

**Worst case.** Each part has its maximum.

1. Seek: the head is at one edge and the sector is at the other edge. The head crosses (tracks per surface − 1) cylinders.
2. Rotational latency: the start of the sector went past the head immediately before the seek ended. The disk makes one full rotation.
3. Transfer: one sector time.

> worst case = (tracks − 1) × time for one cylinder + rotation time + sector time

**Best case.** The head is already on the correct track. The sector starts under the head immediately.

> best case = 0 + 0 + sector time

**Average case.** Use the seek time or the seek distance that the statement gives. Use half a rotation for the rotational latency.

> average = seek time + rotation time / 2 + sector time

The slides do not give a rule to calculate an average seek time from the head speed. If an exam asks for an average, it must give the seek time or the seek distance.

Example: 7,500 RPM, 40,000 tracks per surface, 400 sectors per track, 2 µs for each cylinder.

- Worst case = 39,999 × 2 + 8,000 + 20 = 79,998 + 8,000 + 20 = 88,018 µs.
- Best case = 20 µs.
- The head is at cylinder 5,000 and the sector is on cylinder 17,500, at an unknown position: 12,500 × 2 + 4,000 + 20 = 29,020 µs.

Trap: the number of moves is tracks − 1, not tracks. From track 0 to track 39,999 there are 39,999 moves.

**Check 4.** The disk of Check 3 has 1,000 tracks per surface. The head moves one cylinder in 10 µs. Calculate the worst-case time and the best-case time to read one sector.

### 2.5 Best-case time to read a full disk

This is an exam question. [F1 P5C] The rules come from the instructor key. [F2 P6D]

- All heads read at the same time. The statement says that the controller has zero latency and the I/O bus has infinite bandwidth. Thus nothing limits the transfer.
- One rotation reads one full cylinder (one full track on each surface).
- After each cylinder, the heads move to the adjacent cylinder.
- Best case: do not add a rotational wait. A full track has no "start". The heads can start to read at any sector.
- Best case: the heads start at the first cylinder. They cross (cylinders − 1) cylinders in total.

> full disk = cylinders × rotation time + (cylinders − 1) × time for one cylinder

The number of platters does not change this time. More platters give more heads, and all heads read at the same time.

Example: 7,500 RPM, 40,000 tracks per surface, 2 µs for each cylinder.

- Read time = 40,000 × 8,000 = 320,000,000 µs.
- Seek time = 39,999 × 2 = 79,998 µs.
- Total = 320,079,998 µs (approximately 320 s).

**Check 5.** Calculate the best-case time to read the full disk of Checks 3 and 4.

### 2.6 Trends, RAM, flash and hybrid drives

**Trends for magnetic disks.** [s5]

| Property | Trend |
|---|---|
| Capacity | Still increases significantly. |
| Average seek time | 5 to 12 ms. Very slow improvement. |
| Average rotational latency (half a rotation) | 5,000 RPM, then 10,000 RPM, then 15,000 RPM. Improves slowly. A faster rotation is not easy (reliability, noise). |
| Data transfer rate | Improves at an acceptable rate: new interfaces, more data on each track. |

Half a rotation is 6 ms at 5,000 RPM, 3 ms at 10,000 RPM and 2 ms at 15,000 RPM.

**RAM for storage.** [s6]

- Disks are approximately 100 times cheaper than DRAM for each MB.
- DRAM is approximately 100,000 times faster than a disk (latency).

A **solid-state disk (SSD)** is a storage device that keeps data in memory chips. It has no moving parts. (Not in the slides: the slide uses the name and gives no definition.) [s6]

- Old SSD: DRAM with a battery. It is much faster than a disk and more reliable. It is expensive, so it is not good for archives.
- Current SSD: **flash memory**.
  - Much faster than disks, but slower than DRAM.
  - Very low power consumption.
  - Smaller capacity than disks (GB compared with TB).
  - A flash cell can only be written a limited number of times.

The slide shows two small circuit pictures with no labels. They look like a DRAM cell (a switch and a capacitor) and a flash cell (a transistor with an added layer, with a red arrow through the layer). The slide gives no number and no reason for the write limit. (Not in the slides: the names of the two pictures are my reading of them.)

**Hybrid magnetic-flash drive.** [s7]

| | Magnetic disk | Flash |
|---|---|---|
| Cost and capacity | cheap, very large capacity | small capacity |
| Power | high: the disk always turns | low |
| Speed | slow: the heads must move | fast |
| Other | needs a large buffer to improve access scheduling. Sensitive to impact while it turns | no moving parts |

The idea: put both in one drive.

1. Buffer the writes on the flash. The flash is a cache for writes.
2. Stop the rotation of the magnetic disk ("spin down"). This saves power.
3. Start the rotation from time to time ("spin up") and write the "dirty" blocks from the flash to the magnetic disk.

**Check 6.** (a) Give two disadvantages of flash when you compare it with a magnetic disk. (b) In a hybrid drive, what is the flash used for, and what does this permit?

### 2.7 Dependability: fault, error, failure

**Dependability** is the quality of the delivered service that justifies that we rely on the system to give that service. [s8]

- The **delivered service** is the actual behavior of the system.
- Each module has an ideal **specified behavior**.

Three terms. Learn the direction: fault → error → failure. [s8]

| Term | Definition |
|---|---|
| **Fault** | The cause of an error. |
| **Error** | A defect that results in a failure. |
| **Failure** | The actual behavior deviates from the specified behavior. |

The slide example. [s9]

1. A programmer makes a mistake in an `add` function. The function works correctly, except that 5 + 3 returns 7. The mistake is the **fault**.
2. No one has called `add` with 5 and 3. The defect is there but has no effect. It is a **latent error**.
3. The program calls `add(5, 3)` and gets 7. The fault is activated. It is now an **effective error**.
4. The program uses the 7 and schedules a meeting for the 7th, not the 8th. The behavior deviates from the specification. This is a **failure**.

An effective error does not always cause a failure. If the program never uses the result of that `add`, there is no failure. [s9]

**Check 7.** A particle flips one bit in a memory word. The program writes a new value into this word before it reads the word. Name the fault. Is there an error? Is there a failure?

### 2.8 Reliability and availability

A system is in one of two states. [s10]

- **Service accomplishment:** the system gives the specified service.
- **Service interruption:** the system does not give the specified service.

**Reliability** is the measure of continuous service accomplishment. The usual number is the **mean time to failure (MTTF)**: the mean time that the system works before it fails. [s10]

**Availability** is service accomplishment as a fraction of the total time. It also uses the **mean time to repair (MTTR)**: the mean duration of a service interruption. [s10]

> availability = MTTF / (MTTF + MTTR)

Example: MTTF = 1,000 hours and MTTR = 10 hours. Availability = 1,000 / 1,010 = 0.9901 = 99.01%.

The difference: reliability tells you how long the system works without a stop. Availability tells you which fraction of the time it works. (Not in the slides, but it follows from the two definitions:) a system with frequent, very short interruptions has low reliability but can have high availability.

**Check 8.** A system has MTTF = 500 hours and MTTR = 20 hours. Calculate the availability.

### 2.9 Classes of faults, and four ways to improve reliability

**Faults by cause.** [s11]

| Class | Meaning | Example |
|---|---|---|
| Hardware fault | A hardware device does not operate as designed. | A disk motor stops. |
| Design fault | A fault in software, and some faults in hardware. | The Pentium FDIV bug. |
| Operation fault | A mistake of an operator or a user. | |
| Environmental fault | The environment causes it. | Fire, power failure, sabotage. |

(Not in the slides: the disk motor example. The other examples are from the slide.)

**Faults by duration.** [s12]

| Class | Meaning | Slide example |
|---|---|---|
| Transient fault | Lasts for a limited time and does not occur again. | An alpha particle flips a bit in memory. Usually it does not damage the memory hardware. |
| Intermittent fault | Lasts for a limited time but occurs again. | An overclocked system works for some time and then crashes. After a reboot it does the same. |
| Permanent fault | Time does not correct it. | A processor with a large hole in it. |

**Four ways to improve reliability.** [s13]

| Method | What it does |
|---|---|
| **Fault avoidance** | Prevent the occurrence of faults by construction. |
| **Fault tolerance** | Prevent faults from becoming failures. Usually done with **redundancy** (more hardware or more data than the minimum). |
| **Error removal** | Remove latent errors by verification. |
| **Error forecasting** | Estimate the presence, the creation and the consequences of errors. |

RAID is fault tolerance for disks.

**Check 9.** Classify each fault by cause and by duration, if possible: (a) the Pentium FDIV bug, (b) a power failure of 2 seconds that occurs one time, (c) an overclocked processor that crashes each few hours.

### 2.10 RAID and RAID 0

**RAID** = Redundant Array of Independent Disks. Several smaller disks do the work of one large disk. [s14]

- RAID can improve performance. The data is on more than one disk. Accesses to different disks go in parallel.
- RAID can improve reliability. The array can keep the data with some redundancy.

**RAID 0: striping.** [s15]

The array divides the data into pieces. A **stripe** is one such piece. Consecutive stripes go to different disks.

```
RAID 0, 2 disks          Disk 0    Disk 1
                         stripe 0  stripe 1
                         stripe 2  stripe 3
                         stripe 4  stripe 5
```

The disks share the load. This improves:

- **Throughput:** all disks can work in parallel.
- **Latency:** there is one queue for each disk, so the queuing delay is smaller.

RAID 0 has **no redundancy**. Data capacity with N disks = N disks.

The reliability of RAID 0 is **lower** than the reliability of one disk. If any one disk of the array fails, data is lost. More disks give more possible failures. [s15]

**Check 10.** A RAID 0 array has 4 disks. (a) What is the data capacity, in disks? (b) One disk fails. Can the array recover the data? (c) Why is the queuing delay smaller than with one disk?

### 2.11 RAID 1

**RAID 1: mirroring.** [s17]

- The disks are in pairs. The two disks of a pair hold identical data. Each disk is the **mirror** of the other.
- A write must update the copies on both disks.
- A read can use either of the two copies.

Results:

- Better read performance: the array can do more reads in the same time, because each disk of a pair can do a different read.
- Better reliability: if one disk fails, its mirror still has the data.
- Data capacity with N disks = N / 2 disks.

With more than 2 disks (the slide uses 8 disks) there are two layouts. [s17]

| Name | How to build it with 8 disks |
|---|---|
| **RAID 1+0, "striped mirrors"** | Make 4 mirror pairs. Then stripe across the 4 pairs. |
| **RAID 0+1, "mirrored stripes"** | Make one stripe (RAID 0) from 4 disks. Then mirror it with the other 4 disks. |

Read the name from left to right: the first digit is what you do first.

**Check 11.** You have 8 disks of 1 TB each. (a) What is the data capacity of a RAID 1+0 array? (b) Describe RAID 0+1 in one sentence.

### 2.12 Parity and XOR

RAID 4, 5 and 6 use parity. You must know XOR first.

(Not in the slides: the slides use the words "parity" and "XOR" but do not define them. This section gives the standard definitions. Slide 20 shows that the parity update uses XOR.)

**XOR** (exclusive OR) is an operation on two bits. The result is 1 if the two bits are different. The result is 0 if they are equal.

| a | b | a XOR b |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

For two blocks, do the XOR on each bit position. Example: `1011 XOR 0110 = 1101`.

Three properties make XOR useful:

1. `A XOR A = 0`. A value cancels itself.
2. `A XOR 0 = A`.
3. The order is not important: `A XOR B XOR C` gives the same result in each order.

The **parity block** P of a group of data blocks is the XOR of all of them: [s20 shows the XOR]

> P = D0 XOR D1 XOR D2 XOR ...

Each bit of P tells you if the number of 1 bits at that position is odd (1) or even (0).

**Rebuild a lost block.** Assume D1 is lost. Do the XOR of P and all the other data blocks:

> P XOR D0 XOR D2 XOR ... = (D0 XOR D1 XOR D2 XOR ...) XOR D0 XOR D2 XOR ... = D1

Each block that you have appears two times and cancels (property 1). Only D1 stays.

The limit: one equation gives one unknown. If two blocks of the same group are lost, parity cannot rebuild them.

Example C in section 3 does the full calculation with numbers.

**Check 12.** Three data blocks are `1100`, `1010` and `0111`. Calculate the parity block.

### 2.13 RAID 4 and the parity update

**RAID 4: block-interleaved parity.** [s19]

- One disk is the **parity disk**. It holds only parity blocks. With N disks, N − 1 are data disks.
- The parity block at position X is the parity of all blocks at position X on the data disks. (Slide 21 shows it: the blocks 0, 1, 2, 3 and P0 are in one row.)
- A **read** accesses only the data disk that has the data.
- A **write** must update the data block **and** its parity block.
- The array can recover from an error on any one disk. It uses the parity and the other data disks to rebuild the lost data.
- Data capacity with N disks = N − 1 disks. One parity disk is enough to recover from the failure of any one disk.

A **protection group** (also "stripe" in the exams) is one row: the data blocks at one position and their parity block.

**The parity update for a small write.** A **small write** changes one data block. Slide 20 shows 4 data disks (D0 to D3) and the parity disk P. The write changes D0. [s20]

1. Read the old D0 from the data disk.
2. Read the old P from the parity disk.
3. Write the new D0 to the data disk.
4. Write the new P to the parity disk.

Between the reads and the writes, the array calculates:

> new P = old P XOR old D0 XOR new D0

Why this works: `old P XOR old D0` removes the old D0 from the parity (property 1). The XOR with the new D0 adds the new data. The disks D1, D2 and D3 are not accessed.

Cost of one small write: **2 reads + 2 writes = 4 disk accesses**, on 2 disks (one data disk and the parity disk).

**The problem of RAID 4.** Each write must read and then write the parity disk. Two writes to two different data disks cannot go in parallel, because the two need the same parity disk. The parity disk is the bottleneck. The write performance is worse than with one disk. [s19]

**Check 13.** In a RAID 4 array, the old parity block is `0110`. A small write changes a data block from `1001` to `1111`. (a) Calculate the new parity. (b) How many disk reads and disk writes does this small write need?

### 2.14 RAID 5

**RAID 5: distributed block-interleaved parity.** [s21]

- It is the same as RAID 4, but the parity blocks are distributed over all disks.
- A read accesses only the data disk that has the data.
- A write must update the data block and its parity block. This is still 2 reads + 2 writes.
- All disks now share the parity update load. There is no single bottleneck disk.
- Data capacity with N disks = N − 1 disks, as in RAID 4. The array survives the loss of one disk.

The layout of slide 21, with 5 disks. Each row is one protection group. [s21]

```
RAID 4                               RAID 5
Disk0 Disk1 Disk2 Disk3 Disk4        Disk0 Disk1 Disk2 Disk3 Disk4
  0     1     2     3    P0            0     1     2     3    P0
  4     5     6     7    P1            4     5     6    P1     7
  8     9    10    11    P2            8     9    P2    10    11
 12    13    14    15    P3           12    P3    13    14    15
 16    17    18    19    P4           P4    16    17    18    19
 20    21    22    23    P5           20    21    22    23    P5
```

In RAID 5 the parity moves one disk to the left in each row. After 5 rows the pattern starts again.

Example: write block 1 and block 6 at the same time.

- RAID 4: block 1 needs disk 1 and disk 4. Block 6 needs disk 2 and disk 4. The two writes must wait for each other at disk 4.
- RAID 5: block 1 needs disk 1 and disk 4 (P0). Block 6 needs disk 2 and disk 3 (P1). These are 4 different disks. The two writes go in parallel.

**Check 14.** Use the RAID 5 layout above. (a) Which disk holds the parity of the row with block 9? (b) Which disks does a small write to block 9 access? (c) Which disks does the same write access in the RAID 4 layout?

### 2.15 RAID 6

**RAID 6** has two different check blocks in each protection group, P and Q. [s23]

- Each protection group has N − 2 data blocks, one parity block (P) and one other check block (Q). Q is not the same as parity.
- The array can recover when **two** disks are lost.
- How to think about it: P is the sum of the data blocks and Q is the product of the data blocks. If two blocks are missing, there are two unknowns and two equations. Solve the equations to get the two blocks back.
- More space overhead: only N − 2 of the N disks hold data.
- More write overhead: each write must update P **and** Q.
- P and Q are distributed over all disks, as in RAID 5.

Small example of the "sum and product" idea: the data blocks hold 2, 3 and 4. P = 2 + 3 + 4 = 9. Q = 2 × 3 × 4 = 24. The blocks with 3 and P are lost. From Q: lost data = 24 / (2 × 4) = 3. Then P = 2 + 3 + 4 = 9.

(Not in the slides.) By the same logic as section 2.13, a small write in RAID 6 costs 3 reads and 3 writes: the data block, P and Q. The slide only says "more write overhead".

**Check 15.** A RAID 6 array has 8 disks of 2 TB each. (a) What is the data capacity? (b) How many lost disks can it survive?

### 2.16 RAID on the exam: capacity, damage and full-array read time

**Capacity.** Let C be the capacity of one disk.

| Level | Data capacity with N disks | Survives |
|---|---|---|
| RAID 0 | N × C | nothing |
| RAID 1 | (N / 2) × C | the loss of one disk of each pair |
| RAID 4 | (N − 1) × C | the loss of one disk |
| RAID 5 | (N − 1) × C | the loss of one disk |
| RAID 6 | (N − 2) × C | the loss of two disks |

**The error detection code of a sector.** The exam statement says that each sector has a code "that can detect all errors in its sector but cannot correct any errors". This code tells the array **which** sector is bad. Then the redundancy of the array (mirror or parity) rebuilds the sector. Parity alone cannot tell you which block of a group is bad.

**Damage questions.** Think about one protection group (one row) at a time. Two sectors are in the same group if they are at the **same position on two different disks**.

| Level | Recover if | Maximum damaged sectors that the array can survive (very lucky) | Minimum damaged sectors that lose data (unlucky) |
|---|---|---|---|
| RAID 0 | no damage | 0 | 1 |
| RAID 1 (2 disks) | at least one copy of each sector is good | all sectors of one disk | 2: the two copies of one sector |
| RAID 5 | at most one bad block in each group | all sectors of one disk [F2 P6E] | 2: same position on two different disks [F1 P5G] |
| RAID 6 | at most two bad blocks in each group | all sectors of two disks | 3: same position on three different disks |

The RAID 0 and RAID 5 rows are from the exam key and the conventions. (Not in the slides and not in the sample exams: the RAID 1 and RAID 6 rows.) They follow from the slide statements "if one disk fails, its mirror still has the data" [s17] and "can recover when two disks are lost" [s23].

Notes:

- Two damaged sectors on the **same** disk never defeat RAID 5. They are in two different groups.
- Sectors of one disk = surfaces × tracks per surface × sectors per track.

**Best-case time to read all data of a full array.** [F2 P6C, P6D] The disks of an array work in parallel. Thus the time for the array is the time for one disk.

- **RAID 0:** each disk holds only data. Each disk reads all its cylinders.

  > time = cylinders × rotation time + (cylinders − 1) × time for one cylinder

  This is the same as the time for one disk (section 2.5). The array reads N times more data in that time.

- **RAID 5 with N disks:** read only the data, not the parity. Best case: one stripe unit is one full cylinder, so a parity block fills one full cylinder. Then (N − 1) / N of the cylinders on each disk hold data. The heads do not stop to read a parity cylinder. But the heads must still move across all cylinders.

  > time = cylinders × (N − 1) / N × rotation time + (cylinders − 1) × time for one cylinder

Example: 7,500 RPM, 40,000 cylinders, 2 µs for each cylinder, RAID 5 with 4 disks.

- Data cylinders on each disk = 40,000 × 3 / 4 = 30,000.
- Read time = 30,000 × 8,000 = 240,000,000 µs.
- Seek time = 39,999 × 2 = 79,998 µs.
- Total = 240,079,998 µs.

**Check 16.** A RAID 5 array has 4 disks. Each disk has 1,000,000 sectors. (a) What is the maximum number of damaged sectors that the array can survive? (b) What is the minimum number of damaged sectors that can lose data, and where must they be?

### 2.17 MTTF calculations

Let **P** be the probability that one drive fails during one hour. [s16]

The basic idea: if an event has the probability p in each hour, the mean time until it occurs is 1 / p hours. Thus:

> MTTF = 1 / (probability that the system fails during one hour)

The method for each system:

1. Write the probability that the **system** fails during one hour.
2. MTTF = 1 / that probability.

**One drive.** It fails with probability P. MTTF = 1 / P. [s16]

**RAID 0 with N drives.** The array fails if any drive fails. [s16]

1. Probability that one drive survives the hour = 1 − P.
2. Probability that all N drives survive = (1 − P)^N.
3. Probability of failure = 1 − (1 − P)^N.
4. MTTF = 1 / (1 − (1 − P)^N).

**RAID 1 with 2 drives.** The array fails only if the two drives fail during the same hour. [s18]

1. Probability that both fail = P × P = P^2.
2. MTTF = 1 / P^2.

Condition: this is correct **only if we replace a failed drive in the same hour**. If a failed drive stays in the array, the array has no redundancy from then on. [s18]

**RAID 5 (and RAID 4) with N drives.** The array survives if no drive fails or if exactly one drive fails. [s22]

1. Probability that no drive fails = (1 − P)^N.
2. Probability that exactly one drive fails = N × P × (1 − P)^(N−1). (There are N choices for the failed drive.)
3. Probability that 2 or more drives fail = 1 − [(1 − P)^N + N × P × (1 − P)^(N−1)].
4. MTTF = 1 / that probability.

The same condition applies: replace the failed drive in the same hour.

**The slide numbers, with P = 0.01.** A script reproduced each number.

| System | Formula | Calculation | MTTF (hours) | Slide |
|---|---|---|---|---|
| One drive | 1 / P | 1 / 0.01 | 100 | s16 |
| RAID 0, 2 drives | 1 / (1 − (1 − P)^2) | 1 / (1 − 0.9801) = 1 / 0.0199 | 50.25 | s16 |
| RAID 0, 4 drives | 1 / (1 − (1 − P)^4) | 1 / (1 − 0.96059601) = 1 / 0.03940399 | 25.38 | s16 |
| RAID 1, 2 drives | 1 / P^2 | 1 / 0.0001 | 10,000 | s18 |
| RAID 1, 4 drives | 1 / P^4 | 1 / 0.00000001 | 100,000,000 | s18 |
| RAID 5, 2 drives | s22 formula with N = 2 | 1 − [0.9801 + 0.0198] = 0.0001 | 10,000 | s22 |
| RAID 5, 4 drives | s22 formula with N = 4 | 1 − [0.96059601 + 0.03881196] = 0.00059203 | 1,689 | s22 |

Notes on the table:

- **RAID 1 with 4 drives.** Slide 18 gives the formula only for 2 drives. The value 100,000,000 equals 1 / P^4. P^4 is the probability that all 4 drives fail during the same hour. Thus the slide counts the 4 drives as **4 copies of the same data**. Such an array has the data capacity of one drive. A different reading is RAID 1+0 with 2 mirror pairs (slide 17). Then the array fails if one of the pairs loses its 2 drives: 1 / (1 − (1 − P^2)^2) = 5,000.25 hours. This value is not on the slide. (Not in the slides: my recommendation.) On an exam, use 1 / P^N unless the statement says that the drives are in pairs.
- **RAID 5 with 2 drives.** With N = 2, the failure probability is P^2. This is the same as RAID 1 with 2 drives. Slide 22 says this.
- **RAID 5 with 4 drives.** The exact result is 1,689.1 hours.

Compare: 4 drives in RAID 0 give 25 hours. One drive gives 100 hours. 4 drives in RAID 5 give 1,689 hours. Redundancy changes the MTTF by a large factor.

**Check 17.** P = 0.1. Calculate the MTTF of (a) one drive, (b) RAID 0 with 2 drives, (c) RAID 1 with 2 drives.

## 3. Worked examples (exam style)

### Example A: one disk

A 7,500 RPM disk drive has 3 platters, 40,000 tracks per surface, 400 sectors per track and 1,024 data bytes per sector. Each sector also has a 64-bit error detection code. The head moves from one cylinder to the adjacent cylinder in 2 µs. Longer movements have the same speed. The controller has zero latency. The I/O bus has infinite bandwidth. The drive has no other requests.

**(a) Heads.** 3 platters × 2 surfaces = **6 heads**.

**(b) Capacity.** 6 × 40,000 × 400 × 1,024 = **98,304,000,000 bytes**. The 64-bit code is not data.

**(c) Basic times.**

- Rotation time = 60,000,000 / 7,500 = 8,000 µs.
- Sector time = 8,000 / 400 = 20 µs.
- Full seek = (40,000 − 1) × 2 = 79,998 µs.

**(d) Worst-case time to read one sector.** 79,998 + 8,000 + 20 = **88,018 µs**.

**(e) Best-case time to read one sector.** 0 + 0 + 20 = **20 µs**.

**(f) The head is at cylinder 5,000. The sector is on cylinder 17,500. Its position on the track is random. Average time?**

- Seek = (17,500 − 5,000) × 2 = 25,000 µs.
- Average rotational latency = 8,000 / 2 = 4,000 µs.
- Transfer = 20 µs.
- Total = **29,020 µs**.

**(g) Best-case time to read the full disk.** 40,000 × 8,000 + 79,998 = 320,000,000 + 79,998 = **320,079,998 µs**.

### Example B: arrays of the disk of Example A

One disk holds C = 98,304,000,000 bytes and 6 × 40,000 × 400 = 96,000,000 sectors.

**(a) Capacities.**

| Array | Calculation | Data capacity (bytes) |
|---|---|---|
| RAID 0, 3 disks | 3 × C | 294,912,000,000 |
| RAID 1, 2 disks | 1 × C | 98,304,000,000 |
| RAID 5, 4 disks | 3 × C | 294,912,000,000 |
| RAID 6, 4 disks | 2 × C | 196,608,000,000 |

**(b) RAID 0 with 3 disks: one sector is damaged. Can the array recover all data?** No. RAID 0 has no redundancy. The error detection code tells the array that the sector is bad, but no other copy and no parity exist.

**(c) RAID 5 with 4 disks: maximum number of damaged sectors that the array can survive.** One full disk: **96,000,000 sectors**. Each protection group then has only one bad block.

**(d) RAID 5 with 4 disks: can 2 damaged sectors lose data?** Yes, if the 2 sectors are at the same position on two different disks. Then one group has two unknowns and only one parity equation.

**(e) Best-case time to read all data of the full RAID 0 array.** The 3 disks read in parallel. Time = time for one disk = **320,079,998 µs**.

**(f) Best-case time to read all data of the full RAID 5 array (4 disks).**

- Data cylinders on each disk = 40,000 × 3 / 4 = 30,000.
- Read time = 30,000 × 8,000 = 240,000,000 µs.
- Seek time = 79,998 µs (the heads cross all cylinders).
- Total = **240,079,998 µs**.

### Example C: XOR parity with small blocks

A RAID 4 array has 4 data disks and 1 parity disk. One protection group holds these 4-bit blocks:

```
D0 = 1011    D1 = 0110    D2 = 1100    D3 = 0101
```

**(a) Calculate the parity block.**

```
D0          1011
D1          0110
            ----  XOR
            1101
D2          1100
            ----  XOR
            0001
D3          0101
            ----  XOR
P           0100
```

**P = 0100.** Check one column: the leftmost bits are 1, 0, 1, 0. There are two 1 bits (even), so the parity bit is 0.

**(b) The disk with D2 fails. Rebuild D2.** D2 = D0 XOR D1 XOR D3 XOR P.

```
D0          1011
D1          0110
            ----  XOR
            1101
D3          0101
            ----  XOR
            1000
P           0100
            ----  XOR
D2          1100
```

**D2 = 1100.** This is the original value.

**(c) All disks work again. A small write changes D1 from 0110 to 0011. Update the parity.**

1. Read the old D1 = 0110.
2. Read the old P = 0100.
3. Calculate: old D1 XOR new D1 = 0110 XOR 0011 = 0101. These are the bits that change.
4. Calculate: new P = old P XOR 0101 = 0100 XOR 0101 = 0001.
5. Write the new D1 = 0011.
6. Write the new P = 0001.

**New P = 0001.** Check with all blocks: 1011 XOR 0011 XOR 1100 XOR 0101 = 0001. The result is the same.

Cost: 2 disk reads and 2 disk writes. The disks with D0, D2 and D3 are not accessed.

### Example D: MTTF and availability

The probability that one drive fails during one hour is P = 0.05.

**(a) One drive.** MTTF = 1 / 0.05 = **20 hours**.

**(b) RAID 0 with 2 drives.** Failure probability = 1 − 0.95^2 = 1 − 0.9025 = 0.0975. MTTF = 1 / 0.0975 = **10.26 hours**.

**(c) RAID 1 with 2 drives** (a failed drive is replaced in the same hour). Failure probability = 0.05^2 = 0.0025. MTTF = 1 / 0.0025 = **400 hours**.

**(d) RAID 5 with 3 drives** (a failed drive is replaced in the same hour).

- No drive fails: 0.95^3 = 0.857375.
- Exactly one drive fails: 3 × 0.05 × 0.95^2 = 0.135375.
- 2 or more fail: 1 − (0.857375 + 0.135375) = 0.00725.
- MTTF = 1 / 0.00725 = **137.9 hours**.

**(e) The RAID 1 array of (c) needs 10 hours to repair after a failure. Availability?** 400 / (400 + 10) = **0.9756 = 97.56%**.

## 4. Common mistakes

- You count one head for each platter. Correct: one head for each **surface**, 2 × platters.
- You add the error detection bits to the capacity. Count only the data bytes.
- You use tracks, not tracks − 1, for the full seek.
- You use half a rotation in the worst case. Worst case = one **full** rotation. Half a rotation is the **average**.
- You forget the sector time (the transfer) at the end.
- You mix ms and µs. The instructor key writes "ms" but its numbers are microseconds. Write "µs" or "microseconds".
- You multiply the full-disk read time by the number of heads. All heads read at the same time. One rotation reads one cylinder.
- You add a rotational wait for each cylinder in the best-case full-disk read. Do not add it.
- You multiply the array read time by the number of disks. The disks work in parallel.
- You decrease the seek time in the RAID 5 full read. Only the read time decreases to (N − 1) / N. The heads still cross all cylinders.
- You give RAID 5 the capacity of N disks. It is N − 1. RAID 6 is N − 2. RAID 1 is N / 2.
- You say that RAID 0 improves reliability. It decreases reliability.
- You say that RAID 5 survives any 2 damaged sectors. It does not if they are at the same position on two different disks.
- You say that a small write in RAID 4 or 5 costs 2 accesses. It costs 4: 2 reads and 2 writes.
- You mix fault, error and failure. The fault is the cause. The failure is the visible deviation.
- You calculate availability as MTTR / (MTTF + MTTR). The MTTF is on top.
- You use P^2 for RAID 0. RAID 0 fails if **any** drive fails: 1 − (1 − P)^N.

## 5. Summary sheet

```
heads = surfaces = 2 * platters            cylinders = tracks per surface
capacity = surfaces * tracks * sectors/track * data bytes/sector
rotation = 60,000,000 us / RPM             sector time = rotation / sectors per track
time for one cylinder = 1,000,000 us / (cylinders per second)

access time = queue + seek + rotational latency + transfer + controller
worst case  = (tracks-1)*move + rotation   + sector time
best case   = 0               + 0          + sector time
average     = given seek      + rotation/2 + sector time

full disk (best case)   = cylinders * rotation + (cylinders-1)*move
full RAID 0 (best case) = same as one disk
full RAID 5, N disks    = cylinders*(N-1)/N * rotation + (cylinders-1)*move

parity P = D0 xor D1 xor ... ; lost block = xor of all other blocks of the group
small write: new P = old P xor old D xor new D     cost: 2 reads + 2 writes
availability = MTTF / (MTTF + MTTR)
MTTF: one drive 1/P | RAID 0: 1/(1-(1-P)^N) | RAID 1 (2 drives): 1/P^2
      RAID 5: 1/(1-[(1-P)^N + N*P*(1-P)^(N-1)])
P = 0.01: 100 | 50.25 (RAID 0 x2) | 25.38 (RAID 0 x4) | 10,000 (RAID 1 x2) | 100,000,000 (RAID 1 x4) | 1,689 (RAID 5 x4)
```

| Level | Method | Capacity (N disks) | Survives | Fatal minimum |
|---|---|---|---|---|
| RAID 0 | striping | N | nothing | 1 sector |
| RAID 1 | mirroring | N / 2 | one disk of each pair | 2 sectors: the two copies |
| RAID 4 | parity on one disk | N − 1 | one disk | 2 sectors: same position, two disks |
| RAID 5 | parity on all disks | N − 1 | one disk | 2 sectors: same position, two disks |
| RAID 6 | P and Q on all disks | N − 2 | two disks | 3 sectors: same position, three disks |

| Topic | Words to know |
|---|---|
| Fault → error → failure | fault = cause. Latent error = not activated. Effective error = activated. Failure = behavior deviates |
| Faults by cause | hardware, design, operation, environmental |
| Faults by duration | transient, intermittent, permanent |
| Improve reliability | fault avoidance, fault tolerance, error removal, error forecasting |

## 6. Answers to the checks

1. New time = 80 / 4 + 20 = 40 s. I/O fraction = 20 / 40 = 50%. Speedup = 100 / 40 = 2.5.
2. Heads = 8. Cylinders = 10,000. Tracks in one cylinder = 8 (one on each surface). Total tracks = 8 × 10,000 = 80,000.
3. Rotation time = 60,000,000 / 3,000 = 20,000 µs. Sector time = 20,000 / 400 = 50 µs. Average rotational latency = 10,000 µs.
4. Worst case = 999 × 10 + 20,000 + 50 = 9,990 + 20,000 + 50 = 30,040 µs. Best case = 50 µs.
5. 1,000 × 20,000 + 999 × 10 = 20,000,000 + 9,990 = 20,009,990 µs.
6. (a) Two of: smaller capacity, more expensive for each byte, a limited number of writes. (b) The flash buffers the writes (a cache for writes). This permits the magnetic disk to stop its rotation, which saves power. The disk starts from time to time to write the dirty blocks.
7. The fault is the particle strike (a transient fault). There is an error: the bit is wrong. It is a latent error, because the program never reads the wrong bit. There is no failure. The new write removes the error.
8. 500 / (500 + 20) = 0.9615 = 96.15%.
9. (a) Design fault. Permanent. (b) Environmental fault. Transient. (c) Intermittent. The slide uses this example for duration only. By cause, it is an operation fault if you see the overclocking as a user mistake. (Not in the slides: this classification by cause.)
10. (a) 4 disks. (b) No. RAID 0 has no redundancy. (c) Each disk has its own queue, so each queue has fewer requests.
11. (a) 4 TB. (b) Stripe the data across 4 disks, then mirror this stripe set on the other 4 disks.
12. 1100 XOR 1010 = 0110. 0110 XOR 0111 = 0001. P = 0001.
13. (a) 0110 XOR 1001 XOR 1111 = 1111 XOR 1111 = 0000. (b) 2 reads (old data, old parity) and 2 writes (new data, new parity).
14. (a) Disk 2 (P2). (b) Disk 1 (block 9) and disk 2 (P2). (c) Disk 1 (block 9) and disk 4 (the parity disk).
15. (a) (8 − 2) × 2 TB = 12 TB. (b) 2 disks.
16. (a) 1,000,000 sectors (one full disk, or more generally one sector in each protection group). (b) 2 sectors, at the same position on two different disks.
17. (a) 1 / 0.1 = 10 hours. (b) 1 / (1 − 0.9^2) = 1 / 0.19 = 5.26 hours. (c) 1 / 0.1^2 = 100 hours.

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The exam problem has a fixed form: one disk statement, then heads, worst-case sector time, full-disk or full-array read time, RAID capacity, and recovery questions. Spend most time on sections 2.2 to 2.5 and 2.16, and on Examples A and B. Let the learner do each calculation on paper, in microseconds.
- Make the learner write the two basic times (rotation time, sector time) first in each problem. Most errors come from a wrong basic time or from "tracks" in place of "tracks − 1".
- Teach XOR (2.12) with Example C before RAID 4. The learner must do the three operations by hand: calculate parity, rebuild a block, update parity.
- For damage questions, always ask: "Which protection group is each damaged sector in?" This one question gives the answer for RAID 0, 1, 5 and 6.
- Sections 2.6 to 2.9 are definitions. Go fast. Ask the learner to say fault, error and failure for the `add` example in their own words, and to give the availability formula.
- Section 2.17: the learner must reproduce the slide numbers 50.25, 10,000 and 1,689 with a calculator. Tell the learner about the two readings of "4-drive RAID 1".
- Use only the accounting rules of `01-CONVENTIONS.md`, section 12. Do not teach rules of real drives (for example, that only one head reads at a time, or zoned recording). The exam key does not use them.
- Do not use the numbers of Sample Final 1 P5 or Sample Final 2 P6 as examples. Those problems are for timed practice.
- After the lesson, send the learner to `problems/P12-storage.md`.
