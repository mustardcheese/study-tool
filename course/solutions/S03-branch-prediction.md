# S03 - Branch Prediction and Predication: solutions
> Problems: `problems/P03-branch-prediction.md`. Rules: `01-CONVENTIONS.md`, section 3.

Numeric answers checked with a script: A4, A5, A6, A8, A10, B1, B2, B3, B4, B5, B6, B7, C1, C2. The predictor traces agree with `predict()` in `checkers.py`. That function gives the instructor answers 6, 3 and 2 for Sample Midterm P3.

How to read the tables:

- For a local history predictor, `C[N]` is the counter for "previous outcome N". `C[TN]` is the counter for "T, then N" (the older outcome is on the left). The selected counter is in bold.
- "Counter before" is the state that makes the prediction.

## Part A

**A1.** Method: the decision is final in stage B. The processor does not know what to fetch for B − 1 cycles. [s2]

**9 − 1 = 8 cycles.** About 20% of the instructions are branches. A 4-way processor fetches 4 instructions in each cycle, so it sees a branch in almost every cycle. It does one cycle of work and then stalls for about 8 cycles. [s2]

**A2.** The two parts are the **direction** (taken or not taken) and the **target** (the address if taken). [s4]

- (a) Conditional branch: the direction is difficult. The target is easy to calculate.
- (b) Function call: nothing is difficult. The direction is known (always taken) and the target is easy to calculate.
- (c) Function return: the target is difficult. The direction is known.

**A3.** BTFNT = **backward taken, forward not-taken**. A backward branch is usually a loop branch, and a loop usually has many iterations, so "taken" is correct most of the time. "Always taken" is wrong for the forward branches that are usually not taken. BTFNT predicts them correctly. [s6]

**A4.** Method: states 2 and 3 predict T. N subtracts 1, T adds 1.

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 2 | T | N | **no** | 1 |
| 2 | 1 | N | N | yes | 0 |
| 3 | 0 | N | T | **no** | 1 |

**Predictions T, N, N. Final state 1. Two mispredictions.**

**A5.** Method: useful instructions = (instructions for each branch) × (1 + (1 − m) + (1 − m)^2 + ...) = (instructions for each branch) / m. [s14]

- m = 5%: 6 / 0.05 = **120 instructions**.
- m = 2.5%: 6 / 0.025 = **240 instructions**. Half the misprediction rate gives two times the instructions.

**A6.** **False.** For the pattern T, T, N, N:

- 1-bit predictor: it is wrong when the outcome changes. That is at the first T and at the first N: 2 mispredictions in each occurrence.
- 2-bit counter (start state 0), second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | N | T | **no** | 2 |
| 3 | 2 | T | N | **no** | 1 |
| 4 | 1 | N | N | yes | 0 |

The 2-bit counter has 3 mispredictions in each occurrence. It needs two equal outcomes to change its prediction, and the pattern changes after each two outcomes. **The 2-bit counter is worse here (3 against 2).**

**A7.** 2^3 = **8 counters**. After the start, the 3-bit history is T N T (the next outcome is N) or N T N (the next outcome is T). The branch uses **2 counters**. [s17]

**A8.** Method: state 1 has the most significant bit 0, so Pred0 is selected. [s22]

**The final prediction is N. It is wrong.** Pred0 is wrong and Pred1 is correct, so the meta-counter increments: **new state 2**.

**A9.** A function can be called from many places. The BTB gives one target for the return instruction, for example the last one. If the last call came from a different place, the target is wrong. [s28]

A RAS **pushes the return address on a call**. It **pops the predicted return address when a return is decoded**. [s29]

**A10.** `CMOV R1, R2, R3` means R1 = R3 ? R2 : R1. R3 is zero, so R1 does not change: **R1 = 5**. The instruction has three sources (R2, R3 and the old value of R1). A normal instruction has two. The register file must supply three values. [s36]

## Part B

### B1

Pattern: N, N, T, T, N, T, T, N.

**A) 1-bit predictor.**

1. Run the first occurrence. The bit at the end is the last outcome: N = 0.
2. Run the second occurrence.

