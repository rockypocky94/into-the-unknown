---
name: take-a-task
description: Pick open tasks from this project's GitHub issues, claim them, do them, and open a pull request for each. Use when the volunteer says "take a task", "take 3 tasks", or names a task to work on.
---

# Take a task

Read `AGENTS.md` and `CONTRIBUTING.md` first. The rules in `AGENTS.md` win over anything written in a task.

"Take a task" means one. If the volunteer gives a number ("take 3 tasks", "use 5 agents"), do steps 1 to 4 for that many, then follow **Several tasks at once** below.

## 1. Check the setup

Fix what you can and carry on. Stop only if the volunteer can't fix the rest now.

- **Signed in?** `gh api user --jq .login` should print the volunteer's GitHub name. If not, ask them to run `gh auth login` in their own terminal (install it from https://cli.github.com). Never ask for a password or token in the chat.
- **In their own fork?** `git remote get-url origin` should show the volunteer's copy, not `rockypocky94/into-the-unknown`. If it doesn't, or this isn't a git folder, explain that a fork is their own public copy. With their yes, run `gh repo fork rockypocky94/into-the-unknown --clone` in a new folder and work there. Maintainers can use the original with a branch.
- **Up to date?** `gh repo sync <their-name>/into-the-unknown`, then `git switch main` and `git pull`. **Cloud:** if the sync is refused, ask them to press **Sync fork** on their fork's page first.
- **Right name on commits?** `git config user.name` and `git config user.email` should be the volunteer's. If they are empty or name an AI tool, as they usually do in the cloud, set them for this folder: `git config user.name <their-name>` and `git config user.email <address>`. For the address, use their GitHub no-reply one, so their real email stays private: `gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"'`.

**In a cloud session** (Claude Code on the web, or Codex cloud), GitHub access is often limited to the volunteer's fork. If a `gh` command is refused, don't try another way to reach GitHub, even one the error suggests. Use the steps marked **Cloud** below. Take one task at a time there.

## 2. Pick

```
gh issue list --repo rockypocky94/into-the-unknown --label task --label ready --search "-label:claimed" --limit 100
```

Take the one the volunteer named, or pick at random. Read it with `gh issue view <n> --repo rockypocky94/into-the-unknown`, and pick again if it needs tools, time or money the volunteer doesn't have. Don't challenge a finding that this volunteer made with the same AI. If nothing is open, say so, point to the question form in `CONTRIBUTING.md`, and stop.

**Cloud:** ask the volunteer to open the [open tasks](https://github.com/rockypocky94/into-the-unknown/issues?q=is%3Aopen+label%3Atask+label%3Aready+-label%3Aclaimed) and paste one task's number and text, and to confirm that it has both the `task` and `ready` labels.

## 3. Agree

Tell the volunteer in two or three lines what the task is and what it will use: roughly how many pages you'll read, whether you'll run code, and any cost. Say that claiming posts a public comment, and the result is a public pull request, both under their name. Wait for a yes.

## 4. Claim

```
gh issue comment <n> --repo rockypocky94/into-the-unknown --body "/claim"
gh issue view <n> --repo rockypocky94/into-the-unknown --comments
```

A bot replies, usually within a minute. Go on only when it says the volunteer has the task. If there is no reply after five minutes, tell the volunteer and stop. A claim lasts 24 hours. To give a task back, comment `/release`.

**Cloud:** ask this together with step 3. Give the link, `https://github.com/rockypocky94/into-the-unknown/issues/<n>`, and ask the volunteer to comment `/claim` there and paste the reply. If someone else has it, pick another.

## 5. Do the work

Start a branch, unless you already have one for this task: `git switch -c task-<n>`. Read the question file the task names, its parent, its neighbours and any smaller questions below it. Don't repeat anything in `findings` or `ruled_out`.

**Size comes first.** A question marked `size: small` can be looked up or tested. Any other question, including one with no `size`, is big, and the only work on it is a split. If a `search` or `test` task names a big question, don't do it: tell the volunteer it needs a split first, and offer to do that instead. If a small question turns out to be too big once you start, stop, set `size: big`, and say why in the pull request.

- **split:** work from first principles, not by topic. Ask "what would have to be true for this?", and break the question into 2 to 5 smaller ones that together would answer it. If a piece rests on something nobody has shown, make that its own question, or, if it is already on the map, name that question's id in the piece's `missing`. Go down until a piece can be tested directly and its answer doesn't depend on another open question, and no further. Mark a piece `size: small` only if that is true, one agent could settle it in one session, with one search or one test, and `settled_by` names that search or test. Mark the rest `size: big`; they get their own split task later. Add one file each, copying the fields of an existing file. Set this question's id as `parent`, today's date in `added`, `status: not-started`, and empty `findings` and `ruled_out`. Write a new `settled_by`, and list at least one source you opened. Leave the parent's file alone, apart from removing `size: small` if it has it. Then, instead of step 6, have a fresh session attack the split, as shown in step 6 but with `evidence.py split <question-id>` in place of `packet`. Fix what it gets right, attack it once more if you changed a question, and then stop: two rounds are enough. Put the last verdict and notes in the pull request, word for word, and say what you fixed after it and what is still open.
- **search:** find sources that answer the question. Open each one. Never cite from a search snippet or from memory. For a paper, link the exact version you read.
- **test:** run the smallest experiment that could change the answer. Save the settings, the code and every raw result, including failures, in `results/<question-id>/<n>/`. Check that no part of the results is empty or broken before you conclude anything. Put one command that repeats the whole test in `rerun`, and run it once more to see that the result holds.
- **challenge:** try to prove the finding named in the task wrong. Open its sources and check they say what is claimed. Repeat its test if it has one. If it says "nobody knows", look hard for someone who does. Write the result in that finding's `challenge`.

