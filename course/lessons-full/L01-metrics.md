# L01 - Intro, Trends and Metrics

> **Source:** Lecture 01 slides, "Intro, Trends, and Metrics in Computer Architecture". Slide references look like `[s12]`.
> **Exam weight: high for calculations.** Sample Midterm P1 (10 points) is an Amdahl's Law problem with three parts. Sample Midterm P2 (15 points) is an Iron Law problem with instruction classes and two processors. The final exam is cumulative.
> **Rules for the equations:** `01-CONVENTIONS.md`, sections 1 and 2.
> **Status:** refresher. You studied this for the midterm. Do the worked examples and the traps.

## 1. What you must be able to do

1. Calculate CPU time with the Iron Law, for one CPI and for instruction classes.
2. Compare two processors that have different instruction counts and different clock rates.
3. Calculate an overall speedup with Amdahl's Law, for one improved part and for many parts.
4. Find the correct fraction for Amdahl's Law when the statement gives instruction counts or distances.
5. Explain diminishing returns and "make the common case fast".
6. Calculate the cost of a working die from the wafer cost, the number of dies and the yield.
7. Explain latency and throughput.
8. Select the correct mean: arithmetic, geometric or harmonic.

## 2. The ideas, one step at a time

### 2.1 What computer architecture is

**Architecture** is the work of putting parts together to get a system that is suited to its purpose. In computer science the parts are hardware and software parts. Examples are the architecture of a chip, of the Internet and of a database system. [s9]

Computer architecture uses each advance in technology to make computers faster, smaller and cheaper. This makes new applications possible. [s10]

There are two levels. [s13]

- **ISA (instruction set architecture):** the interface between hardware and software. Different ISAs are more or less effective for different applications.
- **Microarchitecture:** the methods below the ISA level. They are transparent: the program does not see them. Examples: pipelining, caching, branch prediction, superscalar execution, dynamic scheduling, clock-gating.

The purpose of the computer sets the goals. [s14]

| Market | Examples | Important properties |
|---|---|---|
| General-purpose | office, Internet, multimedia, games, AI training | performance, price/performance, power (power affects cost, noise, size) |
| Server | file server, web server, database | throughput (transactions per second), availability. Chip cost is not a major issue |
| Embedded | phones, cars, refrigerators, watches | cost, power, size, predictable performance |

**Check 1.** Is branch prediction part of the ISA or part of the microarchitecture? Must you compile a program again when the branch predictor changes?

### 2.2 Moore's Law

**Moore's Law** (1965): the number of transistors per square inch becomes twice as large after approximately 1.5 to 2 years. [s11]

Related trends: [s11]

- Processor performance: twice as fast after approximately 18 months.
- Memory capacity: twice as much in less than 2 years.

Moore's Law is not a law of nature. It was fairly accurate for more than 45 years. "No exponential is forever, but we can delay forever" (Gordon Moore, 2003). We are now near the end. [s12]

A chip now has more than 10 billion transistors. Computer architecture decides how to use them. [s13]

**Check 2.** The transistor count becomes twice as large each 2 years. By what factor does it increase in 10 years?

### 2.3 Fabrication cost and yield

A **wafer** is a round disc of silicon. A **die** is one chip on the wafer. One wafer holds many dies. [s15]

The die size has a large effect on the cost of all systems. CPUs are now 1 to 2 cm² (the Apple M4 is 1.66 cm²). Embedded chips are much smaller. [s15]

A **manufacturing defect** is a bad point on the wafer. A die with a defect does not work. **Yield** is the fraction of dies that work. [s16]

The slide shows the same wafer area with the same defects, divided two ways: [s16]

| Division | Working dies | Yield |
|---|---|---|
| 16 small dies | 13 of 16 | 81.25% |
| 4 large dies | 1 of 4 | 25.0% |

A large die has a larger area, so it is more probable that a defect is in it.

Cost of one working die: [s17]

```
working dies per wafer = dies per wafer × yield
cost per working die   = wafer cost / working dies per wafer
```

Slide example, wafer cost $250: [s17]

