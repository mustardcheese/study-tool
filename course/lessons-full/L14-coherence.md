# L14 - Cache Coherence

> **Source:** Lecture 14 slides, "Cache Coherence". Slide references look like `[s12]`.
> **Exam weight: very high.** Sample Final 1 P3 (10 points) and Sample Final 2 P4 (25 points) are MESI problems.
> **Rules for MESI traces:** `01-CONVENTIONS.md`, section 9. Known error in an instructor key: section 13.
> **Before this lesson:** L10 (caches: tag, index, offset, dirty bit, write-back) and L13 (multiprocessors).

## 1. What you must be able to do

1. Explain the cache coherence problem with the `allSum` example.
2. State the three properties of a coherent memory system.
3. Compare shared caches, snooping and directories. Compare write-update with write-invalidate.
4. Give the meaning of each state of MSI, MESI and MOESI.
5. Trace a sequence of loads and stores on two or three caches with MESI. For each access, say if there is a bus broadcast, and give the new state and tag of the row in each cache.
6. Find the shortest sequence of accesses that gives a target cache state. Explain why a given state cannot occur.
7. Count the bus requests of MSI and of MESI for one access sequence.
8. Trace a read miss in a directory system (dirty bit and presence vector).
9. Classify a coherence miss as true sharing or false sharing.

## 2. The ideas, one step at a time

### 2.1 More than one processor, and the new problem

L13 showed that many threads on one core (SMT) must share one cache and one set of processor resources. A system with more than one processor (or core) does not have these two problems: [s2]

- Each processor has its own caches. Thus there is no cache thrashing between the threads.
- Each processor has its own reservation stations (RS), reorder buffer (ROB), and so on. Thus there is no contention for processor resources.

But there is a new problem. [s3]

In a **shared-memory** system, all processors use the same memory. If there are no caches, shared memory is easy. There is only one copy of each data item, and it is in memory. If P1 writes, P2 can read the new value.

With caches, each cache holds its own copy of the data. The copies can become different. This is the **cache coherence problem**.

The classic example is a sum. `allSum` is shared. Each processor has a private `mySum`. Each processor does `allSum = allSum + mySum`. [s3]

Use these numbers: `allSum` = 10 in memory, `mySum` of P1 = 5, `mySum` of P2 = 7. The correct result is 22.

1. P1 loads `allSum` (10), adds 5, and stores 15. The value 15 is in the cache of P1 only. The line is dirty. Memory still has 10.
2. P2 loads `allSum` from memory. It gets 10. It adds 7 and stores 17. The value 17 is in the cache of P2 only.
3. Later, the two caches write their dirty lines back to memory.
4. If P1 writes back last, memory has 15. If P2 writes back last, memory has 17.

Each order of the write-backs gives a wrong result. The value 22 is never in memory.

**Check 1.** In the example, why does P2 get 10 and not 15 in step 2?

### 2.2 The definition of coherence

A memory system is **coherent** if it has these three properties. [s4]

1. A read R from address X on processor P1 returns the value of the most recent write W to X on P1, if no other processor wrote to X between W and R.
2. If P1 writes to X, and P2 reads X after a sufficient time, and there are no other writes to X between them, then the read of P2 returns the value that P1 wrote.
3. Writes to the same location are **serialized**: all processors see two writes to location X in the same order.

What each property means: [s5]

| Property | Short name | Meaning |
|---|---|---|
| 1 | Program order | If there is no sharing, each processor operates like a single processor. A processor reads what it wrote. |
| 2 | Writes become visible | All processors must see each write after some time. If P1 writes X and P2 continues to read X, P2 must get the new value at some time. |
| 3 | Causality | All processors agree on the order of the writes. |

Slide example for property 3 [s5]: X starts at 0. P1 sets X to 1. P2 waits until X is 1, and then sets X to 2. P3 must see at the end that X is 2. If processors could see the writes in different orders, P3 could see "2, then 1". Then P3 thinks that the final value is 1. That is wrong, because the write of 2 occurred because of the write of 1.

**Check 2.** P1 writes 5 to X. No other processor writes X. P2 reads X again and again for a very long time and always gets the old value. Which property is broken?

### 2.3 Three hardware schemes

There are three hardware schemes that keep caches coherent. [s6]

| Scheme | How it works | Limit |
|---|---|---|
| Shared caches | All processors use one cache. Coherence is automatic, because there is only one copy. | It does not scale. The L1 cache quickly becomes a bottleneck. |
| Snooping | Each cache monitors a broadcast network (for example a bus). Each cache that has a block keeps the sharing state of that block. | It needs a network on which all caches see each message. |
| Directory | For each block, the full sharing state is kept in one location (the directory). | The slide gives no limit. It works also with a point-to-point network, where a broadcast is not possible. |

The **sharing state** of a block tells which caches have the block and if a copy is dirty.

The remaining part of this lesson is: snooping (2.4 to 2.12), then directories (2.13), then coherence misses (2.14).

**Check 3.** Which scheme needs a broadcast network? Which scheme keeps the sharing state of a block in only one location?

### 2.4 Snooping: write-update and write-invalidate

**Snooping** means that each cache monitors ("snoops") all requests on the bus. It is typical for bus-based multiprocessors. [s7]

The bus carries one request at a time. Thus all caches see all requests in the same order. This order gives property 3. [s7]

There are two types of snooping protocol. They are different in what a write to shared data does. [s7]

| | Write-update (write broadcast) | Write-invalidate |
|---|---|---|
| A write to shared data | The writer broadcasts the new value. All other copies are updated. | The writer makes all other cached copies invalid. |
| Property 2 | Later reads return the new value from the local cache. | Later reads miss and get the new value. |
| Property 3 | All caches see the writes in the order of the broadcasts. One bus gives one order. | The invalidations on the bus give the order of the writes. |

