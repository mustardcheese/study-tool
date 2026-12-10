# L03 - Branch Prediction and Predication

> **Source:** Lecture 3 slides, "Branch Prediction". Slide references look like `[s12]`.
> **Exam weight: high.** Sample Midterm P3 (15 points) is a predictor trace: one repeating pattern, three predictors, count the mispredictions in the second occurrence.
> **Rules for predictor traces:** `01-CONVENTIONS.md`, section 3.
> **Before this lesson:** L02 (pipelining).
> **This is a refresher lesson.** You studied this topic for the midterm. The explanations are short. The worked examples in section 3 are the important part.

## 1. What you must be able to do

1. Trace a 1-bit predictor, a 2-bit counter and a local-history predictor on a repeating pattern. Count the mispredictions in a given occurrence of the pattern.
2. Explain why a processor must predict branches, and what it predicts (direction and target).
3. Give the static prediction rules and their accuracy.
4. Explain local history, global history and tournament predictors. Update a meta-counter.
5. Explain the branch target buffer (BTB) and the return address stack (RAS).
6. Convert an if-then-else to CMOV code and to fully predicated code. Give the benefits and the costs.

## 2. The ideas, one step at a time

### 2.1 Why the processor must predict

The processor wants a pipeline that is full of useful instructions. Branches make this difficult. [s2]

- About 20% of all instructions are branches.
- A long pipeline makes the branch decision final in stage B. For B − 1 cycles the processor does not know what to fetch.
- A 4-way processor fetches 4 instructions in each cycle. It sees a branch in almost every cycle.
- Without prediction, the processor does one cycle of work and then stalls for about B cycles.

The solution is **branch prediction**: the processor guesses the result of the branch and continues on the guessed path. [s3]

1. The processor predicts the branch.
2. It fetches and decodes the instructions on the predicted path.
3. It can wait to execute them until the branch is resolved (option 1). Or it can execute them immediately (option 2). Option 2 is **speculation**.
4. If the prediction is wrong (a **misprediction**), the processor restarts the fetch from the correct path.

**Check 1.** A pipeline makes the branch decision final in stage 12. For how many cycles after the fetch of a branch does the processor not know what to fetch?

### 2.2 What the processor predicts: direction and target

A prediction has two parts. [s4]

- **Direction:** is the branch taken (T) or not taken (N)?
- **Target:** the address of the next instruction if the branch is taken.

| Type of instruction | Direction | Target |
|---|---|---|
| Direct jump, function call | known (always taken) | easy to calculate |
| Conditional branch (usually PC-relative) | **difficult to predict** | easy to calculate |
| Indirect jump, function return | known (always taken) | **difficult to predict** |

Most branches are conditional branches. Thus direction prediction is the largest topic. [s5]

- **Static prediction:** a fixed rule, or a compiler mark in the instruction. Example: `BEQL` means "branch if equal, likely".
- **Dynamic prediction:** the hardware predicts. It usually uses history. Example: predict the same direction as the last execution of this branch.

**Check 2.** For a function return, which part is difficult to predict: the direction or the target?

### 2.3 Static prediction

| Rule | Accuracy | Note |
|---|---|---|
| Always predict not-taken | 30% to 40% | easy to implement |
| Always predict taken | 60% to 70% | |
| **BTFNT** (backward taken, forward not-taken) | better | a backward branch is usually a loop branch, and a loop usually has many iterations |

Source: [s6].

A problem stays: the processor knows the target only after decode. Before decode, it does not know that the instruction is a branch. Section 2.10 gives the solution (the BTB).

**Check 3.** A loop has its conditional branch at the bottom. The branch goes back to the top. The loop runs 10 iterations, so the branch has 9 taken outcomes and then 1 not-taken outcome. What is the accuracy of BTFNT? What is the accuracy of "always not-taken"?

### 2.4 The 1-bit predictor

The predictor is a table of 2^K entries. Each entry has 1 bit. K bits of the branch address select the entry. [s7]

- Bit = 0: predict not-taken. Bit = 1: predict taken.
- The processor reads the table with the address only. It can do this before it fetches the instruction.
- When the branch is resolved, the processor writes the entry: 0 if not taken, 1 if taken.

Thus a 1-bit predictor predicts **the last outcome** of the branch.

