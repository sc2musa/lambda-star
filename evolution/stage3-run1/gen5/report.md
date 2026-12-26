# stage3-run1-gen5

Decision: candidate. It has passed offline checks only; no live game was run.

The parent, stage3-run1-gen4, won 16 of 16 games. On the same seeds this candidate can only tie or get worse, so the paired test cannot show a gain. The change is meant to add safety in games not yet seen.

**Fault found.** The parent counts enemies as a home threat only within 20 of a town hall. The AI's waves fight our army 18-28 away. In 15 of 16 games the policy saw less than half of the force it was fighting. About 38,000 of the 60,000 value lost in home fights was lost that way. In game 07 at 8:42 it left defend mode during the fight and sent three Roaches back while eleven fought on.

**Changes** (everything else is retained)
- G1: the whole enemy force in contact with our army, up to 30 from a town hall, counts as the threat.
- G2: posted Queens support these fights up to 28 away.
- G3: a contact with no enemy at a base holds the army for at most 90 s.
- G4: the big wave counts as beaten only if most of it is gone.

**Checks**
- Orders are identical to the parent before 7:35 in all 16 replays, and first launches are within 3 s.
- In the game 07 fight, orders back to the staging point fell from 113 of 197 to 0 of 218.
- A crude fight simulation lost 2-20% less value than the parent while killing about the same (4% less in the case with the 20%). It has no terrain and does not model the real AI.

**Watch for** more Queen losses before 12:00, and longer gaps between attacks after 12:00.