| Branch | Bit before | Prediction | Outcome | Correct? | Bit after |
|---|---|---|---|---|---|
| 1 | 0 | N | N | yes | 0 |
| 2 | 0 | N | N | yes | 0 |
| 3 | 0 | N | T | **no** | 1 |
| 4 | 1 | T | T | yes | 1 |
| 5 | 1 | T | N | **no** | 0 |
| 6 | 0 | N | T | **no** | 1 |
| 7 | 1 | T | T | yes | 1 |
| 8 | 1 | T | N | **no** | 0 |

Fast method: count the outcomes that are different from the previous outcome. Branch 1 (N) follows the N at the end of the pattern: equal. The changes are at branches 3, 5, 6 and 8.

**Answer: 4 mispredictions.**

**B) 2-bit counter.**

1. First occurrence, from state 0: the states before the eight branches are 0, 0, 0, 1, 2, 1, 2, 3. The N at the end moves the counter from 3 to 2. The first occurrence ends in **state 2**.
2. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 2 | T | N | **no** | 1 |
| 2 | 1 | N | N | yes | 0 |
| 3 | 0 | N | T | **no** | 1 |
| 4 | 1 | N | T | **no** | 2 |
| 5 | 2 | T | N | **no** | 1 |
| 6 | 1 | N | T | **no** | 2 |
| 7 | 2 | T | T | yes | 3 |
| 8 | 3 | T | N | **no** | 2 |

**Answer: 6 mispredictions of 8. The misprediction rate is 75%.**

Note: the second occurrence does not start in state 0. Its first branch is mispredicted. In the first occurrence that branch was correct.

**C) Local history, 1 bit.** First occurrence (training):

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **0** | 0 | N | N | yes | C[N] = 0 |
| 2 | N | **0** | 0 | N | N | yes | C[N] = 0 |
| 3 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 4 | T | 1 | **0** | N | T | **no** | C[T] = 1 |
| 5 | T | 1 | **1** | N | N | yes | C[T] = 0 |
| 6 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 7 | T | 2 | **0** | N | T | **no** | C[T] = 1 |
| 8 | T | 2 | **1** | N | N | yes | C[T] = 0 |

The first occurrence ends with `C[N]` = 2, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **2** | 0 | T | N | **no** | C[N] = 1 |
| 2 | N | **1** | 0 | N | N | yes | C[N] = 0 |
| 3 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 4 | T | 1 | **0** | N | T | **no** | C[T] = 1 |
| 5 | T | 1 | **1** | N | N | yes | C[T] = 0 |
| 6 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 7 | T | 2 | **0** | N | T | **no** | C[T] = 1 |
| 8 | T | 2 | **1** | N | N | yes | C[T] = 0 |

**Answer: 5 mispredictions of 8. The misprediction rate is 62.5%.**

Why one history bit is bad here: after an N, the next outcome is N two times and T two times. After a T, the next outcome is T two times and N two times. The previous outcome gives no information, and the two counters have no stable value.

### B2

Pattern: T, T, N, T, N, N.

**A) 1-bit predictor.** The first occurrence ends with the bit = 0 (last outcome N). Second occurrence:

| Branch | Bit before | Prediction | Outcome | Correct? | Bit after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | T | T | yes | 1 |
| 3 | 1 | T | N | **no** | 0 |
| 4 | 0 | N | T | **no** | 1 |
| 5 | 1 | T | N | **no** | 0 |
| 6 | 0 | N | N | yes | 0 |

**Answer: 4 mispredictions of 6. The misprediction rate is 66.7%.**

**B) 2-bit counter, start state 0.** First occurrence: the states before the six branches are 0, 1, 2, 1, 2, 1. The last N moves the counter to **state 0**. The second occurrence is the same as the first:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | N | T | **no** | 2 |
| 3 | 2 | T | N | **no** | 1 |
| 4 | 1 | N | T | **no** | 2 |
| 5 | 2 | T | N | **no** | 1 |
| 6 | 1 | N | N | yes | 0 |

**Answer: 5 mispredictions of 6. The misprediction rate is 83.3%.**

**C) Local history, 1 bit.** First occurrence (training):

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 2 | T | 1 | **0** | N | T | **no** | C[T] = 1 |
| 3 | T | 1 | **1** | N | N | yes | C[T] = 0 |
| 4 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 5 | T | 2 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **2** | 0 | T | N | **no** | C[N] = 1 |

