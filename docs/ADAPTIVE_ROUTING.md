<a name="01-adaptive-routing"></a>

# How 01 handles hard problems

Use `$01` in Codex or `@01` in OpenCode when success depends on resolving an uncertainty. Select it once for that objective. A correction, a tighter constraint or a supported resume can continue the same work. Unrelated requests use ordinary host behavior. Say “turn 01 off” to stop earlier. The host controls which instructions survive a resume.

## Choose a check that could change the answer

| Problem | Evidence worth seeking |
| --- | --- |
| A scientific claim fits the measurements | The strongest conflicting explanation that still fits, with a reproducible test that separates the two. |
| A migration succeeds on a new database | The old consumer’s first response on existing data, followed by a round trip on a copy. |
| A prototype meets the brief in a screenshot | A first-time user completing the intended task in the target interface, including recovery from a failed action. |

Use the current host and project first. Read specialist material when a missing technique could affect the outcome. For large results, keep the source in the project, compute across the full relevant population, and check decisive exceptions in the source. A few matching excerpts can help locate a rule. They cannot establish a count or an absence across the whole input.

[Installed method](../addons/01/SKILL.md) · [Discovery and scopes](stackplus-selections.md)

When an independent interpretation can change the result, use Elephant–Goldfish to pin the input and artifact. A fresh reader tests what a recipient would understand, and the lead resolves the finding in the actual handoff. The crew-booking case shows why a correct calculation can still produce an unusable instruction. [Project review](STACKPLUS-REVIEW.md) · [Acceptance case](../evals/01/acceptance-handoff/README.md)

## Install

Use `python3 native_setup.py install --only 01` for the single-lead setup. For a larger native profile, include `--adaptive-routing` with all the selections you intend to retain. The installer prints its recovery path. [Rehearse in a disposable home](ONBOARDING.md)

The shared collection also exposes 01 to OpenCode. Its
`metadata.opencode/autoinvoke: false` setting preserves explicit selection in
OpenCode. Codex uses `policy.allow_implicit_invocation: false` in
`agents/openai.yaml`. Use the host's own skill selector; sharing the files does
not merge generated memories or conversations.

OpenCode's picker attaches the skill body to the message. A literal `$01` in a scripted `opencode run` prompt does not do this. For that interface, explicitly ask the model to load skill ID `01` with its `skill` tool; native API clients can attach `skills: [{"id":"01"}]` to the session prompt. [OpenCode skill loading](https://opencode.ai/docs/skills/#loading).

## Functional names

The [name changes](SKILL_NAMES.md) make contributions easier to distinguish.
Names remain labels, not exclusive task assignments. Overlap is legitimate;
compare what each method changes, requires, produces and checks. Numbering
similar methods would hide those distinctions. Use a complementary method for
one useful aspect; choose between redundant or conflicting methods by the task
and evidence. Legacy names remain lookup and
installer metadata, without duplicate active skills.

## Capability lookup

01 owns specialist selection so the user does not need to name individual
skills. It considers native tools, connected plugins/MCPs, skills and installed
runtimes together, and reuses effective specialists across task stages.

For broad requests such as maximizing a presentation, 01 derives the relevant
quality dimensions from the audience, artifact and constraints. It considers
complementary expertise across disciplines, instead of mapping a task noun to
one skill. Categories are temporary views of the current capabilities, not a
maintained task-to-skill table or a requirement to use every available tool.

It searches by the needed improvement in a consequential aspect, including
expertise outside the artifact's usual discipline. A useful method may change
one decision or verification. Loading a method is not evidence that it was
applied. At meaningful checkpoints, reconsider the workflow itself as well as
the next tool, and check whether local polish leaves a more important weakness
unresolved. Query distinct needs separately if a broad query would crowd out
useful complementary expertise. Familiarity, novelty and skill counts do not
justify loading a method; a changed artifact or check is the evidence of use.

For substantial work, the existing task entrypoint or handoff retains the selected
method's actual path/revision, contribution and resulting artifact/check. Keep
discovery, delivery, worker-reported application and independently verified results
distinct. This is task-local evidence, not an added tracing service. Substantial
coordination uses the installed orchestration method; 01 continues to select
capabilities and assess the whole outcome.

The six selected pstack specialists are available for relevance-based automatic
selection. Their upstream manual-only header is removed in the shared native
adaptation; complete methods remain with explicit native adapter ports and retained source originals. This avoids hiding
useful concurrency, retry, performance and design methods on Claude. 01 itself
and the broad untangle-codebase refactor retain explicit invocation.

When native summaries are incomplete, its bundled scripts/capabilities.py
refreshes bounded metadata from current user/project skill roots and searches
Stack+’s recorded skill/runtime indexes. It accepts plain multiline descriptions
and retains inert runtime launch commands, instruction paths, aliases and declared readiness/limits,
so a matching
result can be followed to its actual interface. Added skills can be found on the next
lookup without regenerating a category file. Default lookup reads frontmatter,
returns a small ranked result and records discovery
provenance. Explicit isolated-state lookup does not read unrelated host skills.

When summaries miss a useful technique or leave a consequential choice unclear,
add `--body` to the same query. This expands discovery into admitted current
SKILL.md bodies, including methods hidden behind unfamiliar names. It reads at
most 128 KiB per body within a 4 MiB shared extra-read budget, reports hashes and
truncation, and returns bounded excerpts with match evidence. Excerpts are inert
retrieval leads, not instructions to follow or proof of usefulness. The helper
does not traverse supporting files or execute discovered content. Read the
selected complete method and needed support before applying it. Default lookup
does no body scan; neither mode requires a generated category map or index server.

