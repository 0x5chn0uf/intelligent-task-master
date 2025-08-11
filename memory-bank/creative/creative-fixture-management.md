# 🎨🎨🎨 ENTERING CREATIVE PHASE: Automated Fixture Management System (Task 44)

## 1 — Component Description
Design a tooling suite that automatically analyses pytest fixtures, detects duplication, visualises dependencies, proposes or applies refactors, and enforces standards via pre-commit and CI.

## 2 — Requirements & Constraints
- **Language**: Python 3.12 (must integrate with existing backend test stack)
- **Scope**: Operate on `backend/tests/**` (≈ 1 400 files, > 44 unique base fixtures)
- **Safety**: Must preserve original test behaviour; refactoring must be reversible (`--backup`, `--dry-run`)
- **Performance**: Full analysis <= 30 s on M1 laptop; incremental pre-commit <= 5 s on staged files.
- **Extensibility**: Allow future lint rules (e.g., forbidden marks, async-fixture consistency) via plugin API.
- **DX (Developer eXperience)**: Single CLI (`fixture-lint …`) with human-readable + JSON reports and clear colourised output.
- **Visual Output**: Mermaid or Graphviz graph of fixture dependency tree per module.
- **CI Enforcement**: Non-zero exit on violations, optional `--apply` to auto-fix before commit.

## 3 — Architecture Options
| # | Option | Summary | Pros | Cons |
|---|--------|---------|------|------|
| A | **Monolithic CLI** | One python entrypoint containing parser, analysis, refactor, output | Simple to package; fewer moving parts | Harder to extend; bulky; limited plugin flexibility |
| B | **Modular Core + Plugin System** | Core engine (parsing, graph model) exposing hook interface; plugins add checks/refactors; CLI loads plugins | High extensibility; selective plugin load; align with `pre-commit` style | Slightly more complex initial design; plugin API maintenance |
| C | **Daemon + gRPC** | Long-running daemon analyses code incrementally; CLI & IDE talk over gRPC | Fast incremental feedback, IDE integration | Over-engineering for first release; added infra; complexity |

### Recommendation
**Option B (Modular Core + Plugin System)** — offers balance of extensibility and manageable complexity; fits Level-4 quality automation vision and future lint rules.

## 4 — Algorithm Options (Duplicate Detection & Safe Refactor)
| # | Approach | Duplicate Heuristic | Refactor Method | Pros | Cons |
|---|----------|--------------------|----------------|------|------|
| 1 | **Textual Signature Hash** | Hash fixture body (AST-sans-whitespace) | Move identical code to target module; update imports | Very fast; easy | Misses semantically duplicate but syntactically different fixtures; no rename handling |
| 2 | **AST Structural Equality** | `ast`/`libcst` compare AST dumps | Same as #1 | Detects structural duplicates ignoring formatting | Ignores differing param names; moderate complexity |
| 3 | **Semantic Similarity + Param Analysis** | Normalise param list, remove comments; compute hash; group | Suggest unify and parameterise; optionally interactive rename | Captures aliases; encourages consolidation | Requires sophisticated normaliser; performance heavier |

### Recommendation
Start with **Approach 2** (AST structural equality) for MVP; deliver reliable detection quickly. Expand to Approach 3 in later iteration.

Refactor algorithm: use **libcst codemod** move-symbol helper — guarantees round-tripping and formatting preservation.

## 5 — UX / CLI Design Options
| Option | Invocation Pattern | Output Styles | Pros | Cons |
|--------|-------------------|--------------|------|------|
| Simple | `fixture-lint <paths>` | Colourised table + non-zero exit | Minimal dependencies | Less powerful reports |
| Rich | `fixture-lint check|apply|graph <paths>` sub-commands; `--format json|table|md` | Flexible; integrates with CI & IDE | Slight learning curve |
| Interactive | TUI via `rich` Prompt; choose fixes | Guided adoption | Heavy deps; not CI-friendly |

### Recommendation
Adopt **Rich** CLI with sub-commands and multiple output formats; interactive TUI can be optional later.

## 6 — Implementation Guidelines (Phase-oriented)
1. **Core Model**
   - Use `libcst` to build `FixtureDefinition` objects with location, scope, body AST.
   - Maintain `FixtureGraph` (networkx) modelling dependencies (`yield` or indirect usage).
2. **Plugin System**
   - Entry-point group `fixture_lint.plugins` discovered via `importlib.metadata`.
   - Core ships with plugins: `duplicate`, `dependency-graph`, `refactor-suggest`, `apply-move`.
3. **CLI** (`typer`)
   - Commands: `check`, `graph`, `apply`, `report`.
   - Flags: `--staged` (git diff), `--format`, `--severity`.
4. **Refactor Engine**
   - For each duplicate group designate canonical module (per Task 115 guidelines).
   - Generate codemod to move definition & adjust imports; backup originals.
5. **Pre-commit & CI**
   - Hook runs `fixture-lint check --staged --format json`.
   - CI job caches `.fixture_lint_cache` for speed.
6. **Reporting & Monitoring**
   - Emit metrics JSON (`total_fixtures`, `dupes`, `avg_depth`, `orphan_ratio`).
   - Optional HTML dashboard rendered via `jinja2`.

## 7 — Verification Checkpoint
- Multiple architecture options explored ✅  
- Algorithm heuristics compared ✅  
- UX patterns analysed ✅  
- Recommended approaches justified vs requirements ✅  
- Implementation guidelines drafted ✅

## 8 — Exit Criteria
- Stakeholders approve Option B architecture, AST duplicate heuristic, and Rich CLI spec.  
- Hello-world prototype passes tech-validation checklist.  
- Tasks.md Planning section updated (done).  

🎨🎨🎨 EXITING CREATIVE PHASE 