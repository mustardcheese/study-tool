# L11 - Caching and Memory Technology

> **Source:** Lecture 11 slides, "Caching and Memory Technology". Slide references look like `[s12]`.
> **Exam weight: low to medium.** The sample exams have no problem that is only on this lecture. The ideas (miss types, AMAT comparisons, prefetching, DRAM) are probable short-answer and calculation questions on the cumulative final.
> **Rules for cache traces and AMAT:** `01-CONVENTIONS.md`, sections 6 and 7.
> **Before this lesson:** L10 (caches, AMAT, hit time, miss penalty).

## 1. What you must be able to do

1. Name the 3 Cs. Classify each miss of a trace as compulsory, capacity or conflict.
2. Explain each method that decreases the miss rate: victim cache, larger blocks, larger cache, higher associativity, pseudo-associative cache, loop interchange, blocking.
3. Count the misses of a loop before and after loop interchange.
4. Explain non-blocking caches (hit under miss, miss under miss).
5. Explain prefetching: timeline, pollution, prefetch buffer, software prefetch (binding and non-binding), hardware prefetch.
6. Compare designs with the AMAT equation.
7. Compare SRAM and DRAM. Describe the parts of a DRAM chip, the destructive read and refresh.
8. Read DRAM, SDRAM and DDR timing: RAS, CAS, burst.
9. Calculate the latency of a sequence of memory accesses from the RAS delay and the CAS delay.
10. Explain what the memory controller does and which dependences it must keep.

## 2. The ideas, one step at a time

### 2.1 Where this lecture starts

L10 gave two equations. [s2]

```
AMAT = hit time + miss rate x miss penalty
memory stall cycles = cache misses x (total miss latency - overlapped miss latency)
```

L10 gave methods that decrease the hit time and the miss penalty. This lecture has two more goals:

- **Decrease the miss rate** (sections 2.2 to 2.6).
- **Increase the overlapped miss latency** (sections 2.7 to 2.10). The miss still takes the same time, but the processor does useful work during that time.

The second half of the lecture (2.11 to 2.16) is about the memory chips that are behind the caches.

**Check 1.** Which two quantities of the equations above does this lecture improve?

### 2.2 The three types of cache miss (the "3 Cs")

[s3]

| Type | Cause | The slide says |
|---|---|---|
| **Compulsory** | It is the first access to the block. | "Have to have these." A miss the first time each block is accessed. |
| **Capacity** | The cache is too small. | The miss does not occur if the cache size is infinite. |
| **Conflict** | The associativity is too low. Too many blocks want the same set. | The miss does not occur if the cache is fully associative. |

**How to classify a miss.** The slide gives the definitions. This procedure applies them in order. It is the usual procedure.

For each miss of the real cache:

1. Ask: is this the first access to this block in the full trace? If yes, the miss is **compulsory**. (An infinite cache also has this miss.)
2. If no, ask: does a fully associative cache with the same number of lines (LRU replacement) also miss on this access? If yes, the miss is **capacity**.
3. If no (the fully associative cache has a hit), the miss is **conflict**.

Thus you trace three caches at the same time: the real cache, an infinite cache (a list of all blocks seen), and a fully associative cache of the same size.

Facts that follow:

- A fully associative cache has no conflict misses.
- A larger cache removes capacity misses. Higher associativity removes conflict misses. Nothing in the cache design removes compulsory misses. (Prefetching can hide them. See 2.8.)

Example A in section 3 shows a full classification.

**Check 2.** (a) A program accesses a block for the first time. Which type is the miss? (b) A direct-mapped cache has a miss. A fully associative cache of the same size has a hit on the same access. Which type is the miss?

### 2.3 Victim caches

A **victim cache** is a small, fully associative cache that holds the blocks that the main cache replaced a short time ago. [s4]

- The blocks that the cache "kicked out" go into the victim cache.
- If the processor misses on one of those blocks, it gets the block fast from the victim cache. It does not go to the next level.
- Why it works: it removes the cost of **conflict misses**. These are the misses that an N-way cache has and a fully associative cache does not have.
- Slide example: a direct-mapped L1 cache with a 16-line fully associative victim cache.
- The victim cache prevents **thrashing**. Thrashing is when some "popular" blocks want the same cache entry and replace each other again and again.

**How an access works.** The slides do not give these steps. This is the usual design. (Not in the slides.)

1. Look in the L1 cache. If the block is there, it is an L1 hit.
2. If not, look in the victim cache.
3. If the block is in the victim cache (a **victim hit**): exchange the two blocks. The requested block moves to the L1 line. The block that was in the L1 line moves to the victim cache.
4. If the block is not in the victim cache: get the block from the next level. Put it in the L1 line. The block that was in the L1 line moves to the victim cache. If the victim cache is full, the block that entered the victim cache the longest time ago goes out.

A victim hit is still an L1 miss. But its penalty is small (one or two cycles), not a full memory access.

Example B in section 3 shows a trace.

**Check 3.** (a) Which of the 3 Cs does a victim cache help? (b) Is a victim hit an L1 hit?

### 2.4 Larger blocks, larger caches, higher associativity

**Larger blocks.** [s5]

