# L13 - Multiprocessing and Multithreading

> **Source:** Lecture 13 slides, "Multiprocessing and Multithreading". Slide references look like `[s12]`.
> **Exam weight: low.** No sample exam has a problem only on this lecture. Amdahl's law is on the Sample Midterm (P1). The shared-memory model of this lecture is the base for L14 (coherence) and L15 (synchronization), and those two are on each sample final.
> **Rules:** `01-CONVENTIONS.md`, section 2 (Amdahl's law).
> **Before this lesson:** L01 (speedup, Amdahl's law, CPI), L05 and L06 (RAT, RS, ROB), L10 (PIPT, VIVT, VIPT caches).

## 1. What you must be able to do

1. Name the four classes of Flynn's taxonomy and give an example of each.
2. Compare three machine types: centralized shared memory, distributed shared memory, message passing.
3. Explain send and receive, and the difference between a synchronous and an asynchronous send.
4. Give the three parts of communication latency.
5. Use Amdahl's law for a parallel program. Find the speedup, the necessary number of processors, and the maximum speedup.
6. Calculate the CPI with remote accesses, and the number of processors to break even.
7. Give the advantages and disadvantages of message passing and of shared memory.
8. Explain coarse multithreading, fine multithreading and SMT.
9. Say which hardware an SMT processor has one time for each thread, and which hardware the threads share.
10. Explain how SMT can decrease performance.

## 2. The ideas, one step at a time

### 2.1 Flynn's taxonomy

**Flynn's taxonomy** puts each parallel machine into one of four classes. It asks two questions: how many instruction streams does the machine have, and how many data streams? [s2]

| Class | Meaning | What it is | Example |
|---|---|---|---|
| **SISD** | single instruction stream, single data stream | a uniprocessor | a one-core processor |
| **SIMD** | single instruction stream, multiple data streams | each "processor" works on its own data, but all execute the same instructions in lockstep | a vector processor, MMX |
| **MISD** | multiple instruction streams, single data stream | not used much | stream processors are the nearest |
| **MIMD** | multiple instruction streams, multiple data streams | each processor executes its own instructions and operates on its own data | a usual multiprocessor, a multi-core processor |

Multi-core processors are MIMD. The remaining part of this lesson is about MIMD machines.

### 2.4 Three machine types, and messages

MIMD machines have two organisations: centralized shared memory and distributed memory. There are two kinds of distributed-memory machine. [s5] [s7]

| | Centralized shared memory | Distributed shared memory | Message passing |
|---|---|---|---|
| Other names | SMP, UMA | DSM, NUMA | multicomputer, cluster |
| Where is the memory? | one memory for all | in each node | in each node |
| Can a load read the memory of a different node? | (there is only one memory) | yes | no |
| Latency of memory locations | similar for all | local is fast, remote is slow | only local memory is accessible |
| How do processors share data? | loads and stores | loads and stores | send and receive |
| Size | 2, 4 or 8 processors | well over 1000 | well over 1000 |

- **UMA: uniform memory access.** All memory locations have similar latencies. **NUMA: non-uniform memory access.** A local access is faster than a remote access.
- With shared memory, processors share data through memory reads and writes. P1 writes data to physical address A. Then P2 reads physical address A and gets that data. No special instruction is necessary.
- A centralized machine is small because of **memory contention**. All processors share the one memory. The bandwidth of the memory becomes the bottleneck.
- In a message-passing machine, a processor can directly address only its local memory. To communicate with other processors, the program must explicitly send and receive messages.

Two facts about messages:

- **Synchronous send:** P1 stops until P2 confirms that it received the message. **Asynchronous send:** P1 sends its message and continues immediately.
- communication latency = sender overhead + transfer time + receiver overhead.

**Check 4.** (a) In which of the three machine types can a normal load instruction read data that is in the memory of a different node? (b) Which type has similar latency for all memory locations?

### 2.7 Parallel performance: Amdahl's law

It is very difficult to make a full application parallel. Some sections stay serial. A **serial section** is a part of the program that only one processor can execute. [s10]

Amdahl's law (L01) gives the result. For a parallel program, read the symbols in this way: [s10]

```
                           1
Speedup_overall = -----------------------------------
                  (1 - F_parallel) + F_parallel / Speedup_parallel
```

- **F_parallel** is the fraction of the execution time **on one processor** that can execute in parallel.
- **Speedup_parallel** is the speedup of the parallel part. With N processors and ideal parallel code, Speedup_parallel = N.
- (1 − F_parallel) is the serial fraction. More processors do not make it faster.

The two slide examples use 1024 processors: [s10]

| F_parallel | Speedup_parallel | Calculation | Speedup_overall |
|---|---|---|---|
| 0.5 | 1024 | 1 / (0.5 + 0.5 / 1024) = 1 / 0.500488 | **1.998** |
| 0.99 | 1024 | 1 / (0.01 + 0.99 / 1024) = 1 / 0.010967 | **91.2** |

Points to see:

- With half of the program serial, 1024 processors give a speedup of less than 2.
- With only 1% of the program serial, 1024 processors give a speedup of 91, not 1024.
- **Maximum speedup.** If the number of processors is very large, F_parallel / N goes to 0. Then the speedup goes to 1 / (1 − F_parallel). For F = 0.5 the limit is 2. For F = 0.99 the limit is 100. No number of processors gives more.

**Number of processors for a target speedup S.** Solve the equation for N:

1. Calculate the time that the target permits: 1 / S.
2. Subtract the serial fraction: 1 / S − (1 − F). If this value is 0 or negative, the target is not possible.
3. Divide: N = F / (1 / S − (1 − F)).
4. Round N **up** to an integer.

**Check 7.** A program is 90% parallel. (a) What is the speedup with 10 processors? (b) What is the maximum possible speedup?

### 2.8 The cost of remote accesses

In a distributed machine, an access to remote memory has a large latency. Each remote access stalls the processor for many cycles. Thus the overall IPC goes down (the CPI goes up). [s10]

```
CPI = CPI_base + RemoteRequestRate × RemoteRequestCost
```

- **CPI_base:** the CPI when all accesses are local.
- **RemoteRequestRate:** the number of remote requests for each instruction.
- **RemoteRequestCost:** the cost of one remote request, in cycles.

Slide example: CPI_base = 0.4. One remote request costs 400 ns, which is 1200 cycles (the cycle time is 1/3 ns). RemoteRequestRate = 0.002 (2 remote requests for each 1000 instructions). CPI = 0.4 + 0.002 × 1200 = 0.4 + 2.4 = **2.8**.

Each processor of the parallel machine is 2.8 / 0.4 = 7 times slower than a uniprocessor with only local accesses. Thus 7 processors with ideal parallel speedup do the same work as one fast uniprocessor. This is the **break-even** point.

Rule: break-even number of processors = CPI / CPI_base. If the result is not an integer, round it up.

### 2.10 Shared memory or message passing

| | Message passing | Shared memory |
|---|---|---|
| Advantages | simpler, cheaper hardware. Costly communication is visible in the code | communication is automatic. More natural. No manual data distribution |
| Disadvantages | painful to program. Manual optimization. Explicit sends and receives | more hardware support. Easy to write correct but inefficient code |

Multi-core processors almost always use shared memory. Thus the next lectures (L14, L15, L16) are about shared memory.

The slide program for shared memory calculates the sum of the elements of an array. Each processor adds its part of the array into a private `mySum`. Then each processor adds its `mySum` to the shared `allSum`: [s14]

```c
lock(sumLock);
allSum+=mySum;                        // each processor adds its partial sum to the final result
unlock(sumLock);
```

**Why the lock is necessary.** `allSum+=mySum` is three operations: read `allSum`, add, write `allSum`. If two processors read the same old value, one of the two additions is lost. A **lock** (the slide type is `mutex`) permits only one processor at a time between `lock` and `unlock`. L15 teaches locks.

### 2.11 Multithreaded processors: coarse, fine and SMT

A **thread** is one instruction stream with its own PC and its own register values. (Not in the slides: the slides use the word and do not define it.)

A **multithreaded processor** is one processor that executes more than one thread efficiently. It is the simplest way to implement shared memory. [s16]

Why it helps: [s16]

- In a superscalar processor with one thread, dependences cause most of the stalls.
- Idea: when one thread is stalled, a different thread can go.

There are three granularities: [s16]

| Type | When can the processor change to a different thread? |
|---|---|
| **Coarse multithreading** | each few cycles |
| **Fine multithreading** | each cycle |
| **Simultaneous multithreading (SMT)** | no change is necessary: instructions from different threads execute in the same cycle |

A different name for SMT is **Hyperthreading**. [s16]

Why SMT: [s17]

- A uniprocessor is 4 to 6 instructions wide, but it gets an IPC of only 1 to 2. Its utilization is poor.
- An SMP has 2 to 4 CPUs, but it needs independent tasks. If it does not have them, its utilization is poor also.
- SMT uses one large uniprocessor as a multiprocessor.

**The picture "SMT Visually"** [s18]. Each column is one cycle. Each box in a column is one **issue slot**: a place for one instruction in that cycle. A column has 4 boxes (a 4-wide processor). A coloured box is a used slot. A white box is an empty slot.

| Machine | What the picture shows | Hardware cost on the slide |
|---|---|---|
| Regular CPU | Thread 1 executes alone. Many slots are empty. An interrupt, exception or OS call starts the OS context-switch code. That code uses many cycles. Then Thread 2 executes alone. | (the reference) |
| CMP (two cores) | Two groups of columns, one group for each core. Thread 1 is on one core, Thread 2 on the other core. Each core has many empty slots. | 2x |
| SMT (4 threads) | One core. In each cycle the slots hold instructions of four threads (four colours). Few slots are empty. | approximately 1x |

**CMP** means chip multiprocessor: more than one core on one chip. (Not in the slides: the slide uses only the abbreviation.)

The message: a CMP doubles the hardware and each core still has empty slots. SMT fills the empty slots of one core with work from other threads, for approximately the cost of one core.

**Check 11.** (a) A 4-wide processor issues 2 instructions of thread A and 2 instructions of thread B in the same cycle. Which type of multithreading is this? (b) On slide 18, what is the hardware cost of the 2-core CMP and of the 4-thread SMT?

### 2.12 SMT hardware: what is one for each thread, and what is shared

An N-way SMT processor executes N threads. It needs: [s19]

- the ability to fetch from N threads,
- N sets of registers (PCs included),
- N rename tables (RATs),
- N virtual memory spaces.

It does **not** need N copies of the out-of-order execution engine. The slide lists these as not replicated: schedulers (the RS), execution units, bypass networks, ROBs, and so on.

| One for each thread | Shared by all threads |
|---|---|
| PC | schedulers / reservation stations (RS) |
| architectural registers (ARF) | execution units |
| RAT | bypass network |
| virtual memory space | ROB |
| | physical register file (PRF) |
| | caches (with thread IDs where necessary) |

Why the threads can share the RS: each thread has its own RAT, and all RATs point into **one shared physical register file (PRF)**. Renaming gives each result a physical register that no other instruction of any thread uses. After renaming, the instructions use only physical register names. The names are unique, so the RS does not need to know the thread of an instruction. [s21]

Caches and TLB: the same virtual address in two threads can be different data. Thus the TLB and a VIVT cache must be thread-aware (they use the thread ID). A PIPT cache needs no change. Physical addresses are the same for all threads.

**Check 12.** A processor is a 4-way SMT. How many does it have of each: (a) PCs, (b) RATs, (c) sets of execution units, (d) physical register files?

### 2.14 SMT performance, and how SMT can lose

**When SMT works** [s25]. It fills idle issue slots with work from other threads. The **throughput** (work completed in a unit of time) improves.

**SMT can also decrease performance.** It can be faster to execute two tasks one after the other than to execute them together with SMT. The cause is **cache thrashing** [s26].

1. Thread 0 alone fits in the L1 caches (I$ and D$), with no space left. (The slide: it "just fits".) It executes reasonably quickly because the cache hit rates are high.
2. After a context switch, thread 1 executes alone. It also fits nicely in the caches.
3. With SMT, the two threads use the same I$, D$ and L2 at the same time.
4. The caches are large enough for the data of one thread. They are not large enough for the data of two threads.
5. Now the two threads have significantly higher cache miss rates.

**Cache thrashing** is this condition: threads remove the blocks of each other from the cache again and again, so the miss rate is high for all of them.

## 3. Worked examples (exam style)

### Example A: Amdahl's law for a parallel program

On one processor, a program spends 80% of its time in code that can execute in parallel. The parallel code has ideal speedup.

**(a) Speedup with 8 processors.** Speedup = 1 / (0.2 + 0.8 / 8) = 1 / (0.2 + 0.1) = 1 / 0.3 = **3.33**.

**(b) Number of processors for a speedup of 4.**

1. Time that the target permits: 1 / 4 = 0.25.
2. Subtract the serial fraction: 0.25 − 0.2 = 0.05.
3. N = 0.8 / 0.05 = **16 processors**.
4. Check: 1 / (0.2 + 0.8 / 16) = 1 / 0.25 = 4.

**(c) Maximum speedup.** 1 / (1 − 0.8) = 1 / 0.2 = **5**.

**(d) Is a speedup of 5 possible? Of 6?** For 5: step 2 gives 1 / 5 − 0.2 = 0. No finite number of processors gives 5. For 6: step 2 gives a negative value. **Not possible.**

**(e) Number of processors for a speedup of 4.5.** 1 / 4.5 = 0.2222. 0.2222 − 0.2 = 0.0222. N = 0.8 / 0.0222 = **36 processors**. From speedup 4 to 4.5, the number of processors goes from 16 to 36. Near the limit, each small gain costs many processors.

## 4. Common mistakes

- You use the number of processors as the overall speedup. Correct: the serial fraction limits the speedup to 1 / (1 − F).
- You take F as a fraction of the instructions or of the parallel run. F is a fraction of the **one-processor execution time**.
- You round the number of processors down. Round up. Then check the result in the equation.
- You forget to convert the remote latency from nanoseconds to cycles.
- You use the remote request rate in percent. 0.2% is 0.002.
- You say "7 processors give a speedup of 7". With CPI 2.8 and CPI_base 0.4, 7 processors give a speedup of 1.
- You say that NUMA is message passing. NUMA is DSM: it is shared memory. Message passing has no shared addresses.
- You say that UMA and NUMA differ in the programming style. They differ in the memory latency. The two share data with loads and stores.
- You say that SMT replicates the RS, the execution units or the ROB. SMT replicates only the per-thread state: PCs, registers, RATs, virtual memory spaces.
- You look up the source register of thread 1 in the RAT of thread 0.
- You say that SMT always increases performance. Cache thrashing can make it slower than one task after the other.
- You say that all caches need a thread ID. A PIPT cache needs no change.

## 5. Summary sheet

```
Flynn: SISD uniprocessor | SIMD vector, MMX | MISD not used much | MIMD multiprocessor, multi-core

Speedup = 1 / ((1 - F) + F / N)          F = parallel fraction of the one-processor time
max speedup = 1 / (1 - F)
N for target S = F / (1/S - (1 - F)), round up; not possible if S >= 1 / (1 - F)
slide: F = 0.5, N = 1024 -> 1.998        F = 0.99, N = 1024 -> 91.2

CPI = CPI_base + RemoteRequestRate * RemoteRequestCost     (cost in cycles = latency / cycle time)
slide: 0.4 + 0.002 * 1200 = 2.8          break-even processors = CPI / CPI_base = 7 (round up)

communication latency = sender overhead + transfer time + receiver overhead
synchronous send: sender stops until the receiver confirms. asynchronous send: sender continues.
```

| Machine | Names | Sharing | Size |
|---|---|---|---|
| Centralized shared memory | SMP, UMA | loads and stores, similar latency everywhere | 2, 4, 8 (memory contention) |
| Distributed shared memory | DSM, NUMA | loads and stores, remote is slower | well over 1000 |
| Message passing | multicomputer, cluster, MPI | send and receive, only local memory | well over 1000 |

| | Message passing | Shared memory |
|---|---|---|
| Advantages | simpler, cheaper hardware. Costly communication is visible in the code | communication is automatic. More natural. No manual data distribution |
| Disadvantages | painful to program. Manual optimization. Explicit sends and receives | more hardware support. Easy to write correct but inefficient code |

| SMT: one for each thread | SMT: shared |
|---|---|
| PC, architectural registers (ARF), RAT, virtual memory space | RS, execution units, bypass, ROB, PRF |
| thread ID in the TLB and in VIVT / VIPT caches | PIPT caches (no change) |

Multithreading: coarse = change thread each few cycles. Fine = each cycle. SMT (Hyperthreading) = different threads in the same cycle.
SMT can lose: cache thrashing. The caches hold one thread, not two.

## 6. Answers to the checks

4. (a) Only in distributed shared memory (DSM / NUMA). A centralized machine has no "different node". A message-passing machine can address only local memory. (b) Centralized shared memory (SMP / UMA).
7. (a) 1 / (0.1 + 0.9 / 10) = 1 / 0.19 = 5.26. (b) 1 / 0.1 = 10.
11. (a) SMT. Instructions of different threads are in the same cycle. (b) CMP: 2x. SMT: approximately 1x.
12. (a) 4. (b) 4. (c) 1, shared. (d) 1, shared.

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The lecture is mostly concepts. The exam weight is low. This lesson is a short version. Plan for 30 to 45 minutes.
- Spend most time on: the two calculations (2.7, 2.8, Example A), the table of three machine types (2.4), and what SMT replicates (2.12).
- The learner knows Amdahl's law from L01. New here: F is the parallel fraction, the speedup of that part is the number of processors, and the two reverse questions (number of processors for a target, maximum speedup).
- The learner knows RAT, RS and ROB from L05 and L06. Use that for 2.12.
- Do not teach locks or barriers in detail. They are in L15.
- Do not teach cache coherence here. It is in L14. Do not teach multi-core chip organisation here. It is in L16.
- Slides 9 and 16 give some terms with no definition (bandwidth, latency hiding, thread). The definitions in this lesson have the mark "(Not in the slides.)". Keep them short.
- After the lesson, send the learner to `problems/P13-multiprocessing.md`.
