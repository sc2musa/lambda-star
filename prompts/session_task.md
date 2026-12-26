Agent: solo_agent
Task: solo
Revision: 0
INPUT: <session folder>/input
OUTPUT: <session folder>/output
Python: <path of the Python interpreter>
Prepared UTC: 2026-12-12T11:48:24.179582+00:00
Call time limit: 21600 seconds
Read the role instructions and assigned task. Preserve all prior evidence.
Read INPUT/strategy_context.json for current match settings and metric definitions; historical feedback is not the next match configuration.
Run Python with -B; frozen inputs must not receive bytecode caches.
No SC2 or other agent calls. A postmortem must inspect the supplied actual traces.
