# CS 4290 final exam course: start here

This folder is a full course for the cumulative final exam. It has one lesson, one problem set and one solution file for each of the 16 lectures. It has four new practice exams with keys, and worked solutions to the instructor's three sample exams. You study it with LearnHarness (the tutor) and with paper and pen.

No part of the plan has a date. The plan has three phases and a time budget. **The budget is the limit, not the gates.** Phases 1 and 2 together take about 20 hours, which is 3 study days. Phase 3 (exams) starts after study day 3 at the latest, also if some lectures are not complete.

The folder is `/home/elliot/projects/4290_study/course/`. All paths below start there.

---

## 1. The files

| Path | What it is |
|---|---|
| `01-CONVENTIONS.md` | The exam rules of this course: timing rules, address breakdown, MESI table, disk timing. Attach it to each tutor session. |
| `lessons/LNN-*.md` | One lesson for each lecture. Each has small steps with a check after each step, worked examples, common mistakes, a summary sheet (section 5), and notes for the tutor. |
| `lessons-full/` | The full lessons, as they were before lectures 11 to 16 were made shorter. The short lessons keep the exam topics in full and cut or shorten the topics that no sample exam uses. The step numbers and check numbers did not change, so the short lessons have gaps in the numbers. To get a full lesson back, copy its file from `lessons-full/` to `lessons/`. |
| `problems/PNN-*.md` | Problems for each lecture. Part A = quick checks. Part B = exam-style problems with points and a time. Part C = harder than the exam. |
| `solutions/SNN-*.md` | Full solutions. Do not open a solution before you have an answer on paper. |
| `exams/practice-midterm-A.md` | A new exam on lectures 1 to 8, in the format of the Sample Midterm. |
| `exams/practice-final-A.md`, `-B.md`, `-C.md` | Three new cumulative finals, in the format of the sample finals. |
| `exams/*-key.md` | The keys of the practice exams. |
| `exams/sample-exam-solutions.md` | Worked solutions to the instructor's three sample exams. |
| `../SampleExams/Exams/` | The instructor's Sample Midterm, Sample Final 1 and Sample Final 2. Keep them for timed practice in Phase 3. Do not read them early. |
| `../Lecture Slides/` | The original slides. Lessons cite them as `[s12]` (slide 12 of that lecture). |

### The time budget for each lecture

"Tutor" is the time with LearnHarness. "Paper" is the time for problems on paper and for the check with the solutions. "First-pass problems" are the problems to do in Phases 1 and 2. All other Part B and Part C problems are for Phase 3.

| Lecture | Lesson file | Weight on the final | Tutor | Paper | First-pass problems |
|---|---|---|---|---|---|
| 1 Metrics | `L01-metrics.md` | medium | 15 min | 20 min | Part A, B1, B2 |
| 2 Pipelining | `L02-pipelining.md` | low | none | 10 min | Summary sheet, Part A |
| 3 Branch prediction | `L03-branch-prediction.md` | medium | 25 min | 25 min | Part A, B1, B3 |
| 4 ILP | `L04-ilp.md` | low | none | 10 min | Summary sheet, Part A |
| 5 Tomasulo | `L05-tomasulo.md` | **high** | 45 min | 40 min | Part A, B2, B3, B5 |
| 6 ROB | `L06-rob.md` | **high** | 25 min | 25 min | Part A, B1, B3 |
| 7 Exceptions, memory | `L07-exceptions-memory.md` | medium | 15 min | 15 min | Part A, B1 |
| 8 Compiler ILP, VLIW | `L08-compiler-ilp.md` | **high** | 35 min | 40 min | Part A, B1, B2 |
| **Phase 1 total** | | | **2 h 40** | **3 h 05** | **about 5 h 45** |
| 9 Virtual memory | `L09-virtual-memory.md` | medium | 60 min | 40 min | Part A, B2, B4, B5 |
| 10 Caches | `L10-caches.md` | **very high** | 110 min | 60 min | Part A, B1, B3, B4, B5 |
| 11 Memory | `L11-memory.md` | low to medium | 45 min | 25 min | Part A, B1, B2. For DRAM: summary sheet only |
| 12 Storage, RAID | `L12-storage.md` | **very high** | 90 min | 55 min | Part A, B1, B3, B4, B5 |
| 13 Multiprocessing, SMT | `L13-multiprocessing.md` | low | 25 min | 10 min | Summary sheet, Part A |
| 14 Coherence (MESI) | `L14-coherence.md` | **very high** | 110 min | 60 min | Part A, B1, B2, B3 |
| 15 Synchronization | `L15-synchronization.md` | **very high** | 110 min | 55 min | Part A, B1, B2, B4, B5, B6 |
| 16 Many-core | `L16-many-core.md` | low | 20 min | 10 min | Summary sheet, Part A |
| **Phase 2 total** | | | **9 h 30** | **5 h 15** | **about 14 h 45** |

