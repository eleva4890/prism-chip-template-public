# Chip-Specific Agent Instructions

- After a completed or resumed Interview or a confirmed skip, follow [Pre-HG1 preparation](.agents/skills/prism-pre-hg1/SKILL.md). The host checks the existing evidence and reports gaps and owners. Coordinate any missing contracts, measurements and controls with the Architect within the authorized scope.
- Put your target PDK, shuttle constraints, and circuit architecture notes here.
- Builders may only modify files inside their declared `write_scope` under `workspace/cells/<WorkID>/`.
- Never edit `governance/` or `verify/` during Work exploration; request an ECO to HG1 if contracts or oracles must change.
- `prism.ralplan/v2` records completed audits. `REVIEW_COMPLETE` allows human review only when `ralplan-check` also passes. REVISE, REJECT and serious Oracle findings remain visible to the owner. Read every round in `HG1_REVIEW.md`, including interrupted reviews and unresolved objections. For chat approval with a nonzero `review_dissent_count`, obtain explicit human acceptance of the entire list and supply `--accept-review-dissent <review_dissent_sha256>` with the confirmed subject. Never infer acceptance. A human decision cannot waive a failed check or a required HG2 test. Re-run deliberation to migrate a v1 record.