- One miss brings in more nearby bytes. This helps if the program has more spatial locality.
- The graph on the slide shows the miss rate for block sizes from 16 to 256 bytes, for caches of 4 KB, 16 KB, 64 KB and 256 KB. For the small 4 KB cache, the miss rate goes down to a minimum near 64 bytes and then goes up again. For the larger caches, the curve is much flatter.
- Reason for the increase: for the same cache size, a larger block means fewer lines. Fewer lines give more capacity misses and conflict misses. (The slide shows only the graph. This is the usual explanation.)

**Larger caches.** [s6]

- Fewer capacity misses.
- But a longer hit latency.

**Higher associativity.** [s6]

- Fewer conflict misses.
- But a longer hit latency.

The slide says: you must work through the AMAT equations to find which design is better. A lower miss rate does not help if the hit time increases too much.

Example with my numbers (not from the slides). Miss penalty = 50 cycles.

| Design | Hit time | Miss rate | AMAT |
|---|---|---|---|
| Direct-mapped | 1 cycle | 10% | 1 + 0.10 × 50 = 6.0 |
| 2-way | 1.5 cycles | 7% | 1.5 + 0.07 × 50 = 5.0 |
| Direct-mapped + victim cache | 1 cycle | 10% | 1 + 0.10 × (1 + 0.40 × 50) = 3.1 |

For the third row, the model is: each L1 miss first checks the victim cache (1 cycle). 60% of the L1 misses are victim hits. The other 40% continue to memory (50 cycles more).

```
AMAT with a victim cache = hit time + miss rate x (victim check time + fraction not in the victim cache x miss penalty)
```

**Check 4.** Cache X: hit time 1 cycle, miss rate 6%. Cache Y is two times larger: hit time 2 cycles, miss rate 3%. (a) Which is better if the miss penalty is 40 cycles? (b) Which is better if the miss penalty is 20 cycles?

### 2.5 Pseudo-associative caches

[s7]

- A **pseudo-associative cache** starts as a direct-mapped cache.
- If the access misses on its "primary" entry, the cache tries a second entry.
- It is similar to way prediction (L10, section 2.9).

Result: a hit on the primary entry is as fast as a direct-mapped hit. A hit on the second entry is slower. A block now has two possible places, so there are fewer conflict misses. (The slides do not tell which entry is the second one.)

**Check 5.** A pseudo-associative cache starts from which type of cache? Which type of miss does it decrease?

### 2.6 Compiler methods: loop interchange and blocking

The compiler can change the program so that it has fewer misses. The slide names two methods: loop interchange and blocking. [s7]

**Loop interchange.** [s8]

- It is for loops over arrays with more than one dimension, for example matrices.
- It changes the order of the loops so that the order of the accesses agrees with the layout of the array in memory. This gives better spatial locality.
- Layout in C: **the last index changes first.** `a[i][j]` and `a[i][j+1]` are next to each other in memory. `a[i][j]` and `a[i+1][j]` are one full row apart.

Slide example. Each row has 10000 elements (`j` goes from 0 to 9999).

```
Before:                              After:
for(j=0;j<10000;j++)                 for(i=0;i<40000;i++)
  for(i=0;i<40000;i++)                 for(j=0;j<10000;j++)
    c[i][j]=a[i][j]+b[i][j];             c[i][j]=a[i][j]+b[i][j];
```

- Before: the inner loop changes `i`. Two accesses in sequence are `a[i][j]` and `a[i+1][j]`. They are 10000 elements apart. Each access goes to a different block. There is no spatial locality.
- After: the inner loop changes `j`. Two accesses in sequence are `a[i][j]` and `a[i][j+1]`. They are next to each other. One miss brings in a block, and the next accesses are hits.

**How to count the misses of one array** (when the array is much larger than the cache and no other array conflicts with it):

- Good order (the inner loop changes the last index): misses = number of blocks of the array = array bytes / block size.
- Bad order (the inner loop changes the first index, and one row is larger than a block): each access is a miss, if the cache cannot keep the blocks of all rows until the next pass.

Example C in section 3 counts both cases.

**Blocking.** The slide only gives the name. This explanation is short and is not from the slides. (Not in the slides.)

- Some loops access the same large arrays many times, for example matrix multiplication. Loop interchange is not sufficient for them.
- Blocking divides the arrays into small pieces ("blocks" or tiles) that fit in the cache.
- The program completes all work on one piece before it goes to the next piece. Thus it uses the data again while the data is still in the cache. This improves temporal locality.
- Do not confuse this "block" with a cache block.

**Check 6.** A C program has `int x[100][50];`. (a) Which element is next to `x[3][7]` in memory: `x[3][8]` or `x[4][7]`? (b) How many elements apart is the other one?

### 2.7 Hiding the miss latency: non-blocking caches

The idea of **latency hiding** is to overlap the miss latency with useful work. [s9]

- A **blocking cache** services one access at a time. While it services a miss, all other accesses wait.
- A **non-blocking cache** removes this limit. While it services a miss, it can process other requests.

There are two levels of non-blocking cache. [s10]

| Name | What the cache permits | Limit |
|---|---|---|
| **Hit under miss** | cache hits while one miss is in progress | a second miss must wait |
| **Miss under miss** (also "hit under multiple misses") | hits and more misses while other misses are in progress | the memory system must permit more than one pending request |