Slide example: [s8, s10]

```
0xDC08: for (i = 0; i < 100000; i++) {
0xDC44:     if ((i % 10) == 0) tick();
0xDC50:     if ((i & 1) == 1)  odd();
        }
```

| Branch | Pattern | Mispredictions (1-bit) | Accuracy (1-bit) |
|---|---|---|---|
| 0xDC08 | T T T ... T N, then T again | 2 for each 100,000 | 99.998% |
| 0xDC44 | T T T T T T T T T N, repeat | 2 for each 10 | 80.0% |
| 0xDC50 | T N T N ..., repeat | 2 for each 2 | 0.0% |

A 1-bit predictor is wrong each time the outcome is different from the previous outcome. One N in a sequence of T gives **two** mispredictions: the N, and the T after it. [s9, s10]

Example of [s9]: a loop with 8 iterations has the pattern T T T T T T T N. The processor runs the loop many times. In each run, the first T is mispredicted (the previous outcome was N) and the N is mispredicted. The other 6 are correct.

**Check 4.** A branch has the repeating pattern T, T, T, T, N. What is the accuracy of a 1-bit predictor after the first occurrence?

### 2.5 The 2-bit counter (2bC)

A **2-bit saturating counter** has four states: 0, 1, 2, 3. [s11]

- States 0 and 1 predict not-taken. States 2 and 3 predict taken.
- A taken outcome adds 1. The maximum is 3.
- A not-taken outcome subtracts 1. The minimum is 0.

```
predict N | predict T
  0   1   |   2   3
  ---- T: +1 ---->
  <--- N: -1 -----
```

Result: one unusual outcome does not change the prediction of a counter in state 0 or 3. Two equal outcomes, one after the other, are necessary.

Slide example [s12]: the pattern is T T T ... T N T T ...

| Predictor | States | Mispredictions for the one N |
|---|---|---|
| 1-bit | 0 1 1 1 ... 1 1 **0** 1 1 | 2 (the N, and the next T) |
| 2-bit | 0 1 2 3 ... 3 3 **2** 3 3 | 1 (the N only) |

The 2-bit counter needs two branches to train from state 0 (states 0 and 1 predict N). This is the warm-up.

| Branch | 1-bit accuracy | 2-bit accuracy |
|---|---|---|
| 0xDC08 | 99.998% | 99.999% |
| 0xDC44 | 80.0% | 90% |
| 0xDC50 | 0.0% | 50% at best [s15] |

Trap: for the pattern T N T N, a 2-bit counter that starts in state 1 moves between states 1 and 2. Each prediction is wrong. A counter that starts in state 0, 2 or 3 gets 50%. The start state is important.

Slide 13 shows the misprediction rate for a set of benchmark programs (SPEC89). Three programs have 0% to 1%. Most have 5% to 12%. One (eqntott) has 18%. The slide title is "Still Not Good Enough".

**Check 5.** A 2-bit counter is in state 3. The next outcomes are N, N, T, T. Give the prediction and the new state for each branch. How many mispredictions are there?

### 2.6 Why a small improvement is important

An increase in accuracy from 98% to 99% decreases the misprediction rate from 2% to 1%. The number of mispredictions is half. [s14]

Model of the slide: 1 in 5 instructions is a branch. The misprediction rate is m. The number of useful instructions that the processor can fetch is:

```
5 × (1 + (1 − m) + (1 − m)^2 + ...) = 5 / m
m = 50%:  5 × (1 + 1/2 + 1/4 + ...) = 5 × 2 = 10
m = 25%:  5 × (1 + 3/4 + 9/16 + ...) = 5 × 4 = 20
```

If the misprediction rate is half, the number of useful instructions is two times larger. The processor can only find parallel work in the instructions that it has fetched (L04).

**Check 6.** 1 in 4 instructions is a branch. The misprediction rate is 10%. How many useful instructions can the processor fetch?

### 2.7 Local history predictors

The branch at 0xDC50 has the pattern T N T N. A 1-bit predictor and a 2-bit counter cannot predict it. But the pattern repeats, so it is predictable. The idea is **branch correlation**: the outcome of a branch is related to the previous outcomes. [s15]

A **local history predictor** records the last outcomes of **the same branch**. With 1 history bit, the entry of a branch has: [s16]