Comparison in three situations: [s8]

| Situation | Write-update | Write-invalidate |
|---|---|---|
| One processor writes many times to one address (a burst) | Each write sends an update. | Possibly only the first write sends an invalidation. After that, no other cache has a copy. |
| One processor writes to different words of one block | One update for each word. | Possibly only the first write sends an invalidation. The invalidation is for the full block. |
| Producer-consumer: one processor writes, a different processor reads | The producer sends an update. The consumer reads the new value from its cache (a hit). | The producer invalidates the copy of the consumer. The read of the consumer misses, and the consumer must request the block. |

The word "possibly" is there because a different processor can read the block between two writes. Then the next write must invalidate again.

Which type is better depends on the application. But write-invalidate is simpler, and most multiprocessor-capable processors use it. [s8] MSI, MESI and MOESI are write-invalidate protocols.

**Check 4.** P0 and P1 each have a copy of a block. P0 writes 8 times to the same word. P1 does not access the block. How many bus messages does write-update send? How many does write-invalidate send?

### 2.5 The MSI protocol: three states

In the **MSI protocol**, each cache keeps one of three states for each block. The state replaces the valid bit and the dirty bit of L10. [s9]

| State of block B in cache C | Meaning | Read | Write |
|---|---|---|---|
| **I, Invalid** | B is not in C. | Needs a bus request. | Needs a bus request. |
| **S, Shared** | B is in C and it is clean. Other caches can have B also. C does not update memory when it replaces B. | No bus request. | Needs an **upgrade request** on the bus. |
| **M, Modified** | B is in C and it is dirty. No other cache has B. C must update memory when it replaces B. | No bus request. | No bus request. |

A **bus request** is a message that a cache puts on the bus. All other caches see it. The exams call this a **bus broadcast**.

The idea in one sentence: a cache can write a block only when it is sure that no other cache has a copy. State M gives that guarantee. State S does not.

**Check 5.** A cache has block B in state S. Its processor stores to B. Does the cache already have the data? Why does it still need the bus?

### 2.6 The MSI state diagram

Slide 10 shows the MSI state machine of one block in one cache. The diagram calls state M "Exclusive (read/write)", and the slide adds the note "Also called Modified". The diagram calls state S "Shared (read only)". [s10]

The diagram uses three bus requests. This lesson uses one name for each:

| Name in this lesson | Name on slide 10 | Other names | Meaning |
|---|---|---|---|
| **read request** | "read miss" | RdReq [s11] | "I need this block to read it." |
| **read-exclusive request** | "write miss" | read for ownership | "I need this block to write it. All other caches must drop it." |
| **upgrade request** | "invalidate" | upgrade [s9] | "I have this block in S and I will write it. All other caches must drop it." No data is necessary. |

The diagram has two types of arrows. Black arrows are events from the processor of this cache. Grey arrows are requests that this cache sees on the bus from other caches. Bold text is the action that this cache does.

**Processor-side transitions (black arrows):**

| State | Event from the processor | Action of this cache | Next state |
|---|---|---|---|
| I | CPU read | place read request on bus | S |
| I | CPU write | place read-exclusive request on bus | M |
| S | CPU read hit | none | S |
| S | CPU write | place upgrade request on bus | M |
| M | CPU read hit, CPU write hit | none | M |
| S | CPU read miss | place read request on bus | S (new block) |
| S | CPU write miss | place read-exclusive request on bus | M (new block) |
| M | CPU read miss | write-back data, place read request on bus | S (new block) |
| M | CPU write miss | write-back data, place read-exclusive request on bus | M (new block) |

The last four rows are **replacements**. A "CPU read miss" or "CPU write miss" in state S or M means: the processor accesses a different block that uses the same line. The old block goes out. If the old block is in M, the cache first writes it back to memory. This is the write-back of L10.

**Bus-side transitions (grey arrows):**

| State | Request from another cache for this block | Action of this cache | Next state |
|---|---|---|---|
| S | read-exclusive request ("write miss for this block") | none | I |
| S | upgrade request ("invalidate for this block") | none | I |
| M | read request ("read miss for block") | write-back block | S |
| M | read-exclusive request ("write miss for block") | write-back block | I |

The diagram does not draw two cases, because the state does not change: a cache in S that sees a read request stays in S, and a cache in I ignores all requests.

**Check 6.** A cache has a block in M. It sees a read request for this block from another cache. What does it do, and what is its next state? What if the request is a read-exclusive request?

### 2.7 Cache-to-cache transfers

**The problem.** P1 has block B in state M. P2 wants to read B and puts a read request on the bus. Memory has an old value of B. If P1 does nothing, memory supplies the old data to P2. That is wrong. What does P1 do? [s11]

**Solution 1: abort and retry.** [s11]

1. P1 cancels the request of P2.
2. P1 writes B back to memory.
3. P2 tries the read request again later. Memory now supplies the correct data.

This is slow. The data goes from P1 to memory and then from memory to P2. That is two memory latencies.

**Solution 2: intervention.** [s11]

1. P1 sets an "intervention" signal. The signal says: "I will supply the data."
2. Memory does not supply the data. Memory waits for the data of P1.
3. P1 sends the data on the bus. Memory is updated.
4. P2 snoops this transfer and takes the data.

A transfer of a block from one cache to another cache is a **cache-to-cache transfer**.

**Who supplies the data if the block is in S?** Intervention is clear when one cache has the block in M: no other cache has correct data, so that cache answers. If the block is in S, many caches can have it. Slide 12 gives three solutions: [s12]

