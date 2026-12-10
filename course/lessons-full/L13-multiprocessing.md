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
7. Read the array-sum program in the two styles. Give the advantages and disadvantages of each style.
8. Explain coarse multithreading, fine multithreading and SMT.
9. Say which hardware an SMT processor has one time for each thread, and which hardware the threads share.
10. Explain how SMT can decrease performance.

## 2. The ideas, one step at a time

### 2.1 Flynn's taxonomy

A **parallel machine** is a computer that does more than one operation at the same time. **Flynn's taxonomy** puts each parallel machine into one of four classes. It asks two questions: [s2]

- How many instruction streams does the machine have?
- How many data streams does the machine have?

An **instruction stream** is one sequence of instructions. A **data stream** is one sequence of data items that the instructions operate on.

| Class | Meaning | What it is | Example |
|---|---|---|---|
| **SISD** | single instruction stream, single data stream | a uniprocessor | a one-core processor |
| **SIMD** | single instruction stream, multiple data streams | each "processor" works on its own data, but all execute the same instructions in lockstep | a vector processor, MMX |
| **MISD** | multiple instruction streams, single data stream | not used much | stream processors are the nearest |
| **MIMD** | multiple instruction streams, multiple data streams | each processor executes its own instructions and operates on its own data | a usual multiprocessor, a multi-core processor |

"In lockstep" means: all units do the same instruction at the same time. [s2]

MIMD is the usual multiprocessor. It is made from many "normal" processors. Multi-core processors are MIMD. The remaining part of this lesson is about MIMD machines. [s3]

**Check 1.** Give the Flynn class of each: (a) a 4-core laptop processor, (b) one MMX instruction that adds 8 pairs of bytes, (c) a one-core 5-stage pipeline.

### 2.2 Why multiprocessors, and why they are difficult

Reasons to have multiprocessors: [s4]

- The speed of a uniprocessor still improves, but slowly.
- We want to keep doubling performance each 18 months. The slide calls this: keep up with "Moore's Law".
- Some tasks need more speed than one processor gives. The slide calls this: get ahead of "Moore's Law".

The problem of multiprocessors is the **software**: [s4]

- Most code is sequential (written for a uniprocessor). Sequential code is much easier to write and to debug.
- Correct parallel code is very difficult to write.
- Parallel code that is correct and also efficient is more difficult.
- Parallel code is more difficult to debug. The slide uses the word "Heisenbugs". A **Heisenbug** is a bug that changes or goes away when you try to observe it. (Not in the slides: the slide gives only the word.)

**Check 2.** True or false, with a reason: "The main problem of multiprocessors is the cost of the hardware."

### 2.3 Centralized shared memory (SMP, UMA)

MIMD machines have two organisations: centralized shared memory and distributed memory. [s5]

The picture of the centralized machine shows this: [s5]

```
Processor   Processor   Processor   Processor
  cache       cache       cache       cache
    |           |           |           |
    +-----------+-----+-----+-----------+        one bus
                      |
            Main memory     I/O system           one memory for all processors
```

Each processor has its own cache (one or more levels). All processors use one main memory.

This machine has two more names: [s6]

- **SMP: symmetric multiprocessor.**
- **UMA: uniform memory access.** All memory locations have similar latencies.

Processors share data through memory reads and writes. P1 writes data to physical address A. Then P2 reads physical address A and gets that data. No special instruction is necessary. [s6]

The problem is **memory contention**. All processors share the one memory. The bandwidth of the memory becomes the bottleneck. For this reason, this organisation is used only for small machines. Most often they have 2, 4 or 8 processors. [s6]

**Check 3.** In an SMP, P1 calculates a value and P2 needs it. Which instructions transfer the value? Why does an SMP usually have no more than 8 processors?

### 2.4 Distributed memory (DSM / NUMA, and message passing)

The picture of the distributed machine shows this: [s5]

