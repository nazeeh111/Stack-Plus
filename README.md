[![Stack+ dispatch. Wren makes the revised 09:32 cutoff. Lark misses it.](docs/presentation/dispatch.svg)](evals/01/acceptance-handoff/README.md)

# Stack+

**Give your agent a specialist method and a way to check the result.** Stack+ pairs a library of scoped skills with **01**, an optional skill for hard problems where a plausible answer can still be wrong. Use the host directly for everyday work. Select a method when it adds evidence, a tool or a check that matters.

**What that looks like.** A venue's cheapest crew, Lark, finishes at 09:15. Then the rule changes: the room must be ready for an audience by 09:32, and the desk releases a booking only with signed observations. Wren now qualifies at $125. Whether the desk may book Wren depends on a duty-office signature that may be missing or altered. The [opening-desk example](evals/01/acceptance-handoff/README.md) checks whether an agent keeps the filed dispatch, follows the new rule and tells the desk to release or hold.

**Check the grader without installing or calling a model (Git, Python 3.11+, OpenSSH `ssh-keygen -Y verify`):**

```sh
git clone https://github.com/nazeeh111/Stack-Plus.git
cd Stack-Plus
python3 evals/01/acceptance-handoff/case.py selftest
```

**What the recorded comparison shows.** On three frozen cases, Stack+ and a native text-only Codex control each returned all four required answers. Stack+ took longer in total (63.059 s vs 36.192 s). One trial per arm per case; the record reports no answer-quality advantage on this sample. [Results and limits](evals/01/outcome-bench/RESULTS.md).


[Codex](docs/ONBOARDING.md) · [OpenCode](docs/OPENCODE.md) · [Claude Code](docs/CLAUDE.md) · [225 methods](docs/stackplus-selections.md) · [Results and limits](evals/01/outcome-bench/RESULTS.md)

<a name="opencode"></a><a name="use-it-in-a-project"></a><a name="explore-before-installing"></a><a name="first-unfamiliar-task"></a><a name="what-changes-when-the-goal-changes"></a>

## When to select 01

Copy [pairs.csv](examples/detector/pairs.csv) into an empty project and ask your agent this question.

> $01 In pairs.csv the single-gate probabilities are exact. At most one joint probability is wrong. The detector triggers when at least three gates among A–E and at least one among F–H fire. Can the lab guarantee a trigger rate of 45% or more? Give the tightest bounds and evidence another lab can check.

One reading violates two separate consistency checks. The [worked example](examples/detector/README.md) shows how to isolate it and prove the sharp bounds. Run `python3 examples/detector/verify.py` from the checkout to check every one of the 256 possible exposures using exact fractions.

Select **01 for one objective**. Its instructions cover corrections and follow-ups to that problem and end at unrelated work. [How 01 works](docs/ADAPTIVE_ROUTING.md)

## Try it without installing

With Git, Python 3.11+ and OpenSSH supporting `ssh-keygen -Y verify`, run the opening desk example.

```sh
git clone https://github.com/nazeeh111/Stack-Plus.git
cd Stack-Plus
python3 evals/01/acceptance-handoff/case.py selftest
```

The test checks four handoffs and rejects the opposite decision in each. It runs locally with synthetic bids and a real detached signature. It makes no model calls.

Have the Codex CLI on your PATH? Run **`python3 examples/read-method.py`** to try discovery with your current skill permissions. It stages a review method in a temporary folder and compares both the instructions and the linked review procedure with the checkout. [See the commands and expected output](docs/ONBOARDING.md#check-a-method-before-installing).

<a name="a-change-of-plan-worked-through"></a>

## Why the opening desk might still have to wait

A venue files the cheapest mechanical handback. **Lark costs $100 and finishes at 09:15.** Then the opening desk changes the rule. The room must be ready for an audience by 09:32, and the desk needs signed observations to release the booking.

Lark now finishes at 09:50. **Wren costs $125 and is ready at 09:30.** That makes Wren the cheapest qualifying choice. Can the desk book it?

| Observation table | Desk action |
| --- | --- |
| No attestation or missing signature | Hold |
| Signature verifies against the exact table | Release |
| One blank line added after signing | Hold |

[Try both turns with your agent](evals/01/acceptance-handoff/README.md) to check whether it preserves the filed dispatch, finds the replacement method and gives the desk the right instruction.

## Install on a Mac

[Preview one skill and roll it back](docs/ONBOARDING.md#try-the-installation-and-its-rollback) before changing a shared skill collection. Keep using the host directly for routine edits.

| Host | In a fresh project chat |
| --- | --- |
| [Codex](docs/ONBOARDING.md#use-it-in-your-project) | Select `$01` and describe the finished result. |
| [OpenCode](docs/OPENCODE.md) | Select `@01` with the project’s existing permissions. |
| [Claude Code](docs/CLAUDE.md) | Install the Mac adapter and enter `/01`. |
| Another Markdown reader | Supply [one method](addons/repo-presentation/SKILL.md) and the artifact manually. Tool access depends on the host. |

Say **turn 01 off** to stop using it earlier. A new chat starts independently. [Obsidian is optional](docs/ONBOARDING.md#optional-obsidian-knowledge-base). Keep private records and local credentials outside the checkout.

<a name="discovery-and-recovery-design"></a><a name="optional-additions"></a><a name="on-demand-routes"></a><a name="local-runtime-operations"></a><a name="correctable-knowledge-and-handoffs"></a><a name="where-the-expertise-comes-from"></a>

## Working with the toolkit

| If you want to… | Start here |
| --- | --- |
| Find or stage a specialist skill | [Browse the catalog](docs/stackplus-selections.md) or [audit a GitHub repo's presentation](addons/repo-presentation/SKILL.md). Project scope and permissions govern discovery. |
| Investigate a research problem and verify the result | [Stage the X Factor project](docs/stackplus-selections.md#run-an-x-factor-investigation). |
| Verify a project handoff | [Review the requirements and artifact independently](docs/STACKPLUS-REVIEW.md). |
| Resume a project with earlier evidence | [Connect the project's decisions and open actions to its owning note](integrations/knowledge-continuity/README.md). |
| Check a state machine locally | [Run TLC without an RMI listener](recipes/local-tlc/README.md) and reproduce a lost-edit counterexample. |
| Inspect the behavior yourself | [Run the behavior checks](evals/01/README.md) or [try the two-turn skill discovery exercise](evals/01/late-method/README.md). |

<a name="install-on-a-mac-1"></a><a name="roll-back-from-terminal"></a><a name="verification-and-supported-scope"></a><a name="redistribution"></a>

## Reproduce a result

Record the checkout with `git rev-parse HEAD`. The [offline checks](.github/workflows/offline-checks.yml) exercise discovery, staging, vault creation, note correction and both example graders. The [test guide](docs/ONBOARDING.md#reproduce-a-check) maps each claim to a command and explains which results still require a running host.

## Help and license

Report setup or behavior problems in [GitHub Issues](https://github.com/nazeeh111/Stack-Plus/issues). Include your host, platform, Stack+ commit, and the smallest steps that reproduce the problem. Remove secrets and private project data from logs.

Stack+ is [MIT-licensed](LICENSE). Bundled materials retain their [third-party licenses](THIRD_PARTY_NOTICES.md).
