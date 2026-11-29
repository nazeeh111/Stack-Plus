# Computational tools for conjectures

Choose the smallest project-scoped tool that can answer the mathematical question. Keep the exact statement, inputs, versions, and evidence that a second reader can check.

## Finite counterexamples and impossibility certificates

Use PySAT (Python distribution `python-sat`) with its CaDiCaL backend for finite Boolean constraints. Record the encoding, variable map and bound. For a satisfying result, decode the assignment and check the original predicate directly. For an unsatisfiable result, save the exact DIMACS formula and a proof trace from a proof-capable backend, then verify the pair with an independent checker. [PySAT](https://github.com/pysathq/pysat) · [CaDiCaL](https://github.com/arminbiere/cadical) · [DRAT-trim](https://github.com/marijnheule/drat-trim)

For a reproducible PySAT route, create a fresh `Cadical195(bootstrap_with=cnf, with_proof=True)`, call `solve()`, and on UNSAT write the lines from `get_proof()` to the DRAT file. Run `drat-trim input.cnf proof.drat` and require a verified result. If an exploratory run used assumptions or incremental constraints, materialize the final instance, including the assumptions as unit clauses, before producing its certificate. Check both directions of the encoding when claiming impossibility. Extending a finite result to an unbounded conjecture requires a mathematical reduction.

## Exact algebra

For fast integer and polynomial arithmetic or rigorous scalar enclosures in an existing Python project, try python-flint first. Use SageMath when the calculation requires its algebraic structures or algorithms, such as a Gröbner basis for a multivariate ideal. Declare the coefficient field, variable order and monomial order. Save the constructions and verify an independently checkable consequence, such as ideal membership by reduction. Use a project environment for Sage when needed. [SageMath](https://github.com/sagemath/sage) · [Polynomial ideals](https://doc.sagemath.org/html/en/reference/polynomial_rings/sage/rings/polynomial/multi_polynomial_ideal.html)

## Interactive Lean and formal physics

Use Lean LSP MCP when repeated inspections of goals, inferred types or diagnostics would change the proof workflow. For the tested stdio route, launch the project environment’s `lean-lsp-mcp` (0.33.0) with `LEAN_PROJECT_PATH` set to the Lake project and its pinned toolchain on `PATH`. Request `lean_goal` on a proof step and `lean_diagnostic_messages` after a deliberately invalid edit. Keep the project build and independent theorem acceptance check as the final evidence. For a single known check, the existing Lake launcher suffices. [Lean LSP MCP](https://github.com/oOo0oOo/lean-lsp-mcp) · [Lean acceptance workflow](lean-mathematics.md)

Consider Physlib when the claim uses an existing formal physics definition or theorem. The [reviewed Physlib revision](https://github.com/leanprover-community/physlib/tree/ef0190f1b59a6504b8e4f7815a24fecbcce7f90c) uses Lean 4.36.0 and mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, matching the bundled starter. Compare both pins with an existing project’s lockfile before adding the Lake dependency. For example, `Physlib.ClassicalMechanics.OrbitalMechanics.VisViva` provides `VisViva.periodTwoBody_sq` with total mass `M + m`. Import the specific physics module, state the assumptions of the model, compile a downstream theorem at the desired type and inspect its axioms. Experimental agreement and the choice of physical model require separate evidence. [Physlib](https://github.com/leanprover-community/physlib)
