# P03 - Branch Prediction and Predication: practice problems
> Solutions: `solutions/S03-branch-prediction.md`. Rules: `01-CONVENTIONS.md`.
> Do Part A from memory. Do Part B on paper with a timer. Part C is harder than the exam.

Rules for all predictor problems (conventions, section 3):

- A 2-bit counter has the states 0 to 3. States 0 and 1 predict N. States 2 and 3 predict T.
- All counters, bits and histories are 0 before the first occurrence, unless the problem gives a different start state. History 0 means "all N".
- "The second occurrence" means the outcomes that come after the pattern has run one time. The predictor keeps its state.

## Part A: quick checks (about 1-2 minutes each)

A1. A processor makes the branch decision final in stage 9 of its pipeline. It does not predict branches. For how many cycles does it not know what to fetch after each branch? Why is this worse in a 4-way superscalar processor?

A2. Give the two parts of a branch prediction. For each of these instructions, say which part is difficult: (a) a conditional PC-relative branch, (b) a function call, (c) a function return.

A3. What does BTFNT mean? Why is it better than "always taken" for a program with many loops and many forward if-branches that are usually not taken?

A4. A 2-bit counter is in state 2. The next three outcomes are N, N, T. Give the three predictions and the final state. How many mispredictions are there?

A5. 1 in 6 instructions is a branch. The misprediction rate is 5%. Use the model of the lecture to calculate the number of useful instructions that the processor can fetch. What is the number if the misprediction rate is 2.5%?

A6. True or false, with a reason: "For each repeating pattern, a 2-bit counter has the same number of mispredictions as a 1-bit predictor, or fewer." Use the pattern T, T, N, N in your answer.

A7. A local history predictor uses 3 history bits for each branch. How many 2-bit counters does one branch have? How many of them does the branch use when its pattern is T, N, T, N, ... (after the start)?

A8. A tournament predictor has a 2-bit meta-counter in state 1. Pred0 predicts N. Pred1 predicts T. The outcome is T. Give the final prediction and the new state of the meta-counter.

A9. Why does a BTB predict the target of a function return badly? What does a return address stack do on a call, and what does it do on a return?

A10. `CMOV R1, R2, R3` executes with R1 = 5, R2 = 9, R3 = 0. What is R1 after the instruction? Why does a CMOV make the register file more complex?

## Part B: exam-style problems

### B1. [15 points, 12 minutes] Three predictors, one pattern

The most frequent branch of a program has this repeating sequence of outcomes:

N, N, T, T, N, T, T, N, then repeat.

A) [5 points] For a 1-bit predictor, how many mispredictions occur on this branch in the second occurrence of the pattern (the eight branches that come after the first eight)?

B) [5 points] For a 2-bit saturating counter, what is the misprediction rate on this branch in the second occurrence of the pattern?

C) [5 points] For a local history predictor with a 1-bit history (and two 2-bit counters), what is the misprediction rate on this branch in the second occurrence of the pattern? The history and the counters are all 0 before the first occurrence.

### B2. [15 points, 12 minutes] A pattern of six outcomes

A branch has this repeating sequence of outcomes:

T, T, N, T, N, N, then repeat.

A) [4 points] For a 1-bit predictor, what is the misprediction rate in the second occurrence of the pattern?

B) [4 points] For a 2-bit saturating counter that starts in state 0, what is the misprediction rate in the second occurrence?

C) [4 points] For a local history predictor with a 1-bit history (and two 2-bit counters, all state 0 at the start), what is the misprediction rate in the second occurrence?

D) [3 points] The 2-bit counter of part B now starts in state 3, not in state 0. How many mispredictions occur in the second occurrence?

### B3. [15 points, 12 minutes] One history bit and two history bits

A branch has this repeating sequence of outcomes:

T, N, N, T, N, T, N, N, then repeat.

All histories and counters are 0 before the first occurrence.

A) [6 points] A local history predictor has a 1-bit history and two 2-bit counters. How many mispredictions occur in the second occurrence of the pattern?

B) [7 points] A local history predictor has a 2-bit history and four 2-bit counters. How many mispredictions occur in the second occurrence of the pattern? Fill the table.

| Branch | History (older, newer) | Selected counter and its value | Prediction | Outcome | Correct? |
|---|---|---|---|---|---|
| 1 | | | | T | |
| 2 | | | | N | |
| 3 | | | | N | |
| 4 | | | | T | |
| 5 | | | | N | |
| 6 | | | | T | |
| 7 | | | | N | |
| 8 | | | | N | |

C) [2 points] The predictor of part B still has one misprediction in each occurrence, also after long training. Explain why.

### B4. [15 points, 12 minutes] A loop branch

An inner loop runs 4 iterations each time the program enters it. The program enters the loop many times. The branch at the bottom of the loop has this sequence of outcomes:

T, T, T, N, then repeat.

All predictor state is 0 before the first occurrence.

A) [3 points] For a 1-bit predictor, how many mispredictions occur in the second occurrence?

B) [3 points] For a 2-bit saturating counter, how many mispredictions occur in the second occurrence?

C) [6 points] For a local history predictor with a 2-bit history and four 2-bit counters, how many mispredictions occur in the second occurrence?

D) [3 points] What is the smallest number of history bits with which a local history predictor makes no mispredictions on this branch after sufficient training? Explain.

### B5. [10 points, 8 minutes] Tournament predictor

A tournament predictor has two predictors, P0 and P1, and one 2-bit meta-counter for this branch. The rules are:

