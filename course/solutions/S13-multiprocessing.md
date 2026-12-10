# S13 - Multiprocessing and Multithreading: solutions

> Problems: `problems/P13-multiprocessing.md`. Slide references are to lecture 13.

Numeric answers checked with a script: A5, A6, A7, B1, B2, B3 (B, C), B4 (B, D), C1.

## Part A

**A1.** (a) **SISD**. (b) **SIMD**. (c) **MIMD**. **MISD** is not used much. [s2-s3]

**A2.** UMA = uniform memory access. NUMA = non-uniform memory access. **UMA is the centralized shared-memory machine** (SMP): all memory locations have similar latencies. **NUMA is the distributed shared-memory machine** (DSM): a local access is faster than a remote access. [s6-s7]

**A3.** **False.** In a message-passing machine, a processor can directly address only its local memory. P2 must send the value, and P1 must receive it. [s7]

**A4.** Synchronous send: the sender stops until the receiver confirms receipt of the message. Asynchronous send: the sender sends the message and continues. [s8]

**A5.** Latency = sender overhead + transfer time + receiver overhead = 3 + 40 + 7 = **50 µs**. [s9]

**A6.** Speedup = 1 / (0.25 + 0.75 / 4) = 1 / 0.4375 = **2.29**. Maximum = 1 / 0.25 = **4**. [s10]

**A7.** CPI = 0.5 + 0.001 × 800 = 0.5 + 0.8 = **1.3**. [s10]

**A8.** The ability to fetch from N threads (N PCs), N sets of registers, N rename tables (RATs), N virtual memory spaces. [s19]

**A9.** **False.** SMT does not replicate the out-of-order execution engine (schedulers, execution units, bypass networks, ROBs). All threads share the reservation stations. After renaming, the physical register names are unique, so no change is necessary. [s19, s22]

**A10.** **Cache thrashing.** The caches are large enough for the data of one thread, but not for two. With SMT the two threads have significantly higher miss rates. [s25-s26]

## Part B

### B1

Method: Amdahl's law with F = 0.95 and speedup of the parallel part = N. [s10]

**A)** Speedup = 1 / (0.05 + 0.95 / 16) = 1 / (0.05 + 0.059375) = 1 / 0.109375 = **9.14**.

**B)**

1. The target permits a time of 1 / 10 = 0.1.
2. Subtract the serial fraction: 0.1 − 0.05 = 0.05.
3. N = 0.95 / 0.05 = 19.
4. Check: N = 19 gives 1 / (0.05 + 0.05) = 10.0. N = 18 gives 1 / (0.05 + 0.0528) = 9.73, which is less than 10.

**19 processors.**

**C)** **20.** With a very large number of processors, the parallel part takes almost no time. The serial 5% stays. Speedup limit = 1 / (1 − F) = 1 / 0.05 = 20.

**D)**

- Option 1 (32 processors, F = 0.95): 1 / (0.05 + 0.95 / 32) = 1 / 0.0796875 = **12.55**.
- Option 2 (16 processors, F = 0.99): 1 / (0.01 + 0.99 / 16) = 1 / 0.071875 = **13.91**.

**Option 2 is better.** A smaller serial part helps more than two times the processors. Option 2 also increases the limit from 20 to 100.

### B2

Method: CPI = CPI_base + RemoteRequestRate × RemoteRequestCost. [s10]

**A)** Cycle time = 1 / 2.5 GHz = 0.4 ns. Cost = 200 ns / 0.4 ns = **500 cycles**.

**B)** Rate = 0.4% = 0.004. CPI = 0.5 + 0.004 × 500 = 0.5 + 2.0 = **2.5**.

**C)** Each processor of the distributed machine is 2.5 / 0.5 = 5 times slower than the uniprocessor. **5 processors** are necessary to break even.

**D)** 32 processors, each 5 times slower: speedup = 32 / 5 = **6.4**.

**E)** Rate = 0.05% = 0.0005. CPI = 0.5 + 0.0005 × 500 = 0.5 + 0.25 = **0.75**. Each processor is 0.75 / 0.5 = 1.5 times slower. Speedup = 32 / 1.5 = **21.3**.

The disadvantage: it is easy to write a correct but inefficient shared-memory program, because a remote access looks the same as a local access in the code. The slide also says that manual data distribution is not necessary, "but can help if you do". Here it changes the speedup from 6.4 to 21.3. [s13]

### B3

**A)** Blank 1: **`recv(p,pCount)`**. Blank 2: **`send(0,myCount)`**. The master (processor 0) receives one partial count from each other processor. Each other processor sends its count to processor 0. [s12]

**B)** Each processor examines ASIZE / NUMPROC = 4096 / 8 = **512 elements**. Processors 1 to 7 each send one message: **7 messages**.

**C)** First index = 3 × 4096 / 8 = **1536**. The loop stops before 4 × 4096 / 8 = 2048. Last index = **2047**. [s14]

**D)** `allCount+=myCount` is three operations: read `allCount`, add, write `allCount`. A wrong order (Pa has 5, Pb has 7):

1. Pa reads `allCount` = 0.
2. Pb reads `allCount` = 0.
3. Pa writes 0 + 5 = 5.
4. Pb writes 0 + 7 = 7.

The result is **7**. The correct result is 12. The addition of Pa is lost.

Corrected code, as on the slide: [s14]

```c
shared mutex countLock;
...
lock(countLock);
allCount+=myCount;
unlock(countLock);
```

**E)** **The result is correct.** The lock protects each update of `allCount`. **It is not a good program.** Each negative element now needs a lock, an update of a shared variable and an unlock. The processors wait for each other at the lock. The version with a private `myCount` uses the lock only one time for each processor. This is the disadvantage on the slide: with shared memory it is easy to write correct but inefficient programs. [s13]

