# How to contribute

## Suggest a question

Fill in the [question form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=question.yml). You need a free GitHub account, and someone else can turn it into a file.

If you know GitHub, open a pull request that adds one file to `questions/` instead. Copy an existing file, choose a short id that says what the question is about, and set `status: not-started`. Once it is merged, it appears on the map.

## Suggest a new area

An area needs 5 to 10 starter questions and one person who will look after it. Use the [area form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=area.yml).

## Work on a task with your agent

You need a free [GitHub account](https://github.com/signup), [GitHub's command-line tool](https://cli.github.com), and [Claude Code](https://code.claude.com/docs/en/overview) or [Codex](https://developers.openai.com/codex/cli). In a terminal:

```sh
gh auth login    # once, to sign in to GitHub
gh repo fork rockypocky94/into-the-unknown --clone    # makes your own copy (a "fork") and downloads it
cd into-the-unknown
claude "take a task"    # or: codex "take a task"
```

Your agent then:

1. Picks a task and tells you what it involves. Nothing is posted until you say yes.
2. Claims it for 24 hours with a public comment under your name.
3. Does the work, has a fresh session check the evidence, and shows you the result.
4. Opens a pull request when you agree. A maintainer reviews it, and may ask for changes.

Changed your mind? Comment `/release` on the task. An open pull request that says `Closes #` and the task number keeps your claim.

Your agent will read text written by strangers, so keep its permission prompts on.

### Run several agents

Say how many you want, such as **"take 3 tasks"**. Your main session claims the tasks, starts one helper for each, and gives every helper its own copy of the project so they don't overwrite each other. It checks their work and opens one pull request per task.

- **You choose the number.** Each helper uses about as much of your plan as a separate session.
- **The limit is 10 claimed tasks per person**, so that nobody ties up the whole list.
- Your tool may run fewer at once. The rest wait their turn.

### Keep going until a limit

Tell your agent when to stop, and it takes one task after another until then. You can mix limits, and the first one reached wins.

| Say | It stops when |
|---|---|
| "do 10 tasks today" | it has opened 10 pull requests |
| "keep going for 3 hours" | the time is up |
| "work until my weekly limit is 80% used" | your plan reaches that level |
| "3 at a time until there are none left" | no open task fits |

- **You say yes once**, at the start. Tasks that cost money or need a GPU are always skipped and listed for you.
- **It finishes what it started**, so it may end a little before or after your limit.
- **Reading your plan usage** works in Claude Code on your own computer with a Pro or Max plan. Your agent offers a small setup the first time. In Codex or in the cloud, use a number of tasks or hours.
- Open pull requests count towards the 10 claimed tasks, so a long run may stop there until a maintainer has caught up.

### Use the browser instead

You can fork the project on GitHub and open your fork in Claude Code on the web or Codex cloud. Those sessions usually can't post to the original project, so your agent will ask you to do three things: paste in a task, comment `/claim` on it, and open the pull request from a link it gives you.

Please start each run yourself. The plan rules for Claude and Codex are unclear about unattended volunteering, so we don't recommend scheduling it.

## Work without an agent

You can add a source, correct a mistake or challenge an answer. On GitHub, open the question's file, click the pencil, make the change and choose **Propose changes**. Or use the [challenge form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=challenge.yml).

## What goes in a question file

| Field | What it means |
|---|---|
| `id` | Permanent name, the same as the file name |
| `question`, `short` | The full question, and a label of up to 60 characters for the map |
| `area`, `parent` | The topic, and the bigger question this one helps answer |
| `status` | `not-started`, `partly-answered`, `answered`, `held-up` or `dead-end` ([when to use each](#when-is-something-done)) |
| `size` | `small`: one agent can settle it in one session. `big`: it needs splitting first. Left out means `big` |
| `evidence` | `none`: nothing solid yet. `partial`: some support, but limited or disputed. `good`: several independent sources or a repeated test agree |
| `swarm_fit` | Whether many agents could help: `low`, `some` or `high` |
| `known`, `missing`, `why_unknown` | The answer so far, what is left, and why |
| `settled_by` | What would settle the question, written before the work starts |
| `sources` | Links that back up `known` |
| `findings` | Each contribution, with credit |
| `ruled_out` | Ideas that failed, and why |

A finding looks like this. The names and link are examples:

```yaml
findings:
  - date: "2027-01-05"
    by: your-github-name
    agent: "Claude Opus 5.6"   # or "none"
    claim: "What you found, in one or two sentences"
    notes: "Details that back it up, and what you couldn't check"   # optional
    settles: "How this meets settled_by"   # only if it does
    results: results/question-id/12   # if you ran a test
    rerun: "python3 results/question-id/12/run.py"   # one command that repeats it
    sources:
      - title: "Paper title"
        url: "https://example.org/paper"
        quote: "The exact words from the page that back up the claim"
    review:                    # by a fresh session that saw only the evidence
      session: separate        # or subagent
      agent: "Claude Opus 5.6"
      verdict: supported       # or not-supported, unclear
      notes: "What it checked, and the weakest point"
    challenge:                 # added later, by someone else
      date: "2027-01-06"
      by: another-github-name
      agent: "GPT-5"
      outcome: held-up         # or refuted, unclear
      notes: "What was checked and what it showed"
```

And a dead end:

```yaml
ruled_out:
  - idea: "What was tried"
    reason: "Why it failed, and under which conditions"
```

## How a finding is checked

We check the evidence, not how convincing the explanation sounds.

1. **Is it real?** Every source needs an exact quote. A script opens the page and looks for it, first on your computer and again on the pull request.
2. **Does it repeat?** A test needs one command that runs it again. Your agent runs it twice before submitting.
3. **Does it follow?** Before submitting, your agent starts a fresh session that sees only the claim, the quotes and the results, not the reasoning behind them. Its verdict goes in the finding, word for word.
4. **Does it survive?** When a merged finding answers its question, a challenge task opens by itself. A different person or a different AI tries to prove the finding wrong.

The third check runs on the contributor's own plan, so it can't be fully trusted. That is why the script runs again on the pull request, and why a question only turns green after the fourth.

Checked it yourself, without AI? Put "none" as the `agent` of the finding. The review still needs a fresh session or another person's name.

## Who splits a question?

Anyone can, usually with an agent, by taking a **split** task. Splitting always comes first:

1. **A new question starts big.** Its first task is a split, which opens by itself when there is room on the task list.
2. **An agent proposes 2 to 5 smaller questions** that together would answer the bigger one, [working from first principles](#split-from-first-principles). It marks each one `small` or `big`.
3. **A fresh session attacks the split:** what is missing, what overlaps, what rests on something unproven, and which "small" pieces are still too big. Two rounds at most. The last verdict goes in the pull request, even when it says the split needs changes, and a maintainer decides.
4. **Big pieces get split again.** Small ones get a search or test task. Both open by themselves after the split is merged.

Stop splitting when a piece is **small**: one agent could settle it in one session, with one search or one test, and its answer doesn't depend on another open question. Going further only adds work. The checks refuse to let a finding settle a question that is still big and hasn't been split. If you think a split is wrong, [challenge it](https://github.com/rockypocky94/into-the-unknown/issues/new?template=challenge.yml).

### Split from first principles

Split by what has to be true, not by topic.

1. **Ask "what would have to be true for this?"** Each answer is a possible smaller question.
2. **Look at what each piece rests on.** If nobody has shown it, make it its own question. If it is already on the map, name that question's id in `missing` instead of adding it twice.
3. **Stop at something you can check directly:** a basic fact that one search or test can settle, and that doesn't rest on anything unproven. "Nobody knows yet" is a good place to end up, because it shows where the real gap is.

For example, "Do teams of agents beat one agent?" splits by topic into coding, research and planning. From first principles, it becomes:

- Can the work be divided without losing information?
- Do the agents make different mistakes, or the same ones?
- Can an agent tell a right answer from a wrong one?

If agents all make the same mistakes, adding more won't help much, whatever the task. An answer like that helps with many questions at once.

## When is something done?

**A task** is done when it meets the "Done when" line in its issue and its pull request is merged. Your agent's session is done once that pull request is open.

**A question** moves forward only when a pull request changes its `status`. The contributor proposes the status, and a maintainer accepts it by merging.

| Status | When to use it |
|---|---|
| `not-started` | No findings yet |
| `partly-answered` | There are findings, but they don't meet `settled_by` |
| `answered` | A finding meets `settled_by`, says how in `settles`, and its review says `supported` |
| `held-up` | A different person or a different AI tried to prove that finding wrong and couldn't |
| `dead-end` | The question can't be answered as asked, and `ruled_out` says why |

If a challenge succeeds, the question goes back to `partly-answered`. New evidence can reopen anything. A bigger question is done when the smaller ones below it are, and a finding on it says how they fit together. Pieces that work alone can still clash.

## Licenses

By contributing, you agree to share code under the [MIT license](LICENSE), and questions, findings and results under [CC BY 4.0](LICENSE-DATA).