1. Memory supplies the data.
2. The cache that wins arbitration supplies the data. This needs one more arbitration during a bus operation.
3. Add a state that is almost the same as S. It means: "Other caches possibly have this block in S, but if a cache requests the data, I supply it."

For an exam trace, this choice changes nothing. The states after the access are the same.

**Check 7.** Why is abort and retry slower than intervention?

### 2.8 The MSI example, step by step

Three processors, CPU0, CPU1 and CPU2, use block A. All caches start empty. "A'" is the value of A after one write. "A''" is the value after two writes. [s13-s18]

| Step | Access | Bus request | What occurs | CPU0 | CPU1 | CPU2 | Slide |
|---|---|---|---|---|---|---|---|
| 1 | CPU0 LD A | read request ("Need A to Rd!") | Memory supplies A. | S | - | - | s13 |
| 2 | CPU1 LD A | read request | Memory supplies A. | S | S | - | s14 |
| 3 | CPU2 ST A | read-exclusive request ("Need A to Wr!") | Memory supplies A. CPU0 and CPU1 drop their copies. CPU2 writes: A becomes A'. | I | I | M (A') | s15, s16 |
| 4 | CPU1 LD A | read request | CPU2 has A' in M. CPU2 supplies A' and goes to S. | I | S (A') | S (A') | s17 |
| 5 | CPU1 ST A | upgrade request ("Writing A!") | CPU2 drops its copy. CPU1 writes: A' becomes A''. | I | M (A'') | I | s18 |

Notes:

- In step 1, CPU0 gets state S although no other cache has A. MSI has no other state for a clean block.
- In step 4, slide 17 draws the transfer from CPU2 to CPU1. Slide 11 says that memory is also updated in an intervention. This agrees with the meaning of S: a block in S is clean.
- In steps 3 to 5, CPU0 keeps an old copy of A in state I. An invalid line still holds its old tag and old data. The cache does not use them.
- Each of the five steps needs one bus request. Total: 5.

**The rewind: the weak point of MSI.** [s19-s21] Start again with empty caches. Only CPU0 uses A.

| Step | Access | Bus request | CPU0 |
|---|---|---|---|
| 1 | CPU0 LD A | read request ("Need A to Rd!") | S |
| 2 | CPU0 ST A | upgrade request ("Writing A!") | M |

No other cache has A. But CPU0 is in S, and S means "other caches can have this block". Thus CPU0 must send the upgrade request. Nobody needs it.

"Read a data item, then write it" is very frequent for private data. In MSI it always costs **two** bus requests.

**Check 8.** In MSI, CPU0 reads then writes 100 different private blocks (blocks that no other processor uses). All 100 are not in the cache at the start. How many bus requests are there?

### 2.9 MESI: the Exclusive state

**MESI** adds one state: **E, Exclusive**. [s22]

- The data is valid and clean, as in S.
- But this is the only cached copy, as in M.

Benefit: fewer bus requests (the slide says "bandwidth reduction"). A cache that has a block in E can write it with no bus request, because it knows that no other cache has a copy. The state changes from E to M silently.

The same rewind with MESI: [s23-s24]

| Step | Access | Bus request | CPU0 |
|---|---|---|---|
| 1 | CPU0 LD A | read request | **E** |
| 2 | CPU0 ST A | **none** (slide 24 crosses out "Writing A!") | M |

One bus request, not two.

**How does a cache know if it must go to S or to E?** [s25-s26] Slide 25 shows the problem: CPU0 has A in E. CPU1 loads A and sends a read request. CPU0 sees the request and goes from E to S. But CPU1 does not know which state to use ("??").

The solution is one more bus line, the **"Share" signal**. [s26]

- The signal is 0, unless a cache pulls it to 1. This is a **hardwired OR**: the signal is 1 if one or more caches pull it.
- When a cache that has the block snoops a read request, it pulls "Share" to 1.
- The cache that requested the block goes to S if "Share" is 1. It goes to E if "Share" is 0.

Slide 27 shows the result: CPU0 says "Shared!", CPU0 is in S, and CPU1 gets the block in S.

**Check 9.** CPU0 has block A in E. CPU1 loads A. What are the two states after the access? Then CPU1 stores to A. Is there a bus request?

### 2.10 The full MESI table

This table is the rule set for all exam traces. It agrees with `01-CONVENTIONS.md`, section 9.

**Processor side: the processor of this cache accesses the block.**

| State of this cache | Load | Store |
|---|---|---|
| **M** | Hit. No bus request. Stay M. | Hit. No bus request. Stay M. |
| **E** | Hit. No bus request. Stay E. | Hit. **No bus request.** Go to M. |
| **S** | Hit. No bus request. Stay S. | Hit. **Upgrade request.** Go to M. |
| **I** (or the line holds a different tag) | Miss. **Read request.** Go to S if "Share" = 1. Go to E if "Share" = 0. | Miss. **Read-exclusive request.** Go to M. |

**Bus side: this cache snoops a request from another cache for a block that it has.**

| State of this cache | Read request | Read-exclusive request | Upgrade request |
|---|---|---|---|
| **M** | Supply the data. Memory gets the new data. Pull "Share". Go to **S**. | Supply the data. Go to **I**. | Cannot occur. |
| **E** | Pull "Share". Go to **S**. | Go to **I**. | Cannot occur. |
| **S** | Pull "Share". Stay **S**. | Go to **I**. | Go to **I**. |
| **I** (or a different tag) | No action. | No action. | No action. |

"Cannot occur": an upgrade request comes from a cache that has the block in S. Then no cache has the block in M or E.

The same rules as one list, for the exam question "Does this access result in a bus broadcast?":