- 1 history bit: the previous outcome of this branch.
- 2 counters (2bC): one for "previous outcome = N", one for "previous outcome = T".

In this course material the counters have the names `C[N]` and `C[T]`. (The names are not in the slides. The slides use "counter if prev=0" and "counter if prev=1".)

The procedure for each branch (conventions, section 3):

1. Use the history to select one counter.
2. Read the prediction from that counter (0, 1: N. 2, 3: T).
3. When the outcome is known, update **that counter only**.
4. Shift the outcome into the history.

Slide example [s16]: an entry has history = T, `C[N]` = 3, `C[T]` = 0. After an N it predicts T. After a T it predicts N. It has learned the pattern T N T N. All predictions are correct.

With **k history bits**, the entry has 2^k counters. The last k outcomes select the counter. [s17]

Slide example [s17]: 3 history bits, 8 counters. The counters for the histories 000 to 111 are 1, 3, 1, 0, 3, 2, 0, 2. Thus: after 001 predict 1, after 011 predict 0, after 110 predict 0, after 100 predict 1. The entry has learned the pattern (0011)*.

How to see if k bits are sufficient: write each k-bit history that occurs in the pattern and the outcome that follows it. If each history always has the same next outcome, the trained predictor makes no mispredictions. If one history has two different next outcomes, its counter cannot be correct for both.

Slide 15 asks about the pattern (TTNTN)*. Problem C1 in `problems/P03-branch-prediction.md` gives the answer.

In this course material, a history is written with the oldest outcome on the left. `C[TN]` is the counter for "T, then N". The start history is all N (state 0).

**Check 7.** A local history predictor has 1 history bit. `C[N]` = 3, `C[T]` = 0, history = T. The next outcomes are N, T, N. How many mispredictions are there?

### 2.8 Global history

- **Local** history: predict branch A from the previous outcomes of branch A.
- **Global** history: predict branch Z from the outcomes of **all** the previous branches A, B, ..., Y. The history length limits how many previous branches the predictor records. [s18]

Global correlation exists because different branches test related conditions. [s19, s20]

- Opposite conditions: `if (p is parent)` and later `if (p is a child)`. The outcome of the second branch is always the opposite of the first.
- The same condition two times: the code tests for NULL before a function call, and the function tests for NULL again.
- Partial correlation: one branch tests `cond1`, a later branch tests `cond1 && cond2`. If `cond1` is false, the second condition is false.
- Multiple correlation: one branch tests `cond1`, a second tests `cond2`, a third tests `cond1 && cond2`. The first two outcomes always give the third.

**Check 8.** Branch X tests `a > 0`. Branch Y is later and tests `a > 0 && b > 0`. The variable `a` does not change between them. Which type of history helps to predict Y? In which case is Y fully predictable from X?

### 2.9 Tournament predictors

No predictor is the best for all branches. Some branches are almost constant. Some need global history. Some need local history. [s21]

A **tournament predictor** (also "hybrid predictor") has two predictors, Pred0 and Pred1, and a **meta-predictor**. The meta-predictor is a table of 2-bit or 3-bit counters. It predicts which predictor is better for this branch. [s22]

- If the most significant bit of the meta-counter is 0, use Pred0. If it is 1, use Pred1. For a 2-bit meta-counter: states 0 and 1 select Pred0, states 2 and 3 select Pred1.
- The update of the meta-counter depends on which predictor was correct:

| Pred0 | Pred1 | Meta-counter |
|---|---|---|
| wrong | wrong | no change |
| wrong | correct | increment (toward Pred1) |
| correct | wrong | decrement (toward Pred0) |
| correct | correct | no change |

The meta-counter saturates like a 2bC. The slides do not say if the two predictors train on each branch. This lesson uses the usual rule: **both predictors update on each branch**, selected or not. (Not in the slides.)

Common combinations: global history + local history. A 2bC for "easy" branches + a global predictor (gshare). Short history + long history. [s23]

Slide 24 shows the misprediction rate for three types as the predictor size increases: local 2-bit predictors about 7%, correlating predictors about 4%, tournament predictors about 3%.

**Check 9.** A 2-bit meta-counter is in state 2. Pred0 predicts T. Pred1 predicts N. The outcome is T. What is the final prediction? What is the new state of the meta-counter?