The lessons of lectures 12 to 16 are now shorter than when this table was made. Estimated time in the web tutor, for new material: lecture 12 about 2 h, lecture 13 about 45 min, lecture 14 about 1 h 35, lecture 15 about 2 h, lecture 16 about 40 min. Add up to 50% if you go slowly.

The weights come from the two sample finals. Each of them has caches, MESI and storage. Between them they also have Tomasulo, VLIW scheduling, sequential consistency and barriers. No sample exam has a problem that is only on lectures 2, 4, 13 or 16.

**If a day is short, cut in this order:**

1. Lectures 2, 4, 13, 16: read the summary sheet only. No tutor, no problems.
2. Lecture 11: read the summary sheet and do Part A only.
3. Lectures 1, 3, 7, 9: halve the tutor time. Keep one Part B problem.
4. Do not cut lectures 5, 6, 8, 10, 12, 14, 15.

---

## 2. How to use LearnHarness

Start it:

```
~/apps/LearnHarness-0.6.0-x86_64.AppImage
```

The tutor can read files that you attach by path (the paperclip). It cannot change them. Use the strong model (opus) for Teach sessions.

Make one new session for each lesson. A long session with many lessons becomes slow and loses the first lessons.

To attach a file, give its full path. Example: `/home/elliot/projects/4290_study/course/lessons/L10-caches.md`. In the prompts below, `LNN-name.md` is the lesson file of the lecture (see the table in section 1).

### Prompt 1: learn a new lesson (Teach mode, lectures 9 to 16)

Attach `lessons/LNN-name.md` and `01-CONVENTIONS.md`. Paste:

```
I have a cumulative final exam in CS 4290 (Georgia Tech, Prof. Prvulovic). Teach me the attached lesson.
Rules:
1. The lesson file is the source of truth. Use 01-CONVENTIONS.md for all timing, address, MESI and disk rules. Do not use rules from other textbooks.
2. This material is new to me. Follow "Notes for the tutor" at the end of the lesson. Teach section 2 one sub-section at a time.
3. After each sub-section, ask me its Check question. Do not show the answer. If I am wrong, explain the error and give me one more question of the same type.
4. Then give me each worked example of section 3 as a problem. Let me try first. Then compare my work with the example step by step.
5. Do not skip a step because I say "I understand". Make me show it.
6. At the end, test me on section 4 (common mistakes) and ask me to write the summary sheet from memory.
Write explanations in short, plain sentences.
```

### Prompt 2: refresh a lesson that you studied before (Teach mode, lectures 1 to 8)

Attach `lessons/LNN-name.md` and `01-CONVENTIONS.md`. Paste:

