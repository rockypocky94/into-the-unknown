# Work kept when a defence is switched on

`python3 results/hidden-instructions-and-lost-work/63/build.py` recounts everything from `table.csv`.

- `table.csv`: one line per result, as printed in the paper with that arXiv number. `who_tested` is `outside` (counts), `makers` or `shared` (at least one author also made the defence); the last two don't count. In `makers`, a few lines are a team's own comparison defences.
- `rules.csv`: what each defence does and whose rules it used.

## How results were counted

- One result is one defence, one AI and one set of jobs, scored with and without the defence and with no attack.
- It passes if the score with the defence is at least 0.9 of the score without it. A defence passes a kind of job if more than half of its outside results pass.
- Left out: numbers copied from another paper, scores of zero without the defence, scores for only one step of a job, and scores that mix kinds of job.
- Study 2611.07640 gives only an average over five AIs, so each average counts as one result.
- `Repeat the request` joins "repeat prompt" and "sandwich". `Warning in the prompt` joins "reminder", "instructional" and WASP's warning. `ProtectAI` includes "PI detector".

## Kinds of job

- Office messages and files: AgentDojo Workspace and Slack; the Productivity set in 2611.07640; DTap Workflow and OS-FS (files).
- Money, shopping and travel: AgentDojo Banking and Travel; AgentDyn Shopping; the Marketplace set in 2611.07640; tau-bench and tau2-bench airline and retail; VitaBench; DTap Travel, Finance and Customer Service (refunds and returns).
- Computer screen or web browser: OSWorld, OSWorld-MCP, WebArena, WASP, UCM-B, MicroNet, Mind2Web, WebArena-Infinity, REAL, SOP Bench; DTap Browser, Windows and macOS.
- Job sets that fit no kind, such as coding, law and medicine, are left out.

The makers' tests aren't complete: these are the ones found in papers already opened.