### 2.10 Target prediction: the branch target buffer (BTB)

The fetch stage (IF) needs a fetch address in **each** cycle. [s25]

- The processor needs the target one cycle after it fetches the branch.
- For an indirect branch, the target is known only after the EX stage. That is much too late.
- For an easy target, the processor must still decode the instruction and predict the direction in the ID stage. That is one cycle too late.

The **branch target buffer (BTB)** is a table that predicts the next fetch address. Its only input is the address of the instruction that the processor fetches now. [s26, s27]

1. In the IF stage, the processor looks up the PC in the BTB. At this time it does not know if the instruction is a branch.
2. If no entry matches, the instruction is predicted to be "not a branch". The processor fetches the next sequential instruction.
3. If an entry matches, the instruction is predicted to be a branch. The entry gives the direction (taken or not) and the predicted target. The processor uses the predicted PC as the next fetch address.

The direction prediction can be in a separate table (sections 2.4 to 2.9). [s26]

**Check 10.** The processor fetches an instruction. The BTB has no entry for its address. What does the processor fetch next?

### 2.11 The return address stack (RAS)

Function returns are frequent, but their target is difficult. [s28]

- The address is known only after the EX stage.
- The BTB predicts badly, because a function can be called from many places. The last target of the return is frequently not the next target.

But the return address is easy to predict in a different way. It is the address after the last call instruction from which the program has not returned. This is the behaviour of a stack. [s28]

The **return address stack (RAS)** works as follows: [s29]

1. A call pushes its return address on the RAS.
2. When the processor decodes a return, it pops the predicted return address from the RAS.

The prediction is accurate with a small RAS. The chart on slide 29 shows a misprediction rate near zero with 8 to 16 entries.

**Check 11.** A function `f` is called from address 0x4000 and from address 0x4020, in turn, many times. Instructions are 4 bytes. The BTB predicts the last target of the return. How many returns does the BTB mispredict? How many does a RAS mispredict?

### 2.12 Two real predictors

**Alpha 21264** [s30]: a hybrid predictor. It combines a local component and a global component with a meta-predictor.

- Local: a local history table (1,024 entries × 10 bits) selects a counter in the local prediction table (1,024 × 3 bits).
- Global: the path history selects a counter in the global prediction table (4,096 × 2 bits).
- Choice (the meta-predictor): 4,096 × 2 bits, also selected by the path history.

**Pentium-M** [s31-s33]: also a hybrid predictor, but the selection uses tags.

- Three components: bimodal, local, global. If the local predictor has a tag hit, its prediction replaces the bimodal prediction. If the global predictor has a tag hit, its prediction replaces that result.
- The local component has a loop predictor with the fields Count, Limit and Prediction. It predicts branches of the form (T^k N)* exactly.
- A special target predictor for indirect branches uses the instruction pointer and the global history. Indirect branches are frequent in object-oriented code (vtables).

**Check 12.** A loop branch has the pattern (T^30 N)*. Why does a 2-bit counter mispredict one time in each run of the loop, and which Pentium-M component does not?

### 2.13 Predication

Some branches are hard to predict. Example: `if (random() & 1) a++; else b++;`. No predictor gets 60% on this branch. The goal is more than 90%. Some branches that are not random are also difficult, mostly for simple predictors. [s34]

**Predication** does not guess. It does the work of both sides and keeps only the result that is necessary. This needs **conditional instructions**: instructions that write their result only if a condition is true. It is good for a short if-then-else. [s35]

**CMOV (conditional move)** is the simplest form. [s36]

- `CMOV R1, R2, R3` means `R1 = R3 ? R2 : R1`. If R3 is not zero, R1 gets R2. If R3 is zero, R1 keeps its value.
- It has three sources (R2, R3 and the old R1). The register file is more complex.
- `CMOVN` uses the opposite condition: the move occurs if the condition register is zero. (The slide uses CMOVN in the example and does not define it.)

```
if (cond) a++;         BEQZ R1, else            ADDI  R4, R2, 1
else      b++;         ADDI R2, R2, 1           ADDI  R5, R3, 1
                       B    end                 CMOV  R2, R4, R1
                 else: ADDI R3, R3, 1           CMOVN R3, R5, R1
                 end:
                       (hard to predict)        (no branches)
```