```
[Processor + cache]   [Processor + cache]   [Processor + cache]   ...
[Memory]  [I/O]       [Memory]  [I/O]       [Memory]  [I/O]
        |                     |                     |
========+=====================+=====================+========   interconnection network
```

Each **node** has a processor with its cache, its own memory, and its own I/O. An **interconnection network** connects the nodes. The memory that is in the same node as a processor is the **local** memory of that processor. The memory in a different node is **remote** memory.

There are two kinds of distributed-memory machine. [s7]

**Kind 1: distributed shared memory (DSM).**

- All processors can address all memory locations.
- Data sharing is the same as in an SMP: one processor writes an address, a different processor reads it.
- A different name is **NUMA: non-uniform memory access**. The latencies of different memory locations can differ. A local access is faster than a remote access.

**Kind 2: message passing.**

- A processor can directly address only its local memory.
- To communicate with other processors, the program must explicitly send and receive messages.
- Different names are **multicomputer** and **cluster**.

For the two kinds: most accesses are local. Thus there is less memory contention. These machines can scale to well over 1000 processors. [s7]

| | Centralized shared memory | Distributed shared memory | Message passing |
|---|---|---|---|
| Other names | SMP, UMA | DSM, NUMA | multicomputer, cluster |
| Where is the memory? | one memory for all | in each node | in each node |
| Can a load read the memory of a different node? | (there is only one memory) | yes | no |
| Latency of memory locations | similar for all | local is fast, remote is slow | only local memory is accessible |
| How do processors share data? | loads and stores | loads and stores | send and receive |
| Size | 2, 4 or 8 processors | well over 1000 | well over 1000 |

**Check 4.** (a) In which of the three machine types can a normal load instruction read data that is in the memory of a different node? (b) Which type has similar latency for all memory locations?

### 2.5 Message-passing machines: send and receive

A message-passing machine is a cluster of computers. Each computer has its own processor and its own memory. An interconnect passes messages between them. [s8]

The slide uses a producer and a consumer: [s8]

1. P1 produces data D.
2. P1 uses a **SEND** to send D to P2.
3. The network routes the message to P2.
4. P2 calls a **RECEIVE** to get the message.

There are two types of send: [s8]

- **Synchronous send:** P1 stops until P2 confirms that it received the message.
- **Asynchronous send:** P1 sends its message and continues immediately.

Programs use standard libraries for message passing. The most common library is **MPI (Message Passing Interface)**. [s8]

**Check 5.** P1 sends a message at time 0. P2 confirms receipt at time 5 ms. At which time can P1 continue (a) with a synchronous send, (b) with an asynchronous send?

### 2.6 Communication performance

Two metrics describe the network: [s9]

- **Communication bandwidth:** the quantity of data that the network can transfer in a unit of time. (Not in the slides: the slide gives only the name.)
- **Communication latency:** the time from the start of a send to the time when the receiver has the data.

The slide divides the latency into three parts: [s9]

```
communication latency = sender overhead + transfer time + receiver overhead
```

The meaning of the three parts (Not in the slides: the slide gives only the names):

- **Sender overhead:** the time that the sender uses to prepare the message and give it to the network.
- **Transfer time:** the time that the message is in the network.
- **Receiver overhead:** the time that the receiver uses to take the message from the network.

**Communication latency hiding** is the third item of the slide. The slide gives only the name. The idea (Not in the slides): the processor does other useful work while a communication is in progress. Then the latency does not stop the program.

One metric describes the application: [s9]

- **Communication-to-computation ratio:** the quantity of communication for a given quantity of work. The slide compares the bytes sent over the network with the work done.
- Slide example: 146 bytes for each 1000 instructions.

(Not in the slides.) A high ratio means that the application communicates much. Such an application is more sensitive to a slow network.

**Check 6.** (a) Sender overhead is 10 µs, transfer time is 50 µs, receiver overhead is 15 µs. What is the communication latency? (b) A program sends 600 bytes while it executes 4000 instructions. Give the ratio in bytes for each 1000 instructions.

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

