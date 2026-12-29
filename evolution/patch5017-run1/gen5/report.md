# patch5017-run1-gen5 (solo, task plan; editing parent patch5017-run1-gen3)

Decision: plan + candidate.

What the evidence shows
- Parent gen3 vs CheatInsane Zerg (AcropolisLE, 5.0.17): 18 wins, 09 defeat (12:12), 12 time limit.
- gen4 (C1 commit check + C2 finishing push on this parent) won 09 and changed nothing else before 34:00. It was retained only because 12 stayed a time limit (1 improved pair; the rule needs 2).
- In gen4's 12 the AI was down to 1 worker and 0 townhalls at 40:00. Its main was razed at 39:19-39:59, and a Greater Spire, an Evolution Chamber, a Lurker Den and an Extractor at (22.5,56.5) were still alive. Before that, the army walked from the enemy natural to (47,28) and back (37:00-38:40), and left the bottom-left cluster to chase a 4%-built Hatchery.

Changes (plan.json C1-C5; everything else is the parent's strategy)
- C1 and C2 are ported unchanged from gen4.
- C3: from 34:00, once the attacking army has weighed at least 2.0x the decaying enemy estimate for 5 s, the main army takes the nearest remembered structure of any type.
- C4: during that latch, a one-third detachment (at least 14 supply of Roach/Ravager/Hydralisk/Zergling) clears a second structure cluster. It rejoins the army when out-weighed (<1.0), on unseen damage, on a stall, when the latch drops or when no structures remain.
- C5: identity and documentation. New state is scalars plus one detachment record that is pruned to live tags.

Offline verification (no live games)
- The policy loads with code_policy (UNIT_TYPES unchanged).
- Divergence replay against recorded intents: 17 of 20 parent traces are identical. 09 changes from 442.5 s and reproduces gen4's winning 09 trace with 0 differing ticks. 12 follows gen4 until 2177.9 s. 02 changes only from 2045 s, when the AI had 3 workers; the parent won at 2066 s.
- 28/28 behaviour checks pass: latch, targeting, forming the detachment, pruning dead members, abort, unseen damage, retarget, dissolve, one command per unit.
- state_growth stays flat at 25-38 KB; mean tick time is 1.1-2.9 ms.

Unresolved
- The closed-loop effect of C3/C4 in 12 after 36:18 cannot be replayed offline.
- Whether the other games repeat depends on seeds and determinism being the same as in the supplied games.
