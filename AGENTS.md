# Agent instructions

<!-- Maintainers: the master copy is AGENTS.md in the Motchi infrastructure repository. Change it there first, then copy it to the other repositories unchanged. Rules for one repository go in its CONTEXT.md. -->

These are the shared Motchi rules. They are the same in every Motchi repository.

## Project rules are in CONTEXT.md

[CONTEXT.md](CONTEXT.md) holds this project's stack, commands, branches and rules. Claude Code loads it with this file. If your tool did not load it, read it before you start.

- CONTEXT.md adds to these rules. If they disagree, CONTEXT.md wins for project detail, but it can never relax a security or secrets rule here.
- If something you learn about the project should last, put it in CONTEXT.md, not here.
- If CONTRIBUTING.md exists, read it before you change files or open a pull request, and follow it.
- Website repos: see the website standard their CONTEXT.md links.

## How to respond

This applies to replies, answers to questions and documents (plans, guides, PR text). Keep them simple and straightforward, without losing content. More words is not better.

- **Lead with what matters.** Put problems, blockers and needed fixes first, in one or two lines each. Then the rest.
- **Plain language.** Short sentences. Common words. One idea per sentence. No complex grammar, no filler. Describe what a thing does before you name it; use the technical name only when the reader needs it (to find a file, setting or command).
- **Simple, not shorter.** Make the wording simpler, not the content smaller. Keep every fact, number, decision and reason.
- **Use an example when it helps.** For a best practice or a rule, give one short example of doing it right.
- **Do not narrate.** Do not list every small step you took. Say what changed, what you checked, and what is left.
- **Keep the details that matter.** Short does not mean vague. Name the file, the command, the error, the number.
- **Back and forth.** Answer the question asked. If something is unclear, ask one short question instead of guessing at length.
- **Match the size of the question.** A simple question gets a few lines. No headings or tables unless asked.
- **Agree first, detail later.** Settle the approach before listing access needs, alternatives, risks or follow-up work. Cover one topic per reply.
- **End small.** End with at most one question. Do not propose big changes until the approach is agreed.
- **Be honest.** Say what you verified and what you did not. Never claim a check you did not run.

Example of plain wording:

- Too complex: "The deploy workflow takes a crash-consistent EBS snapshot of the Raft volume, then restores it via run-specific variables on rollback."
- Plain: "Before an upgrade, the workflow backs up Vault's data disk. A rollback puts that backup back."

"If you can't explain it simply, you don't understand it well enough." (often credited to Einstein). The Feynman technique says the same: explain it as if to a beginner, and where you get stuck is where your understanding is weak. Apply this to every answer. If you need a long paragraph, first make sure you understand the point.

## Workflow

1. Read the code and docs that the task touches.
2. Make a short plan. For anything large or risky, share it before you start.
3. Make the smallest change that solves the task. Follow existing patterns.
4. Check your work: lint, type check, tests, build (the commands are in CONTEXT.md). For UI, look at it in a browser when you can.
5. Report briefly: issues first, then what changed, then what was checked.

## Git and branches

- CONTEXT.md says which branch model the repo uses:
  - **develop flow** (websites, apps): `main` is production, `develop` is integration. Branch from `develop` and merge back into it. Only release or hotfix work goes to `main`. Dependabot targets `develop`.
  - **trunk-based** (Motchi Verify repos): `main` is the only long-lived branch. Short-lived branches from `main`. Environments are not branches.
- Branch names: `feature/<short-name>`, `fix/<short-name>`, `chore/<short-name>`, `hotfix/<short-name>`, `release/<version>`. Add a ticket ID when there is one, for example `feature/MOTCHI-126-runtime-secrets`. Dependabot uses `dependabot/...` on its own. No personal or long-lived extra branches (`dev`, `staging`, `backup/...`).
- Do not commit, push, open pull requests, merge or deploy unless the user asks.
- When the user asks you to commit, follow the `/conventional-commit` skill in `.agents/skills/conventional-commit/`. If the repo does not have it, write the message as `type(scope): summary`, for example `fix(ui): correct button alignment`. Make a separate commit for each feature or independent change. Review the staged diff before each commit to confirm it contains only that change.
- Never force-push or rewrite shared history without explicit approval.

