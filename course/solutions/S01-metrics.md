# S01 - Intro, Trends and Metrics: solutions

Numeric answers checked with a script: A3, A4, A5, A6, A7, A8, A10, B1, B2, B3, B4, B5, C1, C2

> Problems: `problems/P01-metrics.md`. Lesson: `lessons/L01-metrics.md`. Slide references are to Lecture 01.

## Part A

**A1.** CPU time = instruction count × CPI × clock cycle time. [s24]

- Instruction count: ISA, compiler technology.
- CPI: organization, ISA.
- Clock cycle time: hardware technology, organization.

**A2.** **False.** The time also depends on the CPI and on the cycle time. A program with fewer instructions can have a higher CPI or run on a slower clock. [s24]

**A3.** (a) 1 / (3 × 10^9) s = **0.333 ns** (333 ps). (b) 1 / (250 × 10^−12 s) = **4 GHz**. [s25]

**A4.** Latency = **4 hours** per item. Throughput = 60 / 6 = **10 items per hour**. Items on the line = 4 h × 10 items/h = **40**. Throughput (10 per hour) is larger than 1 / latency (0.25 per hour) because the work overlaps. [s20]

**A5.** Yield = 1 − 0.20 = **80%**. Working dies = 250 × 0.8 = 200. Cost = 5000 / 200 = **$25**. [s17]

**A6.** (a) 1 / (0.75 + 0.25 / 5) = 1 / 0.80 = **1.25**. (b) 1 / 0.75 = **1.33**. [s34]

**A7.** **False.**

- Enhancement 1: 1 / (0.9 + 0.1 / 100) = 1 / 0.901 = 1.11.
- Enhancement 2: 1 / (0.2 + 0.8 / 2) = 1 / 0.6 = 1.67.

Enhancement 2 is better. Make the common case fast. [s35]

**A8.** Convert to CPI: 1 / 0.5 = 2 and 1 / 2 = 0.5. Average CPI = (2 + 0.5) / 2 = 1.25. Average IPC = 1 / 1.25 = **0.8**. The arithmetic mean (1.25) is wrong because time is in proportion to CPI, not to IPC. The arithmetic mean of IPC is not equal to 1 / (average CPI). Use the harmonic mean. [s33]

**A9.** (a) microarchitecture. (b) ISA. (c) microarchitecture. (d) ISA. (e) microarchitecture. [s13]

**A10.** n = execution time of Y / execution time of X. 3 = 60 / time of X. Time of X = **20 s**. [s28]

## Part B

### B1. Speedup

The fractions are fractions of the old time. They add to 1: 0.60 + 0.25 + 0.15 = 1.00.

**A)**

1. Divide each fraction by its speedup: 0.60 / 8 = 0.075. 0.25 / 5 = 0.050. 0.15 / 1.5 = 0.100.
2. Add: new time = 0.075 + 0.050 + 0.100 = 0.225 of the old time.
3. Speedup = 1 / 0.225 = **4.44**.

**B)** Only the encoding changes. Speedup = 1 / (0.40 + 0.60 / 8) = 1 / 0.475 = **2.11**.

**C)** If the encoding takes no time, the new time is 0.40 of the old time. Largest speedup = 1 / 0.40 = **2.5**.

**D)** Divide the new time of each part by the new total (0.225).

| Part | Fraction of the new time |
|---|---|
| Video encoding | 0.075 / 0.225 = **33.3%** |
| Disk input and output | 0.050 / 0.225 = **22.2%** |
| Other work | 0.100 / 0.225 = **44.4%** |

The part with the smallest speedup is now the largest part.

### B2. Performance

**A)** Buzz 1.

| Class | IC (billions) | CPI | Cycles (billions) |
|---|---|---|---|
| ALU | 30 | 1 | 30 |
| Memory | 20 | 4 | 80 |
| Other | 10 | 2 | 20 |
| Total | 60 | | 130 |

Time = 130 billion cycles / 2 GHz = **65 s**.

**B)** Buzz 2.

1. ALU = 30 × 1.20 = 36 billion. Memory = 20 × 0.60 = 12 billion. Other = 10 billion (no change).
2. Cycles = 36 × 1 + 12 × 4 + 10 × 2 = 36 + 48 + 20 = 104 billion.
3. Time = 104 / 2.5 = **41.6 s**.

