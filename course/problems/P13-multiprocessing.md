# P13 - Multiprocessing and Multithreading: practice problems

> Solutions: `solutions/S13-multiprocessing.md`. Rules: `01-CONVENTIONS.md`, section 2.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

## Part A: quick checks (about 1-2 minutes each)

A1. Give the Flynn class (SISD, SIMD, MISD or MIMD) of each machine: (a) a uniprocessor, (b) a vector processor, (c) a multi-core processor. Which class is "not used much"?

A2. What do the abbreviations UMA and NUMA mean? Which one is a centralized shared-memory machine, and which one is a distributed shared-memory machine?

A3. True or false, with a reason: "In a message-passing machine, P1 can read a variable in the memory of P2 with a normal load instruction."

A4. What is the difference between a synchronous send and an asynchronous send?

A5. A message has a sender overhead of 3 µs, a transfer time of 40 µs and a receiver overhead of 7 µs. Calculate the communication latency.

A6. A program is 75% parallel. Calculate the speedup with 4 processors. Calculate the maximum possible speedup.

A7. CPI_base = 0.5. RemoteRequestRate = 0.001. RemoteRequestCost = 800 cycles. Calculate the CPI.

A8. Name the four items that an N-way SMT processor needs N times.

A9. True or false, with a reason: "A 2-way SMT processor needs two sets of reservation stations, one for each thread."

A10. Two tasks each execute quickly when they execute alone. With SMT, the two together take more time than one task after the other. Give the cause from the slides.

## Part B: exam-style problems

### B1. [10 points, 10 minutes] Speedup of a parallel program

A weather simulation runs on one processor. It spends 95% of its execution time in code that can execute in parallel. The other 5% is serial. Assume that the parallel code has ideal speedup: with N processors it is N times as fast.

A) [2 points] What is the overall speedup with 16 processors?

B) [3 points] What is the minimum number of processors that gives an overall speedup of 10 or more?

C) [2 points] What is the maximum overall speedup, for any number of processors? Explain.

D) [3 points] The simulation now runs on 16 processors. The team can pay for one of two improvements:

- Option 1: use 32 processors in place of 16. The program does not change.
- Option 2: keep 16 processors and change the program. After the change, 99% of the one-processor execution time is parallel. The one-processor execution time does not change.

Calculate the overall speedup (relative to one processor) for each option. Which option is better?

### B2. [10 points, 10 minutes] Remote accesses

A distributed shared-memory machine has processors with a 2.5 GHz clock. When all memory accesses are local, the CPI of a program is 0.5. A remote access has a latency of 200 ns. In this program, 0.4% of the instructions make a remote request.

A) [2 points] What is the cost of one remote request, in cycles?

B) [2 points] What is the CPI of the program on this machine?

C) [2 points] The program runs on a uniprocessor with the same clock and no remote accesses (CPI 0.5). How many processors of the distributed machine are necessary to break even with the uniprocessor? Assume ideal parallel speedup.

D) [2 points] What is the speedup of 32 processors of the distributed machine relative to the uniprocessor? Assume ideal parallel speedup.

E) [2 points] A programmer distributes the data by hand, so that only 0.05% of the instructions make a remote request. Calculate the new CPI and the new speedup of 32 processors relative to the uniprocessor. Which disadvantage of shared memory does this show?

### B3. [10 points, 10 minutes] Message passing and shared memory code

A program counts the negative elements of an array of 4096 integers on 8 processors. `myPID` is the number of the processor (0 to 7). Each processor executes the same code.

Message-passing version (two calls are missing):

```c
#define ASIZE 4096
#define NUMPROC 8
int myData[ASIZE/NUMPROC];
int myCount=0;
for(int i=0;i<ASIZE/NUMPROC;i++)
  if(myData[i]<0) myCount++;
if(myPID==0){
  for(int p=1;p<NUMPROC;p++){
    int pCount;
    ________________;        // blank 1
    myCount+=pCount;
  }
  printf("Negative: %d\n",myCount);
}else
  ________________;          // blank 2
```

Shared-memory version (as a first programmer wrote it):

```c
#define ASIZE 4096
#define NUMPROC 8
shared int data[ASIZE];
shared int allCount=0;
int myCount=0;
for(int i=myPID*ASIZE/NUMPROC;i<(myPID+1)*ASIZE/NUMPROC;i++)
  if(data[i]<0) myCount++;
allCount+=myCount;           // line L
```