In a distributed machine, an access to remote memory has a large latency: hundreds of nanoseconds. Each remote access stalls the processor for many cycles. Thus the overall IPC goes down (the CPI goes up). [s10]

```
CPI = CPI_base + RemoteRequestRate × RemoteRequestCost
```

- **CPI_base:** the CPI when all accesses are local.
- **RemoteRequestRate:** the number of remote requests for each instruction.
- **RemoteRequestCost:** the cost of one remote request, in cycles.

Slide example: [s10]

1. CPI_base = 0.4.
2. One remote request costs 400 ns. One cycle is 0.33 ns. RemoteRequestCost = 400 ns / 0.33 ns = 1200 cycles.
3. RemoteRequestRate = 0.002 (2 remote requests for each 1000 instructions).
4. CPI = 0.4 + 0.002 × 1200 = 0.4 + 2.4 = **2.8**.

Note on step 2: 400 / 0.33 is 1212. The slide writes 1200. The cycle time is 1/3 ns (a 3 GHz clock), and 400 × 3 = 1200. Use 1200.

The slide then says: "So we need at least 7 processors just to break even!" The reason: [s10]

- Each processor of the parallel machine has CPI 2.8. A uniprocessor with only local accesses has CPI 0.4.
- Each processor of the parallel machine is 2.8 / 0.4 = 7 times slower.
- Thus 7 processors with ideal parallel speedup do the same work as one fast uniprocessor. This is the **break-even** point. More than 7 processors are necessary to get a gain.

Rule: break-even number of processors = CPI / CPI_base. If the result is not an integer, round it up.

Assumptions of this rule (the slide does not write them): the program is fully parallel, the parallel speedup is ideal, and the uniprocessor has no remote accesses.

**Check 8.** CPI_base = 0.5. There is 1 remote request for each 1000 instructions. One remote request costs 1000 cycles. (a) Calculate the CPI. (b) How many processors are necessary to break even?

### 2.9 Message passing: advantages, disadvantages and a program

Advantages: [s11]

- The hardware is simpler and cheaper.
- The communication is explicit. Thus the programmer sees each costly communication operation in the code.

Disadvantages: [s11]

- Explicit communication is painful to program.
- It requires manual optimization.
- If you want a variable to be local and accessible with loads and stores, you must declare it so.
- If other processes must read or write this variable, you must write the necessary sends and receives.

The slide program calculates the sum of the elements of an array. Each processor runs the same code. `myPID` is the number of the processor (0 to NUMPROC − 1). [s12]

```c
#define ASIZE 1024
#define NUMPROC 4
double myArray[ASIZE/NUMPROC];        // must manually split the array
double mySum=0;
for(int i=0;i<ASIZE/NUMPROC;i++)
  mySum+=myArray[i];
if(myPID==0){                         // "master" processor adds up partial sums and prints the result
  for(int p=1;p<NUMPROC;p++){
    int pSum;
    recv(p,pSum);
    mySum+=pSum;
  }
  printf("Sum: %lf\n",mySum);
}else
  send(0,mySum);                      // the other processors send their partial results to the master
```

Two misprints are on the slide. The slide prints `if(myPID=0)`. The correct test is `myPID==0`, as shown above. The slide declares `int pSum`, but the value is a `double`.

How the program works:

1. The programmer divides the array by hand. Each processor has its own local array of ASIZE / NUMPROC = 1024 / 4 = 256 elements.
2. Each processor adds its 256 elements into its local `mySum`.
3. Processors 1, 2 and 3 each send `mySum` to processor 0.
4. Processor 0 (the master) calls `recv` one time for each other processor: 3 times. It adds each partial sum to its own sum.
5. Processor 0 prints the result.

All variables are local. Nothing is shared. The only communication is the 3 messages.