| Die | Dies per wafer | Yield | Working dies | Cost per working die |
|---|---|---|---|---|
| small | 52 | 81.25% | 42.25 | 250 / 42.25 = $5.92 |
| large | 17 | 25.0% | 4.25 | 250 / 4.25 = $58.82 |

The wafer holds approximately 3 times fewer large dies (17, not 52). But one working large die costs approximately 10 times more. A larger die has two penalties: fewer dies on each wafer, and a lower yield.

A new architectural feature (for more performance or less power) has these cost effects: [s18]

- The die size increases. There are fewer dies per wafer and more defective dies.
- Die testing is more expensive. The test must show that the feature works.
- The package is more expensive. It is larger and can need more pins.
- If the chip uses more power, it can need a better heat sink.

**Check 3.** A wafer costs $3,000 and holds 120 dies. The yield is 75%. What is the cost of one working die?

### 2.4 The goal of the design. Latency and throughput

The goal of processor design is maximum performance inside these constraints: peak power, average power, thermals, reliability, manufacturing cost, implementation complexity, verification complexity, time-to-market, and the cost to the manufacturer, to the OEM and to the customer. This is an optimization problem with many variables. Not all variables are independent. [s19]

"Performance" has two common measures. [s20]

- **Latency:** how long it takes to do X. Other names: response time, execution time.
- **Throughput:** how often the system can do X (tasks per unit of time).

Slide example, a car assembly line: [s20]

- It takes 6 hours to make one car. The latency is 6 hours per car.
- One car leaves the line each 5 minutes. The throughput is 60 / 5 = 12 cars per hour.
- 1 / latency = 1/6 car per hour. The throughput is much larger than that.

The cause is **overlap**: the line works on many cars at the same time. Thus throughput > 1 / latency. (Not in the slides: the line holds 6 hours × 12 cars per hour = 72 cars at one time.)

A pipelined processor is the same. See L02.

**Check 4.** An assembly line makes one car in 8 hours. One car leaves the line each 10 minutes. Give the latency and the throughput. How many cars are on the line at one time?

### 2.5 How to measure performance

**Peak performance** (MIPS = million instructions per second, MFLOPS = million floating-point operations per second) is often not useful. The slide chart shows four machines on four real scientific applications. They get only 5% to 58% of their peak performance, and the percentage changes with the machine and with the application. [s21]

A **benchmark** is a program that you run to measure performance. There are three types. [s22]

| Type | What it is | Comment |
|---|---|---|
| Real applications and suites | SPEC CPU2000, SPEC 2006, TPC-C, TPC-H, EEMBC, MediaBench | the best measure |
| Kernels | "representative" parts of real applications | easier and quicker to set up and run. Often not really representative of the full application |
| Toy programs, synthetic benchmarks | small artificial programs | not very useful for reporting. Sometimes used to test or stress specific functions |

Performance for each dollar is a different measure from performance. The slide chart shows servers with the highest throughput (TPM, transactions per minute). These servers have the lowest TPM per $1000. High performance is very expensive. [s23]

**Check 5.** Why is peak MIPS often not a useful measure?

### 2.6 The Iron Law

The **CPU performance equation** ("Iron Law"): [s24]

```
CPU time = instruction count × CPI × clock cycle time

 seconds     instructions     clock cycles      seconds
--------- = -------------- × -------------- × -------------
 program       program        instruction      clock cycle
```

- **Instruction count (IC):** the number of instructions that the program executes.
- **CPI:** cycles per instruction (an average).
- **Clock cycle time:** seconds per cycle = 1 / clock frequency.
- IC × CPI = the number of CPU clock cycles.

What changes each term: [s24]

| Term | Changed by |
|---|---|
| instructions / program | ISA, compiler technology |
| clock cycles / instruction (CPI) | organization, ISA |
| seconds / clock cycle | hardware technology, organization |

Two notes: [s25]

- A statement can give the cycle time and not the frequency. Example: cycle = 333 ps is 3 GHz.
- A statement can give **IPC** (instructions per cycle) and not CPI. IPC = 1 / CPI.

Slide example [s25]: 33 billion instructions, 2 cycles per instruction, 3 GHz.

