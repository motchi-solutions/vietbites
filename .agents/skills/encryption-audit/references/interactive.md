# Interactive mode (`--interactive`)

Use it when a person is in the session and wants to steer. The agent asks questions instead of guessing, and every question comes with a recommended answer, so the person can mostly just confirm.

Why: a wrong guess about scope, environment or ownership costs more than a short question. The recommended answer keeps it fast. The person stays in charge, because nothing risky happens without their yes.

## When it applies

- Only with `--interactive` and only when a person is present. In `--ci`, in `--auto` runs without a person, and in any run where nobody can answer, never ask. Pick the safe default, write it down as an assumption in the report, and mark anything unresolved UNKNOWN.
- It combines with every other mode. Recommended for the first run on a project (see [ignore-file.md](ignore-file.md#first-run-set-your-baseline)).

## How to ask

1. **One short question each.** Plain words. Say why you are asking in one clause.
2. **Always give a recommended answer, first, marked "(Recommended)"**, then two or three other likely answers, then room for "something else". Give the reason for the recommendation in one line.
3. **Group related questions** (up to four at a time) instead of asking one by one. If your tool has a structured question prompt, use it. Otherwise use a numbered list.
4. **Do not ask what you can find out.** Read the repo first: language, framework, cloud, config. Ask only about what the files cannot tell you.
5. **Never ask for a secret.** Not a key, token, password or environment-file value. Ask the person to set it themselves.
6. **Keep going if the answer is "you choose".** Take the recommended answer and note it.

## What to ask about when unsure

| Topic | Example of what is unclear |
|---|---|
| Scope | Which folders, services or environments are in bounds. Whether to skip generated or vendored code |
| Environment | Which environment a live action targets. Never guess; production only if named |
| Ownership | Who owns an ignore entry. Never invent an owner |
| Findings | Whether a flagged use is security-relevant (for example MD5 as a cache key) |
| Data | How long the data must stay secret, and who can see it (decides quantum priority) |
| Compliance | Which rules apply (PCI DSS, Law 25, HIPAA), only if it changes a finding |
| Risk | Any change outside the repo, any edit that changes behavior, any rotation or deletion |
| Tools | A missing tool. Ask before installing anything |

## Validation points (always confirm, even in interactive mode)

Get an explicit yes for each of these. A blanket "yes to all" is not accepted.
- Each ignore-file entry.
- Each edit in `--migrate --guided`.
- Each live action (see [live-actions.md](live-actions.md)).
- Anything you chose for the person with "you choose", before it is applied.

## Example

> **Which environment should I check the load balancer settings against?** I can see `staging` and `prod` in the Terraform files.
> 1. `staging` (Recommended): it is safe to inspect, and changes can be tried there first
> 2. `prod`: read-only checks only
> 3. Both, staging first
> 4. Something else

> **Who should own this ignore entry?** The test key in `playwright.config.ts` is Cloudflare's public test key, so I suggest accepting it for six months.
> 1. The admin team, expires in 6 months (Recommended)
> 2. A named person, expires in 6 months
> 3. Do not ignore it, show it in the report
> 4. Something else