A) [2 points] Write the two missing calls of the message-passing version. Use `send(destination, value)` and `recv(source, variable)`.

B) [2 points] In the message-passing version: how many elements does each processor examine? How many messages does the full program send?

C) [2 points] In the shared-memory version: which elements (first index and last index) does processor 3 examine?

D) [2 points] Line L of the shared-memory version has a bug. Two processors have `myCount` = 5 and `myCount` = 7, and `allCount` is 0. Show an order of operations that gives a wrong `allCount`. Write the corrected code for line L. You can add shared variables.

E) [2 points] A second programmer removes `myCount`. In the loop, this programmer writes `lock(countLock); allCount++; unlock(countLock);` for each negative element. Is the result correct? Is this a good program? Explain with a statement from the lecture about shared memory.

### B4. [14 points, 14 minutes] SMT

A 4-wide out-of-order processor with a ROB becomes a 2-way SMT processor.

A) [3 points] For each structure, write "one for each thread" or "shared".

| Structure | One for each thread, or shared? |
|---|---|
| PC | |
| Rename table (RAT) | |
| Reservation stations | |
| Execution units | |
| ROB | |
| Architectural register file (ARF) | |
| Physical register file (PRF) | |

B) [5 points] The processor has one physical register file. The start state is:

- RAT0 (thread 0): R1 → T3, R2 → T7, R3 → T1.
- RAT1 (thread 1): R1 → T5, R2 → T2, R3 → T8.
- Free physical registers, in the order of use: T10, T11, T12, T13, T14, T15.

The processor fetches and renames one instruction for each cycle. It alternates between the threads (round-robin), and it starts with thread 0. Complete the table.

| Rename order | Thread | Instruction | After renaming |
|---|---|---|---|
| 1 | 0 | `Add R1 = R2 + R3` | |
| 2 | 1 | `Sub R2 = R1 - R3` | |
| 3 | 0 | `Sub R3 = R1 - R2` | |
| 4 | 1 | `Add R1 = R2 + R2` | |
| 5 | 0 | `Xor R2 = R3 ^ R1` | |
| 6 | 1 | `Add R3 = R1 + R2` | |

C) [2 points] All six renamed instructions are in the same set of reservation stations. Must each reservation station record the thread of its instruction, so that an instruction of thread 1 does not wake up on a result of thread 0? Explain.

D) [4 points] Task A and task B each execute 12 billion instructions. The clock is 3 GHz. One task alone on this processor has IPC 2.0.

1. How much time is necessary to complete the two tasks, one after the other?
2. With SMT, the two tasks execute together, and each has IPC 1.5. How much time is necessary to complete the two tasks? What is the speedup relative to answer 1?
3. Two different tasks C and D have the same instruction count and the same IPC alone (2.0). Each one alone fills the L1 caches. With SMT, each has IPC 0.8. How much time is necessary to complete the two tasks with SMT? Is SMT better or worse than one task after the other? Give the name of the cause.

## Part C: challenge

### C1. Amdahl's law and remote accesses together

A program runs on a uniprocessor with CPI 0.5. 90% of its execution time is in code that can execute in parallel with ideal speedup. The program moves to a distributed shared-memory machine with the same clock. On that machine, the parallel code has many remote accesses, and its CPI is 2.5. The serial code uses only local data, and its CPI stays 0.5.

A) Write the execution time on N processors of the distributed machine, relative to the uniprocessor time (uniprocessor time = 1).

B) How many processors are necessary to break even with the uniprocessor?

C) What is the speedup with 32 processors? What is the maximum speedup for any number of processors?

D) Now assume that the serial code also has CPI 2.5 on the distributed machine. How many processors are necessary to break even? What is the maximum speedup?

### C2. An SMT cache with no thread ID

A designer adds 2-way SMT to a processor. The L1 data cache is VIVT. The L2 cache is PIPT. The designer does not change the caches. Thread 0 and thread 1 belong to different processes.

- In the process of thread 0, virtual address `0x00001000` maps to physical address `0x00055000`.
- In the process of thread 1, virtual address `0x00001000` maps to physical address `0x00099000`.

A) Thread 0 loads from virtual address `0x00001000`. The access is an L1 miss, and the cache brings the block in. Then thread 1 loads from virtual address `0x00001000`. What does the L1 cache do? Which data does thread 1 get?

B) Which change corrects the L1 cache? Give the new index and the new tag as the slide gives them.

C) Does the L2 cache have the same problem? Explain.

D) Which other structure must become thread-aware for the same reason? What does it translate?
