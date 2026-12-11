# Stack+

Stack+ gives AI agents a reusable workflow for projects that change as you work. Tell **01** what you want to achieve. It can draw on specialist skills and tools, adjust when a requirement changes, and check the result where you’ll use it.

| Your agent | How to start |
| --- | --- |
| Codex | Select `$01` in a project chat. [Mac setup](docs/ONBOARDING.md) |
| OpenCode | Select `@01` in a project chat. [OpenCode setup](docs/OPENCODE.md) |
| Claude Code | Use the Mac adapter, then enter `/01` in a fresh session. [Claude Code setup](docs/CLAUDE.md) |
| Gemini or another assistant that can read Markdown | Give it a [method](addons/repo-presentation/SKILL.md) and the artifact to review. This is a manual workflow. Tool access and verification depend on the host. |

[See a two-turn example](#a-change-of-plan-worked-through) · [Browse the skill catalog](docs/stackplus-selections.md)

<a name="opencode"></a><a name="use-it-in-a-project"></a><a name="explore-before-installing"></a>

## Install on a Mac

For the Codex and OpenCode setup below, start with Git, Python 3.11 or newer, and your installed host. Claude Code has its own [installation and rollback guide](docs/CLAUDE.md).

```sh
git clone https://github.com/nazeeh111/Stack-Plus.git
cd Stack-Plus
```

[Rehearse in a disposable home](docs/ONBOARDING.md#try-the-installation-and-its-rollback) first. The rehearsal profile should list exactly one skill, `01`, and gives you a rollback command. When you're ready, [install into your own setup](docs/ONBOARDING.md#use-it-in-your-project). If you have existing skills, review the replacement and backup guidance before changing your selection.

During first-time setup you can skip knowledge storage, choose an existing Obsidian folder, or create a vault with starter notes. To set up the folder separately, run `./stack+ vault` from this checkout. [Set up a knowledge base](docs/ONBOARDING.md#optional-obsidian-knowledge-base)

Use ordinary host tools directly for routine work. When a task crosses specialties or changes direction, select **`$01` in Codex** or **`@01` in OpenCode** once and describe the result you want. The method asks the lead to retain that selection on follow-ups and supported resumes. Say **turn 01 off** to end it. [OpenCode setup and compatibility](docs/OPENCODE.md) · [Restore a prior setup](docs/RESTORE.md)

<a name="first-unfamiliar-task"></a><a name="what-changes-when-the-goal-changes"></a>

## A change of plan, worked through

In a synthetic release-planning exercise, the agent first files a **\$100 dispatch**. A follow-up changes the requirement: the equipment now has to be ready for the public by **09:32**. The original option would be ready at 09:50. The revised handoff preserves the filed dispatch, identifies a **\$125 option ready at 09:30**, and holds the booking until there is signed evidence.

[Run the acceptance case](evals/01/acceptance-handoff/README.md) to see what allows release and why changing the evidence invalidates sign-off. [See the separate Stack+ vs. plain-chat benchmark](evals/01/outcome-bench/RESULTS.md).

<a name="discovery-and-recovery-design"></a><a name="optional-additions"></a><a name="on-demand-routes"></a><a name="local-runtime-operations"></a><a name="correctable-knowledge-and-handoffs"></a><a name="where-the-expertise-comes-from"></a>

## Working with the toolkit

| If you want to… | Start here |
| --- | --- |
| Find or stage a specialist skill | [Browse the catalog](docs/stackplus-selections.md) or [audit a GitHub repo's presentation](addons/repo-presentation/SKILL.md). Project scope and permissions govern discovery. |
| Investigate a research problem and verify the result | [Stage the X Factor project](docs/stackplus-selections.md#run-an-x-factor-investigation). |
| Verify a project handoff | [Review the requirements and artifact independently](docs/STACKPLUS-REVIEW.md). |
| Resume a project with earlier evidence | [Connect the project's decisions and open actions to its owning note](integrations/knowledge-continuity/README.md). |
| Inspect the behavior yourself | [Run the behavior checks](evals/01/README.md) or [try the two-turn skill discovery exercise](evals/01/late-method/README.md). |

<a name="install-on-a-mac-1"></a><a name="roll-back-from-terminal"></a><a name="verification-and-supported-scope"></a><a name="redistribution"></a>

## Help and license

Report setup or behavior problems in [GitHub Issues](https://github.com/nazeeh111/Stack-Plus/issues). Include your host, platform, Stack+ commit, and the smallest steps that reproduce the problem. Remove secrets and private project data from logs.

Stack+ is [MIT-licensed](LICENSE). Bundled materials retain their [third-party licenses](THIRD_PARTY_NOTICES.md).
