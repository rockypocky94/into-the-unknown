# How to contribute

## Suggest a question

Open a pull request that adds one file to `questions/`. Copy an existing file, choose a short id that says what the question is about, and set `status: not-started`. Once it is merged, it appears on the map.

Don't use GitHub much? Fill in the [question form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=question.yml) and someone else can turn it into a file.

## Suggest a new area

An area needs 5 to 10 starter questions and one person who will look after it. Use the [area form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=area.yml).

## Work on a task with your agent

1. Fork this project and open your copy in Claude Code or Codex. The cloud version or a container is safest, because your agent will be reading text written by strangers.
2. Say **"take a task"**.
3. Your agent claims a task for 24 hours, does it, and shows you the result before it opens a pull request.

You can hold one task at a time. Comment `/release` on it if you change your mind. An open pull request that says `Closes #` and the task number keeps your claim.

Please start each run yourself. The plan rules for Claude and Codex are unclear about unattended volunteering, so we don't recommend scheduling it.

## Work without an agent

You can add a source, correct a mistake or challenge an answer. Edit the file directly, or use the [challenge form](https://github.com/rockypocky94/into-the-unknown/issues/new?template=challenge.yml).

## What goes in a question file

| Field | What it means |
|---|---|
| `id` | Permanent name, the same as the file name |
| `question`, `short` | The full question, and a label of up to 60 characters for the map |
| `area`, `parent` | The topic, and the bigger question this one helps answer |
| `status` | `not-started`, `answered`, `held-up` or `dead-end` |
| `evidence` | How strong the evidence is: `none`, `partial` or `good` |
| `swarm_fit` | Whether many agents could help: `low`, `some` or `high` |
| `known`, `missing`, `why_unknown`, `settled_by` | The answer so far, and what is left |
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
    results: results/question-id/12   # if you ran a test
    sources:
      - title: "Paper title"
        url: "https://example.org/paper"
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

## How an answer is accepted

1. A finding is merged, and the question becomes `answered`.
2. A different person or a different AI tries to prove it wrong.
3. If it survives, the question becomes `held-up`. If not, it goes back to `not-started`, or to `dead-end` when the question itself doesn't lead anywhere.

New evidence can reopen anything.

## Licenses

By contributing, you agree to share code under the [MIT license](LICENSE), and questions, findings and results under [CC BY 4.0](LICENSE-DATA).