**Check 9.** Change NUMPROC to 16 (ASIZE stays 1024). (a) How many elements does each processor add? (b) How many times does the master call `recv`?

### 2.10 Shared memory: advantages, disadvantages and a program

Advantages: [s13]

- Communication occurs automatically.
- It is a more natural way to program. It is easier to write a correct program first and then to optimize it gradually.
- It is not necessary to distribute the data by hand (but it can help if you do).

Disadvantages: [s13]

- It needs more hardware support.
- It is easy to write a program that is correct but inefficient. A remote access looks the same as a local access in the code.

The same program in the shared-memory style: [s14]

```c
#define ASIZE 1024
#define NUMPROC 4
shared double array[ASIZE];           // the array is shared
shared double allSum=0;
shared mutex sumLock;
double mySum=0;
for(int i=myPID*ASIZE/NUMPROC;i<(myPID+1)*ASIZE/NUMPROC;i++)
  mySum+=array[i];                    // each processor sums up "its" part of the array
lock(sumLock);
allSum+=mySum;                        // each processor adds its partial sum to the final result
unlock(sumLock);
if(myPID==0)
  printf("Sum: %lf\n",allSum);        // "master" processor prints the result
```

(The slide prints `if(myPID=0)` here also. The correct test is `myPID==0`.)

How the program works:

1. There is one array. All processors can read it. The word `shared` marks the variables that all processors see.
2. `mySum` has no `shared` mark. Each processor has its own `mySum`.
3. Processor `myPID` adds the elements from `myPID × 256` to `(myPID + 1) × 256 − 1`. Example: processor 2 adds elements 512 to 767.
4. Each processor adds its `mySum` to the shared `allSum`.
5. Processor 0 prints `allSum`.

**Why the lock is necessary.** (Not in the slides: slide 14 shows the lock and does not explain it. L15 gives the explanation.) `allSum+=mySum` is three operations: read `allSum`, add, write `allSum`. If two processors read the same old value, one of the two additions is lost. A **lock** (the slide type is `mutex`) permits only one processor at a time between `lock` and `unlock`. L15 teaches locks.

The loop needs no lock. `mySum` is private, and the processors only read `array`.

(Not in the slides.) The program has one more problem. Processor 0 can print `allSum` before the other processors add their sums. A correct program must wait for all processors first. L15 teaches the tool for this (a barrier).

What comes next in the course: [s15]

- Message passing typically uses standard ("off-the-shelf") machines. There are not many new architecture ideas in each machine. The interesting part is the interconnection network.
- Shared memory needs support from the architecture. Multi-core processors almost always use shared memory. Thus the next lectures (L14, L15, L16) are about shared memory.

**Check 10.** In the shared-memory program: (a) why is a lock necessary for `allSum+=mySum`? (b) why is no lock necessary for `mySum+=array[i]`?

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

### 2.12 SMT hardware: fetch, rename, issue

An N-way SMT processor executes N threads. It needs: [s19]

- the ability to fetch from N threads,
- N sets of registers (PCs included),
- N rename tables (RATs),
- N virtual memory spaces.

It does **not** need N copies of the out-of-order execution engine. The slide lists these as not replicated: schedulers (the RS), execution units, bypass networks, ROBs, and so on. [s19]

| One for each thread | Shared by all threads |
|---|---|
| PC | schedulers / reservation stations (RS) |
| architectural registers (ARF) | execution units |
| RAT | bypass network |
| virtual memory space | ROB |
| | physical register file (PRF) |
| | caches (with thread IDs where necessary, see 2.13) |

**Fetch** [s20]. The fetch logic is multiplexed:

1. There is one PC for each thread (PC0, PC1, PC2 in the picture).
2. A multiplexer selects one PC in each cycle.
3. The selected PC goes to the instruction cache. The fetched instructions go to decode and the later stages, then to the RS.
4. The picture shows the pipeline stages and the RS with instructions of different threads mixed (one colour for each thread).