```
CPU time = 33 × 10^9 × 2 × (1 / (3 × 10^9)) s = 66 / 3 = 22 seconds
```

A fast method: write the instruction count in billions and the frequency in GHz. The factors 10^9 cancel. Time in seconds = (billions of cycles) / GHz.

**Check 6.** A program executes 12 billion instructions. The CPI is 1.5. The clock rate is 4 GHz. What is the CPU time?

### 2.7 The Iron Law with instruction classes

Different kinds of instruction have different CPI values. Add the cycles of each kind: [s26]

```
CPU time = ( sum over i of IC_i × CPI_i ) × clock cycle time
```

- IC_i = how many instructions of kind i the program executes.
- CPI_i = how many cycles one instruction of kind i takes.

Slide table [s27]: total instructions = 50 billion, clock = 2 GHz.

| Instruction type | % of all instructions | CPI | Cycles (billions) |
|---|---|---|---|
| Integer | 40% | 1.0 | 20 × 1.0 = 20 |
| Branch | 20% | 4.0 | 10 × 4.0 = 40 |
| Load | 20% | 2.0 | 10 × 2.0 = 20 |
| Store | 10% | 3.0 | 5 × 3.0 = 15 |

The slide gives no result. This calculation is derived. (Not in the slides.)

- The percentages add to 90%, not 100%. The slide does not say what the other 10% is.
- Assumption: I use the table as printed. The 10% that is not in the table adds no cycles.
- Cycles = 20 + 40 + 20 + 15 = 95 billion. Cycle time = 1 / 2 GHz = 0.5 ns.
- CPU time = 95 / 2 = **47.5 seconds**.
- If the other 10% (5 billion instructions) has a CPI of c, add 5c billion cycles, which is 2.5c seconds. Example: c = 1 gives 50 seconds.

On an exam, do this check first: add the percentages or the counts. If they do not add to the total, write your assumption.

**Check 7.** A program executes 10 billion instructions. 60% have a CPI of 1. 40% have a CPI of 3. The clock rate is 2 GHz. Give the average CPI and the CPU time.

### 2.8 How to compare performance

**Speedup** tells you how many times faster one system is. [s28]

```
"X is n times faster than Y":           n = execution time of Y / execution time of X
"Throughput of X is n times that of Y": n = tasks per unit time of X / tasks per unit time of Y
```

With execution time, the slower system (the larger number) is on top. With throughput, the faster system (the larger number) is on top.

The speedup is different for each application. Slide example: X is 10 times faster than Y on application A, and 1.5 times faster on B. But Y is 2 times faster than X on C, and 3 times faster on D. The slide asks "So does X have better performance than Y?" and "Which would you buy?". [s29]

Answer (derived, not in the slides): there is no single answer. It depends on which applications you run and how much time you spend in each. You must summarize the results with a mean, and the mean that you select changes the answer. See 2.9.

**Check 8.** Machine X runs a program in 12 s. Machine Y runs it in 30 s. Complete the sentence: "X is ___ times faster than Y."

### 2.9 Means that summarize performance

- **Arithmetic mean** of execution times = the average execution time. It gives more weight to the programs that run for a longer time. [s30]
- **Weighted arithmetic mean:** you multiply each time by a weight, so that more important programs count more. The problem is the selection of the weights. Different weights make different machines look better. [s30]
- **Normalized execution time:** the execution time divided by the time of a baseline machine. It is 1 / (speedup over that baseline). [s31]
- **Geometric mean** of N values = the N-th root of their product. (Not in the slides: the slides name the geometric mean but do not give the formula. This is the standard definition.)

Rules from the slide: [s31]

- A speedup that you calculate from arithmetic means of times is not always the same as the arithmetic mean of the speedups.
- Do not use the arithmetic mean for normalized execution times or for speedups. Use the geometric mean.
- The geometric mean is consistent: it gives the same comparison for each reference machine.

The numbers of slide 29 show the problem (derived, not in the slides). The speedups of X over Y are 10, 1.5, 1/2 and 1/3. The speedups of Y over X are 1/10, 1/1.5, 2 and 3.