**C)** Speedup = 65 / 41.6 = **1.56** (1.5625).

**D)**

1. Cycles = 36 × 1 + 12 × 5 + 10 × 2 = 36 + 60 + 20 = 116 billion.
2. Time = 116 / 2.5 = **46.4 s**.
3. Speedup = 65 / 46.4 = **1.40**.

### B3. Fraction of what?

**A)** FP instructions = 0.2 × 40 = 8 billion. Other instructions = 32 billion. Cycles = 8 × 6 + 32 × 1.5 = 48 + 48 = 96 billion. Time = 96 / 2 = **48 s**.

**B)** FP cycles / all cycles = 48 / 96 = **0.5 (50%)**. FP is 20% of the instructions but 50% of the time.

**C)** F = 0.5 (fraction of the old time). S = 3. Speedup = 1 / (0.5 + 0.5 / 3) = 1 / 0.667 = **1.5**.

**D)** New cycles = 8 × 2 + 32 × 1.5 = 16 + 48 = 64 billion. New time = 64 / 2 = **32 s**. Speedup = 48 / 32 = **1.5**. Yes, it agrees with part C.

**E)** 1 / (0.8 + 0.2 / 3) = 1 / 0.867 = **1.15**. The error: 0.2 is a fraction of the instruction count. Amdahl's Law needs the fraction of the old execution time. [s34, "fraction of what?"]

### B4. Diminishing returns

**A)** Speedup = 1 / (0.2 + 0.8 / 4) = 1 / 0.4 = **2.5**.

**B)** On generation 2, NN uses 0.8 / 4 = 0.2 and other work uses 0.2 (in units of the generation 1 time). Fraction = 0.2 / 0.4 = **0.5 (50%)**.

**C)** The old system is now generation 2. F = 0.5. S = 4. Speedup = 1 / (0.5 + 0.5 / 4) = 1 / 0.625 = **1.6**.

**D)** Method 1: multiply the steps. 2.5 × 1.6 = **4**. Method 2: from generation 1, NN is 4 × 4 = 16 times as fast. Speedup = 1 / (0.2 + 0.8 / 16) = 1 / 0.25 = **4**.

**E)** If NN takes no time, the speedup is 1 / 0.2 = **5**.

**F)** After each generation, NN is a smaller fraction of the execution time (80%, then 50%, then 20%). The same speedup of 4 applies to a smaller fraction, so the overall speedup is smaller (2.5, then 1.6, then 1.18). Other work does not change and becomes the limit. This is diminishing returns. [s38, s39]

### B5. Means

**A)** X: (2 + 30 + 10) / 3 = **14 s**. Y: (10 + 10 + 40) / 3 = **20 s**. By this measure **X is faster, by a factor of 20 / 14 = 1.43**.

**B)** Speedup of X over Y = time on Y / time on X. A: 10 / 2 = 5. B: 10 / 30 = 0.333. C: 40 / 10 = 4. Arithmetic mean = (5 + 0.333 + 4) / 3 = **3.11**.

**C)** Speedup of Y over X = time on X / time on Y. A: 0.2. B: 3. C: 0.25. Arithmetic mean = (0.2 + 3 + 0.25) / 3 = **1.15**.

The problem: B says that X is 3.11 times faster than Y. C says that Y is 1.15 times faster than X. The two statements contradict each other. The arithmetic mean of speedups depends on the reference machine. Also, 3.11 is not the 1.43 of part A: a speedup from arithmetic means of times is not the same as the arithmetic mean of speedups. [s31]

**D)** X over Y: (5 × 0.333 × 4)^(1/3) = 6.667^(1/3) = **1.88**. Y over X: (0.2 × 3 × 0.25)^(1/3) = 0.15^(1/3) = **0.53**. Product = **1**. The geometric mean is consistent for each reference machine. [s31]

**E)** Convert each IPC to CPI: 1 / 0.5 = 2. 1 / 1.5 = 0.667. 1 / 3 = 0.333.