The graph on s11 shows the average memory stall time of many programs, as a percentage of the stall time with a blocking cache. It has three curves: hit under 1 miss, hit under 2 misses, hit under 64 misses. Lower is better. For some programs, "hit under 1 miss" gives almost all of the gain. For other programs, more simultaneous misses decrease the stall time much more.

A non-blocking cache is useful with an out-of-order processor (L05, L06). While one load waits for its miss, the processor executes other instructions, and these can do more memory accesses. (Not in the slides.)

**Check 7.** A cache supports hit under miss, but not miss under miss. One miss is in progress. A second access also misses. What occurs?

### 2.8 Prefetching

**Prefetching** predicts which block the program will need and gets it before the program asks for it. [s9, s12]

- The fetch of the block starts earlier.
- The miss latency overlaps with the work that the program does before the access.

**The timeline on s12.**

- Without a prefetch: the load checks L1, then L2, then memory. The data arrives after all three. The slide calls this time the "total load-to-use latency".
- With a prefetch: the memory access starts a long time before the load. When the load executes, the data is in the cache, or it is almost there.
- The picture has a short arrow from the load to the data, with the label "much improved load-to-use latency". It also has a longer arrow with the label "somewhat improved latency". The slide does not explain the difference. I read it as: the short arrow is a prefetch that started early enough. The longer arrow is a prefetch that is not complete when the load executes (a partial miss, see below).
- A note on the slide says that the prefetch can cause resource contention, because of the extra cache and memory activity.

**Results of a prefetch.** [s13]

- The access occurs, and the block is in the cache: a **hit** in place of a miss.
- The access occurs, and the block is still on its way: a **partial miss**. The access waits only for the remaining time.
- The access does not occur: **cache pollution**. The prefetched block replaced other data with data that the program does not need.

**Prefetch buffers.** [s13]

- Pollution is a large problem for small caches.
- A **prefetch buffer** is a small, separate buffer that holds the prefetched blocks.
- When the program accesses a prefetched block, the block moves from the buffer into the cache.
- If the program does not access it, the cache is not polluted.

**Check 8.** A prefetcher brings in a block that the program never uses. What is the name of this problem? Which hardware structure prevents it?

### 2.9 Software prefetching

In **software prefetching**, the program (the compiler or the programmer) adds instructions that prefetch. [s14]

There are two types:

- **Register prefetch:** it loads the value into a register early. It is a normal load that is moved to an earlier place.
- **Cache prefetch:** it only brings the block into the cache. It does not write a register.

Each type can be **faulting** or **non-faulting**. The question is: if the address is bad, does the prefetch cause an exception?

| | Faulting register prefetch | Non-faulting cache prefetch |
|---|---|---|
| Name | **binding** | **non-binding** |
| What it is | a normal load | a special prefetch instruction |
| Bad address | exception. The address must be correct | it becomes a NOP (no operation) |
| Register state | it uses (changes) a register | no effect |
| Cost | none more than the load | more overhead (the real load is still there), a change to the ISA (a prefetch instruction), a more complex cache (prefetches and loads are different) |

"Binding" means that the value is bound to a register at the time of the prefetch. If the memory location or the register changes after that, the program can get a wrong result.

**The reordering example.** [s15] Block A ends with `R1 = R1 - 1` and then branches to block B or to block C. Block C has the load that misses.

```
Original:               Binding (load moved up):     Non-binding (prefetch added):

A:  ...                 A:  R1 = [R2]                A:  R0 = [R2]     (prefetch)
    R1 = R1 - 1             R1 = R1 - 1                  R1 = R1 - 1
    branch to B or C        branch to B or C             branch to B or C

C:  R1 = [R2]  (miss)   C:  R3 = R1 + 4              C:  R1 = [R2]     (now a hit)
    R3 = R1 + 4                                          R3 = R1 + 4
```

- Original: the load in C misses. `R3 = R1 + 4` waits for the full miss.
- Binding version: the load is moved up into block A. The hope is that the miss is serviced before the program gets to the consumer `R3 = R1 + 4`. But the slide says: "Reordering can mess up your code." Here is why. In the original, C calculates R3 = [R2] + 4. In the binding version, `R1 = R1 - 1` executes after the load, so C calculates R3 = [R2] − 1 + 4. Also, if the branch goes to B, block B gets a wrong value in R1.
- Non-binding version: block A gets a prefetch instruction, or a load to the zero register (`R0 = [R2]`, written "load to $zero" on the slide). It writes no register that the program uses. The original load stays in C. It is now a hit, or a partial miss. The data dependences are not changed.

**Check 9.** Which of these is binding: (a) a load into R5 that the compiler moves to an earlier place, (b) a prefetch instruction? Which one can change the result of the program if the compiler makes an error?

### 2.10 Hardware prefetching

In **hardware prefetching**, the program does not change. [s16]

- A hardware prefetcher is between the processor and memory. It monitors the miss traffic to memory.
- It uses a prefetch algorithm. When it sees a pattern in the misses, it injects additional memory requests.
- It cannot be too aggressive. Reason 1: the prefetches contend for memory bandwidth. Reason 2: the prefetches can pollute the cache (they replace other useful lines).

The slides do not give an algorithm. A simple example: after misses on blocks X and X + 1, the prefetcher requests block X + 2. (Not in the slides.)

**Check 10.** Give the two reasons why a hardware prefetcher cannot be very aggressive.