| Mean | X over Y | Y over X |
|---|---|---|
| Arithmetic | (10 + 1.5 + 0.5 + 0.333) / 4 = 3.08 | (0.1 + 0.667 + 2 + 3) / 4 = 1.44 |
| Geometric | (10 × 1.5 × 0.5 × 0.333)^(1/4) = 1.26 | 1 / 1.26 = 0.80 |

The arithmetic mean says that X is 3.08 times faster than Y, and also that Y is 1.44 times faster than X. That is a contradiction. The geometric mean gives one consistent answer: X over Y is 1.26, and Y over X is exactly 1 / 1.26.

**Check 9.** The speedups of X over Y on two programs are 4 and 0.25. Give the arithmetic mean and the geometric mean of the speedups.

### 2.10 Average CPI and average IPC

In many architecture studies the program is the same and the clock rate is the same for the two CPUs. Then you can compare the CPI values directly. Often IPC is used and not CPI. [s32]

For N programs: [s33]

```
Average CPI = (CPI_1 + CPI_2 + ... + CPI_N) / N         correct
Average IPC = (IPC_1 + IPC_2 + ... + IPC_N) / N         WRONG: it is not equal to 1 / (average CPI)
```

For IPC you must use the **harmonic mean**. Then the result stays in agreement with the run time. In practice: convert each IPC to CPI, calculate the average CPI, and convert back. [s33]

```
harmonic mean of IPC = N / (1/IPC_1 + 1/IPC_2 + ... + 1/IPC_N) = 1 / (average CPI)
```

(Not in the slides: the slide names the harmonic mean but does not print this formula. The plain average of CPI agrees with the total run time when the N programs have the same instruction count.)

Reason: time is in proportion to CPI. Time is not in proportion to IPC. You can add and average quantities that are in proportion to time.

**Check 10.** Two programs have the same instruction count. Their IPC values are 1 and 3. What is the correct average IPC?

### 2.11 Amdahl's Law

An **enhancement** is a change that makes a part of the execution faster. Frequently it does not make all of the execution faster. [s34]

```
Speedup = execution time without the enhancement / execution time with the enhancement
        = old time / new time

new time = old time × ( (1 − F) + F / S )

                              1
Overall speedup = -----------------------
                    (1 − F) + F / S
```

- **F** (Fraction_Enhanced) = the fraction of the **old execution time** in which the enhancement can be used.
- **S** (Speedup_Enhanced) = how many times faster that part becomes.
- (1 − F) is the part that does not change.

With more than one improved part (see `01-CONVENTIONS.md`, section 2):

```
Overall speedup = 1 / ( F_1/S_1 + F_2/S_2 + ... )      All F_i add to 1.
```

A part that does not change has S = 1.

**Make the common case fast.** Slide example: [s35]

| Enhancement | S | F | Overall speedup |
|---|---|---|---|
| large speedup of a small part | 20 | 0.1 | 1 / (0.9 + 0.1 / 20) = 1.105 |
| small speedup of a large part | 1.2 | 0.9 | 1 / (0.1 + 0.9 / 1.2) = 1.176 |

The small speedup of the large part is better. The **principle of locality** says that a program spends approximately 90% of its time in 10% of its code. Thus there is a common case, and it is worth the effort to make it fast. [s35]

The limit: if S is infinite, the overall speedup is 1 / (1 − F). The part that does not change limits the speedup. (Not in the slides as a formula. It follows from the equation.)

**Check 11.** An enhancement makes 60% of the execution time 3 times faster. What is the overall speedup?

### 2.12 "Fraction of what?" and diminishing returns

Slide 34 has a caution: "fraction of what?". The answer: F is a fraction of the **old execution time**. It is not a fraction of the instruction count, the distance, the code size or the new time.

**Car analogy** [s36]. A trip is 10 miles on the highway at 50 mph and 2 miles on campus at 10 mph. A turbo gives 100 mph on the highway. It gives no benefit on campus. The slide asks for the overall speedup. The slide gives no result. This calculation is derived. (Not in the slides.)

| | Highway time | Campus time | Total |
|---|---|---|---|
| Plain | 10 / 50 = 0.2 h = 12 min | 2 / 10 = 0.2 h = 12 min | 24 min |
| Turbo | 10 / 100 = 0.1 h = 6 min | 12 min | 18 min |