How to select the PC: [s20]

- Simple: round-robin between the active threads. The picture labels the select signal `cycle % N`. In cycle c the processor fetches from thread c mod N.
- Better: favor some threads over others. The decision uses how much each thread stalls relative to the others.

**Rename** [s21]. Thread 0 and thread 1 each have a register R12. These are different registers. The name spaces are separate, and the processor must tell them apart.

- Each thread has its own RAT (RAT0, RAT1).
- All RATs point into **one shared physical register file (PRF)**.
- Renaming gives each result a physical register that no other instruction of any thread uses.

**Issue, execute, bypass** [s22]. No change is necessary. After renaming, the instructions use only physical register names. The names are unique, so the RS does not need to know the thread of an instruction.

Slide example. The two threads execute the same four instructions. After renaming, no physical register name is in the two threads: [s22]

| Thread 0, before | Thread 0, after renaming | Thread 1, before | Thread 1, after renaming |
|---|---|---|---|
| `Add R1 = R2 + R3` | `Add T12 = T20 + T8` | `Add R1 = R2 + R3` | `Add T17 = T29 + T3` |
| `Sub R4 = R1 - R5` | `Sub T19 = T12 - T16` | `Sub R4 = R1 - R5` | `Sub T5 = T17 - T2` |
| `Xor R3 = R1 ^ R4` | `Xor T14 = T12 ^ T19` | `Xor R3 = R1 ^ R4` | `Xor T31 = T17 ^ T5` |
| `Load R2 = 0[R3]` | `Load T23 = 0[T14]` | `Load R2 = 0[R3]` | `Load T25 = 0[T31]` |

The shared RS on the slide holds all eight renamed instructions, mixed, in this order: `Sub T5`, `Add T12`, `Load T25`, `Xor T14`, `Load T23`, `Sub T19`, `Xor T31`, `Add T17`. Each instruction waits for its T-numbers only. [s22]

Read the table in this way: in thread 0, `R1` becomes T12, and the two later instructions read T12. In thread 1, `R1` becomes T17, and the two later instructions read T17. The two `R1` registers never mix.

**Check 12.** A processor is a 4-way SMT. How many does it have of each: (a) PCs, (b) RATs, (c) sets of execution units, (d) physical register files?

### 2.13 SMT caches, TLB and commit

Each process has its own virtual address space. The same virtual address in two threads can be different data. [s23]

| Structure | Change for SMT |
|---|---|
| TLB | It must be thread-aware. It translates (thread ID, virtual page) to a physical page. |
| VIVT cache | The virtual part must be thread-aware. The cache is indexed with (virtual address, thread ID) and tagged with (virtual address, thread ID). |
| VIPT cache | "Similar", says the slide. |
| PIPT cache (for example L2) | No change. Physical addresses are the same for all threads. |

**Commit** [s24].

- Register file management (ARF / PRF organisation): the processor needs **one ARF for each thread**.
- The processor must keep interrupts, exceptions and faults for each thread separately.
- Compare: an out-of-order processor must look in-order to the outside world. In the same way, an SMT processor must look as if it is N CPUs.

**Check 13.** Thread 0 and thread 1 are from different processes. Each loads from virtual address `0x4000`. The L1 cache is VIVT. (a) What must the cache add to its index and tag? (b) Does the PIPT L2 cache need a change?

### 2.14 SMT performance, and how SMT can lose

**When SMT works** [s25]. It fills idle issue slots with work from other threads. The **throughput** (work completed in a unit of time) improves. The picture shows a grid of issue slots. With one thread, few slots are used. With three threads, most slots are used.

**SMT can also decrease performance** [s25]. The slide shows:

```
Time(finish one task, then do the other)  <  Time(do both at the same time using SMT)
```

In this case, it is faster to execute the two tasks one after the other than to execute them together with SMT.

**How? Cache thrashing** [s26].