- Load hit (M, E or S): **no** broadcast.
- Store hit in M: **no** broadcast.
- Store hit in E: **no** broadcast. This is the silent upgrade.
- Store hit in S: **yes**.
- Each miss (state I, or a different tag): **yes**.

Five more rules for traces. All are in the conventions, section 9.

1. **A hit needs two things:** the tag in the row is the tag of the address, and the state is not I.
2. **An invalid line keeps its tag.** The exam tables show the tag of a line in state I. When a cache invalidates a line, only the state changes.
3. **Replacement.** If the row holds a valid block with a different tag, the access is a miss. The old block goes out. If the old block is in M, the cache writes it back to memory. If it is in E or S, the cache drops it. The other caches do not change because of the old block.
4. **S stays S.** If one of two caches in S replaces its copy, the other cache stays in S. It is now the only cache with the block, but it does not know that. Its next store still needs an upgrade request.
5. **Different tag, no interaction.** Two caches interact only if the same row holds the **same tag** in both. A block in M in one cache does nothing to a block with a different tag in the other cache.

**Procedure for one access:**

1. Divide the address into tag, index and offset (L10). The index gives the row.
2. Look at this row in the cache of the processor that makes the access. Compare the tag. Read the state. Decide: hit or miss.
3. Look at the same row in each other cache. A cache "has the block" only if its tag is equal and its state is not I.
4. Use the processor-side table for the cache that makes the access. Use the bus-side table for each other cache that has the block.
5. Write the new state and tag of the row in each cache. If nothing changes, write the old content again.

**A small trace.** Two processors. Each cache is direct-mapped with four 16-byte blocks. Addresses are 8 bits. All lines start in I with tag 0.

- Offset = 4 bits (bits 3-0). Index = 2 bits (bits 5-4). Tag = 2 bits (bits 7-6).
- `0x40` = `01 00 0000`: tag 1, row 0. `0x44` and `0x48` are in the same block. `0x80` = `10 00 0000`: tag 2, row 0.

| # | Access | Row 0 before (P0 / P1) | Bus broadcast? | Row 0 after (P0 / P1) | Why |
|---|---|---|---|---|---|
| 1 | P0 LB 0x40 | I 0 / I 0 | Yes | E 1 / I 0 | Miss. No other cache has the block: E. |
| 2 | P0 SB 0x44 | E 1 / I 0 | **No** | M 1 / I 0 | Store hit in E. Silent upgrade. |
| 3 | P1 LB 0x48 | M 1 / I 0 | Yes | S 1 / S 1 | Miss. P0 supplies the data and goes from M to S. |
| 4 | P1 SB 0x40 | S 1 / S 1 | Yes | I 1 / M 1 | Store hit in S: upgrade request. P0 keeps tag 1 in state I. |
| 5 | P0 LB 0x80 | I 1 / M 1 | Yes | E 2 / M 1 | Miss on a different block. P1 has tag 1, not tag 2. Thus P0 gets E and P1 does not change. |
| 6 | P1 LB 0x40 | E 2 / M 1 | No | E 2 / M 1 | Load hit in M. |

**Check 10.** Continue the small trace. Access 7 is P1 SB 0x80. Is there a bus broadcast? What is row 0 in the two caches after it? Is there a write-back to memory?

### 2.11 Which states can exist together

Look at one block in two caches. These pairs are possible in MESI:

| Cache X | Cache Y | Possible? |
|---|---|---|
| M | I | Yes |
| E | I | Yes |
| S | S | Yes |
| S | I | Yes, if the table is given. See below. |
| I | I | Yes |
| M | M, E or S | **No.** M means "only copy". |
| E | E or S | **No.** E means "only copy". |

Here "I" also includes "the row holds a different tag".

**What each state tells you about the past.** Sample Final 2 asks for the shortest sequence of accesses that gives a target state, from the start state "all lines I with tag 0". Use these facts. They are for **two processors** and for that start state.

| You see in a row of cache X | What occurred |
|---|---|
| A tag that is not the start tag | The last access of X to this row was to the block with this tag. |
| M with tag t | X stored to block t. |
| E with tag t | X loaded block t, and cache Y did not have block t at that time. |
| S with tag t | One of the two caches loaded block t while the other cache had block t (state not I). |
| I with tag t (not the start tag) | X accessed block t. After that, Y **stored** to block t. Only a store by another processor makes a line invalid. |

Three results from these facts (two processors, start state all I):

- **The cache that made the most recent access to a row has a valid line in that row.** An access always ends in M, E or S.
- If X shows "I, tag t", then Y stored to block t after the last access of X. Y then has block t in M. Y can only change this by its own later accesses. Thus the row of Y shows: M with tag t, or E with tag t (see recipe 5), or a different tag. It never shows S with tag t or I with tag t.
- If X shows "S, tag t", then the row of Y shows: S with tag t, or a different tag in state E or M (Y replaced the block later). It never shows I with tag t.

**Recipes (two processors X and Y, block t):**

| Target | Shortest sequence | Length |
|---|---|---|
| 1. X: E t | X loads t | 1 |
| 2. X: M t | X stores t | 1 |
| 3. X: S t, Y: S t | X loads t, Y loads t | 2 |
| 4. X: M t, Y: I t | Y loads t, X stores t | 2 |
| 5. X: E t, Y: I t | Y loads t, X stores t, X loads a different block u of the same row, X loads t | 4 |
| 6. X: S t, Y: E u (same row, different block) | X loads t, Y loads t, Y loads u | 3 |
| 7. X: S t, Y: M u (same row, different block) | X loads t, Y loads t, Y stores u | 3 |