- Speedup = 24 / 18 = **1.33**.
- With Amdahl's Law: the highway is 12 of 24 minutes, so F = 0.5 and S = 2. Speedup = 1 / (0.5 + 0.5 / 2) = 1.33.
- The trap: the highway is 10 of 12 miles (83% of the **distance**). If you use F = 0.833, you get 1.71. That is wrong. The highway is only 50% of the **time**.

**Price and performance** [s37]. The turbo is a performance improvement. Is it a good product?

- Without turbo: the car costs $8,000 to make and sells for $12,000. The profit is $4,000 per car. 10,000 cars give $40 million.
- With turbo: the car costs $3,000 more ($11,000) and sells for $16,000. The profit is $5,000 per car. But only 400 customers buy it. The profit is $2 million.

Conclusion: a faster product is not always a better product. Cost and the size of the market are part of the decision.

**Turbo++** [s38]. The car already has the turbo. Turbo++ gives 200 mph on the highway. The slide asks for the speedup of Turbo++ over Turbo, and if it is the same as Turbo over Plain. The slide says only "No! The fraction improved part has changed!". The numbers are derived. (Not in the slides.)

- Turbo++: highway time = 10 / 200 = 0.05 h = 3 min. Total = 3 + 12 = 15 min.
- Speedup of Turbo++ over Turbo = 18 / 15 = **1.2**.
- With Amdahl's Law: the "old" system is now the Turbo car. The highway is 6 of 18 minutes, so F = 1/3. S = 2. Speedup = 1 / (2/3 + (1/3) / 2) = 1.2.
- Speedup of Turbo++ over Plain = 24 / 15 = 1.6 = 1.33 × 1.2.

**Diminishing returns** [s39]. Each time you make the same part faster, that part becomes a smaller fraction of the time. Thus the same S gives a smaller overall speedup each time. The slide shows a green phase and a blue phase:

| Generation | Fraction green (of the old time) | S of green | Overall speedup |
|---|---|---|---|
| 1 to 2 | 1/2 | 2 | 1.33 over generation 1 |
| 2 to 3 | 1/3 | 2 | 1.2 over generation 2 |

These are the same numbers as the car analogy. The method for a chain of generations:

1. Calculate the new time of each part.
2. Calculate the new fraction of each part: new time of the part / new total time.
3. Use the new fractions for the next generation.

**Check 12.** A trip is 30 miles on the highway at 60 mph and 5 miles in the city at 15 mph. A turbo makes the highway speed twice as high. What is F? What is the overall speedup?

### 2.13 The "Are you prepared?" questions

Slides 6 to 8 ask questions and give no answers. The answers below are derived. (Not in the slides.)

**Question 1** [s6]: "Going from a 3-stage to 5-stage pipeline usually..." Select one answer for each term of the Iron Law.

- Clock cycle time: **A, it decreases.** Each stage does less work. The longest stage sets the cycle time (L02 s12).
- Instructions completed per cycle: **D, it decreases.** More stages are between the fetch of a branch and its comparison, and between a load and the instruction that uses its value. The pipeline waits or wastes more cycles (L02 s15). For 3 to 5 stages this effect is small.
- Instructions to complete the program: **I, approximately the same.** The ISA and the program do not change. The number of stages is microarchitecture.

**Question 2** [s7]: "When we power on the system, the first load instruction the processor executes will be..." Answer: **a cache miss.** At power-on the cache holds no valid data. Assumption: the data cache is separate from the instruction cache, so the instruction fetches did not bring in the block.

**Question 3** [s7]: "We are encrypting a large file with RSA using a 2048-bit key. Half-way through the file, the loads that get parts of the key are..." Answer: **mostly cache hits.** The key is 2048 bits = 256 bytes. The program uses it again and again (temporal locality), so it stays in the cache. This does not depend on the data in the file.

**Question 4** [s8]: the code examines the lines of one set from the last line (`setEnd - 1`) to the first line (`theSet`).

