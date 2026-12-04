> **This is a read-only, release-only mirror** of [motchi-solutions/encryption-audit](https://github.com/motchi-solutions/encryption-audit), made for tools that cannot read SHA-256 Git repositories. It holds the skill files only, one commit per release. Open issues and pull requests on the original repository. Changes made here are overwritten.

# encryption-audit

[![ci](https://github.com/motchi-solutions/encryption-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/motchi-solutions/encryption-audit/actions/workflows/ci.yml) [![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-blue.svg)](LICENSE)

An agent skill that audits the encryption in your code and systems. It finds every use of cryptography and classes it as weak, quantum-vulnerable, safe or post-quantum-ready.
It explains what each finding means for your setup, tests it, and can migrate it step by step to current and post-quantum-safe standards.
With `--audit` it goes further than inventory: it hunts for crypto **misuse** (nonce reuse, JWT algorithm confusion, skipped verification, weak randomness, key handling, padding oracles and more), has every claim checked by a fresh reviewer, and keeps a coverage ledger so a report never says "covered" without evidence.
It works with any AI coding agent that reads Agent Skills, and it has a read-only mode (`--ci`) that runs in a pipeline without any agent.

License: [AGPL-3.0](LICENSE). Changes: [CHANGELOG.md](CHANGELOG.md). Status: version 0.3.2, an early release. Please read the [limits](#limits) before you rely on it.

## Install

The skill is the folder [`skills/encryption-audit/`](skills/encryption-audit/). It is the only folder you need. Pick one route. Each route below was tested on 2026-12-03 or 2026-12-04 from a clean folder (Windows, with the versions shown).

**Claude Code plugin** (tested with Claude Code 2.1.336)

```
claude plugin marketplace add motchi-solutions/encryption-audit
claude plugin install encryption-audit@encryption-audit-skill
```

You can also type `/plugin marketplace add motchi-solutions/encryption-audit` and `/plugin install encryption-audit@encryption-audit-skill` inside Claude Code.

This installs straight from this repository. A listing in Claude's own plugin directory is not live yet: the submission is in review and waiting on Anthropic's organization verification. Until it is approved, use this route or one of the routes below.

**`npx skills`** (the open [skills](https://www.npmjs.com/package/skills) installer; needs Node.js 22.20 or newer; tested with Node 26.14 and skills 1.10.1)

```
DO_NOT_TRACK=1 npx skills add motchi-solutions/encryption-audit --skill encryption-audit
```

Add `--agent claude-code`, `--agent codex` or `--agent cursor` to choose where it installs. **The `skills` command collects anonymous usage data.** `DO_NOT_TRACK=1` (or `DISABLE_TELEMETRY=1`) turns it off. This skill itself sends nothing.

**GitHub CLI** (`gh skill` is a **preview** feature and may change; tested with gh 2.104.0)

```
gh skill install motchi-solutions/encryption-audit encryption-audit@v0.3.2
```

Change `v0.3.2` to the release you want. It installs for the agent you choose with `--agent`, at project or user scope (`--scope`).

**By hand, from a release** (tested)

Download `encryption-audit-<version>.zip` from the [releases page](https://github.com/motchi-solutions/encryption-audit/releases), unzip it, and copy the `encryption-audit/` folder into your agent's skills folder. For Claude Code that is `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project). Other agents use other folders: check your tool's documentation.

If your agent has no skills folder, add a line to its rules file that says: "For crypto audits, read and follow `skills/encryption-audit/SKILL.md`."

You need Python 3.7 or newer for the scripts. `git` is needed for the edit modes and `--since`. `openssl` is optional: without it, certificate details are reported as unknown.

## Use with your agent

The skill is a folder with a `SKILL.md` file, which is a common format, so it works with any agent that can read skills. Say the same thing in every agent: "Run encryption-audit on this repo."

| Agent | Easiest install | Skills folder, if you copy it by hand | Notes |
|---|---|---|---|
| Claude Code | `npx skills add motchi-solutions/encryption-audit --skill encryption-audit --agent claude-code` | `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project) | The folder layout is the one Claude Code documents. |
| Codex | the same command with `--agent codex` | `<repo>/.agents/skills/` | Codex's documentation also mentions `.codex/skills/` and `~/.codex/skills/`. Check which one your version uses. |
| Cursor | the same command with `--agent cursor` | let the installer choose | Check Cursor's documentation for the folder. |
| Windsurf | `npx skills add`, then pick the agent | `<project>/.windsurf/skills/` | From the skills installer's list of folders. Not tested here. |
| Any other agent (Copilot, Gemini CLI, and so on) | not tested | its own skills folder, if it has one | If it has none, add the rules-file line from "By hand" above. |
| No agent, or CI | none | none | Run `python3 skills/encryption-audit/scripts/scan . --out .encryption-audit`. See [CI mode](skills/encryption-audit/references/ci-mode.md). |

Folder names were checked against each tool's documentation on 2026-12-04, except where marked "not tested". Agents change their folder rules, so check your tool's current documentation if the skill does not show up. Every agent also needs Python 3.7 or newer for the scripts.

## Quick start

Open your project in your agent and say:

> Run encryption-audit on this repo.

That runs `--scan --report`. It is read-only, and writes `findings.json`, `report.md`, `cbom.json` and `results.sarif` to `.encryption-audit/`. No agent? Run the scanner directly:

```
python3 skills/encryption-audit/scripts/scan . --out .encryption-audit
python3 skills/encryption-audit/scripts/render-report .encryption-audit/findings.json --out .encryption-audit/report.md
```

## Options

| Option | Does | Edits source? |
|---|---|---|
| `--scan` | Finds and classes every crypto use | No |
| `--report` | Implications, exposure ranking, compliance mapping, migration plan | No |
| `--test` | Proves what is really in use | No (adds tests only with `--migrate`) |
| `--migrate --plan` | The plan, plus every change as a diff (`--migrate` alone means this) | No |
| `--migrate --guided` | Applies each diff only after you approve it | Yes, on a new branch |
| `--migrate --auto` | Applies code, config and test changes by itself. Live actions become steps for you | Yes, on a new branch |
| `--migrate --live` (**experimental**) | `--auto` plus live actions, each one confirmed by you. Not yet tested against real systems | Yes, plus live systems |
| `--audit` | Full crypto-misuse audit: reconnaissance, hunting by attack class, independent verification, coverage ledger ([method](skills/encryption-audit/references/full-audit/README.md)) | No |
| `--ci` | Non-interactive, read-only scan for pipelines. Exit 0 pass, 1 findings, 2 error | No |

Modifiers: `--profile quick|standard|deep` and `--budget <n>` (with `--audit`), `--path <dir>`, `--out <dir>` (default `.encryption-audit/`), `--hosts <file>` (the only hosts live tests may touch), `--since <git-ref>`, `--resume`, `--baseline <file>`, `--fail-on <weak|new-qv|qv>`, `--skip-secret-files` (never open files whose names look like secrets: env files, keys, credentials, secrets folders; they are listed as skipped, and a committed private key is then not reported, so use it for scans run by an agent, not for your CI secret check), `--suggest-ignore` (also write `suggested-ignore.json`: draft ignore entries with the reason, owner and expiry left empty for a person to fill in; recommended on a project's first run, see [the ignore file guide](skills/encryption-audit/references/ignore-file.md#first-run-set-your-baseline)), `--interactive` (the agent asks you when unsure and always offers a recommended answer: [guide](skills/encryption-audit/references/interactive.md)).

More: [options](skills/encryption-audit/references/options.md), [CI mode](skills/encryption-audit/references/ci-mode.md), [ignore file](skills/encryption-audit/references/ignore-file.md), [large repos](skills/encryption-audit/references/large-repos.md).

## What it checks

JavaScript/TypeScript, Python, Go, Java/Kotlin, C#/.NET, Rust, C/C++, PHP, Ruby, Swift/Obj-C, Android and Dart/Flutter. Terraform, CloudFormation, CDK, Pulumi, Bicep/ARM, Kubernetes, Helm, cert-manager, Istio, Linkerd, nginx, Apache, HAProxy, Envoy, Traefik, Caddy, database TLS settings, cloud KMS, CDN and load-balancer policies, Vault and cloud secret stores. Keys and certificates in the repo (private keys are reported by path and type only), JWT/JWKS, OAuth/OIDC, SAML, WebAuthn, webhooks, cookies, password hashing, random numbers, lockfiles, container images, CI signing, and the crypto your docs claim (compared with the code). Every external service the code talks to is listed. One detection file per area: [references/detection/](skills/encryption-audit/references/detection/).

## Full audit (`--audit`)

The scanner shows where crypto is. The audit decides whether it can be attacked. It runs six phases: reconnaissance (assets, attackers, key lifecycle), a deterministic **coverage ledger**, hunting across 19 crypto attack classes, a fresh verifier for every candidate, structured records, and a final re-check. Only `confirmed` findings get a severity. Anything that depends on a setting outside the files is `needs_validation`, with the missing fact named. Two stdlib scripts validate the results: `validate-coverage-ledger` (and `--require-complete`, which refuses a "complete" claim while units are still open) and `validate-audit-findings`. Target code runs only in an enforced sandbox, and the output folder must be outside the repo or git-ignored. Samples: [examples/full-audit/](examples/full-audit/). See [Credits and relationship](#credits-and-relationship) for where this design comes from.

## Credits and relationship

The full-audit workflow (the phases, the coverage ledger, the candidate gate, independent verification and the run profiles) is inspired by the design of Cloudflare's [security-audit-skill](https://github.com/cloudflare/security-audit-skill) (MIT license). No text or code was copied.

This is a separate project with a different goal. It looks at cryptography only: weak or misused algorithms, key management, token and signature verification, TLS configuration, certificate lifecycle and post-quantum readiness. It adds things Cloudflare's skill does not have: a deterministic crypto scanner, CBOM and SARIF output, compliance mapping and migration playbooks.

Cloudflare's skill covers general vulnerability classes such as injection, access control and memory safety. The two are complementary. This skill does not replace a general security audit.

## Sample outputs

In [examples/](examples/), made from a real run on the test fixtures: [sample-report.md](examples/sample-report.md), [sample-findings.json](examples/sample-findings.json), [sample.sarif](examples/sample.sarif), [sample-cbom.json](examples/sample-cbom.json), and a pipeline example, [ci-workflow.yml](examples/ci-workflow.yml).

## Privacy

**The skill sends nothing anywhere.** The scripts use no network and no telemetry, and the tests check that. The one exception is the opt-in `discover-live --versions`, which runs the version command of tools you already have installed (such as `terraform`); a vendor's own tool may contact its vendor for an update check, so it is off by default and the agent asks first. (The `npx skills` installer, a separate tool, collects anonymous usage data unless you set `DO_NOT_TRACK=1`.) But your **AI agent does send the code it reads to its AI model provider**. Check your own agreements with that provider before you point an agent at sensitive code. The scripts never read `.env` values or secret stores, never print secrets, and report private keys by path and type only. Reports map where your keys live, so keep `.encryption-audit/` out of git (the repo's `.gitignore` already does this for this project).

## Disclaimer

This skill helps you find and fix crypto problems. It does **not** guarantee security. It is not a certified audit, and it is not legal or compliance advice. Compliance references in reports are guidance only. It can miss things. A clean report does not prove that nothing is wrong. A person should review findings and every migration diff.

## Limits

- The scanner matches patterns. It does not run your code, follow variables or resolve templates. It can miss things and can report names found in comments.
- It cannot see vendor defaults, cloud-console settings, or runtime settings. Those show as UNKNOWN, with what would settle them.
- Vendor and standards facts are date-stamped, with a source, and were re-checked against primary sources on 2026-12-04: [standards-and-vendors.md](skills/encryption-audit/references/standards-and-vendors.md). A monthly job opens an issue when a fact is older than 180 days. No fact is currently open: the list of [open VERIFY items](skills/encryption-audit/references/standards-and-vendors.md#open-verify-items-one-list) is empty. One caveat is written in its row: the CNSA 2.0 dates come from secondary sources.
- `--migrate --live` is **experimental** and was not exercised against real systems. The documented `openssl s_client` live-check commands are tested against a throwaway server on `127.0.0.1` only (OpenSSL 3.5 or newer), not against real hosts, CDNs or load balancers.
- In `--ci`, findings in test code and claims in docs are reported but do not fail the build (use `--include-tests` for test code).
- Measured so far: 53 of 53 misuse cases found and 0 of 20 safe look-alikes flagged in the repo's own labeled corpus ([tests/recall/](tests/recall/)). That corpus is small and was used to tune the rules, so treat it as a regression guard, not a promise. Out-of-sample, the scanner was run on three public intentionally vulnerable apps (NodeGoat, a vulnerable Flask app, WebGoat) and its findings were read by hand, without a full count of misses. Recall on large real codebases is still unmeasured.
- The audit method (`--audit`) depends on an agent reading code. It is as good as the agent and the evidence it records, and `--profile quick` or `--path` runs are partial coverage by design.

## Safety

Read-only unless you pick an edit mode. Edit modes need a git repo with a clean tree, work on a new `encryption-audit/<date>-<mode>` branch, make small commits, check each commit for secrets, and never push, rewrite history, change git config or skip hooks ([git-safety](skills/encryption-audit/references/git-safety.md)). Live actions need a yes for each single action, and some stay human steps always ([live-actions](skills/encryption-audit/references/live-actions.md)).

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Everyone must follow the [Code of Conduct](CODE_OF_CONDUCT.md). To report a security problem, see [SECURITY.md](SECURITY.md). Maintainer setup: [MAINTAINERS.md](MAINTAINERS.md).

## License

[AGPL-3.0](LICENSE). Contributions are licensed under AGPL-3.0 too.
