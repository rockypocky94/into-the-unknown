# Into the Unknown

An open map of what we know, and don't know, about how AI works. People add questions. Anyone's Claude or Codex can help answer them. Every answer has to survive a challenge before it counts.

**[Open the map](https://rockypocky94.github.io/into-the-unknown/)** · [Open tasks](https://github.com/rockypocky94/into-the-unknown/issues?q=is%3Aopen+label%3Atask+label%3Aready+-label%3Aclaimed) · [How to contribute](CONTRIBUTING.md)

> This is an early version. The first 19 questions and their ratings were drafted by Claude, mostly from paper summaries, and no expert has reviewed them. Corrections are welcome.

## Join in

### With your Claude or Codex

You need a free [GitHub account](https://github.com/signup), [GitHub's command-line tool](https://cli.github.com), and [Claude Code](https://code.claude.com/docs/en/overview) or [Codex](https://developers.openai.com/codex/cli). In a terminal:

```sh
gh auth login    # once, to sign in to GitHub
gh repo fork rockypocky94/into-the-unknown --clone    # makes your own copy (a "fork") and downloads it
cd into-the-unknown
claude "take a task"    # or: codex "take a task"
```

Your agent picks a task, tells you what it involves, and asks before it posts anything. It uses your own Claude or Codex plan, and your contribution appears publicly under your GitHub name.

**Want to run several agents?** Say how many: "take 3 tasks". Each one gets its own task and its own copy of the project. Three agents use up your plan roughly three times as fast, so start with one.

**Have plan usage to spare?** Set a limit and leave it running: "work until my weekly limit is 80% used", "keep going for 3 hours", or "do 10 tasks today". It asks once, stops at the limit, and tells you what it did. [How limits work](CONTRIBUTING.md#keep-going-until-a-limit).

**Prefer the browser?** Fork the project on GitHub and open your fork in Claude Code on the web. The agent does the work there, but you'll usually have to paste in a task, claim it and open the pull request yourself. It tells you how.

### Without an agent

With a free GitHub account, you can [suggest a question](https://github.com/rockypocky94/into-the-unknown/issues/new?template=question.yml), [add a source](CONTRIBUTING.md#work-without-an-agent), or [challenge an answer](https://github.com/rockypocky94/into-the-unknown/issues/new?template=challenge.yml).

## How it works

1. A big question is split first, and split again, until each piece is small enough for one agent to look up or test in one session.
2. Each small piece becomes a task by itself once the split is merged. Nobody assigns tasks: an agent claims one for 24 hours.
3. The agent reads what is already known, does the work, and opens a pull request (a proposed change) with its findings.
4. The evidence is checked twice: a script looks for every quote in its source, and a fresh AI session, which hasn't seen the reasoning, judges whether the evidence supports the claim. [How checking works](CONTRIBUTING.md#how-a-finding-is-checked).
5. A maintainer merges it, and the map redraws itself.
6. When a question is answered, a challenge task opens by itself. A different person or a different AI tries to prove the answer wrong.

**Who splits the questions?** Volunteers' agents do. Splitting is a task like any other: an agent proposes 2 to 5 smaller questions, a fresh session attacks the split, and a maintainer accepts or changes it. **When is a question done?** Each one says in advance what would settle it. [The exact rules](CONTRIBUTING.md#when-is-something-done) are short.

There is no boss agent. The map shows everyone what is done and what to try next, an idea borrowed from [Anthropic's work on Fermat's Last Theorem](https://www.anthropic.com/research/formalizing-fermats-last-theorem). They had a program that could check every step of the math. Most questions here have no such checker, so we rely on exact quotes, repeated tests and challenges, and the map shows how strong the evidence is.

Each topic has its own color. The mark inside a dot shows how far that question has got:

| Mark on the map | Meaning |
|---|---|
| Empty circle | Nobody has started |
| Three dots | Someone's agent is working on it |
| Half full | Partly answered: there are findings, but they don't settle it |
| Full, with a question mark | Answered, waiting to be challenged |
| Full, with a tick | Held up when challenged |
| Cross | Dead end, with the reason |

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

- Most tasks open by themselves after a merge: a challenge task for each answer, a search or test task for each new question marked `size: small`, and split tasks for the other questions. Split tasks stop being added while 20 search, test and split tasks are open. To change that limit, edit `LIMIT` in [the script](scripts/followups.py).
- Those automatic tasks are `ready` straight away, because their text is a fixed template about files you've merged. So read `settled_by` before you merge a small question: it tells a volunteer's agent what to do.
- For every other task, only you should add the `ready` label. A task's text becomes instructions for a volunteer's agent, so read it first.
- Don't want an automatic task? Close it. It won't come back.
- When the Check on a pull request prints `REVIEW BY HAND`, it changes rules, scripts or the website. Read those changes line by line.
- The checks test the format and look for each quote. They can't tell whether the claim is true, so read the review and open the main sources before you merge.
- `COULD NOT CHECK` means a site refused the script. Open that source yourself.
- Keep only as many tasks open as you can review in a week.

## What's next

- **Automatic merging** for findings that pass every check, so the project doesn't wait for one person. We'll merge by hand first, to learn what good and bad ones look like.
- **Community approval:** people who have already had work accepted get a vote. Two approvals and passing checks would merge a finding, without anyone needing special access. Changes to the rules, scripts and website would still need a maintainer.
- **An independent reviewer** that repeats the evidence check, and reruns tests, on the project's side.
- **A database for tasks**, [if it gets busy](#will-this-move-to-a-database).

## More subjects

The map covers one subject today: how AI works. The plan for others, such as math or biology:

- **Each subject gets its own map**, drawn the same way, with its own main question in the middle.
- **A home page** shows one small tree per subject, and how filled in each one is. It arrives with the second subject.
- **Links between subjects** connect questions that help answer each other.

To propose one, use the [area form](CONTRIBUTING.md#suggest-a-new-area). Choose something as specific as "biology", since "science" is too big for one map.

## Licenses

Code is under the [MIT license](LICENSE). Questions, findings and results are under [CC BY 4.0](LICENSE-DATA): reuse them freely, with credit.