```
I studied the attached lesson some weeks ago for the midterm of CS 4290. I need a fast refresher for the cumulative final.
Rules:
1. Test first. Ask me the Check questions of section 2 one at a time, without teaching. Do not show answers.
2. Teach a sub-section only if I answer its Check wrongly or slowly.
3. Then give me the worked examples of section 3 as problems. Let me try first.
4. Use 01-CONVENTIONS.md for all rules. Do not use rules from other textbooks.
5. At the end, list the sub-sections where I made errors.
Write in short, plain sentences.
```

### Prompt 3: drill problems (Practice mode)

Use this after you did the problem file on paper, for the topics where you made errors. Attach `problems/PNN-name.md`, `solutions/SNN-name.md` and `01-CONVENTIONS.md`. Paste:

```
Give me new problems of the same types as Part B of the attached problem file, with different numbers. One problem at a time, in exam format (points, sub-parts, blank tables).
Use 01-CONVENTIONS.md for all rules. The solution file shows the expected method and level of detail.
Before you show a problem, solve it yourself step by step and check your own answer two times. If you are not sure that your answer is correct, make the problem simpler.
Do not show the answer until I give mine. Then grade each sub-part and show the full method.
Start with: <write the topic here, for example "MESI table traces">.
```

Caution: the tutor can make arithmetic errors in long traces. The files in this folder were checked with simulators. A problem that the tutor invents was not. If the tutor's answer and your answer disagree and you cannot find your error with the rules of `01-CONVENTIONS.md`, ask the tutor to show each step again. Believe the rules, not the tutor.

### Prompt 4: review a graded exam (Teach mode)

Attach the exam, its key and `01-CONVENTIONS.md`. Paste:

```
I did the attached exam on paper and graded it with the key. I lost points on: <list the problem parts and what you wrote>.
For each one: 1) ask me to explain my method, 2) find the exact step where it goes wrong, 3) name the rule in 01-CONVENTIONS.md or the lesson, 4) give me one new question of the same type and check it.
Do not only repeat the key.
```

### The web tutor (a second way to study)

A local web page does the main work of Prompt 1 and the grading of the problem files. It is in `/home/elliot/projects/4290_study/tutor/`.

Start it:

```
python3 /home/elliot/projects/4290_study/tutor/server.py
```

Then open `http://127.0.0.1:4290` in a browser. Press Ctrl+C in the terminal to stop it.

- **Learn tab.** The page shows the lesson one step at a time. Type your answer to each check. The tutor grades it against the answer in the lesson file, explains the error, and gives one new question if you were wrong.
- **Review tab.** The left side shows the review plan: blocks of problems and exams, in the order that you do them, with the time for each one. Press **Next** to go from the first item to the last. The page shows one problem with a timer. Do the work on paper, type your results and main steps, and the tutor grades each sub-part against the solution file. An exam item shows the full exam, one timer, and one answer field for each problem. The plan is the file `tutor/review.json`.
- **Crib sheet.** The exam permits a crib sheet with no size limit. Use your crib sheet for each problem and each exam. Each answer has a field for a note about the crib sheet (what was missing, wrong or slow to find).
- **Error log tab.** Each check that was not correct and each problem below full score is there, with the cause. The list of your crib sheet notes is at the top.
- **Tutor pane (right side).** Ask a question at any time. Each lecture has its own session.
- **Visuals.** Below the text of a step, the page shows the lecture slides that the step cites. Click a slide to enlarge it. Some steps of lectures 9, 10, 12, 13, 14 and 15 also have a diagram at the top. The diagrams are in `tutor/figures/`, and `tutor/make_figures.py` draws them.

The tutor engine is the `claude` program of Claude Code. It uses the usage limit of your Claude account. The page shows how much of the 5-hour limit is used. Select the model at the top left: `sonnet` for usual work, `opus` for a lesson that is hard, `haiku` to save the limit.

The web tutor does not do these things. Use LearnHarness for them:

- The test-first refresher of Prompt 2. The page always shows the text first. For lectures 1 to 8 you can go directly to the checks and read the text only when you are wrong.
- New problems with different numbers (Prompt 3). The page gives only the problems of the files.
- Worked examples as problems. The page shows each example with its solution. Cover the solution and try first.
- The review of a graded exam (Prompt 4).