Problem of CMOV: the code uses more registers, and each value needs its own CMOV.

**Full predication** [s37]: each instruction can have a predicate.

- There are separate predicate registers, and separate instructions that set them.
- Each instruction needs more bits to name its predicate. An instruction has four operands: 2 sources, 1 predicate, 1 destination.
- The ISA must change. Intel Itanium uses full predication. x86 does not. TriMedia and SHARC also use it.

```
CMP.EQZ P1, P2, R1       ; P1 = (R1 == 0), P2 = (R1 != 0)
(P1) ADDI R2, R2, 1      ; IF P1 THEN ...
(P2) ADDI R3, R3, 1      ; IF P2 THEN ...
```

Note: this is the code as slide 38 prints it. It does not agree with the branch code on the same slide. `BEQZ R1, else` increments R2 when R1 is **not** zero. Thus the correct guards are `(P2) ADDI R2, R2, 1` and `(P1) ADDI R3, R3, 1`. In a problem, use the definition of the predicates, not the pattern of the slide.

**Exceptions** [s39]: if the predicate is false, the instruction must look like a NOP. A predicated divide must not show a divide-by-zero. A predicated load must not show a NULL reference or a page fault.

**If-conversion** is the change of an if-then-else to code with no branch, by predication. [s40]

| Benefits [s40] | Costs [s41] |
|---|---|
| A hard-to-predict control dependence becomes a normal data dependence | Resources are always wasted: the processor does both sides |
| No costly mispredictions. A misprediction costs power and performance | Only for small sequences |
| More scheduling flexibility: more compiler optimizations, better instruction scheduling | The ISA must support it |

Predication is useful if the condition can be calculated early. If the condition waits for a cache miss (example: `if (p->next == NULL)`), predication changes a control stall into a data stall. [s41]

Predict or predicate? It depends: [s42]

- Does the ISA support predication?
- What is the cost of a branch? It increases with the pipeline depth and the superscalar width.
- Performance or power?
- How many branches does the program have, and how hard are they to predict?

Pentium and Core predict. SHARC predicates. Itanium does both.

**Check 13.** `CMOV R4, R6, R1` executes with R1 = 0, R4 = 10, R6 = 20. What is R4 after the instruction? What is R4 after `CMOVN R4, R6, R1` with the same start values?

## 3. Worked examples (exam style)

### Example A: three predictors on one pattern

A branch has the repeating pattern **T, T, N, N, T, N, T, N**. All predictor state is 0 before the first occurrence. Count the mispredictions in the second occurrence (branches 9 to 16) for a 1-bit predictor, a 2-bit counter, and a local history predictor with 1 history bit.

Method for each predictor:

1. Run the first occurrence. Record only the state at its end.
2. Run the second occurrence with a table. Count the wrong predictions.

**1-bit predictor.** After the first occurrence the bit is 0 (the last outcome was N). Second occurrence:

| Branch | Bit before | Prediction | Outcome | Correct? | Bit after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | T | T | yes | 1 |
| 3 | 1 | T | N | **no** | 0 |
| 4 | 0 | N | N | yes | 0 |
| 5 | 0 | N | T | **no** | 1 |
| 6 | 1 | T | N | **no** | 0 |
| 7 | 0 | N | T | **no** | 1 |
| 8 | 1 | T | N | **no** | 0 |

Result: **6 mispredictions**. Fast method: count the positions where the outcome is different from the previous outcome. The previous outcome of branch 1 is the last outcome of the pattern.

**2-bit counter.** The first occurrence goes 0, 1, 2, 1, 0, 1, 0, 1, and ends in state 0. Second occurrence:

| Branch | Counter before | Prediction | Outcome | Correct? | Counter after |
|---|---|---|---|---|---|
| 1 | 0 | N | T | **no** | 1 |
| 2 | 1 | N | T | **no** | 2 |
| 3 | 2 | T | N | **no** | 1 |
| 4 | 1 | N | N | yes | 0 |
| 5 | 0 | N | T | **no** | 1 |
| 6 | 1 | N | N | yes | 0 |
| 7 | 0 | N | T | **no** | 1 |
| 8 | 1 | N | N | yes | 0 |

