# P02 - Pipelining Review: practice problems
> Solutions: `solutions/S02-pipelining.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

## Part A: quick checks (about 1-2 minutes each)

A1. Name the five pipeline stages in order. For each stage, name one hardware unit that is in it.

A2. True or false, with a reason: "Pipelining decreases the latency of one instruction."

A3. What sets the clock cycle time of (a) the one-cycle design and (b) the pipelined design?

A4. A design has four stages with times 2 ns, 3 ns, 1 ns and 2 ns. Give the cycle time of the 1-stage design, the cycle time of the 4-stage pipeline, the instruction latency of the pipeline, and the speedup due to pipelining.

A5. A 5-stage pipeline has a speedup of 3.42 over the 1-cycle design, not 5. Give two reasons why a real speedup is smaller than the number of stages.

A6. (a) How many cycles does the simple datapath with microcode need for a NOP? (b) What is the CPI of the one-cycle design for most instructions? (c) A 5-stage pipeline runs 100 instructions with no dependences. How many cycles does it need, with the warm-up period?

A7. Name the two kinds of instruction dependence that cause problems in a pipeline with many stages. Give one sentence for each.

A8. What is a latch in a pipeline? How many latches does the 5-stage pipeline of the slides have between its stages?

## Part B: exam-style problems

### B1. [10 points, 8 minutes] Stage times

A processor has these stage times:

| Stage | IF | ID | EX | MEM | WB |
|---|---|---|---|---|---|
| Time | 0.8 ns | 0.5 ns | 1.0 ns | 1.4 ns | 0.3 ns |

Ignore the latch delay.

A) [4 points] Complete the table.

| Design | Cycle time | Number of cycles for one instruction | Instruction latency |
|---|---|---|---|
| 1-stage | | | |
| 5-stage | | | |

B) [3 points] What is the speedup due to pipelining? The ideal speedup is 5. Why is the result smaller? Explain:

C) [3 points] A designer can make one stage 0.4 ns faster. (i) The designer selects MEM. What is the new cycle time of the pipeline, and by what factor does the throughput of the pipeline increase? (ii) What is the new cycle time if the designer selects IF and not MEM? Explain:

### B2. [12 points, 10 minutes] More stages and the latch delay

The logic of a processor has a total delay of 6.0 ns. The 1-stage design has a cycle time of 6.0 ns. A designer can divide the logic into N stages of equal length. Each latch adds 0.2 ns to the cycle time of a pipelined design. Thus:

```
cycle time of the N-stage pipeline = 6.0 ns / N + 0.2 ns
```

Assume that there are no dependences: the pipeline completes one instruction in each cycle.

A) [5 points] Complete the table. The speedup is over the 1-stage design.

| N | Cycle time | Speedup | Latency of one instruction |
|---|---|---|---|
| 3 | | | |
| 5 | | | |
| 10 | | | |
| 30 | | | |

B) [2 points] What is the limit of the speedup when N becomes very large?

C) [2 points] How does the latency of one instruction change when N increases? Explain:

D) [3 points] This analysis assumes one completed instruction in each cycle. Which term of the Iron Law does it ignore? Why does that term become worse when N increases? Explain:

### B3. [10 points, 8 minutes] Dependences in a deep pipeline

A processor has a 24-stage pipeline. An instruction that is fetched in cycle 1 is in stage 1 in cycle 1, in stage 2 in cycle 2, and so on. The processor fetches one instruction in each cycle.

- A conditional branch executes its comparison in stage 18. The outcome is ready at the end of that cycle.
- A load (`LW`) gets its value from memory in stage 20. The value is ready at the end of that cycle.
- An `ADD` needs its operands in stage 12.

A) [3 points] A conditional branch is fetched in cycle 1. In which cycles does the processor fetch instructions when it does not know the outcome of the branch? How many instructions is that?

B) [3 points] The processor executes this code. For how many cycles must the ADD wait?

```
LW  R1,0(R2)
ADD R3,R1,R4
```

C) [2 points] Now there is one independent instruction between the two. For how many cycles must the ADD wait?

```
LW  R1,0(R2)
SUB R6,R7,R8
ADD R3,R1,R4
```

D) [2 points] The clock of this processor is very fast. Why do the results of A and B decrease the benefit of the fast clock? Explain:

## Part C: challenge

### C1. [15 points] Is the deeper pipeline faster?

Two pipelined processors run the same program with the same ISA. 20% of the instructions are conditional branches. Assume this simple model: the processors do not predict branches. After each branch is fetched, the processor fetches nothing until the branch decision is final. If the decision is final in stage B, each branch costs B − 1 additional cycles. There are no other waits.

| Processor | Stages | Cycle time | Branch decision is final in stage |
|---|---|---|---|
| Short | 5 | 1.2 ns | 3 |
| Deep | 15 | 0.5 ns | 9 |

A) Calculate the CPI and the average time for each instruction, for each processor. What is the speedup of Deep over Short? Compare it with the ratio of the clock frequencies.

B) A branch predictor is added to Deep only. For a branch that the predictor predicts correctly, the cost is 0 additional cycles. For each other branch, the cost stays 8 cycles. What fraction of the branches must the predictor predict correctly, so that Deep is 2 times as fast as Short (Short as in part A)?

C) What is the speedup of Deep over Short (Short as in part A) if the predictor is always correct?