```c
line **l = setEnd - 1;
while (l >= theSet) {
    if ((*l)->getTag() == tag) { lineHit = l; break; }
    if (!(*l)->isValid())      lineToReplace = l;   // an invalid line always becomes the candidate
    else if (!lineToReplace)   lineToReplace = l;   // a valid line becomes the candidate only if there is none
    l--;
}
```

Answer: **the policy is "an invalid line first. If there is no invalid line, the LRU line".** Reasons:

- The first line that the loop examines is the last line of the set. If it is valid, it becomes the candidate. Assumption: the last line of the set is the least recently used line.
- A valid line that comes later cannot replace the candidate.
- An invalid line that comes later always replaces the candidate. If there are two or more invalid lines, the code selects the invalid line that is nearest to the start of the set.

**Check 13.** A 4-way set has valid lines in positions 0 and 3 and invalid lines in positions 1 and 2. Position 3 is `setEnd - 1`. The lookup is a miss. Which position does the code of slide 8 select?

## 3. Worked examples (exam style)

### Example A: Amdahl's Law with three parts

An old processor spends 40% of its time on video decoding, 40% on network processing and 20% on other work. A new processor does video decoding 8 times as fast, network processing 4 times as fast, and all other work 2 times as fast. What is the overall speedup?

1. Check the fractions: 0.4 + 0.4 + 0.2 = 1.0. They are fractions of the old time.
2. Divide each fraction by its speedup: 0.4 / 8 = 0.05. 0.4 / 4 = 0.10. 0.2 / 2 = 0.10.
3. Add: new time = 0.05 + 0.10 + 0.10 = 0.25 of the old time.
4. Speedup = 1 / 0.25 = **4**.

Points to see:

- No part has S = 1 here. "All other work" also becomes faster. Do not write (1 − F) for it without the division.
- The result is not the average of 8, 4 and 2. It is also not 0.4 × 8 + 0.4 × 4 + 0.2 × 2 = 5.2. You must add **times**, not speedups.
- "Other work" (S = 2) is 20% of the old time but 0.10 / 0.25 = 40% of the new time. The part with the smallest speedup becomes more important.

### Example B: the Iron Law with two processors

Processor P1 has a clock rate of 3 GHz. Processor P2 has a new ISA and a clock rate of 4 GHz. For the same program, the P2 code has 25% fewer memory instructions and 10% more ALU instructions. The CPI of each class is the same on the two processors: ALU 1, memory 5, other 2. On P1 the program executes 20 billion ALU instructions, 8 billion memory instructions and 12 billion other instructions.

**Step 1: time on P1.**

| Class | IC (billions) | CPI | Cycles (billions) |
|---|---|---|---|
| ALU | 20 | 1 | 20 |
| Memory | 8 | 5 | 40 |
| Other | 12 | 2 | 24 |
| Total | 40 | | 84 |

Time = 84 billion cycles / 3 GHz = **28 s**.

**Step 2: instruction counts on P2.** ALU = 20 × 1.10 = 22. Memory = 8 × 0.75 = 6. Other = 12 (no change).

**Step 3: time on P2.** Cycles = 22 × 1 + 6 × 5 + 12 × 2 = 22 + 30 + 24 = 76 billion. Time = 76 / 4 = **19 s**.

**Step 4: speedup** = old time / new time = 28 / 19 = **1.47**.

Points to see:

- "25% fewer" means × 0.75. "10% more" means × 1.10. A class that the statement does not name does not change.
- All three terms of the Iron Law can change at the same time. Calculate each time fully. Then divide.
- Do not calculate the speedup from the clock rates only (4 / 3 = 1.33) or from the cycle counts only (84 / 76 = 1.11). The speedup is the product: 1.33 × 1.11 = 1.47.

### Example C: fraction of what?

In a program, 25% of the executed instructions are loads. A load has a CPI of 5. All other instructions have a CPI of 1. A new cache makes loads 2.5 times as fast (CPI 2). What is the overall speedup?