The loop of section 3 and the time budget stay the same. Do the practice exams on paper, then type the results in the Review tab.

---

## 3. The loop for one lecture

1. **Tutor session.** Use Prompt 1 (lectures 9 to 16) or Prompt 2 (lectures 1 to 8). Write on paper while you work. Stop at the tutor time of the table. If the lesson is not complete, tell the tutor: "Skip to the worked examples of section 3."
2. **Problems on paper.** Close the tutor. Open `problems/PNN-name.md`. Do Part A from memory. Do the first-pass Part B problems of the table with a timer set to the time that each problem gives.
3. **Check.** Open `solutions/SNN-name.md`. Grade each part.
4. **Error log.** For each lost point write one line in a file or notebook: problem, what you did, the correct rule, the cause. Causes: (a) did not know the rule, (b) knew the rule but applied it wrongly, (c) arithmetic or hex error, (d) did not read the statement.
5. **Repair, one time.** For a cause (a) or (b), read that lesson sub-section again. Then go on.
6. **Soft gate.** The target is 80% of the first-pass Part B points (90% for the "very high" lectures). If you are below the target after one repair, mark the lecture "open" in the error log and **go on**. Open lectures come back in Phase 3. Do not use more than 1.5 times the budget of a lecture.

---

## 4. The three phases

> **For the last two days, use the Review tab of the web tutor.** Its plan replaces the phases below. The practice exams say "Closed book" and this section says "with no notes": that is not correct for this exam. Use your crib sheet.

**Order: Phase 2 first, then Phase 1, then Phase 3.** The new lectures need the most time, so they come first. They do not need the refresher: no lesson of lectures 9 to 16 uses the timing tables of lectures 5 to 8.

### Phase 2: lectures 9 to 16 (about 15 hours, study days 1 and 2)

1. Do the loop for each lecture with Prompt 1, in this order: L09, L10, L11, L12, L13, L14, L15, L16.
2. Suggested division: complete L09 to L12 by the end of day 1. Do L13 to L16 on day 2.
3. If study day 2 has time left after L16, start Phase 1 on day 2.
4. At the start of each study day, before new material, do 15 minutes of old material: write the summary sheets of two earlier lessons from memory.

### Phase 1: refresher of lectures 1 to 8 (about 6 hours, study day 3)

1. Do the loop for L01 to L08 with Prompt 2 and the budget of the table.
2. For lectures 2 and 4, read the summary sheet (section 5 of the lesson) and do Part A. Use the tutor only for a Part A question that you cannot answer.

**Hard limit:** Phase 3 starts at the beginning of study day 4. If a lecture of Phase 2 is not complete then, do its tutor session as the first block of a Phase 3 day (one lecture for each day at most), and do the exams also. Lectures 10, 12, 14 and 15 have priority. If Phase 1 is not complete then, do `exams/practice-midterm-A.md` as planned. Its key tells you which first-half lessons to repeat.

### Phase 3: exams (all remaining days)

Each day: one or two exams, then repair. Do each exam on paper, with a timer, with no notes. Then grade it, write the error log, and repair (Prompt 4, then Prompt 3 for the weak types) before the next exam. The repair is as important as the exam.

Order:

1. `exams/practice-midterm-A.md` (80 minutes). It checks the first half. Its key tells you which lessons to repeat.
2. `exams/practice-final-A.md`
3. `../SampleExams/Exams/Sample_Final_2.pdf`. Solutions: `exams/sample-exam-solutions.md` (the instructor's key, corrected).
4. `exams/practice-final-B.md`
5. `../SampleExams/Exams/SampleFinal1.pdf`. Solutions: `exams/sample-exam-solutions.md`.
6. `exams/practice-final-C.md`
7. `../SampleExams/Exams/SampleMidterm.pdf`. Solutions: `exams/sample-exam-solutions.md`.

Between exams, in this order of priority:

1. The types of problem where you lost points (Prompt 3, or the Part B problems that you did not do in the first pass).
2. The lectures marked "open" in the error log.
3. The Part B problems not yet done for lectures 5, 8, 10, 12, 14 and 15. Then their Part C.

The last two days:

- Two days before the exam: do again each exam problem where you lost points, from a blank page.
- The day before the exam: read `01-CONVENTIONS.md` and the summary sheet of each lesson. Read your error log. Do one timed problem of each "very high" type. Stop early and sleep.

The practice finals have 120 minutes for 100 points. The real exam time can be different. Learn the time of the real exam from the course page and keep the same minutes for each point.

**You are ready when** you get 85% or more on two finals in sequence, and you can do each item of the checklist below with no notes.

---

## 5. Readiness checklist

First half:

- [ ] Amdahl's Law with two or three parts, and the Iron Law with instruction classes.
- [ ] Trace a 1-bit predictor, a 2-bit counter and a local history predictor on a pattern.
- [ ] Read a Tomasulo timing table: find latency, pipelined or not, number of RS, CDB priority, a hidden operand.
- [ ] Complete a Tomasulo timing table from the parameters, with a ROB and commit cycles.
- [ ] Find the ROB size from a table. Describe an exception cycle by cycle.
- [ ] Read a reservation station state: issue order, values and tags that are broadcast.
- [ ] Unroll a loop and schedule it on a VLIW machine in the minimum number of rows.

Second half:

- [ ] Divide an address into tag, index and offset for each cache, and into page number and page offset.
- [ ] Trace a cache and a TLB together: hit or miss, LRU, write-backs.
- [ ] VIPT: say which bits come from which address, the no-aliasing condition, and count metadata bits.
- [ ] Array scan: misses, first full set, write-backs, tag of the last write-back.
- [ ] AMAT with one, two and three cache levels. Local and global miss rates.
- [ ] Page table sizes: flat and multi-level.
- [ ] Trace MESI for two or three processors: bus request or not, new states, write-backs.
- [ ] Find the shortest access sequence for a MESI state, and explain why a state cannot occur.
- [ ] Sequential consistency: show an interleaving for a result, or show that it is not possible.
- [ ] Find the failing interleaving of a broken lock or barrier. Write LL/SC code for an atomic update.
- [ ] Disk: heads, worst-case sector time, best-case full read, capacity.
- [ ] RAID 0, 1, 4, 5, 6: capacity, full-read time, what damage each survives, parity with XOR, MTTF and availability.
- [ ] Short answers: 3 Cs, prefetching, DRAM, SMT, message passing against shared memory, many-core directories.

---

## 6. Places where the instructor's keys are in doubt

These are in `01-CONVENTIONS.md`, section 13, and in `exams/sample-exam-solutions.md`. The important ones:

1. **Sample Midterm, problem 6C, row 7.** The handwritten key says that `ST 0x0000BCEC` is a hit. The rules of lecture 10 and a simulation give a miss. This course uses "miss". If you can, ask a TA.
2. **Sample Final 2, problem 4D.** The key's sequence gives state E where the target shows S. A search of all sequences shows that the target state cannot occur with strict MESI rules.
3. **Sample Final 2, problem 5.** The exam says that Implementation 1 of the barrier is correct. A search finds one rare failing order for it also, because its test of `cnt` is outside the lock. Give the answer that the exam expects (the bug of Implementation 2).
4. **Sample Final 1** has no instructor key. Its solutions in this folder are from Claude. The numbers were checked with scripts. The wording of the explanations is not official.
5. **Sample Final 2, problem 6C** has no answer in the key. The answer in this folder is from Claude.

If a rule in this folder and a statement from the instructor or a TA disagree, the instructor is correct. Tell the tutor about the difference at the start of the session.
