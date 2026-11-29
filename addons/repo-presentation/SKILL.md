---
name: repo-presentation
description: Audit or improve a GitHub repository's About, topics, README, evidence, first use, documentation, distribution, and share preview. Use for repository presentation and review.
---

# GitHub repository presentation checklist

**Pass condition.** The intended visitor can tell what the project is, judge its claims, and take the next useful action.

- [ ] **Scope.** Record the audience, main visitor action, exact repository, default branch and reviewed ref. Apply only checks relevant to the request. Audit requests are read-only.
- [ ] **About and naming.** Check that the description states what the project does. Reconcile the displayed name, slug, package, command or skill ID wherever they appear. Follow the homepage and visible sidebar links with the intended access. Check that topics match the project and likely search intent. Git tags point to revisions.
- [ ] **README and navigation.** Inspect the README GitHub actually displays. The opening explains what the project is, any status that affects use, and where to start. Follow essential links and anchors to current docs, examples, help or contribution routes as applicable. Use clear headings and links, and check readability at narrow widths where relevant.
- [ ] **Evidence and existing media.** Tie material claims to inspectable code, results, artifacts or an example with a visible outcome. Identify mockups, simulations and benchmarks, and state relevant versions and limitations. If media is present, check relevance, accuracy, legibility, contrast, text alternatives or captions, and rendering. Check for sensitive details and confirm reuse rights where relevant. Keep essential information in text.
- [ ] **First use.** Follow the shortest appropriate path to try, install, reproduce or inspect. Check access, prerequisites, working directory, version and expected result before recommending it. Prefer an existing preview or reversible rehearsal if setup changes the environment. Keep user setup distinct from contributor setup.
- [ ] **Distribution and trust.** Where relevant, match the instructions to the actual source ref, package, release, tag or asset the visitor gets. Check version, platform and prerelease status. Verify maintenance or archival status, licenses, provenance and ways to report problems when they affect the visitor.
- [ ] **Share preview.** If links are meant to be shared, verify the public title, description, destination and served image. Check the configured preview and the receiving app separately where accessible.

A text-only README can pass. Assess banners, badges, videos, demos, releases and community files only when they exist or would solve a specific visitor need. Use [GitHub surfaces](references/github-surfaces.md) for platform details and [Evidence by artifact](references/artifact-evidence.md) when the right first action depends on the project type.

## Verify and report

- [ ] Replay the primary path in rendered GitHub at the intended ref. Run the smallest example in a clean environment when safe, feasible and authorized. Source can establish a mismatch. Rendered, remote, runtime and receiving-app claims each need corresponding evidence.
- [ ] Report material problems with **location, evidence, priority and smallest useful correction**. Prioritize blocked actions and misleading claims. Use **verified**, **needs work**, **unverified** (applicable, evidence missing), or **not applicable** (irrelevant). Distinguish access failures from broken destinations. Give exact proposed values for pending settings.
- [ ] Apply only authorized changes and read them back. Respect existing authorization for settings, publishing, renames, visibility, releases, deployments and licensing. For consequential judgments, compare an independent interpretation with the evidence when feasible.