1. Thread 0 alone fits in the L1 caches (I$ and D$), with no space left. (The slide: it "just fits".) It executes reasonably quickly because the cache hit rates are high.
2. After a context switch, thread 1 executes alone. It also fits nicely in the caches.
3. With SMT, the two threads use the same I$, D$ and L2 at the same time.
4. The caches are large enough for the data of one thread. They are not large enough for the data of two threads.
5. Now the two threads have significantly higher cache miss rates.

**Cache thrashing** is this condition: threads remove the blocks of each other from the cache again and again, so the miss rate is high for all of them.

How to decide with numbers (Not in the slides: this test follows from the definition of IPC). Condition: the two tasks have the same instruction count and the same IPC alone. Compare the total IPC of the two threads with SMT to the IPC of one thread alone. If the total IPC with SMT is lower, then "one task, then the other" is faster. Example D in section 3 shows the calculation.

**Check 14.** Each of two threads has an L1 hit rate of 98% when it executes alone. When they execute together with SMT, the hit rate of each is 80%. (a) What is the name of this effect? (b) Each thread alone has IPC 2.0. With SMT each thread has IPC 0.9. Is SMT faster or slower than "one task, then the other"?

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

### Example B: remote accesses and break-even

A DSM machine has a 2 GHz clock. With only local accesses, the CPI is 0.6. A remote access takes 300 ns. There are 3 remote accesses for each 1000 instructions.

1. Cycle time = 1 / 2 GHz = 0.5 ns.
2. RemoteRequestCost = 300 ns / 0.5 ns = 600 cycles.
3. RemoteRequestRate = 3 / 1000 = 0.003.
4. CPI = 0.6 + 0.003 × 600 = 0.6 + 1.8 = **2.4**.
5. Slowdown of each processor = 2.4 / 0.6 = 4. **At least 4 processors** are necessary to break even.
6. With 16 processors and ideal parallel speedup, the speedup relative to the uniprocessor is 16 / 4 = **4**, not 16.

### Example C: rename two threads into one physical register file

A 2-way SMT processor has one shared PRF. The start state is:

- RAT0 (thread 0): R1 → T1, R2 → T2, R3 → T3.
- RAT1 (thread 1): R1 → T4, R2 → T5, R3 → T6.
- Free physical registers, in the order of use: T7, T8, T9, T10.

Each thread executes `Add R1 = R2 + R3` and then `Mul R2 = R1 * R1`. The processor renames in this order: thread 0 instruction 1, thread 1 instruction 1, thread 0 instruction 2, thread 1 instruction 2.

Method for each instruction:

1. Read the sources in the RAT **of its thread**.
2. Take the next free physical register for the destination.
3. Write the new mapping in the RAT **of its thread**.

| Order | Thread | Instruction | Sources from the RAT | New destination | After renaming |
|---|---|---|---|---|---|
| 1 | 0 | `Add R1 = R2 + R3` | R2 = T2, R3 = T3 (RAT0) | R1 → T7 in RAT0 | `Add T7 = T2 + T3` |
| 2 | 1 | `Add R1 = R2 + R3` | R2 = T5, R3 = T6 (RAT1) | R1 → T8 in RAT1 | `Add T8 = T5 + T6` |
| 3 | 0 | `Mul R2 = R1 * R1` | R1 = T7 (RAT0) | R2 → T9 in RAT0 | `Mul T9 = T7 * T7` |
| 4 | 1 | `Mul R2 = R1 * R1` | R1 = T8 (RAT1) | R2 → T10 in RAT1 | `Mul T10 = T8 * T8` |

End state: RAT0 is R1 → T7, R2 → T9, R3 → T3. RAT1 is R1 → T8, R2 → T10, R3 → T6.

Points to see: the two threads have the same code, but no T-number is in the two threads. The four renamed instructions can sit in one shared RS. `Mul T9 = T7 * T7` waits for T7 only. It cannot wake up from the result of thread 1 (T8).