1. Find the fraction of the **time**, not of the instructions. For each instruction on average: loads use 0.25 × 5 = 1.25 cycles. Others use 0.75 × 1 = 0.75 cycles. Total = 2.0 cycles.
2. F = 1.25 / 2.0 = 0.625. Loads are 25% of the instructions but 62.5% of the time.
3. Speedup = 1 / ((1 − 0.625) + 0.625 / 2.5) = 1 / (0.375 + 0.25) = **1.6**.
4. Check with the Iron Law: old average CPI = 2.0. New average CPI = 0.25 × 2 + 0.75 = 1.25. Speedup = 2.0 / 1.25 = 1.6. The two methods agree.

The trap: F = 0.25 gives 1 / (0.75 + 0.25 / 2.5) = 1.18. That is wrong.

### Example D: diminishing returns

Generation 1 of a chip spends 60% of its time in part G. Each new generation makes part G 3 times as fast. Nothing else changes.

1. Generation 2 over generation 1: speedup = 1 / (0.4 + 0.6 / 3) = 1 / 0.6 = **1.67**.
2. New fraction of G in generation 2: G uses 0.2. The total is 0.6. F = 0.2 / 0.6 = 1/3.
3. Generation 3 over generation 2: speedup = 1 / (2/3 + (1/3) / 3) = 1 / 0.778 = **1.29**.
4. Generation 3 over generation 1: 1 / (0.4 + 0.6 / 9) = **2.14**. Check: 1.67 × 1.29 = 2.14.
5. Limit: if G takes no time, the speedup over generation 1 is 1 / 0.4 = 2.5.

The same S = 3 gives 1.67 the first time and 1.29 the second time. The fraction that you improve becomes smaller each time.

### Example E: cost of a working die

A wafer costs $2,000. Design 1 has 80 dies on a wafer, and 12 of them have defects. Design 2 adds a feature. It has 60 dies on a wafer, and 15 of them have defects.

- Design 1: working dies = 80 − 12 = 68. Yield = 68 / 80 = 85%. Cost = 2000 / 68 = **$29.41**.
- Design 2: working dies = 60 − 15 = 45. Yield = 45 / 60 = 75%. Cost = 2000 / 45 = **$44.44**.
- The feature makes the die 44.44 / 29.41 = 1.51 times as expensive. The costs of testing, package and cooling can also increase. [s18]

### Example F: which mean?

| Program | Time on X | Time on Y | Speedup of X over Y | Speedup of Y over X |
|---|---|---|---|---|
| A | 4 s | 2 s | 0.5 | 2 |
| B | 20 s | 40 s | 2 | 0.5 |

- Arithmetic mean of times: X = 12 s, Y = 21 s. By this measure, X is 21 / 12 = 1.75 times faster. Program B has the most weight, because it runs for the longest time.
- Arithmetic mean of speedups: X over Y = (0.5 + 2) / 2 = 1.25. Y over X = (2 + 0.5) / 2 = 1.25. The two results contradict each other.
- Geometric mean of speedups: X over Y = (0.5 × 2)^(1/2) = 1. Y over X = 1. The results are consistent.

The three measures give three different statements. Say which mean you use.

## 4. Common mistakes

- You use the fraction of instructions (or of distance) as F in Amdahl's Law. F is a fraction of the old execution time.
- You use the old fractions for a second improvement. After an improvement, calculate the fractions again.
- You multiply fractions by speedups (0.5 × 10 + ...). Divide: F / S.
- You forget a part. All fractions must add to 1. A part with no change has S = 1. "Everything else is twice as fast" has S = 2.
- You write new time / old time for the speedup. Speedup = old time / new time. A speedup of an improvement is larger than 1.
- You read "reduces by 25%" as × 0.25. It is × 0.75.
- You compare two processors by the clock rate only, or by the instruction count only. Calculate the full time for each.
- You multiply by the frequency. Time = cycles × cycle time = cycles / frequency.
- You mix units: instructions in billions and frequency in MHz. Convert first.
- You calculate the cost per die with all dies. Use the working dies: dies × yield.
- You average IPC values with the arithmetic mean. Convert to CPI first.
- You average speedups or normalized times with the arithmetic mean. Use the geometric mean.
- You say that throughput = 1 / latency. That is true only if there is no overlap.

## 5. Summary sheet