The first occurrence ends with `C[N]` = 1, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 2 | T | 2 | **0** | N | T | **no** | C[T] = 1 |
| 3 | T | 2 | **1** | N | N | yes | C[T] = 0 |
| 4 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 5 | T | 3 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **3** | 0 | T | N | **no** | C[N] = 2 |

**Answer: 3 mispredictions of 6. The misprediction rate is 50%.**

**D) 2-bit counter, start state 3.** First occurrence from state 3: the states before the six branches are 3, 3, 3, 2, 3, 2. The last N moves the counter to **state 1**. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 1 | N | T | **no** | 2 |
| 2 | 2 | T | T | yes | 3 |
| 3 | 3 | T | N | **no** | 2 |
| 4 | 2 | T | T | yes | 3 |
| 5 | 3 | T | N | **no** | 2 |
| 6 | 2 | T | N | **no** | 1 |

**Answer: 4 mispredictions.** The start state changes the result (5 with start state 0). Read the start state in the problem statement.

### B3

Pattern: T, N, N, T, N, T, N, N.

**A) 1-bit history.** First occurrence (training):

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 2 | T | 1 | **0** | N | N | yes | C[T] = 0 |
| 3 | N | **1** | 0 | N | N | yes | C[N] = 0 |
| 4 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 5 | T | 1 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 7 | T | 2 | **0** | N | N | yes | C[T] = 0 |
| 8 | N | **2** | 0 | T | N | **no** | C[N] = 1 |

The first occurrence ends with `C[N]` = 1, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 2 | T | 2 | **0** | N | N | yes | C[T] = 0 |
| 3 | N | **2** | 0 | T | N | **no** | C[N] = 1 |
| 4 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 5 | T | 2 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 7 | T | 3 | **0** | N | N | yes | C[T] = 0 |
| 8 | N | **3** | 0 | T | N | **no** | C[N] = 2 |

**Answer: 4 mispredictions.**

**B) 2-bit history.** First occurrence (training). The start history is NN:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NN | **0** | 0 | 0 | 0 | N | T | **no** | C[NN] = 1 |
| 2 | NT | 1 | **0** | 0 | 0 | N | N | yes | C[NT] = 0 |
| 3 | TN | 1 | 0 | **0** | 0 | N | N | yes | C[TN] = 0 |
| 4 | NN | **1** | 0 | 0 | 0 | N | T | **no** | C[NN] = 2 |
| 5 | NT | 2 | **0** | 0 | 0 | N | N | yes | C[NT] = 0 |
| 6 | TN | 2 | 0 | **0** | 0 | N | T | **no** | C[TN] = 1 |
| 7 | NT | 2 | **0** | 1 | 0 | N | N | yes | C[NT] = 0 |
| 8 | TN | 2 | 0 | **1** | 0 | N | N | yes | C[TN] = 0 |

The first occurrence ends with `C[NN]` = 2, `C[NT]` = 0, `C[TN]` = 0, `C[TT]` = 0, history = NN. Second occurrence:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NN | **2** | 0 | 0 | 0 | T | T | yes | C[NN] = 3 |
| 2 | NT | 3 | **0** | 0 | 0 | N | N | yes | C[NT] = 0 |
| 3 | TN | 3 | 0 | **0** | 0 | N | N | yes | C[TN] = 0 |
| 4 | NN | **3** | 0 | 0 | 0 | T | T | yes | C[NN] = 3 |
| 5 | NT | 3 | **0** | 0 | 0 | N | N | yes | C[NT] = 0 |
| 6 | TN | 3 | 0 | **0** | 0 | N | T | **no** | C[TN] = 1 |
| 7 | NT | 3 | **0** | 1 | 0 | N | N | yes | C[NT] = 0 |
| 8 | TN | 3 | 0 | **1** | 0 | N | N | yes | C[TN] = 0 |

For the table of the problem: "Selected counter and its value" is the bold cell of each row.

**Answer: 1 misprediction (branch 6).**

**C)** Write each 2-bit history and the outcome that follows it:

- NN is followed by T (branches 1 and 4). Always T.
- NT is followed by N (branches 2, 5 and 7). Always N.
- TN is followed by N (branch 3), by **T (branch 6)**, and by N (branch 8).

