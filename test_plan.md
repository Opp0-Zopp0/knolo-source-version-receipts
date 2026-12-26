# Bounded test, frozen before execution
One real CDC correction case from D-20. Reconstructed curated evidence sets, not historical snapshots. Same exact query in two locally pinned images: original abstract and original table (prior set); add publisher erratum, current abstract and two observed replicas (updated set). Every case note contains a uniquely tagged JSON evidence record and exact source locator.
1. Prior image query retrieves A/B; updated retrieves A–F; both export and verify/cite redacted receipt against correct copy.
2. Prior evidence returns CONFLICT for 2026-01-16, updated returns CONSISTENT 21.7, prior/updated both CONFLICT on 2026-01-14; updated returns NO_EVIDENCE 2025-12-17; E/F stale observed only.
3. Cross-image receipt verification fails; altered image fails. Query alone/receipt only is not semantic evidence.
4. Compare actual retrieved evidence against frozen D20 standard SQL logic, not claim superior temporal reasoning. Same curated case, no held-out outcomes or human baseline. Value is transport/replay-proof of exactly which evidence version was retrieved, not a replacement for external verification.
Stop if retrieval misses records, receipt fails or no evidence of distinct practical use; no contest submission absent owner approval.