### 2.11 Memory technology: SRAM and DRAM

RAM = random access memory. [s17-s18]

| | SRAM (static RAM) | DRAM (dynamic RAM) |
|---|---|---|
| Transistors for each bit | **6** (6T) | **1** (1T), plus one capacitor |
| How the bit is stored | two inverters in a loop hold the value | electric charge on a capacitor |
| Connections of the cell | one wordline, two bitlines (`b` and its inverse) | one wordline, one bitline |
| Technology | normal high-speed CMOS | a special DRAM process, optimized for density |

- The **wordline** selects the cells of one row. The **bitline** carries the data of one column.
- An SRAM cell is large and fast. A DRAM cell is very small, so a DRAM chip holds many more bits.
- The DRAM capacitor is built as a deep "trench cell" in the silicon. This keeps the cell area small. [s19]
- Caches use SRAM and main memory uses DRAM. (This sentence is not on the slides. It follows from the speed and the density.)

**Check 11.** How many transistors does one SRAM bit use? One DRAM bit?

### 2.12 The organization of a DRAM chip

The chip has these parts. [s20]

| Part | Function |
|---|---|
| **Memory cell array** | the bits, in rows and columns |
| **Row decoder** | it gets the row address and selects one row (one wordline) |
| **Sense amplifiers** ("sense amps") | they detect the small signals on the bitlines and make them full 0 or 1 values |
| **Row buffer** | it holds the bits of the full selected row |
| **Column decoder** | it gets the column address and selects the bits of the row buffer that go to the data bus |

The address has two parts: a **row address** and a **column address**.

**A read.** [s22]

1. The row address goes to the row decoder. The decoder selects one row.
2. All cells of that row put their values on the bitlines.
3. The sense amplifiers detect the values.
4. The row buffer holds the full row.
5. The column address goes to the column decoder. The decoder sends the selected bits to the data bus.
6. For more data from the same row, only step 5 is necessary again, with a new column address. The slide example uses row `0x1FE` and then the columns `0x000`, `0x001`, `0x002`. The slide says that the accesses do not have to be sequential.

Differences from SRAM. [s21]

- **Reads are destructive:** the read erases the content of the cells (see 2.13).
- **Row buffer:** the chip reads many bits at one time and then gives them out by column address. This is similar to a cache that reads a full line but uses one word at a time.
- **Fast-page mode (FPM) DRAM:** one DRAM row holds the bits of a complete page. The row address stays constant, and the chip does fast reads from different locations of the same page.

The important result for timing: **an access to the row that is already in the row buffer is fast. An access to a different row is slow.**

**Check 12.** The processor reads two different columns of the same row, one after the other. Which steps of the read are not necessary for the second read?

### 2.13 Destructive read, refresh, volatile memory

**Destructive read.** [s23]

- The wordline connects the cell capacitor to the bitline. The charge of the cell goes onto the bitline and changes the bitline voltage by a small quantity.
- The sense amplifier detects this small change and moves the bitline to a full 0 or a full 1.
- After a read of a 0 or a 1, the cell holds a voltage near one half of Vdd (the supply voltage). The stored value is gone.

**Refresh after a read.** [s24]

- After the read, the content of the cells is gone.
- The values are in the row buffer.
- The chip writes them back into the cells, so that a later read is possible.

**Regular refresh.** [s25]

- The cell loses its charge gradually, also when nothing accesses it. The cause is leakage (the slide shows gate leakage).
- This is why the name is "dynamic" RAM.
- SRAM is "static": after a write, it keeps the value as long as the power is on.
- Thus all DRAM rows must be read and written again at regular intervals. This operation is **refresh**.

**Volatile and non-volatile.** [s25]

- **Non-volatile** memory keeps its value when the power is removed. Examples: flash, hard disks (HDD), DVDs.
- **Volatile** memory loses its value when the power is removed. SRAM and DRAM are volatile.
- Do not confuse "static" with "non-volatile". SRAM is static and volatile.

**Check 13.** Give the two reasons why a DRAM must write its cells again. Is DRAM non-volatile?

### 2.14 Read timing: DRAM, SDRAM and DDR

Two control signals start the two parts of an access.

- **RAS (row address strobe):** it tells the chip that the row address is on the address lines.
- **CAS (column address strobe):** it tells the chip that the column address is on the address lines.

**Asynchronous DRAM.** [s26]

1. The row address is on the address lines. RAS becomes active. The **row access** starts.
2. The column address is on the address lines. CAS becomes active. The **column access** starts.
3. The data comes out on the data lines (DQ). This is the **data transfer**.
4. For more data from the same row, RAS stays active. CAS becomes active again with a new column address, and new data comes out. The picture shows three column accesses after one row access.

There is no clock. The RAS and CAS signals start the accesses. In theory they can occur at any time, if the timing limits of the chip are satisfied.

**SDRAM (synchronous DRAM).** [s27]

- The chip has a clock. Commands and data are aligned to clock cycles.
- The picture shows: the row address with RAS, then the row access (2 clock cycles in the picture), then the column address, then the column access (2 clock cycles in the picture), then the data.
- **Burst:** after one column address, the chip sends some data items one after the other, with no new command. The number of items is the **burst length**.

**DDR (double data rate) DRAM.** [s27]