Recipe 5 is the difficult one. X needs a **clean** copy, and Y must show I with tag t. First make Y invalid (steps 1 and 2: X is now in M). Then X must lose the block and load it again. Step 3 replaces the block (X writes it back to memory). Step 4 loads it again. Y does not have it, so X gets E.

Rows are independent in a direct-mapped cache. If the target has more than one changed row, solve each row alone. Then put the sequences one after the other. The total length is the sum.

**"This state cannot happen. Explain why."** Write one or two sentences that use the facts above. Examples:

- "X: S t, Y: I t": Y is in I with tag t only if X stored to the block after the last access of Y. Then X is in M. X can get S only if Y has the block (not in I) at that time.
- "X: I t, Y: I t" (t is not the start tag): only a store by the other processor makes a line invalid. The processor that made the last access to this row has a valid line. Thus the two lines cannot both be invalid. A third processor would be necessary.
- "X: S t, Y: S u" in the same row, with different blocks t and u: the cache that loaded its block last found a different tag in the other cache. Thus "Share" was 0 and it got E, not S.

Two cautions:

- These "cannot happen" results are for two processors and the all-Invalid start. A **given** table on an exam can contain "S in one cache, I with the same tag in the other", or S lines with different tags in the two caches. Sample Final 1 does this. Do not say that the table is wrong. Apply the rules to it.
- The instructor key of Sample Final 2, part 4D, gives S to a cache that loads a block that the other cache does not have. With the rules of this lesson, that cache gets E. See `01-CONVENTIONS.md`, section 13. If an exam asks for a shortest sequence to "X: S t, Y: S u", write recipe 6 (X loads t, Y loads t, Y loads u). Add one sentence: "With strict MESI the last load gives E, because the other cache does not have block u."

**Check 11.** Two processors, start state all I with tag 0. Block t uses row 0. (a) Give the shortest sequence for "P0: I t, P1: M t". (b) Can "P0: M t, P1: E t" occur? Why?

### 2.12 MOESI: the Owned state

**MOESI** adds a fifth state, **O, Owned**. [s28]

| State | Meaning |
|---|---|
| **M, Modified** | I have the only copy, and it is dirty. Memory is stale (old). |
| **O, Owned** | I have the most up-to-date copy. Other caches can have copies too. I am responsible for supplying the data and for updating memory. |
| **E, Exclusive** | I have the only copy, and it is clean. |
| **S, Shared** | There are multiple copies. All are clean (memory is up to date). |
| **I, Invalid** | No copy. |

The use of O: in MESI, a cache in M that sees a read request must also update memory when it goes to S. With O, the cache can go from M to O. It supplies the data to the reader, and memory stays stale for now. The owner writes the block to memory later, when it replaces the block. O also answers the question of slide 12: the owner supplies the data when other caches share the block.

The sentence "it goes from M to O" is the usual use of the state. (Not in the slides. The slide gives only the meaning of each state.)

**Check 12.** In MOESI, a block is dirty and three caches have a copy. In which states can the three copies be?

### 2.13 Directory-based coherence

Snooping needs a broadcast: all caches must see each request. That does not scale to many processors. A **directory** decides who can write, and when, **with no broadcasts**. It works with any point-to-point network, not only with a bus. It is typical in **distributed shared memory**. [s29]

Terms:

- A **node** is one processor with its cache, a part of the memory, and a directory for that part of the memory.
- The **home node** of a block is the node whose memory holds the block.
- For each block of its local memory, the local directory has one **directory entry**. The entry tells who has cached copies of the block, and in which state. [s29]

**The basic scheme.** Each entry has: [s30]

- one **dirty bit** (D). D = 1 if there is a dirty cached copy.
- a **presence vector** (P), with one bit for each node. P[k] = 1 means that node k **may** have a cached copy.

All misses go to the home node of the block. The directory does the necessary coherence actions. At the end, the directory answers with the data. [s30]

**Read miss.** Processor Pk has a read miss on block B. [s31]

1. Pk sends a request to the home node of B.
2. The directory controller finds the entry for B and checks the D bit.
3. If D = 0:
   1. The directory reads memory and sends the data back to Pk.
   2. The directory sets P[k].
4. If D = 1:
   1. The directory requests the block from the processor whose P bit is 1. (With D = 1, only one P bit is 1. That processor is the owner.)
   2. When the block arrives, the directory updates memory.
   3. The directory clears the D bit.
   4. The directory sends the block to Pk and sets P[k].

After a read miss with D = 1, the slide does not clear the P bit of the old owner. The old owner keeps a clean copy. Thus two P bits are 1 after the access.

**Write miss.** (Not in the slides. This is the usual extension of the basic scheme. My assumptions: caches use the states M, S and I, and the directory waits for each acknowledgement.) Processor Pk wants to write block B.

1. Pk sends a request to the home node of B.
2. If D = 0: the directory sends an invalidation to each node whose P bit is 1 (not to Pk). Each node drops its copy and sends an acknowledgement. The directory clears those P bits.
3. If D = 1: the directory requests the block from the owner. The owner sends the block and makes its copy invalid. The directory clears the P bit of the owner.
4. The directory sends the block to Pk. If Pk already has the block in S (an upgrade), the directory sends only the permission.
5. The directory sets P[k] and sets D = 1. Now P[k] is the only P bit that is 1.

**How the system operates.** [s32]

- A **network controller** is connected to each bus. It is a **proxy** for the remote caches and memories. A proxy acts in the place of something else.
  - It forwards requests for remote addresses to the home node. It puts the responses from the home node on the bus.
  - It puts requests from the home node on the bus. It sends the responses of the cache back to the home node.
- Each cache still has its own coherence state (for example MESI). The directory is there only to prevent broadcasts and to put the accesses to each location in one order.
- The simplest scheme for order: if access A1 to block B is not fully processed by the directory when access A2 to block B arrives, A2 waits in a **queue** until A1 is done.

