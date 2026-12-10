# P12 - Storage and Reliability: practice problems
> Solutions: `solutions/S12-storage.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

Give all disk times in microseconds (µs). 1 s = 1,000,000 µs. Show your work for each time.

## Part A: quick checks (about 1-2 minutes each)

A1. A disk drive has 3 platters and 25,000 tracks per surface. How many surfaces, heads and cylinders does it have?

A2. Name the five parts of the disk access time. Which two parts are usually zero in an exam statement, and which words of the statement tell you this?

A3. A disk turns at 20,000 RPM. Calculate the rotation time and the average rotational latency.

A4. True or false, with a reason: "In the worst case, the rotational latency is half a rotation."

A5. True or false, with a reason: "Flash memory is faster than DRAM." Then give one disadvantage of flash that a magnetic disk does not have.

A6. Use the `add` example of the slides (5 + 3 returns 7). For each item, write fault, latent error, effective error or failure:
(a) The meeting is scheduled for the 7th, not the 8th.
(b) The programming mistake in `add`.
(c) The program calls `add(5, 3)` and gets 7.
(d) The mistake is in the code, but no one has called `add(5, 3)`.

A7. A system has MTTF = 99 hours and MTTR = 1 hour. Calculate its availability.

A8. Classify by duration (transient, intermittent or permanent): (a) an alpha particle flips a bit in memory, (b) an overclocked system crashes, works again after a reboot, and then crashes again, (c) a processor has a hole in it. Then classify by cause: (d) the Pentium FDIV bug, (e) a fire in the machine room.

A9. You have 4 disks of 1 TB each. (a) Give the data capacity in RAID 0, RAID 1, RAID 5 and RAID 6. (b) True or false, with a reason: "RAID 0 is more reliable than one disk."

A10. Calculate `1101 XOR 0111`. Then give the equation for the new parity block after a small write in RAID 4.

## Part B: exam-style problems

### B1. [12 points, 10 minutes] Disk geometry and timing

A 10,000 RPM disk drive has 4 platters, with 60,000 tracks per surface, 600 sectors per track, and 4,096 data bytes per sector. Each sector also has a 64-bit error detection code that can detect all errors in its sector but cannot correct any errors. The head takes 2 microseconds to move from one cylinder to an adjacent cylinder, and multi-cylinder movements are done at the same speed. The disk controller is very fast (assume zero latency for everything it does) and the I/O bus has very large (assume infinite) bandwidth.

A) [1 point] How many heads does the disk drive have?

Answer: ______ heads

B) [2 points] What is the data capacity of the disk drive?

Answer: ______ bytes. Show your work:

C) [2 points] Assuming that the disk controller and the drive itself are not servicing any other requests, what is the worst-case time needed to read a sector from the disk?

Answer: ______ microseconds. Show your work:

D) [1 point] With the same assumption, what is the best-case time needed to read a sector from the disk?

Answer: ______ microseconds. Explain:

E) [3 points] The head is at cylinder 12,000. A request arrives for one sector on cylinder 42,000. The position of the sector on its track is random. No other requests are waiting. What is the average time needed to read this sector?

Answer: ______ microseconds. Show your work:

F) [3 points] Assuming that the disk controller and the drive itself are not servicing any other requests, what is the best-case time needed to read the entire disk?

Answer: ______ microseconds. Show your work:

### B2. [17 points, 14 minutes] Disk timing with a head speed in cylinders per second

A 15,000 RPM disk drive has 3 platters, with 50,000 tracks per surface, 800 sectors per track, and 2,048 data bytes per sector. Each sector also has a 256-bit error detection code that can detect all errors in its sector but cannot correct any errors. The head moves at a speed of 50,000 cylinders per second, for single-cylinder and multi-cylinder movements. The disk controller is very fast (assume zero latency for everything it does) and the I/O bus has very large (assume infinite) bandwidth.

A) [2 points] How many heads does the disk drive have?

Answer: ______ heads

B) [3 points] Assuming that the disk controller and the drive itself are not servicing any other requests, what is the worst-case time needed to read a sector from the disk?

Answer: ______ microseconds. Show your work:

C) [2 points] With the same assumption, what is the best-case time needed to read a sector? Give the two conditions that make this case occur.

Answer: ______ microseconds. Conditions:

D) [3 points] For a given workload, the average seek time of this drive is 250,000 microseconds. The drive is not servicing any other requests. What is the average time needed to read a sector?

Answer: ______ microseconds. Show your work:

E) [2 points] Now the controller is not ideal. The controller time is 50 microseconds for each request, and the average queuing delay is 1,200 microseconds. What is the average time needed to read a sector for the workload of part D?

Answer: ______ microseconds. Show your work:

F) [3 points] With the ideal controller again and no other requests, what is the best-case time needed to read the entire disk?

Answer: ______ microseconds. Show your work:

G) [2 points] How many sectors does the disk drive have, and what is its data capacity?

Answer: ______ sectors, ______ bytes. Show your work:

### B3. [13 points, 12 minutes] RAID capacity and recovery

A disk drive has 2 platters, with 20,000 tracks per surface, 500 sectors per track, and 1,024 data bytes per sector. Each sector also has a 128-bit error detection code that can detect all errors in its sector but cannot correct any errors.

A) [4 points] Give the total data capacity of each array.

| Array | Data capacity (bytes) |
|---|---|
| RAID 0 with 3 of these drives | |
| RAID 1 with 2 of these drives | |
| RAID 5 with 4 of these drives | |
| RAID 6 with 6 of these drives | |

B) [4 points] For each array, give the maximum number of damaged sectors that still allows the array to recover all data (if we are extremely lucky), and the minimum number of damaged sectors that can make the array lose data (if we are extremely unlucky).

| Array | Maximum damaged sectors, all data recovered | Minimum damaged sectors that can lose data |
|---|---|---|
| RAID 0 with 3 drives | | |
| RAID 1 with 2 drives | | |
| RAID 5 with 4 drives | | |
| RAID 6 with 6 drives | | |

C) [1 point] In the RAID 0 array, one sector on one drive is damaged. Can we recover all data? Explain:

D) [1 point] In the RAID 1 array, one of the two drives is destroyed fully. Can we recover all data? Explain:

E) [1 point] In the RAID 5 array, two sectors are damaged, and the two are on the same drive. Can we recover all data? Explain:

F) [1 point] In the RAID 5 array, two sectors are damaged, and the two are on different drives. Can we always recover all data? Explain:

G) [1 point] In the RAID 6 array, two drives are destroyed fully. Then one sector is damaged on a third drive. Can we recover all data? Explain:

### B4. [10 points, 10 minutes] Best-case time to read a full array

A 5,000 RPM disk drive has 4 platters, with 30,000 tracks per surface, 1,200 sectors per track, and 4,096 data bytes per sector. The head moves at a speed of 200,000 cylinders per second, for single-cylinder and multi-cylinder movements. The disk controller is very fast (assume zero latency for everything it does) and the I/O bus has very large (assume infinite) bandwidth. No other requests are serviced.

A) [2 points] What is the best-case time needed to read one entire drive?

Answer: ______ microseconds. Show your work:

B) [2 points] We use three of these drives in a RAID 0 configuration. The array is full (it contains as much data as its capacity allows). What is the best-case time needed to read all of the data stored in the array?

Answer: ______ microseconds. Show your work:

C) [3 points] We use six of these drives in a RAID 5 configuration. The array is full. What is the best-case time needed to read all of the data stored in the array?

Answer: ______ microseconds. Show your work:

D) [2 points] We use three of these drives in a RAID 5 configuration. The array is full. What is the best-case time needed to read all of the data stored in the array?

Answer: ______ microseconds. Show your work:

E) [1 point] The seek part of the time is the same in parts A to D. Explain why it does not decrease in parts C and D.

### B5. [10 points, 10 minutes] MTTF and availability

The probability that one disk drive fails during one hour is P = 0.02. Use the method of the lecture slides. Give each MTTF in hours with two decimal places.

A) [1 point] What is the MTTF of one drive?

B) [2 points] What is the MTTF of a RAID 0 array with 3 drives? Show the probability that the array fails during one hour.

C) [2 points] What is the MTTF of a RAID 1 array with 2 drives? Which condition must be true for this result?

D) [3 points] What is the MTTF of a RAID 5 array with 5 drives? Show the three probabilities: no drive fails, exactly one drive fails, two or more drives fail.

E) [1 point] After the RAID 1 array of part C fails, the repair takes 4 hours (MTTR = 4 hours). What is the availability of the array?

F) [1 point] The owner wants an availability of at least 0.999 for the RAID 1 array of part C. What is the maximum MTTR?

### B6. [10 points, 10 minutes] Parity update

Two arrays have 5 disks each. The tables show which block is at each position. `P0`, `P1`, ... are parity blocks. Each row is one protection group.

```
RAID 4                               RAID 5
Disk0 Disk1 Disk2 Disk3 Disk4        Disk0 Disk1 Disk2 Disk3 Disk4
  0     1     2     3    P0            0     1     2     3    P0
  4     5     6     7    P1            4     5     6    P1     7
  8     9    10    11    P2            8     9    P2    10    11
 12    13    14    15    P3           12    P3    13    14    15
 16    17    18    19    P4           P4    16    17    18    19