Result: **5 mispredictions** (62.5%). The counter stays in the states 0 to 2 and predicts N most of the time. All T outcomes are mispredicted, and one N.

**Local history, 1 bit.** First occurrence (training). The start history is N. The selected counter is in bold.

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 2 | T | 1 | **0** | N | T | **no** | C[T] = 1 |
| 3 | T | 1 | **1** | N | N | yes | C[T] = 0 |
| 4 | N | **1** | 0 | N | N | yes | C[N] = 0 |
| 5 | N | **0** | 0 | N | T | **no** | C[N] = 1 |
| 6 | T | 1 | **0** | N | N | yes | C[T] = 0 |
| 7 | N | **1** | 0 | N | T | **no** | C[N] = 2 |
| 8 | T | 2 | **0** | N | N | yes | C[T] = 0 |

The first occurrence has 4 mispredictions. It ends with `C[N]` = 2, `C[T]` = 0, history = N. Second occurrence:

| Branch | History | C[N] | C[T] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|
| 1 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 2 | T | 3 | **0** | N | T | **no** | C[T] = 1 |
| 3 | T | 3 | **1** | N | N | yes | C[T] = 0 |
| 4 | N | **3** | 0 | T | N | **no** | C[N] = 2 |
| 5 | N | **2** | 0 | T | T | yes | C[N] = 3 |
| 6 | T | 3 | **0** | N | N | yes | C[T] = 0 |
| 7 | N | **3** | 0 | T | T | yes | C[N] = 3 |
| 8 | T | 3 | **0** | N | N | yes | C[T] = 0 |

Result: **2 mispredictions** (25%).

Points to see:

- After a T, the next outcome is N three times and T one time. `C[T]` goes to 0 and predicts N. The one T after a T (branch 2) is mispredicted.
- After an N, the next outcome is T three times and N one time. `C[N]` goes to 3 and predicts T. The one N after an N (branch 4) is mispredicted.
- The history at branch 1 of the second occurrence is the last outcome of the first occurrence.
- Only the selected counter changes.

### Example B: two history bits, and "second occurrence" is not "steady state"

A branch has the repeating pattern **T, T, N, T, T, N**. A local history predictor has 2 history bits and four 2-bit counters. All state is 0. Count the mispredictions in the second and in the third occurrence.

First, see if 2 bits are sufficient. The histories and their next outcomes are: TT → N, TN → T, NT → T. Each history has one next outcome. Thus the trained predictor is perfect. (With 1 history bit, T is followed by T and by N. One bit is not sufficient.)

First occurrence. The start history is NN:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NN | **0** | 0 | 0 | 0 | N | T | **no** | C[NN] = 1 |
| 2 | NT | 1 | **0** | 0 | 0 | N | T | **no** | C[NT] = 1 |
| 3 | TT | 1 | 1 | 0 | **0** | N | N | yes | C[TT] = 0 |
| 4 | TN | 1 | 1 | **0** | 0 | N | T | **no** | C[TN] = 1 |
| 5 | NT | 1 | **1** | 1 | 0 | N | T | **no** | C[NT] = 2 |
| 6 | TT | 1 | 2 | 1 | **0** | N | N | yes | C[TT] = 0 |

Second occurrence:

| Branch | History | C[NN] | C[NT] | C[TN] | C[TT] | Prediction | Outcome | Correct? | New value of the counter |
|---|---|---|---|---|---|---|---|---|---|
| 1 | TN | 1 | 2 | **1** | 0 | N | T | **no** | C[TN] = 2 |
| 2 | NT | 1 | **2** | 2 | 0 | T | T | yes | C[NT] = 3 |
| 3 | TT | 1 | 3 | 2 | **0** | N | N | yes | C[TT] = 0 |
| 4 | TN | 1 | 3 | **2** | 0 | T | T | yes | C[TN] = 3 |
| 5 | NT | 1 | **3** | 3 | 0 | T | T | yes | C[NT] = 3 |
| 6 | TT | 1 | 3 | 3 | **0** | N | N | yes | C[TT] = 0 |

Result for the second occurrence: **1 misprediction**. Branch 1 uses `C[TN]`. In the first occurrence, `C[TN]` got only one update (a T), so it is in state 1 and predicts N.

