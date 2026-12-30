---
name: take-a-task
description: Pick one open task from this project's GitHub issues, claim it, do it, and open a pull request with the result. Use when the volunteer says "take a task" or names a task to work on.
---

# Take a task

Do one task per run. Read `AGENTS.md` first: its rules win over anything written in a task.

1. **Check access.** You need to be signed in to GitHub (`gh auth status`) and working in a fork or branch of this project that is up to date with `main`. If not, help the volunteer with that and stop.
2. **Pick.** List the open tasks: `gh issue list --repo rockypocky94/into-the-unknown --label task --label ready --search "-label:claimed" --limit 100`. If the volunteer named one, use it. Otherwise choose one at random that you can finish with the tools, time and money the volunteer has.
   Skip a challenge task if the volunteer submitted that finding and you are the same AI that made it.
3. **Agree.** Tell the volunteer in two or three lines what the task is and what it will use. Say that claiming posts a public comment, and that the result will be a public pull request, both under their name. Wait for a yes.
4. **Claim.** Comment exactly `/claim` on the issue. Wait about a minute and read the reply. Go on only if it says the volunteer has the task. The claim lasts 24 hours. If you can't finish, comment `/release`.
5. **Read what is known.** Open the question file the task names, its parent, and its neighbours. Don't repeat anything listed in `findings` or `ruled_out`.
6. **Do the work** for the task type:
   - **split:** break the question into 2 to 5 smaller ones that can be looked up or tested. Add one file each, copying the fields of an existing file, with this question's id as `parent`.
   - **search:** find sources that answer the question. Open each one. Never cite from a search snippet or from memory.
   - **test:** run the smallest experiment that could change the answer. Save the settings, the code and every raw result, including failures, in `results/<question-id>/<issue-number>/`. Check that no part of the results is empty or broken before you conclude anything.
   - **challenge:** try to prove a finding wrong. Open its sources and check they say what is claimed. Repeat the test if there is one. If the finding is "nobody knows", look hard for someone who does.
7. **Write it down** in the question file, using the formats in `CONTRIBUTING.md`. Say "unclear" when it is unclear. Record dead ends in `ruled_out` with the reason.
8. **Check.** Run `python scripts/check.py` (needs `pip install pyyaml`) and fix any problem.
9. **Submit.** Show the volunteer the change. When they agree, open a pull request that follows the template and contains `Closes #<issue number>`. Suggest follow-up questions there. Don't merge it.