- It transfers data on the rising edge and on the falling edge of the clock. Thus it transfers two data items in each clock cycle.
- The command frequency does not change. The row access and the column access take the same number of clock cycles as before.
- Thus DDR makes the data transfer faster (the burst), not the time until the first data item.

**Check 14.** What does DDR make two times faster? What does it not change?

### 2.15 The memory latency example

Slides 28, 29 and 32 give this example and ask questions. The slides give no method and no answer. **All of this section is derived. It is not from the slides.** State your assumptions if you get a question like this.

**The data [s28]:**

- FSB frequency = 200 MHz, SDRAM. The **FSB (front-side bus)** is the bus between the processor and the memory.
- RAS delay = 4, CAS delay = 3.
- Access sequence: `A0, A1, B0, C0, C2, C1, C3, D3, D0, C1, A1, A2, A3, C3, C2, D1, D2` (17 accesses).
- The processor clock is 2 GHz.

**My model (the assumptions):**

1. In "A0", the letter is the row and the digit is the column.
2. The two delays are in bus cycles. **RAS delay** = the cycles from the row address to the time when the column address can be sent. **CAS delay** = the cycles from the column address to the first data. These definitions follow the timing picture on s27.
3. The memory keeps one row open (in the row buffer). At the start, no row is open. (Slide 30 shows two banks. A real system keeps one open row for each bank. I use one.)
4. The memory does one access at a time, in the given order.
5. An access to a row that is not open costs RAS delay + CAS delay, then the data transfer.
6. An access to the open row costs only the CAS delay, then the data transfer.
7. Each access transfers one data item. With SDRAM this takes 1 bus cycle. With DDR it takes one half of a bus cycle. The command delays are the same with DDR [s27].
8. All other times are zero (for example the time to write the row back).

```
new row : 4 + 3 + 1 = 8 bus cycles          same row: 3 + 1 = 4 bus cycles
1 bus cycle = 1 / 200 MHz = 5 ns.   1 CPU cycle = 1 / 2 GHz = 0.5 ns.   1 bus cycle = 10 CPU cycles.
```

**Question 1 [s28]: SDRAM, in CPU cycles.**

| # | Access | Row | Bus cycles | Total |
|---|---|---|---|---|
| 1 | A0 | new row | 4 + 3 + 1 = 8 | 8 |
| 2 | A1 | same row | 3 + 1 = 4 | 12 |
| 3 | B0 | new row | 8 | 20 |
| 4 | C0 | new row | 8 | 28 |
| 5 | C2 | same row | 4 | 32 |
| 6 | C1 | same row | 4 | 36 |
| 7 | C3 | same row | 4 | 40 |
| 8 | D3 | new row | 8 | 48 |
| 9 | D0 | same row | 4 | 52 |
| 10 | C1 | new row | 8 | 60 |
| 11 | A1 | new row | 8 | 68 |
| 12 | A2 | same row | 4 | 72 |
| 13 | A3 | same row | 4 | 76 |
| 14 | C3 | new row | 8 | 84 |
| 15 | C2 | same row | 4 | 88 |
| 16 | D1 | new row | 8 | 96 |
| 17 | D2 | same row | 4 | 100 |

There are 8 accesses to a new row and 9 accesses to the open row. Total = 8 × 8 + 9 × 4 = **100 bus cycles = 1000 CPU cycles**.

If you do not count a data transfer cycle (a different assumption), the result is 8 × 7 + 9 × 3 = 83 bus cycles = 830 CPU cycles.

**Question 2 [s28]: effect on AMAT.**

- The memory latency is the miss penalty of the last cache level (L10).
- Average for one access = 1000 / 17 = 58.8 CPU cycles.
- An access to the open row costs 4 × 10 = 40 CPU cycles. An access to a new row costs 8 × 10 = 80 CPU cycles.
- Thus the miss penalty is not one constant. It depends on how frequently two accesses in sequence go to the same row.

**Question 3 [s29]: with DDR.**

- Only the data transfer changes: 0.5 bus cycle for each access in place of 1.
- Total = 8 × 7.5 + 9 × 3.5 = 60 + 31.5 = **91.5 bus cycles = 915 CPU cycles**.
- The gain is small, because most of the time is RAS delay and CAS delay. DDR helps much more when each access transfers a long burst.

**Question 4 [s32]: with scheduling in the memory controller.**

More assumptions: all 17 accesses are reads, and all are in the queue of the controller at the same time. Then the controller can use any order (see 2.16).

- The controller puts the accesses to the same row together. It keeps the first-arrival order of the rows and the order inside each row:

```
A0 A1 A1 A2 A3 | B0 | C0 C2 C1 C3 C1 C3 C2 | D3 D0 D1 D2
```

- New rows = 4. Same-row accesses = 13.
- SDRAM, no coalescing: 4 × 8 + 13 × 4 = **84 bus cycles = 840 CPU cycles**.
- DDR, no coalescing: 4 × 7.5 + 13 × 3.5 = 75.5 bus cycles = **755 CPU cycles**.

Slide 30 says that the scheduler can also **coalesce** accesses (do two requests for the same address as one access). A1, C1, C2 and C3 each occur two times. With coalescing there are 13 different accesses: 4 to a new row and 9 to the open row.