The history TN has two different next outcomes. The counter `C[TN]` gets N, T, N in each occurrence. It stays at 0 or 1 and predicts N. **Branch 6 is mispredicted in each occurrence.** A longer history is necessary to separate the three TN cases.

### B4

Pattern: T, T, T, N.

**A) 1-bit predictor.** The bit is 0 after the first occurrence. Second occurrence:

| Branch | Bit before | Prediction | Outcome | Correct? | Bit after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | T | T | yes | 1 |
| 3 | 1 | T | T | yes | 1 |
| 4 | 1 | T | N | **no** | 0 |

**Answer: 2 mispredictions** (the first T and the N). This is the "two mispredictions for each anomaly" rule of slide 9.

**B) 2-bit counter.** First occurrence from state 0: the states before the four branches are 0, 1, 2, 3. The N moves the counter to **state 2**. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 2 | T | T | yes | 3 |
| 2 | 3 | T | T | yes | 3 |
| 3 | 3 | T | T | yes | 3 |
| 4 | 3 | T | N | **no** | 2 |

**Answer: 1 misprediction** (the N only).

**C) Local history, 2 bits.** First occurrence (training). The start history is NN:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NN | **0** | 0 | 0 | 0 | N | T | **no** | C[NN] = 1 |
| 2 | NT | 1 | **0** | 0 | 0 | N | T | **no** | C[NT] = 1 |
| 3 | TT | 1 | 1 | 0 | **0** | N | T | **no** | C[TT] = 1 |
| 4 | TT | 1 | 1 | 0 | **1** | N | N | yes | C[TT] = 0 |

The first occurrence ends with `C[NN]` = 1, `C[NT]` = 1, `C[TN]` = 0, `C[TT]` = 0, history = TN. Second occurrence:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | TN | 1 | 1 | **0** | 0 | N | T | **no** | C[TN] = 1 |
| 2 | NT | 1 | **1** | 1 | 0 | N | T | **no** | C[NT] = 2 |
| 3 | TT | 1 | 2 | 1 | **0** | N | T | **no** | C[TT] = 1 |
| 4 | TT | 1 | 2 | 1 | **1** | N | N | yes | C[TT] = 0 |

**Answer: 3 mispredictions.**

The predictor is not trained. Each counter that it uses is still in state 0 or 1. In the second occurrence it is worse than the 2-bit counter. Number of mispredictions in the occurrences 1, 2, 3, 4: 3, 3, 2, 1. After that it stays at 1.

**D) 3 history bits.**

- With 2 bits, the history TT is followed by T (branch 3) and by N (branch 4). One counter cannot predict both. One misprediction stays in each occurrence.
- With 3 bits, the histories and their next outcomes are: TTT → N, TTN → T, TNT → T, NTT → T. Each history has one next outcome. After training there are no mispredictions.

Check with the script: with 3 history bits the mispredictions in the occurrences 1, 2, 3, 4 are 3, 3, 2, 0.

**Answer: 3 bits (8 counters; the branch uses 4 of them).**

### B5

**A)**

| Branch | P0 | P1 | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | T | N | 1 | P0 | T | N | **no** | 2 |
| 2 | T | T | 2 | P1 | T | T | yes | 2 |
| 3 | T | N | 2 | P1 | N | N | yes | 3 |
| 4 | N | N | 3 | P1 | N | N | yes | 3 |
| 5 | T | T | 3 | P1 | T | T | yes | 3 |
| 6 | T | N | 3 | P1 | N | N | yes | 3 |
| 7 | N | N | 3 | P1 | N | T | **no** | 3 |
| 8 | T | T | 3 | P1 | T | T | yes | 3 |

Method for each row:

1. Meta before: 0 or 1 selects P0. 2 or 3 selects P1.
2. The final prediction is the prediction of the selected predictor.
3. Compare P0 and P1 with the outcome. Only P1 correct: add 1. Only P0 correct: subtract 1. Other cases: no change.

**B)** **Tournament: 2 mispredictions** (branches 1 and 7). **P0 alone: 4** (branches 1, 3, 6, 7). **P1 alone: 1** (branch 7).