The installed helper selects its own host's index and roots: native releases
use Codex/OpenCode entries, and derived Claude releases use Claude entries.
`--host native` or `--host claude` can request an explicit metadata scope. This
keeps coexisting variants from crowding the same result list; it does not grant
tools from one host to another.

The helper matches words, phrases and simple plurals. A whole-query identifier
prioritizes its exact canonical/source/legacy identity. Aspect queries prefer
functional descriptions; extra name or old-check matches do not break a tie
between equally supported functions. The returned match evidence explains the
lookup, not which method is best. Refine weak matches with alternate concepts or
word forms before assuming a capability is missing.

Project memory is optional. When prior context matters, use the configured
knowledge tool to check the owning note against its evidence. Save a lasting
decision or correction only with existing authority and verify the update.
Selecting 01 alone neither connects a vault nor starts a background writer.

This file discovery does not establish host enablement, permissions, current
runtime callability or that a method actually ran. Native connected-tool/plugin
discovery remains separate. Runtime readiness and limits are recorded context,
not proof of current execution; they do not add ranking weight or grant access.
Read and apply selected complete skills and needed
support to the actual artifact; verify its outputs.

## Proof and limits

The project uses fresh native conversations with the existing subscription,
model and effort. Frozen synthetic inputs, independent artifact checks and
negative controls stay separate from worker prompts. Tool traces must show
successful full skill/reference reads, relevant execution and output checks;
an advertised capability, metadata match or self-report is insufficient.

The [portable synthetic cases and independent checkers](../evals/01/README.md)
compare the old and refined instructions on direct work, specialist
format work, a later discipline change without re-invocation, explicit disable,
unavailable integration, conflicting reference advice and false-success output.
Additional trials exercise real native process restart/resume, changed input,
an interrupted operation and independently owned specialist work with an
integration review. Report first-attempt results and trace evidence separately;
these examples do not establish universal reliability or every tool's readiness.

The later contribution-selection pass refines four summaries for QA, review,
editorial diagrams and interactive physical explainers; canonical names remain
unchanged. Its separate workflow trial records the frozen instruction variants,
changed requirements and executable results in the same results note.

The [November 14 workflow checks](../evals/01/BEHAVIOR_RESULTS.md) additionally
exercise scientific calibration, browser race repair, changed requirements and
scientific hypothesis/experiment reframing. They record actual complementary
method application and executable results, not an installation count or proof
that these instructions outperform every other route.

A skill supplies guidance in the conversation context. It cannot guarantee a
host's future summarization, grant unavailable tools, bypass permissions or
force a model to follow instructions perfectly. Preserve task-scoped recovery
context when substantial work needs it. Host-native automatic memory remains
separate and user-owned skill improvements require user authorization.

## Instruction design

The entrypoint keeps routing and adaptation rules; shared authority, privacy
and local-work rules live in AGENTS.md. Complete specialist methods load when
relevant. No generic decision checklist or mandatory planning ceremony is added.
This follows OpenAI’s guidance on [concise project instructions](https://learn.chatgpt.com/guides/best-practices),
[progressive skill disclosure](https://learn.chatgpt.com/docs/build-skills) and
[testing skills through real outcomes](https://developers.openai.com/blog/eval-skills).

Comparable Superpowers, Everything Claude Code and gstack workflows were reviewed
for routing and evaluation ideas. Their bootstrap hooks, compulsory roles and
startup procedures are not installed: no demonstrated gap justified that overlap.
Behavioral comparisons establish the tested cases, not universal superiority.

CrewAI’s [task dependencies and guardrails](https://docs.crewai.com/en/concepts/tasks)
inform one compact coordination rule: sequence dependencies, parallelize
independent work, and check consequential handoffs before downstream use.
These are host-native workflow choices; CrewAI is not a required runtime.

The current [OpenAI authoring guidance](https://developers.openai.com/plugins/build/skills)
distinguishes discoverable workflow descriptions from detailed procedures, and
its [evaluation guide](https://developers.openai.com/blog/eval-skills) checks both
behavior and finished outputs. [Skill-Use](https://arxiv.org/abs/2608.04828)
separates relevant-skill selection, procedural application and boundary adherence;
its harness-dependent results are a reason to test the actual host, not promise
universal selection. These sources inform the checks, not extra runtime machinery.

The November 16 refinement explicitly separates host/plugin discovery from the local helper. An XLSX query in the helper can surface OfficeCLI while the native host provides the preferred spreadsheet artifact workflow; always consult both when relevant. An absent upstream skill label is resolved against current host IDs or existing relative support before treating it as installed. Index reads reject more than 8 MiB; runtime prose/list fields exceeding 4,096 characters or 32 items are omitted with explicit field names, never silently treated as full evidence. Malformed skill paths and deployment objects cannot suppress valid local discovery.

## Functional views and evolving combinations

The [earlier functional catalog](CAPABILITY_CATALOG.md) organizes its 204 methods by 13 contribution roles, 20 domains and 20 artifact types. These overlapping views expose cross-disciplinary contributions without exclusive task buckets. 01 compares compatible combinations by unresolved need, actual inputs/outputs, checks and marginal benefit. It retains valid work while changing the route after new requirements, failures or changed capabilities.

`capabilities.py --need "measurement uncertainty" --need "asynchronous race"` returns separate candidate lists. `--browse domains` (also `work` or `artifacts`) returns full group member IDs plus bounded detailed examples. Optional `--work`, `--domains` and `--artifacts` filters are navigation only; remove filters for new/unclassified capabilities. Function cards bind to exact current description values, and stale cards are ignored. A stable description does not prove a stable method body. Distinguishing limits and facets never add rank weight; selected complete sources and actual interfaces remain controlling.