```
CPU time = IC × CPI × cycle time = IC × CPI / f = IC / (IPC × f)
CPU time = (sum of IC_i × CPI_i) × cycle time          average CPI = sum of (fraction_i × CPI_i)
time [s] = (billions of cycles) / (GHz)                cycle time = 1 / f     2 GHz = 0.5 ns

speedup = old time / new time      "X is n times faster than Y": n = time_Y / time_X
Amdahl: speedup = 1 / ((1 − F) + F / S)      F = fraction of OLD TIME      limit = 1 / (1 − F)
many parts: speedup = 1 / (sum of F_i / S_i)           all F_i add to 1
time fraction of class i = (IC_i × CPI_i) / (sum of IC_j × CPI_j)
chain of generations: calculate the fractions again after each step. Overall = product of the steps.

working dies = dies per wafer × yield        cost per working die = wafer cost / working dies
throughput > 1 / latency when work overlaps

arithmetic mean: for times (weights long programs)
geometric mean = (x_1 × ... × x_N)^(1/N): for speedups and normalized times
harmonic mean = N / (sum of 1/x_i): for IPC (= 1 / average CPI)
```

| Iron Law term | Changed by |
|---|---|
| instruction count | ISA, compiler |
| CPI | organization (microarchitecture), ISA |
| cycle time | hardware technology, organization |

## 6. Answers to the checks

1. Microarchitecture. No. The program does not see the microarchitecture. [s13]
2. 10 years = 5 doublings. 2^5 = 32.
3. Working dies = 120 × 0.75 = 90. Cost = 3000 / 90 = $33.33.
4. Latency = 8 hours per car. Throughput = 60 / 10 = 6 cars per hour. Cars on the line = 8 × 6 = 48.
5. Real applications get only a small part of the peak (5% to 58% on the slide), and the part is different for each machine and each application. [s21]
6. 12 × 1.5 = 18 billion cycles. 18 / 4 = 4.5 s.
7. Average CPI = 0.6 × 1 + 0.4 × 3 = 1.8. Cycles = 18 billion. Time = 18 / 2 = 9 s.
8. 30 / 12 = 2.5.
9. Arithmetic mean = (4 + 0.25) / 2 = 2.125. Geometric mean = (4 × 0.25)^(1/2) = 1.
10. CPI values are 1 and 1/3. Average CPI = 0.667. Average IPC = 1 / 0.667 = 1.5. The arithmetic mean (2) is wrong.
11. 1 / (0.4 + 0.6 / 3) = 1 / 0.6 = 1.67.
12. Highway time = 30 / 60 = 0.5 h. City time = 5 / 15 = 0.333 h. F = 0.5 / 0.833 = 0.6. Speedup = 1 / (0.4 + 0.6 / 2) = 1.43. Check: new time = 0.25 + 0.333 = 0.583 h, and 0.833 / 0.583 = 1.43.
13. Position 1. The loop goes 3, 2, 1, 0. Position 3 is valid and becomes the candidate. Position 2 is invalid and replaces it. Position 1 is invalid and replaces it. Position 0 is valid and does not replace it.

## 7. Notes for the tutor

- This is a refresher lesson. The learner did these calculations on the midterm. Do not teach sections 2.1 to 2.5 slowly. Ask the checks. Continue if the answers are correct.
- Spend most time on: Example A (Amdahl with three parts), Example B (Iron Law with two processors), Example C (fraction of what) and Example D (diminishing returns). These are the exam types.
- For each Amdahl problem, make the learner say first: "fraction of what?" and "do the fractions add to 1?".
- For each Iron Law problem, make the learner write a table with IC, CPI and cycles for each class and for each processor.
- The calculations for slide 27, the car analogy (slides 36 and 38) and the "Are you prepared?" slides (6 to 8) are derived. The slides give no results for them. Tell the learner this.
- Slide 27 has percentages that add to 90%. Use it to teach the habit "add the percentages first".
- Sections 2.9 and 2.10 (means) have no sample-exam problem. Teach the rule and one example. Do not spend more than 10 minutes.
- Skip slides 1 to 5 (administration).
- After the lesson, send the learner to `problems/P01-metrics.md`. Part B problems B1 to B4 are the most important.