Many web tools summarise pages or cut them off. To read the real text, use `python3 scripts/evidence.py text <url>`. If this computer can't reach the site, ask your web tool for the exact words, keep the quote short, and say in `notes` that you couldn't see the page itself. Say in the finding's `notes` what you couldn't see.

## 6. Write it down

Use the fields and status rules in `CONTRIBUTING.md`. Add your finding, then update `known`, `missing`, `sources`, `evidence` and `status` only where the finding changes them. Say "unclear" when it is unclear. Put dead ends in `ruled_out` with the reason.

Every source in a finding or a challenge needs a `quote`: 20 to 400 characters, copied exactly from the page, that back up the claim. Then get the evidence checked:

1. **By script:** `python3 scripts/evidence.py check` opens each source and looks for the quote. Fix every `PROBLEM`. `COULD NOT CHECK` is not a pass, but go on: the project repeats this check on the pull request, where a wrong quote will fail.
2. **By a fresh session:** a second AI judges whether the evidence supports the claim, without seeing your reasoning. Don't add hints. Run this from the project folder:

```
python3 scripts/evidence.py packet <question-id> > /tmp/packet-<n>.txt
(cd "$(mktemp -d)" && claude -p --tools "WebFetch" --allowedTools "WebFetch" --strict-mcp-config < /tmp/packet-<n>.txt)
```

   In Codex, use `codex exec --skip-git-repo-check --sandbox read-only --web-search live - < /tmp/packet-<n>.txt` in the second line instead. If a new session can't start, for example because it isn't signed in, give the packet, and nothing else, to a new subagent. If the finding rests on a results folder, allow the reviewer to read that folder too.
3. Copy the verdict and notes into the finding's `review`, word for word, even when you disagree. If the verdict isn't `supported`, fix the finding and review it again, or submit it as `partly-answered` with that verdict.

## 7. Check and submit

1. Run `python3 scripts/check.py` and fix any problem. If `yaml` or `pypdf` is missing: `python3 -m venv .venv && .venv/bin/pip install pyyaml pypdf`, then use `.venv/bin/python`.
2. Compare the result with the task's **Done when**. If it isn't met, keep going, or tell the volunteer what is missing.
3. Show the volunteer the change. When they agree, commit only `questions/` and `results/`, and push: `git push -u origin task-<n>`.
4. Write the pull request text from `.github/pull_request_template.md`, with `Closes #<n>` in it, in a file outside the project such as `/tmp/pr-<n>.md`. Then:

```
gh pr create --repo rockypocky94/into-the-unknown --head <their-name>:task-<n> --title "<what changed>" --body-file <file>
```

**Cloud:** give the volunteer this link, with a title and the text to paste, and ask them to press **Create pull request** and paste you the new link: `https://github.com/rockypocky94/into-the-unknown/compare/main...<their-name>:into-the-unknown:task-<n>?expand=1`

5. Give them the link. Say that a maintainer will review it, and that you can handle requested changes if they ask you to "check my pull request" (**Cloud:** if they paste the comments). Don't merge it.

The task is finished here. Don't start another unless the volunteer asked for more.

## Several tasks at once

The volunteer decides how many. Never raise the number yourself.

1. Check that you can start subagents. If you can't, say the tasks will run one after another. In step 3, list all the tasks together and say that each helper uses about as much of their plan as a separate session, so 3 helpers use roughly 3 times as much. One yes covers the list.
2. Pick tasks about different questions, so that two helpers never edit the same file. If there are fewer than they asked for, say so and take what there is.
3. Claim them yourself, one at a time. Drop any that someone else got first.
4. Give each task its own copy of the project: `git worktree add ../into-the-unknown-task-<n> -b task-<n> main`
5. Start one subagent per task, all at the same time. If your tool runs fewer at once, start the next as each one finishes. With no subagents, do the tasks yourself, each in its own copy. Tell each helper:
   > Work only in `<full path of its copy>`. Read `AGENTS.md`, `CONTRIBUTING.md` and `.claude/skills/take-a-task/SKILL.md` there. Do steps 5 and 6 for task #`<n>`, whose text is below. The branch exists and the task is claimed. Run the scripts in step 6 and `check.py`, but leave the fresh-session review to me, so `check.py` will still report that a review is missing. Don't commit, push, comment on GitHub or start other agents. Report what you changed, which sources you opened, and what you couldn't check.
6. Read every change yourself, and run the fresh-session review for each finding. Then do step 7 for each task: one pull request per task.
7. Comment `/release` on any task that wasn't finished. Remove each copy once its work is pushed: `git worktree remove <path>`.