**C)** The meta-counter starts in state 1, so it selects P0 for branch 1. P0 is wrong there. The meta-counter needs this one event (P0 wrong, P1 correct) to move to state 2 and select P1. That event is a misprediction that P1 alone does not have.

At branch 7 both predictors are wrong. The meta-counter changes only when exactly one predictor is correct. Also, it is in state 3 and cannot increment. [s22]

### B6

**A)** The processor reads the BTB in the **IF stage**. The input is the **address (PC) of the instruction that the processor fetches now**. The fetch stage needs a new address in each cycle. The decode stage gives the target one cycle too late, and for an indirect branch the target is known only after EX. Before decode, the processor does not know that the instruction is a branch. [s25, s26]

**B)** The return address of a call is the call address + 4. Events of one pass, with the BTB and the RAS of part C:

| Event | Actual target | BTB prediction | BTB correct? | RAS prediction | RAS correct? | RAS after the event (top is on the right) |
|---|---|---|---|---|---|---|
| CALL at 0x1000 | | | | | | 0x1004 |
| RET at 0x2008 | 0x1004 | 0x3004 | **no** | 0x1004 | yes | empty |
| CALL at 0x1010 | | | | | | 0x1014 |
| RET at 0x2008 | 0x1014 | 0x1004 | **no** | 0x1014 | yes | empty |
| CALL at 0x1020 | | | | | | 0x1024 |
| CALL at 0x3000 | | | | | | 0x1024, 0x3004 |
| RET at 0x2008 | 0x3004 | 0x1014 | **no** | 0x3004 | yes | 0x1024 |
| RET at 0x3008 | 0x1024 | 0x1024 | yes | 0x1024 | yes | empty |

The BTB entry for the return at 0x2008 always holds the target of the previous execution of that return. That was a different call each time.

**Answer: the BTB mispredicts 3 of the 4 returns.** Only the return of `g` at 0x3008 is correct. `g` has one call site, so its return target is always 0x1024.

**C)** See the two RAS columns in the table of part B. The largest number of entries in use is 2, so a RAS with 4 entries does not overflow.

**Answer: the RAS mispredicts 0 returns.**

**D)** With 1 entry:

| Event | Actual target | BTB prediction | BTB correct? | RAS prediction | RAS correct? | RAS after the event (top is on the right) |
|---|---|---|---|---|---|---|
| CALL at 0x1000 | | | | | | 0x1004 |
| RET at 0x2008 | 0x1004 | 0x3004 | **no** | 0x1004 | yes | empty |
| CALL at 0x1010 | | | | | | 0x1014 |
| RET at 0x2008 | 0x1014 | 0x1004 | **no** | 0x1014 | yes | empty |
| CALL at 0x1020 | | | | | | 0x1024 |
| CALL at 0x3000 | | | | | | 0x3004 |
| RET at 0x2008 | 0x3004 | 0x1014 | **no** | 0x3004 | yes | empty |
| RET at 0x3008 | 0x1024 | 0x1024 | yes | none | **no** | empty |

`CALL g` pushes 0x1024. `CALL f` at 0x3000 finds the RAS full and replaces 0x1024 with 0x3004. The return of `f` pops 0x3004: correct. The return of `g` finds the RAS empty.

**Answer: 1 return is mispredicted, the return of `g` at 0x3008.** The three returns of `f` are correct.

Note: the size limit and the rule for a full RAS are not in the slides. Slide 29 says only that a small RAS is accurate. (Not in the slides.)

### B7

Find the condition of each side first. `BEQZ R1, else` jumps to `else` when R1 is zero. Thus ADD and SUB execute when **R1 != 0**. ADDI executes when **R1 == 0**.

**A) CMOV code.**

1. Calculate each new value in a free register.
2. Move each value to its register with the condition of its side.

```
ADD   R6, R2, R5
SUB   R7, R3, R5
ADDI  R8, R4, 1
CMOV  R2, R6, R1      ; R1 != 0: R2 = R2 + R5
CMOV  R3, R7, R1      ; R1 != 0: R3 = R3 - R5
CMOVN R4, R8, R1      ; R1 == 0: R4 = R4 + 1
```

**B) Fully predicated code.**

```
CMP.EQZ P1, P2, R1    ; P1 = (R1 == 0), P2 = (R1 != 0)
(P2) ADD  R2, R2, R5
(P2) SUB  R3, R3, R5
(P1) ADDI R4, R4, 1
```

