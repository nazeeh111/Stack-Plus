# Stack+

Stack+ gives a Codex or OpenCode project one entry point for work that can change as you go. Select **01** and describe the result you need. A small edit can go straight to its check. For a larger task, the lead can combine project tools and specialist methods, revise the workflow when new evidence arrives, and verify the finished artifact where you’ll use it.

<a name="opencode"></a><a name="use-it-in-a-project"></a>

| In Codex | In OpenCode |
| --- | --- |
| Select `$01` once in the chat. | Select `@01` once in the chat. |

Follow-ups keep the selection. Say **turn 01 off** to end it. A fresh chat starts independently. [Installation guide](docs/ONBOARDING.md) · [Method catalog](docs/stackplus-selections.md) · [OpenCode guide](docs/OPENCODE.md)

<a name="explore-before-installing"></a>

## Install on a Mac

With Git, Python 3.11 or newer, and an existing Codex or OpenCode installation, clone the toolkit.

```sh
git clone https://github.com/nazeeh111/Stack-Plus.git
cd Stack-Plus
```

For a new shared skill root, run `python3 native_setup.py install --only 01`. If you already have a skill collection, follow the rehearsal in the installation guide before changing your selection. The installer prints the rollback path. [Rehearse the installation](docs/ONBOARDING.md) · [Restore a prior setup](docs/RESTORE.md)

<a name="first-unfamiliar-task"></a><a name="what-changes-when-the-goal-changes"></a>

## A change of plan, worked through

In a release-planning exercise, the lead filed a $100 dispatch. Operations then required the equipment to be ready for the public by **09:32**. The replacement project method put the original crew’s ready time at 09:50. Wren could be ready at 09:30 for $125.

The crucial detail was a missing signature. The handoff kept the filed dispatch intact and named Wren as the lowest-cost backup crew that could meet the deadline. The reproducible fixture checks that a valid signature releases the booking and that a later change invalidates the sign-off. [Run the acceptance case](evals/01/acceptance-handoff/README.md) · [See the measured comparison](evals/01/outcome-bench/README.md)

<a name="discovery-and-recovery-design"></a><a name="optional-additions"></a><a name="on-demand-routes"></a><a name="local-runtime-operations"></a><a name="correctable-knowledge-and-handoffs"></a><a name="where-the-expertise-comes-from"></a>

## Working with the toolkit

| What you want to do | Where to start |
| --- | --- |
| Find a method for a project | Browse the 222-method catalog or stage a single selection. Project overrides, opt-ins, and explicit disables govern discovery. [Discovery and staging](docs/stackplus-selections.md) |
| Check a consequential handoff | Give an independent reviewer the requirements and artifact, then resolve differences against the evidence. [Elephant–Goldfish review](docs/STACKPLUS-REVIEW.md) |
| Resume work with the evidence intact | Keep working files in the project and link durable decisions from the project’s owning note. [Knowledge integration](integrations/knowledge-continuity/README.md) |
| Verify the behavior yourself | Run the changed-goal fixture, try a method introduced mid-chat, or inspect the runtime commands. [Behavior checks](evals/01/README.md) · [Mid-chat discovery](evals/01/late-method/README.md) · [Registry commands](docs/REGISTRY.md) |

<a name="install-on-a-mac-1"></a><a name="roll-back-from-terminal"></a><a name="verification-and-supported-scope"></a><a name="redistribution"></a>

Stack+ is MIT-licensed. Bundled third-party materials retain their own licenses. [License](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