```

A) [2 points] A program writes new data to block 10 only (a small write). List the disk operations that the RAID 4 array does, in order. How many disk reads and how many disk writes are there?

B) [2 points] For the write of part A: the old content of block 10 is `11001010`, the new content is `01101100`, and the old content of P2 is `10010110`. Calculate the new content of P2.

C) [2 points] Two programs write at the same time: one writes block 1, the other writes block 6. For the RAID 4 array, list the disks that each write accesses. Can the two writes go fully in parallel? Explain.

D) [2 points] Repeat part C for the RAID 5 array.

E) [2 points] A workload does 100 small writes. The writes are spread evenly over all data blocks. Fill the table with the number of disk accesses (reads + writes).

| | RAID 4 | RAID 5 |
|---|---|---|
| Total accesses on all disks | | |
| Accesses on the parity disk (Disk4) | | (no parity disk) |
| Accesses on each data disk (RAID 4) / on each disk on average (RAID 5) | | |

Which disk is the bottleneck in RAID 4?

## Part C: challenge

### C1. RAID 1+0 and RAID 0+1

(Not in the slides: the slides define the two layouts on slide 17 but do not compare them. Use this assumption: a RAID 0 stripe set with one failed disk is fully out of service.)

A) You have 8 disks. In RAID 1+0, the mirror pairs are (0,1), (2,3), (4,5), (6,7). In RAID 0+1, the disks 0 to 3 are one stripe set and the disks 4 to 7 are its mirror. Exactly two disks fail. How many different pairs of failed disks exist? How many of these pairs lose data in RAID 1+0? How many in RAID 0+1?

B) Now you have 4 disks and P = 0.01 (the probability that one disk fails during one hour). A failed disk is replaced in the same hour. Use the method of the slides to calculate the MTTF of RAID 1+0 (two mirror pairs) and of RAID 0+1 (two stripe sets of two disks).

C) Slide 18 gives 100,000,000 hours for a "4-drive RAID-1". Which arrangement of the 4 drives gives this value? Show the formula.

### C2. Full-array read time for RAID 1 and RAID 6

(Not in the slides and not in the sample exams. This problem extends the exam method of problem B4. State your assumptions in your answer.)

Use the disk drive of B4: 5,000 RPM, 30,000 tracks per surface, 200,000 cylinders per second, ideal controller and bus.

A) Two of these drives are in a RAID 1 configuration. The array is full. The array reads all data from one drive only. What is the best-case time?

B) The same RAID 1 array now uses the two drives in parallel: each drive reads one half of the cylinders. What is the best-case time to read all of the data? Which slide statement permits this?

C) Six of these drives are in a RAID 6 configuration. The array is full. Use the same best-case assumption as for RAID 5: each check block (P or Q) fills one full cylinder. What is the best-case time to read all of the data?
