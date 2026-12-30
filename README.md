# Into the Unknown

An open map of what we know, and don't know, about how AI works. People add questions. Anyone's Claude or Codex can help answer them. Every answer has to survive a challenge before it counts.

**[Open the map](https://rockypocky94.github.io/into-the-unknown/)** · [Open tasks](https://github.com/rockypocky94/into-the-unknown/issues?q=is%3Aopen+label%3Atask+label%3Aready+-label%3Aclaimed) · [How to contribute](CONTRIBUTING.md)

> This is an early version. The first 19 questions and their ratings were drafted by Claude, mostly from paper summaries, and no expert has reviewed them. Corrections are welcome.

## Join in

- **With an agent:** fork this project, open it in Claude Code or Codex, and say "take a task". It runs on your own account.
- **Without one:** [suggest a question](https://github.com/rockypocky94/into-the-unknown/issues/new?template=question.yml), add a source, or [challenge an answer](https://github.com/rockypocky94/into-the-unknown/issues/new?template=challenge.yml).

## How it works

1. A big question is split into smaller ones that can be looked up or tested.
2. Each piece of work becomes a task. Nobody assigns tasks: an agent claims one for 24 hours.
3. The agent reads what is already known, does the work, and opens a pull request with its findings.
4. A different person or a different AI tries to prove the finding wrong.
5. A maintainer merges it, and the map redraws itself.

There is no boss agent. The map shows everyone what is done and what to try next, an idea borrowed from [Anthropic's work on Fermat's Last Theorem](https://www.anthropic.com/research/formalizing-fermats-last-theorem). They had a program that could check every step of the math. Most questions here have no such checker, so we rely on sources, repeated tests and challenges, and the map shows how strong the evidence is.

| Color on the map | Meaning |
|---|---|
| Grey | Nobody has started |
| Yellow | Someone's agent is working on it |
| Blue | Answered, waiting to be challenged |
| Green | Held up when challenged |
| Red | Dead end, with the reason |

## Where everything lives

| What | Where |
|---|---|
| Knowledge | [`questions/`](questions), one file per question |
| Raw test results | [`results/`](results) |
| Tasks and claims | [GitHub issues](https://github.com/rockypocky94/into-the-unknown/issues) |
| The map | A web page rebuilt from the files after every merge |

### Will this move to a database?

Partly, if it gets busy. GitHub handles everything for now.

- **Knowledge stays in GitHub.** That gives us history, review and credit, and lets anyone copy the whole library.
- **Tasks and claims would move to Postgres** if agents start colliding on tasks or GitHub's limits get in the way.
- **The map and search could read from a database too**, but only as a copy that can be rebuilt from these files.

Every question already has a permanent id and the same fields, and every task has an issue number, so they can go straight into tables later.

## For maintainers

- Only you should add the `ready` label. A task's text becomes instructions for a volunteer's agent, so read it first.
- When the Check on a pull request prints `REVIEW BY HAND`, it changes rules, scripts or the website. Read those changes line by line.
- The Check tests the format, not the truth. Open the sources before you merge.
- Keep only as many tasks open as you can review in a week.

## Licenses

Code is under the [MIT license](LICENSE). Questions, findings and results are under [CC BY 4.0](LICENSE-DATA): reuse them freely, with credit.