### B4

**A)** [s19, s21, s24]

| Structure | One for each thread, or shared? |
|---|---|
| PC | **one for each thread** |
| Rename table (RAT) | **one for each thread** |
| Reservation stations | **shared** |
| Execution units | **shared** |
| ROB | **shared** (slide 19 lists ROBs with the parts that are not replicated) |
| Architectural register file (ARF) | **one for each thread** |
| Physical register file (PRF) | **shared** |

**B)** Method for each instruction: [s21-s22]

1. Read the sources in the RAT of its thread.
2. Take the next free physical register for the destination.
3. Write the new mapping in the RAT of its thread.

| Rename order | Thread | Instruction | Sources | After renaming | RAT change |
|---|---|---|---|---|---|
| 1 | 0 | `Add R1 = R2 + R3` | R2 = T7, R3 = T1 | **`Add T10 = T7 + T1`** | RAT0: R1 → T10 |
| 2 | 1 | `Sub R2 = R1 - R3` | R1 = T5, R3 = T8 | **`Sub T11 = T5 - T8`** | RAT1: R2 → T11 |
| 3 | 0 | `Sub R3 = R1 - R2` | R1 = T10, R2 = T7 | **`Sub T12 = T10 - T7`** | RAT0: R3 → T12 |
| 4 | 1 | `Add R1 = R2 + R2` | R2 = T11 | **`Add T13 = T11 + T11`** | RAT1: R1 → T13 |
| 5 | 0 | `Xor R2 = R3 ^ R1` | R3 = T12, R1 = T10 | **`Xor T14 = T12 ^ T10`** | RAT0: R2 → T14 |
| 6 | 1 | `Add R3 = R1 + R2` | R1 = T13, R2 = T11 | **`Add T15 = T13 + T11`** | RAT1: R3 → T15 |

End state: RAT0 is R1 → T10, R2 → T14, R3 → T12. RAT1 is R1 → T13, R2 → T11, R3 → T15.

Points to check in your answer: instruction 3 reads the **new** R1 of thread 0 (T10) and the **old** R2 of thread 0 (T7). Instruction 4 reads the new R2 of thread 1 (T11), not the R2 of thread 0.

**C)** **No.** After renaming, each instruction uses physical register names only. Each physical register belongs to one instruction of one thread. An instruction of thread 1 waits for T-numbers that only thread 1 instructions produce. Thus issue, execute and bypass need no change. [s22]

**D)**

1. One task: 12 × 10^9 / (2.0 × 3 × 10^9) = 2 s. Two tasks, one after the other: **4 s**.
2. Each task: 12 × 10^9 / (1.5 × 3 × 10^9) = 2.67 s. The two tasks execute at the same time, so the two are complete after **2.67 s**. Speedup = 4 / 2.67 = **1.5**.
3. Each task: 12 × 10^9 / (0.8 × 3 × 10^9) = 5 s. The two are complete after **5 s**. This is **worse** than 4 s (speedup 0.8). The cause is **cache thrashing**: the caches hold the data of one task, but not of two. The miss rates of the two tasks increase. [s25-s26]

Quick test (Not in the slides. It is for tasks with the same instruction count and the same IPC alone): the total IPC with SMT must be more than the IPC of one task alone. Case 2: 3.0 > 2.0, SMT wins. Case 3: 1.6 < 2.0, SMT loses.

## Part C

### C1

The CPI of the parallel code increases from 0.5 to 2.5. The instruction count and the clock do not change. Thus the parallel code on **one** processor of the distributed machine takes 2.5 / 0.5 = 5 times as long. [s10]

**A)** Time(N) = serial part + parallel part = 0.1 + (0.9 × 5) / N = **0.1 + 4.5 / N**.

**B)** Break-even: 0.1 + 4.5 / N = 1. Then 4.5 / N = 0.9 and N = **5 processors**. This is the same as the simple rule (CPI / CPI_base = 5), because only the parallel part is slower.

**C)** N = 32: Time = 0.1 + 4.5 / 32 = 0.1 + 0.140625 = 0.240625. Speedup = 1 / 0.240625 = **4.16**. Maximum: for very large N the time goes to 0.1. Maximum speedup = **10**. The remote accesses do not change the limit, but they make it much more expensive to get near it.

**D)** The serial part now takes 0.1 × 5 = 0.5. Time(N) = 0.5 + 4.5 / N. Break-even: 4.5 / N = 0.5, so N = **9 processors**. Maximum speedup = 1 / 0.5 = **2**. With N = 32 the speedup is only 1 / (0.5 + 0.140625) = 1.56. A slow serial part on the parallel machine is very expensive.

### C2

**A)** A VIVT cache uses only the virtual address for the index and for the tag. The access of thread 1 has the same index and the same tag as the block that thread 0 brought in. **The cache reports a hit.** **Thread 1 gets the data of physical address `0x00055000`**, which belongs to the process of thread 0. This is wrong. The correct data is at physical address `0x00099000`. [s23]

**B)** Make the virtual part of the cache thread-aware. The cache is indexed with (virtual address, thread ID) and tagged with (virtual address, thread ID). Then the block of thread 0 does not match an access of thread 1. [s23]

**C)** **No.** A PIPT cache is indexed and tagged with the physical address. `0x00055000` and `0x00099000` are different physical blocks. No change is necessary. [s23]

**D)** **The TLB.** It must translate (thread ID, virtual page) to a physical page. With no thread ID, thread 1 can get the translation of thread 0. [s23]
