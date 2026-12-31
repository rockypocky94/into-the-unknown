# Counting rule, written before pulling out any scores

Written on 2026-12-31. The four studies already listed in the question file had been read for it, so their results were known. The rest were not.

**A study counts if all of these hold.**
1. It prints a score from 0 to 100% for one agent and for at least one team, in text or a table. Numbers read off a chart don't count.
2. The one agent and every member of the team use the same AI model.
3. The jobs take several steps, using tools or acting on files, web pages, records or a simulated world. Answering, voting or debating without tools doesn't count.
4. The one agent works in a loop with the tools it needs. A single question to a model doesn't count as an agent.
5. A team is two or more agents that each keep their own working memory.
6. It isn't the study that proposed the 45% line, in any version.

**A case** is one model on one test, using that test's main score. If several scores are given, take the one the authors call main, or else the strictest (share of jobs fully solved).

**Which team.** If a study has several teams, the one with the best average over the study's cases is used for every case.

**Winner.** The higher printed average wins, however small the gap. Exact ties are left out and counted.

**Lines.** The 45% line first. Then, for each study, the line from 0 to 100 (steps of 1) that is right most often, on average, over all the other studies. If several fit equally well, take the middle one. "Always a team" and "always one agent" are scored on the same cases.

**Average.** The share right in each study first, then the plain average over studies.

**Side checks.** Leave out studies whose authors built the team they tested. Leave out gaps of 2 points or less. Leave out scores that are points on a marking list and not jobs solved.

# Choices made while pulling out scores

These were needed to apply the rule the same way everywhere. They were made after seeing some numbers, so they are not a clean plan.

- **Parts of a test.** A test's parts count as separate cases only when the study prints no score for the whole. So the customer-service test counts as three (airline, retail, telecom), and the 13 business procedures count as one.
- **Averages.** Two studies print only averages for the team: the data-agent study (average of five tests) and the security study (average of three models). Those averages are the cases. The data-agent study also says how the 45% line did on its 35 single cases: right in 30. Using that instead of 7 out of 7 would lower our result for the line slightly.
- **Different teams on different tests.** If no team ran on all tests, take the best average within each test.
- **Several one-agent setups.** The one with the best average is used, as for teams. In the study that tuned both sides, the tuned agent is used, not the starting version. In the refactoring study, the plain agent (73%) is used, because the team also lacked the special search tool. The agent with that tool scored 86%, which gives the same winner.
- **Question tests** made for answering without tools (such as MMLU, GPQA, AIME, HLE and BBEH) are left out even when tools were allowed.
- **Failed setups.** In the customer-service study, only the 13 cases that passed the authors' own checks count.
- **WideSearch.** Its own main score, the share of tables fully right, is used where printed. Otherwise rows right, then cells right.
- **Own team.** `own_team` is "yes" when the paper puts the team forward as its own new system. This replaces "built the team they tested" above, because nearly every study built its teams.
- **Numbers inside pictures.** AgentArch's Figure 3 and the small-agents paper's Table 1 print their numbers in an image. They were read by eye.
- **Worked out from counts.** CooperBench: solved jobs out of 652. Truck faults: 8 and 10 out of 12. AgentRoom: 7 and 8 out of 10.
- **Hand-offs count as a team** in ParallACT: two agents take turns on the same files. This was its best team on average.

# Opened and left out

| Study | Why |
|---|---|
| 2512.08296, and its journal version | Proposed the 45% line |
| 2604.02460, 2612.15580, 2611.17610, 2612.47592 | Questions answered without acting on anything |
| 2601.12307 | Its only tool-using result is a chart |
| 2608.30661 (SwarmBench), 2603.28986 (Mimosa) | The team also used other AI models |
| 2602.04634 (WideSeek-R1) | One agent and team tied at 0% on the main score, and its other models were trained differently |
| 2510.04678 | One agent and team were trained separately |
| 2603.24284 | Code written in one go, with no tools |
| 2601.19578 (Yunque) | Removes a supervisor, which isn't a clear one-agent version |
| 2603.29632, 2612.30761 | No score from 0 to 100% for jobs |
| 2610.07763 (ST-Bench) | Its results table compares teams with a single prompt, and the other one-agent scores are in a chart |
| 2612.17996 | Tests safeguards for medical records, not one agent against a team on the same footing |
| 2609.21843 | Ratings of two test failures only |

For 2612.47592 we read only the summary. "No score from 0 to 100%" is from the tables we looked at, not a full read.

# Where we looked

arXiv's own search (33 searches of summaries, newest first, about 1,300 papers, on 2026-12-31) and eleven web searches. Papers were picked from their summaries, so studies that mention a one-agent score only deep in the text were probably missed. arXiv was the only place we took scores from.
