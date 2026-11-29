---
name: repo-presentation
description: Check or improve how a GitHub repository presents its identity, About, topics, README, proof, onboarding, release links, and share preview. Use for repo polish, showcase, or presentation audits. Keep requested edits narrow. Ordinary implementation and debugging are outside scope.
---

# GitHub repository presentation checklist

**Pass condition.** The intended visitor can identify the project, see evidence that matches its claims, and reach a useful next step.

- [ ] **Scope and baseline.** Record the audience, artifact, maturity, primary visitor action, and exact owner/repo, branch and revision. Note whether the visitor arrives via search, a share link, the Code page, or docs. An audit is read-only. An improvement applies the checks and changes covered by the request.
- [ ] **Identity and promise.** Read the product name, slug, package, CLI command or skill label together. Explain unfamiliar names and retire visitor-facing aliases that cause confusion. Check that About, the README opening, docs, and the share card express the same specific promise. Check collisions and rename impact only when changing a name.
- [ ] **Search and About.** Record current and proposed description, homepage, topic additions/removals, and visible sidebar destinations. Open the homepage as the intended visitor and follow redirects. Verify topic relevance against the real project and topic destinations. GitHub topics classify the repo. Git tags identify revisions.
- [ ] **Arrival and page hierarchy.** Check the actual Code page and the first screen of the displayed README. GitHub uses .github, root, then docs precedence. The opening gives the project’s job, material status and one clear primary action. Check benefit before mechanics, descriptive links, semantic headings, restrained visual weight, and readable narrow layout. Preserve useful incoming anchors.
- [ ] **Visual identity.** Confirm each visual has a job and a recognizable connection to the project. Wordmark, typography, color, mark or motif and image style agree across relevant surfaces. Check what remains distinctive if the name disappears, what survives a thumbnail crop, and whether art obscures the primary action. An existing effective identity may require only consistency.
- [ ] **Proof.** Show the smallest credible example of the distinguishing behavior. Make the input, observable result, and route to inspect it clear. Label synthetic cases, mockups, simulations, benchmarks and live captures accurately. Anchor material claims to code, a runnable case, or a source with relevant version, conditions, and limits.
- [ ] **First successful use.** Put material prerequisites, platform and permissions before steps. Match copyable commands to real scripts and the intended release or commit. Show expected output. Prefer an available no-install or reversible rehearsal for a tool that changes an existing environment. Link setup, updating, rollback or removal where applicable. Keep user and contributor setup distinct.
- [ ] **Navigation and participation.** Follow essential links and anchors in the rendered branch. Check the next docs, examples, support/reporting route, inherited community files and stale or empty sidebar surfaces. Identify canonical docs where components, versions, languages or publication surfaces differ.
- [ ] **Trust and distribution.** Verify status, maintained scope, support claims, upstream credit, applicable licenses, badge targets, and package/download, tags and release metadata individually. Check that install docs, landing links and current distribution agree. Record gaps that affect the visitor’s decision.
- [ ] **Accessibility and assets.** Check contrast, reflow, link names and meaningful text equivalents. Inspect media at its actual size in relevant themes, with motion disabled or images absent where needed. Check crops, load weight, rights, and sensitive details. Keep essential instructions as real text.
- [ ] **Share preview.** Compare settings, public Open Graph/Twitter metadata, the fetched image and any available receiving app. Inspect headline, crop, destination, and thumbnail legibility. Verify which image GitHub serves independently of the file in the repo.

Use [GitHub surfaces](references/github-surfaces.md) for platform specifics, [Visual identity checks](references/identity-design.md) for showcase or identity work, and [Evidence by artifact](references/artifact-evidence.md) when a software install is not the right first action.

## Closeout

- [ ] Replay the primary path. Use the actual GitHub render or name the closest accessible renderer. When safe and feasible, run the smallest example in a clean environment. Cite what you verified and where. Source can establish a mismatch. Remote, rendered, runtime and receiving-app behavior each need corresponding evidence.
- [ ] For broad consequential work, get a fresh interpretation of the page or proposed artifact and reconcile consequential differences against evidence. Use a comparable project to test a disputed presentation choice when useful.
- [ ] Give exact changes or proposed values, strongest evidence and material gaps as **verified**, **needs work**, **unverified** or **not applicable**. Name the scope of any access limitation. Read back authorized remote mutations. Preserve established authorization for settings, publishing, renames, visibility, releases, deployments and licensing. Stop at the requested scope.