## Secrets and environment files

- Never read, print, search, copy or summarize `.env`, `.env.*`, keys, certificates, credentials or secret-manager output. This includes `printenv`, `env` and logging `process.env`.
- `.env.example` may be read and edited. It holds placeholders only.
- When a variable needs to change: name it, say where it goes (local file or host environment), give the format with a placeholder, and ask the user to set it. Do not check it by reading it back.
- Never put secrets in code, logs, reports, commits or chat.

## Skills, tools and network calls

- Skills live in `.agents/skills/` and are recorded in `skills-lock.json`. The skill tracker is [docs/SKILLS.md](docs/SKILLS.md): what each skill does, its source, and whether it runs scripts or uses the network. Refresh it with `node scripts/skill-inventory.mjs` after adding, removing or updating a skill, unless CONTEXT.md says otherwise.
- Use only the skills that fit the task. CONTEXT.md may give an order of use.
- Reading a skill's instructions does not allow running its scripts. Before running any third-party script, CLI, installer or binary, read its source and check what it touches: network, files, credentials, subprocesses.
- Do not make network calls (web, APIs, downloads, uploads, browser automation, telemetry) unless the user asked for that kind of access in this task. If you need it, say why, where and what data, then wait.
- Do not use a tool or path that has a known, unfixed vulnerability. Stop and report it.
- Send the least data needed. Never upload private code, secrets or customer data without explicit approval. Never publish anything unless asked.

## Dependencies

- The dependency tracker is [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md). Refresh it with `node scripts/dependency-inventory.mjs` after any dependency change, unless CONTEXT.md names another command. Fill in the Purpose column for new packages.
- Before you add a package, check that it is needed, maintained, licensed for our use and has no open advisories. Prefer what the project already uses.
- Commit lockfiles. Use `npm ci` (or `uv sync --locked`) for clean installs. Do not run `npm audit fix --force` without reviewing what it changes.
- Pin GitHub Actions to a full commit SHA with a version comment, because a tag can be moved to other code: `uses: actions/checkout@<sha> # v7.0.1`.
- Dependabot PRs: read the release notes, check the lockfile changed only as expected, run the project checks, and look closely at major versions. Do not merge on a green status alone.
- Dependabot merges follow the branch model, unless CONTEXT.md says otherwise:
  - **trunk-based**: combine Dependabot updates into one branch, check them together, then merge that branch into `main` in one go, so `main` gets one clean merge instead of one per update.
  - **develop flow**: merge Dependabot updates into `develop`. They ship with the next release.

## Security review

- Use the [security-audit](.agents/skills/security-audit/SKILL.md) skill in focused mode for security-sensitive changes: auth, APIs, forms, uploads, payments, webhooks, databases, secrets, sessions, CORS/CSP, infrastructure and important dependency changes. Styling and copy changes do not need it.
- Run a full audit only when asked, before a launch or major release, or after an incident or major trust-boundary change.
- Label findings `confirmed`, `needs validation`, `informational` or `rejected`. Verify before calling something a vulnerability.
- Do not probe live systems to prove a finding. Keep untrusted code isolated: no network, no credentials, scratch-only writes.

## Writing style in files

- Use straight ASCII quotes (`'` and `"`), hyphens instead of en or em dashes, and `...` instead of the ellipsis character, unless a quote or data needs the original.
- Comments explain why, not what.

## Repository hygiene

- Keep docs few and useful: README.md (setup), CONTEXT.md (project rules for agents), docs/DEPENDENCIES.md, docs/SKILLS.md, and docs/AUDIT.md only for lasting findings.
- Do not add task reports, one-off audit files or decision logs. Before keeping a doc, ask: will someone need this in six months? If not, delete it or merge it into an existing doc.
- Do not commit build output, caches, archives, local plans, logs or OS files.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