Note: slide 38 puts P1 on the first instruction after the branch. That does not agree with the branch code of the slide. Use the definition of the predicates.

**C)**

| Version | R1 == 0 | R1 != 0 |
|---|---|---|
| Branch code | **2** (BEQZ, ADDI) | **4** (BEQZ, ADD, SUB, B) |
| CMOV code | **6** | **6** |
| Predicated code | **4** | **4** |

The code with no branch always executes all its instructions. This is the "guaranteed resource waste" of slide 41.

**D)** R1 = 0, so the predicate P2 = (R1 != 0) is false. **The divide must look like a NOP. The processor must not raise the divide-by-zero exception, and R3 must not change.** [s39]

A script checked that the three versions give the same R2, R3 and R4 for R1 = 0, R1 = 5 and R1 = −3.

## Part C

### C1

Pattern: T, T, N, T, N.

**A)**

(1) 1-bit predictor. The bit is 0 after the first occurrence. Second occurrence:

| Branch | Bit before | Prediction | Outcome | Correct? | Bit after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | T | T | yes | 1 |
| 3 | 1 | T | N | **no** | 0 |
| 4 | 0 | N | T | **no** | 1 |
| 5 | 1 | T | N | **no** | 0 |

**4 mispredictions.**

(2) 2-bit counter. First occurrence from state 0: the states before the five branches are 0, 1, 2, 1, 2. The last N moves the counter to state 1. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 1 | N | T | **no** | 2 |
| 2 | 2 | T | T | yes | 3 |
| 3 | 3 | T | N | **no** | 2 |
| 4 | 2 | T | T | yes | 3 |
| 5 | 3 | T | N | **no** | 2 |

**3 mispredictions.** (From the third occurrence the number is 2. The second occurrence still has one warm-up error.)

(3) Local history, 1 bit. The first occurrence has 3 mispredictions and ends with `C[N]` = 2, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 2 | T | 3 | **0** | N | T | **no** | C[T] = 1 |
| 3 | T | 3 | **1** | N | N | yes | C[T] = 0 |
| 4 | N | **3** | 0 | T | T | yes | C[N] = 3 |
| 5 | T | 3 | **0** | N | N | yes | C[T] = 0 |

**1 misprediction.**

**B)** **Branch 2** (the second T). After an N, the next outcome is always T (branches 1 and 4), so `C[N]` goes to 3 and is always correct. After a T, the next outcome is T one time (branch 2) and N two times (branches 3 and 5). `C[T]` stays at 0 or 1 and predicts N. Branch 2 is the one T after a T.

**C) 4 history bits.** Method: write each k-bit history that occurs and the outcome that follows it. The pattern is predictable if no history has two different next outcomes.

| k | Histories and next outcomes | Result |
|---|---|---|
| 1 | T → T (branch 2), T → N (branches 3, 5) | not sufficient |
| 2 | NT → T (branch 2), NT → N (branch 5) | not sufficient |
| 3 | TNT → T (branch 2), TNT → N (branch 5) | not sufficient |
| 4 | NTNT → T, TNTT → N, NTTN → T, TTNT → N, TNTN → T | sufficient |

Why 3 is not sufficient: the three outcomes before branch 2 are T, N, T (branches 4, 5, 1). The three outcomes before branch 5 are also T, N, T (branches 2, 3, 4). Branch 2 is T and branch 5 is N.

Check with the script: the number of mispredictions in each occurrence after training is 1, 1, 1 and 0 for k = 1, 2, 3 and 4. With k = 4 the occurrences 1, 2, 3, 4 have 3, 3, 2, 0 mispredictions.

(Not in the slides. Slide 15 asks the question and does not give the answer.)

**D)** 2^4 = **16 counters**. The trained predictor uses **5** of them, one for each of the five histories in the table.

### C2

Pattern: N, T, N, T, N, T, T, N.