Why "may have" a copy: a cache can replace a clean block and not tell the directory. Then the P bit stays 1 although the copy is gone. (Not in the slides. The slide only says "may".)

**Check 13.** A system has four nodes, P0 to P3. The entry of block B is D = 1, P = 0010 (the bits are P[0] P[1] P[2] P[3], so only P[2] is 1). P0 has a read miss on B. Give the steps. Give D and P after the access.

### 2.14 Coherence misses: the fourth C

L11 has three types of cache miss: compulsory, capacity and conflict. A shared-memory system has a fourth type: the **coherence miss**. [s33]

A coherence miss is a miss on a block that the cache had, but another cache invalidated it.

There are two sources: [s33]

- **True sharing:** different processors access the **same data**.
- **False sharing:** different processors access **different data**, but the data items are in the **same block**.

Coherence states are for a full block, not for a word. A write to one word invalidates the full block in the other caches. Thus false sharing causes misses that the program does not need.

How to classify a coherence miss:

1. Find the time at which this cache lost the block.
2. Look at the stores that other processors made to the block from that time until now.
3. If one of these stores wrote the data item that this access uses, the miss is a true sharing miss. The processor needs the new value.
4. If these stores wrote only other data items of the block, the miss is a false sharing miss.

(The slides give only the two definitions. This four-step test is my method. It is not in the slides.)

How to remove false sharing: put the data items in different blocks (for example, add padding between them). (Not in the slides.) True sharing misses stay, because the processors really communicate.

**Check 14.** Variables `a` and `b` are in the same block. P0 only writes `a`. P1 only reads `b`. P1 gets many misses on `b`. Which type of miss is it?

## 3. Worked examples (exam style)

### Example A: a table trace (the style of Sample Final 1)

Two processors. Each has a direct-mapped cache with sixteen 16-byte blocks. Addresses are 16-bit physical addresses. The protocol is MESI. These rows of the two caches are used (the other rows are not shown):

| Row | P0 State | P0 Tag | P1 State | P1 Tag |
|---|---|---|---|---|
| 2 | S | 0x3A | S | 0x3A |
| 5 | E | 0x10 | I | 0x10 |
| 9 | M | 0x7C | I | 0x7C |
| B | I | 0x44 | M | 0x44 |
| E | S | 0x21 | E | 0x55 |

**Step 1: breakdown.** Offset = log2(16) = 4 bits = the last hex digit. Index = log2(16) = 4 bits = the third hex digit. Tag = the first two hex digits. Example: `0x3A2C` has tag 0x3A, row 2, offset C.

**Step 2: the accesses, in order.**

| # | Access | Tag, row | Row before (P0 / P1) | Bus broadcast? | Row after (P0 / P1) |
|---|---|---|---|---|---|
| 1 | P0 SB 0x3A2C | 0x3A, row 2 | S 3A / S 3A | **Yes** | M 3A / I 3A |
| 2 | P0 SB 0x1050 | 0x10, row 5 | E 10 / I 10 | **No** | M 10 / I 10 |
| 3 | P1 LB 0x7C98 | 0x7C, row 9 | M 7C / I 7C | **Yes** | S 7C / S 7C |
| 4 | P0 LB 0x44B0 | 0x44, row B | I 44 / M 44 | **Yes** | S 44 / S 44 |
| 5 | P1 SB 0x21E4 | 0x21, row E | S 21 / E 55 | **Yes** | I 21 / M 21 |

Why:

1. Store hit in S. Upgrade request. The other copy becomes invalid and keeps its tag.
2. Store hit in E. No bus request. P1 does not change.
3. Load miss (state I). P0 has the block in M. P0 supplies the data, memory gets the new data, and the two caches are in S.
4. The same as access 3 with the processors exchanged.
5. The row of P1 holds tag 0x55, not 0x21. This is a miss, and a replacement. The old block (0x55) is in E, thus clean: no write-back. P1 sends a read-exclusive request. P0 has block 0x21 in S and makes it invalid. P1 gets M with tag 0x21.

### Example B: shortest sequences and impossible states (the style of Sample Final 2)

Two processors. Each has a direct-mapped cache with two 4-byte blocks. Addresses are 8 bits. MESI. All lines start in I with tag 0.

**Breakdown.** Offset = 2 bits (bits 1-0). Index = 1 bit (bit 2). Tag = bits 7-3. The address of the block with tag t in row r is t × 8 + r × 4. Thus tag 3, row 0 is `0x18`. Tag 2, row 0 is `0x10`. Tag 1, row 0 is `0x08`.

In all targets, row 1 of the two caches is "I, tag 0". Thus no access can use row 1.

**Target 1.** P0 row 0: S 3. P1 row 0: S 3.

Recipe 3. `P0 L 0x18`, `P1 L 0x18`. **2 accesses.** The first load gives E. The second load makes the two caches S.

**Target 2.** P0 row 0: M 3. P1 row 0: I 3.

P1 shows tag 3, so P1 accessed the block. P1 is invalid, so P0 stored after that. Recipe 4. `P1 L 0x18`, `P0 S 0x18`. **2 accesses.** One access is not sufficient: `P0 S 0x18` alone leaves tag 0 in P1.

**Target 3.** P0 row 0: E 3. P1 row 0: I 3.

Recipe 5. **4 accesses:**

| # | Access | P0 row 0 | P1 row 0 |
|---|---|---|---|
| 1 | P1 L 0x18 | I 0 | E 3 |
| 2 | P0 S 0x18 | M 3 | I 3 |
| 3 | P0 L 0x08 | E 1 | I 3 |
| 4 | P0 L 0x18 | E 3 | I 3 |