- SDRAM, with coalescing: 4 × 8 + 9 × 4 = **68 bus cycles = 680 CPU cycles**.
- DDR, with coalescing: 4 × 7.5 + 9 × 3.5 = 61.5 bus cycles = **615 CPU cycles**.

| Case | Bus cycles | CPU cycles |
|---|---|---|
| SDRAM, given order | 100 | 1000 |
| DDR, given order | 91.5 | 915 |
| SDRAM, scheduled | 84 | 840 |
| DDR, scheduled | 75.5 | 755 |
| SDRAM, scheduled and coalesced | 68 | 680 |
| DDR, scheduled and coalesced | 61.5 | 615 |

**"Think about hardware complexity" [s32].** My answer (not in the slides): the controller needs queues that hold many requests. It must compare the row of each request with the open row. It must compare the addresses of all queued requests to find dependences (2.16). It needs a buffer to return the responses to the processor. All of this costs area, power and design time.

**Check 15.** Use the model above with RAS delay = 4 and CAS delay = 3. How many bus cycles does the sequence `A0, A1, B0` take with SDRAM? How many CPU cycles is that (bus 200 MHz, CPU 2 GHz)?

### 2.16 The memory controller and memory reference scheduling

The **memory controller** is between the processor and the memory banks. [s30]

- It has a **read queue**, a **write queue** and a **response queue** to and from the processor.
- A **scheduler** selects the next request and sends commands to the memory banks (bank 0, bank 1).
- A **buffer** holds data.
- Like a write-combining buffer (the merging write buffer of L10), the scheduler can **coalesce** some accesses into one. It can also **change the order** of the accesses to decrease the number of row accesses.

**Dependences.** [s31] Requests to memory have dependences, as instructions have dependences through registers (L04).

- **RAW (read after write):** a read must get the value of the earlier write to the same address.
- **WAW (write after write):** the later write must be the one that stays in memory.
- **WAR (write after read):** the earlier read must get the old value, not the value of the later write.

A processor removes WAW and WAR dependences of registers with register renaming (L04, L05). The memory controller has no "memory renaming". Thus it must keep **all three** types of dependence.

The rule: the controller must keep the appearance of sequential access. If the queue has more than one read or write to the same address, their order must not change. Requests to different addresses can change order.

A useful fact: two requests to the same address are always in the same row. Thus the controller can put the requests of one row together, and keep their old order inside the row. This order keeps all dependences.

**Check 16.** The queue holds `write X0` and then `read X0`. Can the controller do the read first? Which dependence gives the answer?

## 3. Worked examples (exam style)

### Example A: classify the misses (3 Cs)

A 64-byte, direct-mapped cache has 16-byte blocks. The cache starts empty. The block addresses (address / 16) of the trace are: 0, 4, 0, 1, 2, 0, 3, 4, 0, 2.

**Step 1: geometry.** Lines = 64 / 16 = 4. Direct-mapped: line = block number mod 4. Blocks 0 and 4 go to line 0.

**Step 2: trace three caches.** The fully associative cache has 4 lines and LRU.

| # | Block | Line | Real cache | Seen before? | Fully associative, 4 lines (LRU first, after the access) | Type |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | miss | no | miss: 0 | compulsory |
| 2 | 4 | 0 | miss (replaces 0) | no | miss: 0, 4 | compulsory |
| 3 | 0 | 0 | miss (replaces 4) | yes | **hit**: 4, 0 | **conflict** |
| 4 | 1 | 1 | miss | no | miss: 4, 0, 1 | compulsory |
| 5 | 2 | 2 | miss | no | miss: 4, 0, 1, 2 | compulsory |
| 6 | 0 | 0 | hit | yes | hit: 4, 1, 2, 0 | (hit) |
| 7 | 3 | 3 | miss | no | miss (replaces 4): 1, 2, 0, 3 | compulsory |
| 8 | 4 | 0 | miss (replaces 0) | yes | **miss** (replaces 1): 2, 0, 3, 4 | **capacity** |
| 9 | 0 | 0 | miss (replaces 4) | yes | **hit**: 2, 3, 4, 0 | **conflict** |
| 10 | 2 | 2 | hit | yes | hit: 3, 4, 0, 2 | (hit) |

**Result:** 8 misses: 5 compulsory, 1 capacity, 2 conflict. 2 hits.

Points to see:

- Access 8: the trace uses 5 different blocks (0, 1, 2, 3, 4). The cache has 4 lines. Block 4 was the least recently used block, so the fully associative cache also lost it. This is a capacity miss.
- Accesses 3 and 9: the cache has free or less useful lines, but blocks 0 and 4 must use the same line. These are conflict misses.

### Example B: a victim cache trace

A direct-mapped L1 cache has 4 lines. It has a fully associative victim cache with 2 entries. Both start empty. The rules are those of section 2.3. The block addresses of the trace are: 0, 4, 0, 4, 1, 8, 0, 1, 12, 4.

Blocks 0, 4, 8 and 12 go to L1 line 0. Block 1 goes to line 1.

