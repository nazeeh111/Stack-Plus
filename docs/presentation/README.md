# Read-only discovery: task → component → route

The checked-in outputs below were regenerated from the Stack+ checkout on December 11, 2026. Each command reads the local registry. The state directory remained absent. These commands need no installed specialist runtime or provider connection.

Use an unused path for `STACKPLUS_STATE`.

```sh
STACKPLUS_STATE=/tmp/stackplus-discovery-example ./stack+ search web-ui-design --brief
STACKPLUS_STATE=/tmp/stackplus-discovery-example ./stack+ show L010
STACKPLUS_STATE=/tmp/stackplus-discovery-example ./stack+ route L010
```

| Raw output | Useful evidence |
| --- | --- |
| [search.json](search.json) | L010 selects `web-ui-design` and `mcp-builder` |
| [show.json](show.json) | Pinned upstream revision, selected paths and distinct rights |
| [route.json](route.json) | Explicit prerequisites, task checks and retirement guidance |

The route says preparation is not target runtime acceptance. `staged_builds` was
empty in this isolated session. This is not a check of installed native discovery,
macOS permissions, optional runtimes or a live activation/rollback. Follow
[onboarding](../ONBOARDING.md), [source fidelity](../SOURCE_FIDELITY.md) and
[transactions](../TRANSACTIONS.md) for those separate workflows.

## Source identity

The [November session](https://github.com/nazeeh111/Stack-Plus/tree/c7f6c73bb3ae7fd5aba7c9bd41d8514a932926b7) used the previous launcher. Run the commands here from the same revision as the linked JSON to reproduce the new instruction text.

The [dispatch diagram](dispatch.svg) plots the two quoted audience-ready times from the [opening desk exercise](../../evals/01/acceptance-handoff/README.md). Its vertical mark is the 09:32 deadline.

## Reading the illustration

The [editable registry card](discovery.svg) depicts one search result. Its
component identifier and two native names come from `search.json`. The
seven-character revision is the prefix of the full `show.json` revision.
The rights label covers the two selected source paths only. The original
vector artwork uses system fonts and is distributed under the repository's
[MIT license](../../LICENSE). No upstream artwork or font files are bundled.

## Repository share card

[Stack+ social preview](social-preview.png) depicts a project starting with Skill 01, changing course, and checking the result. The dashed branch represents the previous plan. To rebuild the PNG on a Mac, run `swift docs/presentation/render-social-preview.swift` from the repository root. The export is 1280 × 640.