In the third occurrence, the counters are `C[NT]` = 3, `C[TN]` = 3, `C[TT]` = 0. All predictions are correct: **0 mispredictions**.

Points to see:

- The exam asks for the second occurrence. The predictor is frequently not fully trained there. Do not give the steady-state result. Trace it.
- The history NN occurs only at the start. `C[NN]` gets one update and is not used again.
- For comparison, the same pattern in the second occurrence: the 1-bit predictor has 4 mispredictions, the 2-bit counter has 2, the local predictor with 1 history bit has 2.

### Example C: a tournament predictor

A tournament predictor has a 2-bit meta-counter that starts in state 1. The table gives the predictions of P0 and P1 and the outcomes for 6 branches. Find the final predictions.

| Branch | P0 | P1 | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | T | N | 1 | P0 | T | N | **no** | 2 |
| 2 | T | T | 2 | P1 | T | T | yes | 2 |
| 3 | N | T | 2 | P1 | T | T | yes | 3 |
| 4 | N | N | 3 | P1 | N | N | yes | 3 |
| 5 | T | N | 3 | P1 | N | T | **no** | 2 |
| 6 | T | T | 2 | P1 | T | T | yes | 2 |

Steps for each row:

1. Read the meta-counter. States 0 and 1 select P0. States 2 and 3 select P1.
2. The final prediction is the prediction of the selected predictor.
3. Compare **each** predictor with the outcome. If only P1 is correct, add 1. If only P0 is correct, subtract 1. If both are correct or both are wrong, do not change the meta-counter.

Result: **2 final mispredictions**. P0 alone has 2. P1 alone has 1.

Points to see:

- Branch 1: P0 is selected and is wrong. P1 is correct. The meta-counter goes to 2 and selects P1 from branch 2.
- Branch 5: the selected predictor P1 is wrong and P0 is correct. The meta-counter goes from 3 to 2. P1 stays selected. One error does not change the selection of a saturated meta-counter.
- The update of the meta-counter does not depend on which predictor was selected.

### Example D: if-conversion

Convert this code to CMOV code and to fully predicated code. R1 holds the condition. Free registers: R6, R7.

```
      BEQZ R1, else
      SUB  R2, R2, R5     ; then-side: executes if R1 != 0
      B    end
else: ADD  R3, R3, R5     ; else-side: executes if R1 == 0
end:
```

**CMOV code.** Calculate both results in free registers. Then move each result with the correct condition.

```
SUB   R6, R2, R5
ADD   R7, R3, R5
CMOV  R2, R6, R1      ; R2 = R6 if R1 != 0
CMOVN R3, R7, R1      ; R3 = R7 if R1 == 0
```

**Fully predicated code.** `CMP.EQZ P1, P2, R1` sets P1 = (R1 == 0) and P2 = (R1 != 0).

```
CMP.EQZ P1, P2, R1
(P2) SUB R2, R2, R5   ; then-side: R1 != 0
(P1) ADD R3, R3, R5   ; else-side: R1 == 0
```

Number of executed instructions:

| Code | R1 != 0 | R1 == 0 |
|---|---|---|
| Branch code | 3 (BEQZ, SUB, B) | 2 (BEQZ, ADD) |
| CMOV code | 4 | 4 |
| Predicated code | 3 | 3 |

Points to see:

- `BEQZ R1, else` jumps when R1 is zero. Thus the instruction immediately after the branch is the side for R1 != 0. Find the condition of each side before you write a guard.
- The CMOV code needs 2 more registers and one CMOV for each changed value.
- The code with no branch always executes all its instructions. It is better only if the branch has many mispredictions.

## 4. Common mistakes

- You count the mispredictions of the first occurrence, or of the steady state. The question asks for the second occurrence.
- You start the second occurrence with state 0. The state continues from the end of the first occurrence. For a local predictor the history also continues.
- You let a 2-bit counter go above 3 or below 0.
- You use state 2 as "predict N". States 2 and 3 predict T.
- You update both counters of a local history predictor. Update only the selected counter.
- You update the history before you select the counter. Select first. Shift the outcome in at the end.
- You give the number of mispredictions when the question asks for the misprediction rate, or the opposite.
- You update the meta-counter only when the final prediction is wrong. Update it each time exactly one predictor is correct.
- You think that the BTB is read after decode. The BTB is read in IF, with the PC only.
- You copy the predicate order of slide 38. Derive the guards from the branch condition.