| # | Block | Result | L1 line 0 | L1 line 1 | Victim cache (oldest first) |
|---|---|---|---|---|---|
| 1 | 0 | miss, from memory | 0 | | |
| 2 | 4 | miss, from memory | 4 | | 0 |
| 3 | 0 | **victim hit** (exchange) | 0 | | 4 |
| 4 | 4 | **victim hit** (exchange) | 4 | | 0 |
| 5 | 1 | miss, from memory | 4 | 1 | 0 |
| 6 | 8 | miss, from memory | 8 | 1 | 0, 4 |
| 7 | 0 | **victim hit** (exchange) | 0 | 1 | 4, 8 |
| 8 | 1 | **L1 hit** | 0 | 1 | 4, 8 |
| 9 | 12 | miss, from memory (4 goes out) | 12 | 1 | 8, 0 |
| 10 | 4 | miss, from memory (8 goes out) | 4 | 1 | 0, 12 |

**Result:** 1 L1 hit, 3 victim hits, 6 accesses to memory. Without the victim cache, the same trace has 1 hit and 9 accesses to memory.

Points to see:

- Accesses 3, 4 and 7 are conflict misses of the direct-mapped cache. The victim cache makes them cheap.
- Access 10: four blocks (0, 4, 8, 12) want line 0. The L1 line and the 2 victim entries hold only three of them. Block 4 was gone.

### Example C: loop interchange

```
int a[32][32];            // 4-byte elements, the array starts at address 0x8000
for (j = 0; j < 32; j++)
  for (i = 0; i < 32; i++)
    sum = sum + a[i][j];
```

The cache is 512 bytes, direct-mapped, with 32-byte blocks. It starts empty. `sum`, `i` and `j` are in registers.

**Geometry.** Lines = 512 / 32 = 16. One block holds 32 / 4 = 8 elements. One row is 32 elements = 128 bytes = 4 blocks. The array is 1024 elements = 4096 bytes = 128 blocks. The array starts on a block border.

**(a) The loop as written (column order).**

1. The inner loop changes `i`. Two accesses in sequence are 128 bytes apart. They are in different blocks.
2. `a[i][j]` and `a[i][j+1]` are in the same block (for most `j`). But between these two accesses, the loop touches 31 other blocks.
3. The cache has only 16 lines. The block is gone before the loop comes back to it.
4. Thus each access is a miss. **Misses = 32 × 32 = 1024.**

**(b) After loop interchange (row order).**

```
for (i = 0; i < 32; i++)
  for (j = 0; j < 32; j++)
    sum = sum + a[i][j];
```

1. The accesses go through memory in address order.
2. The first access to each block is a miss. The next 7 accesses are hits.
3. **Misses = 128** (one for each block). All are compulsory misses.

The interchange makes the number of misses 8 times smaller. The factor is the number of elements in one block.

### Example D: latency of a DRAM access sequence

Use the model of section 2.15. Bus frequency = 100 MHz. CPU clock = 1 GHz. RAS delay = 3. CAS delay = 2. All accesses are reads: `X0, X1, Y0, X2, Y1, Y0, X0, Z5`.

**Step 1: costs.** 1 bus cycle = 1 GHz / 100 MHz = 10 CPU cycles. New row = 3 + 2 + 1 = 6 bus cycles. Same row = 2 + 1 = 3 bus cycles.

**Step 2: given order, SDRAM.**

| Access | X0 | X1 | Y0 | X2 | Y1 | Y0 | X0 | Z5 |
|---|---|---|---|---|---|---|---|---|
| Row | new | same | new | new | new | same | new | new |
| Bus cycles | 6 | 3 | 6 | 6 | 6 | 3 | 6 | 6 |

6 new rows and 2 same-row accesses: 6 × 6 + 2 × 3 = **42 bus cycles = 420 CPU cycles**.

**Step 3: DDR.** Each data transfer takes 0.5 bus cycle. 6 × 5.5 + 2 × 2.5 = **38 bus cycles = 380 CPU cycles**.

**Step 4: scheduled by the controller (SDRAM, no coalescing).** Order: `X0 X1 X2 X0 | Y0 Y1 Y0 | Z5`. 3 new rows and 5 same-row accesses: 3 × 6 + 5 × 3 = **33 bus cycles = 330 CPU cycles**.

**Step 5: scheduled and coalesced.** X0 and Y0 each occur two times, and all accesses are reads. 6 different accesses: `X0 X1 X2 | Y0 Y1 | Z5`. 3 new rows and 3 same-row accesses: 3 × 6 + 3 × 3 = **27 bus cycles = 270 CPU cycles**.

## 4. Common mistakes

- You call each miss after the first one a "capacity" miss. Check the fully associative cache first. If it has a hit, the miss is a conflict miss.
- You use the real cache's replacement decisions for the fully associative cache. The two caches have different contents. Trace them separately.
- You count a victim hit as an L1 hit. It is an L1 miss with a small penalty.
- You forget the exchange on a victim hit: the block from the L1 line goes into the victim cache.
- You think that a larger block always decreases the miss rate. With a fixed cache size, a larger block gives fewer lines.
- You think that a larger cache or higher associativity is always better. Calculate the AMAT. The hit time increases.
- You get the C array layout wrong. The last index changes first: `a[i][j+1]` is the neighbour of `a[i][j]`.
- You say that prefetching decreases the miss latency. The latency of the fetch is the same. Prefetching starts it earlier, so less of it is visible.
- You confuse binding and non-binding. Binding = a normal load that is moved up (it writes a register, it can fault). Non-binding = a prefetch instruction (no register, no fault).
- You say that SRAM is non-volatile because it is "static". SRAM loses its data without power.
- You say that DDR makes the RAS delay and the CAS delay shorter. DDR changes only the data transfer rate.
- You add the RAS delay for each access. Add it only when the row changes.
- You let the memory controller change the order of a read and a write to the same address. It must keep RAW, WAW and WAR.

