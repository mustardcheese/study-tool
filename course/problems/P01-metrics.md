# P01 - Intro, Trends and Metrics: practice problems
> Solutions: `solutions/S01-metrics.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

## Part A: quick checks (about 1-2 minutes each)

A1. Write the Iron Law. For each of the three terms, name what can change it (ISA, compiler technology, organization, hardware technology).

A2. True or false, with a reason: "A program that executes fewer instructions always runs in less time."

A3. (a) What is the cycle time of a 3 GHz clock? (b) What is the frequency of a clock with a cycle time of 250 ps?

A4. An assembly line makes one item in 4 hours. One item leaves the line each 6 minutes. Give the latency and the throughput. How many items are on the line at one time?

A5. A wafer costs $5,000 and holds 250 dies. 20% of the dies have defects. What is the yield? What is the cost of one working die?

A6. An enhancement makes 25% of the execution time 5 times faster. (a) What is the overall speedup? (b) What is the overall speedup if that part takes no time at all?

A7. True or false, with a calculation: "Enhancement 1 makes 10% of the execution time 100 times faster. Enhancement 2 makes 80% of the execution time 2 times faster. Enhancement 1 is better."

A8. Two programs have the same instruction count. Program 1 runs with an IPC of 0.5. Program 2 runs with an IPC of 2. What is the correct average IPC? Why is (0.5 + 2) / 2 wrong?

A9. For each item, write "ISA" or "microarchitecture": (a) pipelining, (b) the number of registers that an instruction can name, (c) a cache, (d) a new multiply-add instruction, (e) branch prediction.

A10. Machine X is 3 times faster than machine Y on a program. Y runs the program in 60 s. How long does X take? Write the ratio that defines "n times faster".

## Part B: exam-style problems

### B1. [10 points, 8 minutes] Speedup

A film student edits video on an old workstation. A profile of the render job shows that the old workstation spends

- 60% of its time on video encoding,
- 25% of its time on disk input and output,
- 15% of its time on all other work.

A new workstation has

- an encoder unit that does video encoding 8 times as fast as the old workstation,
- a solid-state disk that does disk input and output 5 times as fast,
- a better processor that does all other work 1.5 times as fast.

A) [5 points] What is the overall speedup of the new workstation over the old workstation for this job?

B) [2 points] The student can afford only the encoder unit. Disk and other work stay at the old speed. What is the overall speedup?

C) [1 point] With only an encoder unit, what is the largest overall speedup that any encoder unit can give?

D) [2 points] On the new workstation of part A, what fraction of the render time does each of the three parts use?

| Part | Fraction of the new time |
|---|---|
| Video encoding | |
| Disk input and output | |
| Other work | |

### B2. [20 points, 15 minutes] Performance

A company replaces its old processor, Buzz 1, with a new processor, Buzz 2. Buzz 2 has a new ISA with more addressing modes, which

- reduces the number of memory (load/store) instructions by 40%,
- while it increases the number of simple ALU instructions by 20%.

Buzz 1 has a clock frequency of 2 GHz. Buzz 2 has a clock frequency of 2.5 GHz.

The two processors have the same average CPI for each type of instruction:

- 1 CPI for simple ALU instructions,
- 4 CPI for memory instructions,
- 2 CPI for all other instructions.

A simulation program, on Buzz 1, executes 30 billion simple ALU instructions, 20 billion memory instructions and 10 billion other instructions.

A) [5 points] How long does the program run on Buzz 1?

B) [7 points] How long does the program run on Buzz 2?

C) [3 points] What is the speedup of Buzz 2 over Buzz 1 for this program?

D) [5 points] Measurements show that the faster clock of Buzz 2 has a cost: a memory instruction has a CPI of 5 on Buzz 2, not 4. All other values stay as given. How long does the program run on Buzz 2 now, and what is the speedup over Buzz 1?

### B3. [12 points, 10 minutes] Fraction of what?

A program executes 40 billion instructions on a 2 GHz processor.

- 20% of the instructions are floating-point (FP) instructions. An FP instruction has a CPI of 6.
- 80% of the instructions are other instructions. They have an average CPI of 1.5.

A new FP unit makes each FP instruction 3 times as fast (CPI of 2). Nothing else changes.

A) [3 points] How long does the program run on the old processor?

B) [3 points] What fraction of the old execution time do the FP instructions use?

C) [3 points] Use Amdahl's Law to calculate the overall speedup. Show F and S.

D) [2 points] Calculate the new execution time with the Iron Law, and calculate the speedup from the two times. Does it agree with part C?

E) [1 point] A student uses F = 0.2 in Amdahl's Law. What result does the student get, and what is the error?

### B4. [12 points, 10 minutes] Diminishing returns

Generation 1 of a phone processor spends 80% of its time on neural-network (NN) computation and 20% on other work. Each new generation makes NN computation 4 times as fast as the generation before it. Other work does not change.

A) [2 points] What is the speedup of generation 2 over generation 1?

B) [2 points] On generation 2, what fraction of the execution time is NN computation?

C) [3 points] What is the speedup of generation 3 over generation 2?

D) [2 points] What is the speedup of generation 3 over generation 1? Show two methods.

E) [1 point] What is the largest possible speedup over generation 1, for any number of generations?

F) [2 points] The NN speedup is 4 in each generation. Explain why the overall speedup is smaller in each generation. Explain:

### B5. [15 points, 12 minutes] Means

Two machines, X and Y, run three benchmark programs. The table gives the execution times.

| Program | Time on X | Time on Y |
|---|---|---|
| A | 2 s | 10 s |
| B | 30 s | 10 s |
| C | 10 s | 40 s |

A) [2 points] Calculate the arithmetic mean of the execution times for each machine. By this measure, which machine is faster, and by what factor?

B) [3 points] Calculate the speedup of X over Y for each program. Calculate the arithmetic mean of these three speedups.

C) [3 points] Calculate the speedup of Y over X for each program. Calculate the arithmetic mean of these three speedups. What is the problem when you put the results of B and C together?

D) [3 points] Calculate the geometric mean of the speedups of X over Y, and the geometric mean of the speedups of Y over X. What is their product?

E) [4 points] A different experiment: a 3 GHz processor runs three programs. Each program executes 6 billion instructions. The IPC values are 0.5, 1.5 and 3.0.

| Quantity | Value |
|---|---|
| Average CPI | |
| Correct average IPC (harmonic mean) | |
| Arithmetic mean of the IPC values (not correct) | |
| Total time for the three programs | |

## Part C: challenge

### C1. [20 points] Two improvements, a target and a faster clock

A program executes 40 billion instructions on a 2.5 GHz processor. The instruction mix is:

| Class | Fraction of instructions | CPI |
|---|---|---|
| ALU | 50% | 1 |
| Memory | 25% | 4 |
| Branch | 25% | 2 |

A) What is the execution time? What fraction of the execution time does each class use?

B) Option 1 is a better cache. It changes the memory CPI from 4 to 2. Option 2 is a better branch predictor. It changes the branch CPI from 2 to 1. Calculate the speedup of option 1 alone, of option 2 alone, and of the two options together. Is the speedup of the two together equal to the product of the two single speedups? Explain.

C) The team can change only the memory CPI. (i) Can the overall speedup be 2? (ii) What memory CPI gives an overall speedup of 1.6?

D) Option 3 increases the clock rate from 2.5 GHz to 3.125 GHz. The memory latency in nanoseconds does not change, so the memory CPI becomes 5. The ALU CPI and the branch CPI stay the same. What is the speedup of option 3 over the original processor? Compare it with the increase of the clock rate.

### C2. [15 points] Cost, yield and price-performance

A wafer costs $6,000.

- Design P has a small die. A wafer holds 400 dies. The yield is 90%.
- Design Q adds a large accelerator. A wafer holds 256 dies. The yield is 75%.

On the target benchmark, Q is 1.5 times faster than P.

A) What is the cost of one working die for each design?

B) Which design gives more performance for each dollar of die cost, and by what factor?

C) Name three other costs that can increase when a feature makes the die larger.

D) P sells for $40. Q sells for $70. Marketing expects to sell 1,000,000 chips of P, or 300,000 chips of Q. Count only the die cost. Which design gives more profit?