- If the most significant bit of the meta-counter is 0 (states 0 and 1), the final prediction is the prediction of P0. If it is 1 (states 2 and 3), the final prediction is the prediction of P1.
- If P0 is wrong and P1 is correct, the meta-counter increments (maximum 3). If P0 is correct and P1 is wrong, it decrements (minimum 0). In the other cases it does not change.

The meta-counter starts in state 1.

A) [6 points] Fill the table.

| Branch | P0 predicts | P1 predicts | Meta before | Selected | Final prediction | Outcome | Correct? | Meta after |
|---|---|---|---|---|---|---|---|---|
| 1 | T | N | 1 | | | N | | |
| 2 | T | T | | | | T | | |
| 3 | T | N | | | | N | | |
| 4 | N | N | | | | N | | |
| 5 | T | T | | | | T | | |
| 6 | T | N | | | | N | | |
| 7 | N | N | | | | T | | |
| 8 | T | T | | | | T | | |

B) [2 points] How many mispredictions does the tournament predictor have? How many would P0 alone have? How many would P1 alone have?

C) [2 points] The tournament predictor is not as good as its better component here. Explain why. Why does the meta-counter not change at branch 7?

### B6. [10 points, 8 minutes] BTB and return address stack

Each instruction is 4 bytes. The program runs the code of `main` again and again.

```
main:  0x1000: CALL f
       ...
       0x1010: CALL f
       ...
       0x1020: CALL g
       ...
       0x1030: B    main

f:     0x2000: ...
       0x2008: RET

g:     0x3000: CALL f
       0x3004: ...
       0x3008: RET
```

Look at one pass through `main` after the program has made many passes.

A) [2 points] In which pipeline stage does the processor read the BTB? What is the input of the BTB? Why can the processor not wait for the decode stage?

B) [3 points] The processor has only a BTB. The BTB entry of a return instruction holds the target of the last execution of that return. One pass executes four returns. For each one, give the correct target and the BTB prediction. How many returns are mispredicted?

C) [3 points] The processor also has a return address stack (RAS) with 4 entries. Show the content of the RAS after each call and each return of one pass. How many returns are mispredicted?

D) [2 points] The RAS now has only 1 entry. A call that finds the RAS full replaces the oldest entry with its return address. A return that finds the RAS empty has no prediction and is mispredicted. Which returns are mispredicted in one pass?

### B7. [10 points, 8 minutes] Predication

R1 holds a condition. This code implements `if (R1 != 0) { R2 = R2 + R5; R3 = R3 - R5; } else { R4 = R4 + 1; }`:

```
      BEQZ R1, else
      ADD  R2, R2, R5
      SUB  R3, R3, R5
      B    end
else: ADDI R4, R4, 1
end:
```

The branch is hard to predict. These instructions are available:

- `CMOV Rd, Rs, Rc`: if Rc is not zero, Rd = Rs. If Rc is zero, Rd does not change.
- `CMOVN Rd, Rs, Rc`: if Rc is zero, Rd = Rs. If Rc is not zero, Rd does not change.
- `CMP.EQZ Pa, Pb, Rc`: sets the predicate Pa = (Rc == 0) and the predicate Pb = (Rc != 0).
- `(P) instruction`: the instruction executes only if the predicate P is true.

A) [3 points] Write code with the same result that uses CMOV and CMOVN and has no branch. The registers R6, R7 and R8 are free.

B) [3 points] Write code with the same result that uses full predication (`CMP.EQZ` and predicated instructions) and has no branch.

C) [2 points] How many instructions does each of the three versions execute when R1 is zero? When R1 is not zero?

D) [2 points] In the predicated code of part B, the SUB is replaced with a divide, `DIV R3, R3, R5`, with the same predicate. At run time R1 = 0 and R5 = 0. What must the processor do with the divide? Explain.

## Part C: challenge

### C1. The pattern of slide 15

Slide 15 of the lecture asks about the pattern (TTNTN)*: T, T, N, T, N, then repeat. All predictor state is 0 before the first occurrence.

A) How many mispredictions occur in the second occurrence for (1) a 1-bit predictor, (2) a 2-bit counter, (3) a local history predictor with 1 history bit?

B) After long training, the local history predictor with 1 history bit still has one misprediction in each occurrence. Which branch of the pattern is it, and why?

C) What is the smallest number of history bits with which a local history predictor makes no mispredictions on this pattern after sufficient training? Show that each smaller number is not sufficient.

D) With the number of history bits of part C, how many 2-bit counters does the branch have, and how many of them does the trained predictor use?

### C2. A complete tournament predictor

A tournament predictor for one branch has:

- P0: a 2-bit counter.
- P1: a local history predictor with a 1-bit history and two 2-bit counters.
- A 2-bit meta-counter with the rules of problem B5.

All counters, the history and the meta-counter are 0 before the first occurrence. P0 and P1 both update on each branch, also when they are not selected.

The branch has this repeating sequence of outcomes: N, T, N, T, N, T, T, N, then repeat.

A) Give the predictions of P0 for the second occurrence, and its state at the start of the second occurrence.

B) Give the predictions of P1 for the second occurrence, and its state at the start of the second occurrence.

C) Trace the meta-counter through the first and the second occurrence. How many mispredictions does the tournament predictor have in the second occurrence?

D) Compare the result of part C with P0 alone and with P1 alone. How many mispredictions does the tournament predictor have in the third occurrence?