## 5. Summary sheet

```
AMAT = hit + missrate * penalty
stall cycles = misses * (total miss latency - overlapped miss latency)
3 Cs: compulsory (first access), capacity (also misses in a fully associative cache of the same size),
      conflict (hits in a fully associative cache of the same size)
AMAT with victim cache = hit + missrate * (victim check + fraction not in victim * penalty)
C layout: a[i][j] and a[i][j+1] are neighbours.  Good loop order: the inner loop changes the last index.
misses of a sequential scan = array bytes / block size
DRAM (my model): new row = RAS + CAS + data,  same row = CAS + data
                 data = 1 bus cycle (SDRAM) or 0.5 bus cycle (DDR) for each item
CPU cycles for each bus cycle = CPU frequency / bus frequency
```

| Goal | Methods |
|---|---|
| Decrease miss rate | victim cache, larger blocks, larger cache, higher associativity, pseudo-associative cache, loop interchange, blocking |
| Hide miss latency | non-blocking cache (hit under miss, miss under miss), prefetching (software, hardware) |
| Avoid pollution | prefetch buffer |

| | SRAM | DRAM |
|---|---|---|
| Transistors for each bit | 6 | 1 + capacitor |
| Read | not destructive | destructive, needs a write-back |
| Refresh | no | yes (leakage) |
| Volatile | yes | yes |
| Optimized for | speed | density |

| Term | Meaning |
|---|---|
| RAS | row address strobe: starts the row access |
| CAS | column address strobe: starts the column access |
| Burst | some data items after one column address |
| DDR | data on both clock edges. The command frequency does not change |
| Memory controller | queues + scheduler. It can coalesce and change order. It keeps RAW, WAW and WAR |

## 6. Answers to the checks

1. The miss rate (in the AMAT equation) and the overlapped miss latency (in the stall equation).
2. (a) Compulsory. (b) Conflict.
3. (a) Conflict misses. (b) No. It is an L1 miss with a small penalty.
4. (a) X: 1 + 0.06 × 40 = 3.4. Y: 2 + 0.03 × 40 = 3.2. Y is better. (b) X: 1 + 0.06 × 20 = 2.2. Y: 2 + 0.03 × 20 = 2.6. X is better.
5. It starts from a direct-mapped cache. It decreases conflict misses.
6. (a) `x[3][8]`. (b) `x[4][7]` is 50 elements away (one full row).
7. The second miss waits until the first miss is complete. Hits can continue during that time.
8. Cache pollution. A prefetch buffer prevents it.
9. (a) is binding. (a) can change the result of the program, because it writes a register early and it can fault. (b) cannot change the result.
10. The prefetches contend for memory bandwidth. The prefetches can pollute the cache.
11. SRAM: 6 transistors. DRAM: 1 transistor (and one capacitor).
12. Steps 1 to 4 (the row access). The row is already in the row buffer. Only the column access is necessary.
13. Reason 1: a read is destructive, so the chip writes the row back after each read. Reason 2: the cells lose charge by leakage, so the chip refreshes all rows at regular intervals. DRAM is volatile, not non-volatile.
14. DDR makes the data transfer two times faster (two data items in each clock cycle). It does not change the command frequency, so the RAS delay and the CAS delay stay the same.
15. A0: new row, 8. A1: same row, 4. B0: new row, 8. Total = 20 bus cycles = 200 CPU cycles.
16. No. The read must get the value of the write. This is a RAW (read after write) dependence.

## 7. Notes for the tutor

- This lecture is new to the learner. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The learner knows L10: cache traces, AMAT, hit time and miss penalty methods. Do not teach those again. Refer to L10.
- The lecture has two parts. Part 1 (2.1 to 2.10) is about caches. Part 2 (2.11 to 2.16) is about DRAM. Take a break between the two parts.
- Spend most time on the topics that give calculation questions: the 3 Cs classification (2.2, Example A), the victim cache trace (2.3, Example B), loop interchange miss counts (2.6, Example C), AMAT comparisons (2.4), and the DRAM latency model (2.15, Example D).
- For the 3 Cs, make the learner trace the fully associative cache as a separate list. The usual error is to guess "capacity" or "conflict" without that trace.
- Section 2.15 is derived. The slides give the example with no answer. Tell the learner this. On an exam, the learner must write the assumptions (new row = RAS + CAS, same row = CAS, data transfer time) before the numbers. If the exam statement gives a different rule, use the rule of the exam.
- The victim cache steps (2.3), the explanation of blocking (2.6) and the answers to "hardware complexity" (2.15) are also not from the slides. They are marked.
- Concept topics (2.5, 2.7 to 2.14): ask the learner to explain each one in two sentences. Useful pairs to compare: blocking cache and non-blocking cache, binding and non-binding prefetch, software and hardware prefetch, SRAM and DRAM, static and non-volatile, SDRAM and DDR.
- Skip the physical details of the trench capacitor (s19). The learner needs only "1 transistor + 1 capacitor, very dense".
- After the lesson, send the learner to `problems/P11-memory.md`.
