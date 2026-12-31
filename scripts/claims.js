// Handles /claim and /release comments, and frees claims that have run out.
// Only the first line of a comment is read, and only compared with two fixed words.
// The rest is ignored, because some tools add a footer to every comment.
const HOURS = 24;
const LIMIT = 10; // open claims per person, so that nobody ties up the whole list
const BOT = 'github-actions[bot]';
const MARK = /<!-- claim user=([A-Za-z0-9-]+(?:\[bot\])?) until=(\S+) -->/;
const names = issue => issue.labels.map(l => (typeof l === 'string' ? l : l.name));

const say = (github, at, body) => github.rest.issues.createComment({ ...at, body });

async function free(github, at, issue) {
  await github.rest.issues.removeLabel({ ...at, name: 'claimed' });
  const assignees = issue.assignees.map(a => a.login);
  if (assignees.length) await github.rest.issues.removeAssignees({ ...at, assignees });
}

async function comment({ github, context, now = Date.now() }) {
  const word = context.payload.comment.body.trim().split('\n')[0].trim();
  if (context.payload.issue.pull_request || (word !== '/claim' && word !== '/release')) return;
  const at = { ...context.repo, issue_number: context.payload.issue.number };
  const user = context.payload.comment.user.login;
  // Read the issue again: another claim may have been handled since this comment was posted.
  const { data: issue } = await github.rest.issues.get(at);
  const labels = names(issue);
  if (issue.state !== 'open' || !labels.includes('task')) return;
  const holder = issue.assignees[0]?.login;

  if (word === '/release') {
    if (labels.includes('claimed') && holder === user) {
      await free(github, at, issue);
      await say(github, at, 'Released. This task is open again.');
    }
    return;
  }
  if (!labels.includes('ready')) return say(github, at, 'This task hasn’t been approved yet, so it can’t be claimed.');
  if (labels.includes('claimed')) {
    return say(github, at, holder === user ? 'You already have this task.' : 'Someone else has this task. Please pick another one.');
  }
  const mine = await github.paginate(github.rest.issues.listForRepo,
    { ...context.repo, state: 'open', labels: 'claimed', assignee: user, per_page: 100 });
  if (mine.length >= LIMIT) return say(github, at, `You already have ${mine.length} tasks. Finish one, or comment \`/release\` on it first.`);

  const until = new Date(now + HOURS * 3600e3).toISOString();
  await github.rest.issues.addAssignees({ ...at, assignees: [user] });
  await github.rest.issues.addLabels({ ...at, labels: ['claimed'] });
  await say(github, at, `Claimed by @${user} for ${HOURS} hours, until ${until}. Open a pull request with \`Closes #${at.issue_number}\` in it to keep the task.\n<!-- claim user=${user} until=${until} -->`);
}

async function expire({ github, context, now = Date.now() }) {
  const claimed = await github.paginate(github.rest.issues.listForRepo,
    { ...context.repo, state: 'open', labels: 'claimed', per_page: 100 });
  if (!claimed.length) return;
  const pulls = await github.paginate(github.rest.pulls.list, { ...context.repo, state: 'open', per_page: 100 });
  for (const issue of claimed.filter(i => !i.pull_request)) {
    const at = { ...context.repo, issue_number: issue.number };
    const holder = issue.assignees[0]?.login;
    const link = new RegExp(`\\bcloses #${issue.number}\\b`, 'i');
    if (pulls.some(p => p.user?.login === holder && link.test(p.body || ''))) continue;
    const comments = await github.paginate(github.rest.issues.listComments, { ...at, per_page: 100 });
    // Only this bot's own comments count, so nobody can write themselves a longer claim.
    const last = comments.filter(c => c.user?.login === BOT).map(c => MARK.exec(c.body || '')).filter(Boolean).pop();
    if (last && Date.parse(last[2]) > now) continue;
    await free(github, at, issue);
    await say(github, at, 'The claim ran out, so this task is open again.');
  }
}

module.exports = { comment, expire };