Access 3 replaces block 3 in P0 (with a write-back, because it is in M). Access 4 loads it again. P1 does not have it, so P0 gets E.

**Target 4.** P0 row 0: E 2. P1 row 0: S 3.

P1 is in S, so P0 had block 3 when one of them loaded it. P0 replaced it later with block 2. Recipe 6. `P0 L 0x18`, `P1 L 0x18`, `P0 L 0x10`. **3 accesses.** P1 stays in S (rule "S stays S").

**Target 5.** P0 row 0: I 3. P1 row 0: S 3. **Cannot happen.** P0 is invalid with tag 3 only if P1 stored to the block after the last access of P0. That puts P1 in M. P1 can get S only if P0 has the block in a state that is not I.

**Target 6.** P0 row 0: I 3. P1 row 0: I 3. **Cannot happen.** Only a store by the other processor invalidates a line. That store leaves the storing processor in M. The processor that made the last access to row 0 has a valid line. A third processor would be necessary to invalidate both.

**Target 7.** P0 row 0: S 2. P1 row 0: S 3. **Cannot happen** with strict MESI. One of the two caches loaded its block last. At that time the other cache held a different tag. Thus "Share" was 0, and the last cache got E, not S.

### Example C: MSI and MESI bus requests

Three processors. One block X. All caches start in I. Count the bus requests for each protocol.

| # | Access | MSI request | MSI states (P0 P1 P2) | MESI request | MESI states (P0 P1 P2) |
|---|---|---|---|---|---|
| 1 | P0 LD X | read | S I I | read | E I I |
| 2 | P0 ST X | upgrade | M I I | **none** | M I I |
| 3 | P1 LD X | read | S S I | read | S S I |
| 4 | P2 LD X | read | S S S | read | S S S |
| 5 | P2 ST X | upgrade | I I M | upgrade | I I M |
| 6 | P2 ST X | none | I I M | none | I I M |

**MSI: 5 bus requests. MESI: 4 bus requests.** The only difference is access 2. P0 loaded X when no other cache had it. MESI gave E, so the store is silent. In access 5, P2 is in S in the two protocols, so the two protocols need the upgrade request.

### Example D: true sharing and false sharing

Block size is 16 bytes. `int x` is at address `0x100`. `int y` is at address `0x104`. The two variables are in the block `0x100` to `0x10F`. Two processors use MESI. The caches start empty. A store that finds the block in S is a hit (it needs an upgrade request, but it is not a miss).

| # | Access | Hit or miss | Type of miss | States after (P0 P1) |
|---|---|---|---|---|
| 1 | P0 LD x | miss | first access (compulsory) | E I |
| 2 | P1 LD y | miss | first access (compulsory) | S S |
| 3 | P0 ST x | hit (upgrade) | | M I |
| 4 | P1 LD y | miss | **false sharing** | S S |
| 5 | P1 LD x | hit | | S S |
| 6 | P1 ST x | hit (upgrade) | | I M |
| 7 | P0 LD x | miss | **true sharing** | S S |

- Access 4: P1 lost the block in access 3, when P0 wrote `x`. P1 now reads `y`. Nobody wrote `y`. The miss is false sharing.
- Access 7: P0 lost the block in access 6, when P1 wrote `x`. P0 now reads `x`. It needs the new value. The miss is true sharing.

### Example E: a directory trace

Three nodes: N0, N1 and N2. N0 is the home node of block B. N0 does not access B in this example. At the start, D = 0 and P = 000 (the bits are P[0] P[1] P[2]). The caches use M, S and I.

| # | Access | Messages | D after | P after |
|---|---|---|---|---|
| 1 | N1 LD B | N1 to home: read request. Home reads memory. Home to N1: data. | 0 | 010 |
| 2 | N2 ST B | N2 to home: write request. Home to N1: invalidate. N1 to home: acknowledge. Home to N2: data. | 1 | 001 |
| 3 | N1 LD B | N1 to home: read request. D = 1, so home to N2: send the block. N2 to home: data. Home updates memory. Home to N1: data. | 0 | 011 |
| 4 | N1 ST B | N1 to home: upgrade request. Home to N2: invalidate. N2 to home: acknowledge. Home to N1: permission. | 1 | 010 |

Accesses 1 and 3 are the two read-miss cases of slide 31. Accesses 2 and 4 use the write-miss steps of section 2.13 (not in the slides).

No message goes to a node that has nothing to do with the block. That is the purpose of the directory.

## 4. Common mistakes

- You say "no broadcast" for a store to a block in S, because "the cache already has the data". Correct: S needs an upgrade request.
- You say "broadcast" for a store to a block in E. Correct: E goes to M silently. This is the purpose of E.
- You give S to a load miss when no other cache has the block. Correct: E. You give E when another cache has the block. Correct: S, and the other cache also goes to S (from M or E).
- You compare only the state and not the tag. A line in M with a different tag is a miss, and the other cache with a different tag does not react.
- You change the tag of a line when it becomes invalid. Correct: the tag stays.
- You change S to E in a cache when the other cache replaces its copy. Correct: S stays S.
- You forget the write-back when a miss replaces a block in M.
- In a "shortest sequence" problem, you forget that an invalid line with a new tag needs two events: an access by that processor, and then a store by the other processor.
- You try to reach "E in one cache, I with the same tag in the other" in two accesses. It needs four.
- In MSI, you give E to the first reader. MSI has no E. The first reader gets S.
- You mix write-update and write-invalidate. Update sends the new value on each write. Invalidate sends one message and then writes locally.
- You call each miss after an invalidation "false sharing". Check if the other processor wrote the same data item.
- In a directory read miss with D = 1, you forget to clear D and to update memory.