### Example D: does SMT help?

Task A and task B each execute 6 billion instructions. The clock is 2 GHz. One task alone on the core has IPC 1.5.

**One task, then the other.** Time of one task = 6 × 10^9 / (1.5 × 2 × 10^9) = 2 s. Total = **4 s**.

**SMT, case 1.** Each thread has IPC 1.0 (total IPC 2.0). Each task takes 6 × 10^9 / (1.0 × 2 × 10^9) = 3 s. The two tasks execute at the same time, so the total is **3 s**. SMT is faster: speedup = 4 / 3 = 1.33.

**SMT, case 2 (cache thrashing).** Each thread has IPC 0.6 (total IPC 1.2). Each task takes 6 × 10^9 / (0.6 × 2 × 10^9) = 5 s. Total = **5 s**. SMT is slower: 4 / 5 = 0.8.

Rule (Not in the slides): SMT is faster only if the total IPC of the threads with SMT (2.0, then 1.2) is more than the IPC of one thread alone (1.5). The rule is for two tasks with the same instruction count and the same IPC alone.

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

1. (a) MIMD. (b) SIMD. (c) SISD.
2. False. The main problem is the software. Correct and efficient parallel code is very difficult to write and to debug. [s4]
3. P1 does a store to an address A. P2 does a load from address A. No special instruction is necessary. An SMP is small because all processors share one memory, and the memory bandwidth becomes the bottleneck (memory contention). [s6]
4. (a) Only in distributed shared memory (DSM / NUMA). A centralized machine has no "different node". A message-passing machine can address only local memory. (b) Centralized shared memory (SMP / UMA).
5. (a) At 5 ms, after the confirmation. (b) At time 0, immediately.
6. (a) 10 + 50 + 15 = 75 µs. (b) 600 / 4000 × 1000 = 150 bytes for each 1000 instructions.
7. (a) 1 / (0.1 + 0.9 / 10) = 1 / 0.19 = 5.26. (b) 1 / 0.1 = 10.
8. (a) CPI = 0.5 + 0.001 × 1000 = 1.5. (b) 1.5 / 0.5 = 3 processors.
9. (a) 1024 / 16 = 64 elements. (b) 15 times (one time for each processor from 1 to 15).
10. (a) `allSum` is shared. Two processors can read the same old value, and then one addition is lost. (b) `mySum` is private to each processor, and the processors only read `array`.
11. (a) SMT. Instructions of different threads are in the same cycle. (b) CMP: 2x. SMT: approximately 1x.
12. (a) 4. (b) 4. (c) 1, shared. (d) 1, shared.
13. (a) The thread ID. The cache is indexed and tagged with (virtual address, thread ID). (b) No. A PIPT cache uses physical addresses.
14. (a) Cache thrashing. (b) Slower. The total IPC with SMT is 1.8. One thread alone has IPC 2.0. "One task, then the other" completes the same work faster.

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The lecture is mostly concepts. The exam weight is low. Plan for one session of 60 to 90 minutes.
- Spend most time on: the two calculations (2.7, 2.8, Examples A and B), the table of three machine types (2.4), and what SMT replicates (2.12).
- The learner knows Amdahl's law from L01. New here: F is the parallel fraction, the speedup of that part is the number of processors, and the two reverse questions (number of processors for a target, maximum speedup).
- The learner knows RAT, RS and ROB from L05 and L06. Use that for 2.12. Example C is a good test.
- 2.9 and 2.10: let the learner read the two programs and say which variables are local and which are shared. Do not teach locks or barriers in detail. They are in L15.
- Do not teach cache coherence here. It is in L14. Do not teach multi-core chip organisation here. It is in L16.
- Slides 9 and 16 give some terms with no definition (bandwidth, latency hiding, thread). The definitions in this lesson have the mark "(Not in the slides.)". Keep them short.
- After the lesson, send the learner to `problems/P13-multiprocessing.md`.