## 5. Summary sheet

```
1-bit:   predict the last outcome. Mispredictions = number of changes of outcome.
2bC:     0,1 -> N    2,3 -> T    T: +1 (max 3)    N: -1 (min 0)
local k: 2^k counters. history selects -> predict -> update that counter only -> shift history
"second occurrence": train on occurrence 1, keep all state, count in occurrence 2
useful instructions = (instructions per branch) / (misprediction rate)      5 / 0.5 = 10
tournament: meta MSB 0 -> Pred0, MSB 1 -> Pred1
            only Pred1 correct: +1     only Pred0 correct: -1     other cases: no change
BTB:  input = PC of the instruction in IF. Match -> branch, use predicted PC. No match -> next sequential.
RAS:  call pushes return address. Return pops it.
CMOV Rd, Rs, Rc:  Rd = Rc ? Rs : Rd          (P) instr: a NOP if P is false, also no exception
```

| Predictor | Good for | Weak point |
|---|---|---|
| Static (always N 30-40%, always T 60-70%, BTFNT) | no hardware table | low accuracy |
| 1-bit | very stable branches | 2 mispredictions for each anomaly |
| 2-bit counter | stable branches with rare anomalies | 1 misprediction for each anomaly. Cannot learn a pattern |
| Local history | repeating patterns of one branch | needs sufficient history bits and training |
| Global history | branches that correlate with other branches | |
| Tournament | selects the better of two predictors for each branch | more hardware |

## 6. Answers to the checks

1. 12 − 1 = 11 cycles.
2. The target. The direction is known (always taken).
3. BTFNT predicts taken each time: 9 of 10 correct, 90%. "Always not-taken" is correct only for the last one: 10%.
4. Two mispredictions for each 5 branches (the N, and the T after it). Accuracy = 3 / 5 = 60%.
5. State 3: predict T, outcome N, wrong, new state 2. State 2: predict T, outcome N, wrong, new state 1. State 1: predict N, outcome T, wrong, new state 2. State 2: predict T, outcome T, correct, new state 3. Three mispredictions.
6. 4 / 0.10 = 40 instructions.
7. None. History T selects `C[T]` = 0: predict N, correct. History N selects `C[N]` = 3: predict T, correct. History T selects `C[T]` = 0: predict N, correct.
8. Global history. If X finds `a > 0` false, the condition of Y is false also. If `a > 0` is true, Y depends on `b`.
9. State 2 selects Pred1. The final prediction is N. It is wrong. Pred0 is correct and Pred1 is wrong, so the meta-counter decrements to 1.
10. The next sequential instruction. No BTB match means "predicted not a branch".
11. The BTB mispredicts all returns: the last target is always the other call site. The RAS mispredicts none.
12. The counter is in state 3 during the loop. The one N at the loop exit is mispredicted and moves the counter to 2. The loop predictor (Count, Limit, Prediction) counts the iterations and predicts the exit.
13. CMOV: R1 is zero, so no move. R4 = 10. CMOVN: R1 is zero, so the move occurs. R4 = 20.

## 7. Notes for the tutor

- The learner studied this lecture for the midterm. Start with Check 5 and Check 7. If both are correct, go directly to section 3.
- Spend most time on Example A and Example B. The sample midterm asks exactly this type of trace. Let the learner fill the tables on paper before you show them.
- Always use the rules of `01-CONVENTIONS.md`, section 3: start state 0, start history 0 (all N), update only the selected counter, count in the second occurrence.
- Sections 2.8, 2.12 and the charts of slides 13, 24 and 29 are concept material. One or two questions are sufficient.
- For the tournament predictor, the slides give only the selection rule and the update table. The rule "both predictors train on each branch" is the usual one and is not in the slides. If an exam statement gives a different rule, use the statement.
- Slide 38 has guards that do not agree with its branch code. Teach the learner to derive the guards from the branch condition.
- Do not teach gshare internals or other predictors from textbooks. The slides name gshare only.
- After the lesson, send the learner to `problems/P03-branch-prediction.md`.