## 5. Summary sheet

```
Coherent = (1) a processor reads its own last write   (program order)
           (2) a write becomes visible to all          (after a sufficient time)
           (3) all see writes to X in one order        (serialized, causality)

Schemes:   shared cache (does not scale) | snooping (broadcast bus) | directory (point-to-point)
Snooping:  write-update (send value on each write) | write-invalidate (kill other copies, then write locally)

States:    M = only copy, dirty      E = only copy, clean
           S = clean, others can have it      I = invalid (tag stays in the line)
           O (MOESI) = most recent copy, others can have copies, I supply data and update memory

MESI, this processor:           Load                  Store
   M                            no bus, M             no bus, M
   E                            no bus, E             NO BUS, M
   S                            no bus, S             upgrade request, M
   I or different tag           read request,         read-exclusive request, M
                                S if Share=1, E if Share=0
MESI, snooped request:          read          read-exclusive     upgrade
   M                            supply, S     supply, I          -
   E                            S             I                  -
   S                            S             I                  I

MSI = MESI without E: a load miss always gives S. Read-then-write of private data: MSI 2 requests, MESI 1.
Replacement: old block in M -> write-back. Other caches do not change. S stays S.
Never together for one block: M+M, M+E, M+S, E+E, E+S.

Shortest sequences (2 processors, all-Invalid start):
   S,S = 2      M,I(same tag) = 2      E,I(same tag) = 4      S t , E u or M u (same row) = 3
Cannot be reached: S t + I t      I t + I t (changed tags)      S t + S u (same row, t != u)

Directory entry: D bit + presence vector P.
   Read miss, D=0: memory sends data, set P[k].
   Read miss, D=1: get block from owner, update memory, clear D, send data, set P[k].
Coherence miss = had the block, another cache invalidated it.
   True sharing: same data.   False sharing: different data, same block.
```

## 6. Answers to the checks

1. The value 15 is only in the cache of P1. Memory still has 10, and nothing tells P2 that a newer copy exists.
2. Property 2. A write must become visible to all processors after a sufficient time.
3. Snooping needs a broadcast network. The directory keeps the full sharing state of a block in one location.
4. Write-update: 8 messages (one for each write). Write-invalidate: 1 message (the first write invalidates the copy of P1, the next 7 writes are local).
5. Yes, it has the data. It needs the bus because other caches can have copies. The upgrade request makes those copies invalid.
6. Read request: it writes the block back (it supplies the data) and goes to S. Read-exclusive request: it writes the block back and goes to I.
7. Abort and retry moves the data from P1 to memory and then from memory to P2: two memory latencies. With intervention, P1 puts the data on the bus one time, and P2 and memory take it together.
8. 200. Each block needs a read request and then an upgrade request. (MESI needs 100.)
9. After the load: CPU0 is S and CPU1 is S. The store of CPU1 finds S, so there is a bus request (upgrade). After it, CPU1 is M and CPU0 is I.
10. P1 has tag 1 in M in row 0. The address `0x80` has tag 2. This is a miss: yes, there is a bus broadcast (read-exclusive request). P1 writes the old block (tag 1) back to memory. P0 has block 2 in E and makes it invalid. After the access: P0 = I 2, P1 = M 2.
11. (a) `P0 L t`, `P1 S t`. Two accesses. (`P0 S t`, `P1 S t` is also correct.) (b) No. M means that P0 has the only copy. A store by P0 invalidates the copy of P1. If P1 loads the block after that, P0 goes from M to S and P1 gets S.
12. One copy is in O. The other two are in S. M is not possible, because M means "only copy". The cache in O is responsible for supplying the data and for updating memory.
13. P0 sends a read request to the home node. The directory finds D = 1. It requests the block from P2. When the block arrives, the directory updates memory and clears D. It sends the block to P0 and sets P[0]. After the access: D = 0, P = 1010.
14. False sharing. P0 and P1 use different data items in the same block. Each write to `a` invalidates the block in the cache of P1.

## 7. Notes for the tutor

- This lecture is new to the learner and it is one of the most exam-heavy lectures. Teach in the order of section 2. Each subsection is one step. Ask the check question before you continue.
- The learner knows L10: tag, index, offset, dirty bit, write-back, direct-mapped caches. Do not teach these again. Ask for an address breakdown as a warm-up.
- Spend most time on 2.10 (the MESI table and the procedure), 2.11 (states that exist together, recipes, "cannot happen") and Examples A and B. These are the two exam problem types.
- Make the learner say the answer to these three questions for each access: "Hit or miss?", "Who else has the block?", "Bus broadcast?". Do this until it is automatic.
- The usual errors are: store in S (broadcast: yes), store in E (broadcast: no), a row with a different tag (miss, no interaction with the other cache), and the tag of an invalid line (it stays).
- For 2.6, the learner does not have to draw the diagram of slide 10 from memory. The learner must be able to give the next state and the bus action for each event.
- MSI (2.8) is on the exam only as a comparison with MESI. Example C is sufficient.
- 2.12 (MOESI) and 2.13 (directory) are definition-level. The write-miss steps of the directory are not in the slides. Tell the learner that.
- Do not use rules from other textbooks (for example, MESI variants where E or S caches supply data, or where S changes to E). Use `01-CONVENTIONS.md`, section 9.
- Sample Final 1 P3 and Sample Final 2 P4 are reserved for timed practice. Do not use them as examples. The note about part 4D in section 2.11 is sufficient.
- Synchronization and sequential consistency are in L15. Do not teach them here.
- After the lesson, send the learner to `problems/P14-coherence.md`. B1 to B4 are the most important problems.