| Quantity | Value |
|---|---|
| Average CPI | (2 + 0.667 + 0.333) / 3 = **1.0** |
| Correct average IPC (harmonic mean) | 1 / 1.0 = **1.0** |
| Arithmetic mean of the IPC values (not correct) | (0.5 + 1.5 + 3) / 3 = **1.67** |
| Total time for the three programs | 18 billion instructions × 1.0 / 3 GHz = **6 s** |

Check of the total time: 6 × 2 / 3 = 4 s. 6 × 0.667 / 3 = 1.33 s. 6 × 0.333 / 3 = 0.67 s. Sum = 6 s. The wrong IPC (1.67) gives 18 / 1.67 / 3 = 3.6 s, which is not the real time. [s33]

## Part C

### C1. Two improvements, a target and a faster clock

**A)**

1. Cycles for each average instruction: ALU 0.50 × 1 = 0.5. Memory 0.25 × 4 = 1.0. Branch 0.25 × 2 = 0.5. Average CPI = 2.0.
2. Time = 40 × 2.0 / 2.5 = **32 s**.
3. Time fractions: ALU 0.5 / 2.0 = **25%**. Memory 1.0 / 2.0 = **50%**. Branch 0.5 / 2.0 = **25%**.

**B)**

- Option 1: new CPI = 0.5 + 0.25 × 2 + 0.5 = 1.5. Speedup = 2.0 / 1.5 = **1.33**.
- Option 2: new CPI = 0.5 + 1.0 + 0.25 × 1 = 1.75. Speedup = 2.0 / 1.75 = **1.14**.
- Together: new CPI = 0.5 + 0.5 + 0.25 = 1.25. Speedup = 2.0 / 1.25 = **1.6**.
- Product of the single speedups = 1.33 × 1.14 = 1.52. **It is not equal to 1.6.**

Explanation: after option 1, the branches are a larger fraction of the time (0.5 / 1.5 = 33%, not 25%). Thus option 2 gives more after option 1 than it gives alone: 1 / (0.667 + 0.333 / 2) = 1.2, and 1.33 × 1.2 = 1.6. The fractions change after each improvement. [s38]

**C)**

(i) **No.** Memory is 50% of the time. The limit is 1 / (1 − 0.5) = 2, and only a memory CPI of 0 gives it. A real memory CPI is larger than 0, so the speedup is always smaller than 2.

(ii) Speedup 1.6 needs an average CPI of 2.0 / 1.6 = 1.25. ALU and branch use 1.0. Memory can use 0.25 = 0.25 × CPI. **Memory CPI = 1.** Check with Amdahl's Law: S = 4, speedup = 1 / (0.5 + 0.5 / 4) = 1.6.

**D)**

1. New average CPI = 0.5 + 0.25 × 5 + 0.5 = 2.25.
2. New time = 40 × 2.25 / 3.125 = **28.8 s**.
3. Speedup = 32 / 28.8 = **1.11**.

The clock rate increases by a factor of 1.25. The speedup is only 1.11, because the CPI increases from 2.0 to 2.25. The Iron Law terms are not independent: a faster clock can increase the CPI. [s24]

### C2. Cost, yield and price-performance

**A)**

- P: working dies = 400 × 0.90 = 360. Cost = 6000 / 360 = **$16.67**.
- Q: working dies = 256 × 0.75 = 192. Cost = 6000 / 192 = **$31.25**.

**B)** Let the performance of P be 1. Then the performance of Q is 1.5.

- P: 1 / 16.67 = 0.060 per dollar.
- Q: 1.5 / 31.25 = 0.048 per dollar.

**P gives more performance for each dollar, by a factor of 0.060 / 0.048 = 1.25.** Q is 1.5 times faster but 1.875 times more expensive.

**C)** Die testing (the test must show that the feature works), the package (larger, possibly more pins), and cooling (a better heat sink if the chip uses more power). [s18]

**D)**

- P: (40 − 16.67) × 1,000,000 = **$23.33 million**.
- Q: (70 − 31.25) × 300,000 = **$11.63 million** ($11,625,000).

**P gives more profit.** Q has more profit for each chip ($38.75 against $23.33), but it sells fewer chips. This is the same conclusion as the turbo car. [s37]