**A) P0 (2-bit counter).** First occurrence from state 0: the states before the eight branches are 0, 0, 1, 0, 1, 0, 1, 2. The last N moves the counter to **state 1**. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 1 | N | N | yes | 0 |
| 2 | 0 | N | T | **no** | 1 |
| 3 | 1 | N | N | yes | 0 |
| 4 | 0 | N | T | **no** | 1 |
| 5 | 1 | N | N | yes | 0 |
| 6 | 0 | N | T | **no** | 1 |
| 7 | 1 | N | T | **no** | 2 |
| 8 | 2 | T | N | **no** | 1 |

**P0 predicts N, N, N, N, N, N, N, T.** It has 5 mispredictions alone.

**B) P1 (local history, 1 bit).** First occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **0** | 0 | N | N | yes | C[N] = 0 |
| 2 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 3 | T | 1 | **0** | N | N | yes | C[T] = 0 |
| 4 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 5 | T | 2 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 7 | T | 3 | **0** | N | T | **no** | C[T] = 1 |
| 8 | T | 3 | **1** | N | N | yes | C[T] = 0 |

P1 starts the second occurrence with `C[N]` = 3, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **3** | 0 | T | N | **no** | C[N] = 2 |
| 2 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 3 | T | 3 | **0** | N | N | yes | C[T] = 0 |
| 4 | N | **3** | 0 | T | T | yes | C[N] = 3 |
| 5 | T | 3 | **0** | N | N | yes | C[T] = 0 |
| 6 | N | **3** | 0 | T | T | yes | C[N] = 3 |
| 7 | T | 3 | **0** | N | T | **no** | C[T] = 1 |
| 8 | T | 3 | **1** | N | N | yes | C[T] = 0 |

**P1 predicts T, T, N, T, N, T, N, N.** It has 2 mispredictions alone (branches 1 and 7).

**C) Meta-counter.** First occurrence (the predictions of P0 and P1 come from the first-occurrence traces):

| Branch | P0 | P1 | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | N | N | 0 | P0 | N | N | yes | 0 |
| 2 | N | N | 0 | P0 | N | T | **no** | 0 |
| 3 | N | N | 0 | P0 | N | N | yes | 0 |
| 4 | N | N | 0 | P0 | N | T | **no** | 0 |
| 5 | N | N | 0 | P0 | N | N | yes | 0 |
| 6 | N | T | 0 | P0 | N | T | **no** | 1 |
| 7 | N | N | 1 | P0 | N | T | **no** | 1 |
| 8 | T | N | 1 | P0 | T | N | **no** | 2 |

Second occurrence:

| Branch | P0 | P1 | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | N | T | 2 | P1 | T | N | **no** | 1 |
| 2 | N | T | 1 | P0 | N | T | **no** | 2 |
| 3 | N | N | 2 | P1 | N | N | yes | 2 |
| 4 | N | T | 2 | P1 | T | T | yes | 3 |
| 5 | N | N | 3 | P1 | N | N | yes | 3 |
| 6 | N | T | 3 | P1 | T | T | yes | 3 |
| 7 | N | N | 3 | P1 | N | T | **no** | 3 |
| 8 | T | N | 3 | P1 | N | N | yes | 3 |

**Answer: 3 mispredictions in the second occurrence** (branches 1, 2 and 7).

**D)** Second occurrence: P0 alone has 5 mispredictions. P1 alone has 2. The tournament predictor has 3. It is between the two. At branch 1, the selected P1 is wrong and P0 is correct, so the meta-counter goes back to 1. At branch 2 it then selects P0, and P0 is wrong.

Third occurrence: the meta-counter starts in state 3. Branch 1 moves it to 2, and P1 stays selected. The tournament predictor makes the same predictions as P1: **2 mispredictions** (branches 1 and 7).

| Branch | P0 | P1 | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | N | T | 3 | P1 | T | N | **no** | 2 |
| 2 | N | T | 2 | P1 | T | T | yes | 3 |
| 3 | N | N | 3 | P1 | N | N | yes | 3 |
| 4 | N | T | 3 | P1 | T | T | yes | 3 |
| 5 | N | N | 3 | P1 | N | N | yes | 3 |
| 6 | N | T | 3 | P1 | T | T | yes | 3 |
| 7 | N | N | 3 | P1 | N | T | **no** | 3 |
| 8 | T | N | 3 | P1 | N | N | yes | 3 |

Note: the rule "both predictors update on each branch" is the usual one. (Not in the slides.)
