# E2 Prompt Dry Run

Origin: Prepared during the dry-run stage before protocol freeze. These exact
44 prompt files were subsequently reviewed and frozen for primary generation.
Use them only through the checks in `../generate_e2_answers.py` after the
release conditions and protocol tag are in place.

Prompts created: 44
Queries: 22
A passage instances: 99
C passage instances: 133

Manifest SHA-256: e7cdcab211a4ab1e08883a66cc56985f31438bfa95a1879312285576f67f72e4
Corpus SHA-256: 2397bcade7431c955e70054c826c1ce7db0659073d00c310dc1f91d5770f67cf

Prompt instruction: frozen wording in `../EVIDENCE_PROMPT_SPEC.md`.

The rendered-token audit is maintained at `../rendered_token_audit.csv`.
This file records the original dry-run stage, before any Ollama request or
model generation was performed.

The prompts preserve source chunk text and manifest order.
Condition labels and chunk IDs are stored in metadata, not inserted
into the prompt text.

Known qualifications:
- Q05: C-only chunk 00113 overlaps with direct fact D1.
- Q18: chunk 00029 is the manual C-only prerequisite override.
- Q39: P2 remains exploratory; chunk 00172 is absent.
- Q39 chunk 00168 is preserved without silent text alteration.
