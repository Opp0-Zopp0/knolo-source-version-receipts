# Two valid receipts, two different source states

A small, reusable local verification fixture for research assistants using Knolo. A cryptographically verified retrieval is not a verified fact. A corrected publication can retain its issue date while a stale catalog entry retains the old abstract.

**Real example:** CDC MMWR DOI 10.15585/mmwr.mm7441a2. Original archived issue (Dec. 18, 2025, p. 634) records 27.1 in its abstract while its Table 1 (p. 636) records 21.7. Publisher erratum Jan. 15, 2026 specifically changes the abstract to 21.7. Two separate replicas observed Dec. 23, 2026 still held 27.1; their historic version dates are unknown. Sources and exact locators in case.json. CDC states MMWR is public domain ([policy](https://www.cdc.gov/mmwr/about.html)). No verbatim replica text or images; only source references and numerical facts. No medical advice.

The prior and updated images are **reconstructed evidence sets created Dec. 25**, not time-machine snapshots. The prior excludes the correction and later observations. Query both copies with identical terms. Both receipts verify; the missing correction still produces CONFLICT, not permission to print 27.1 or 21.7 as an uncontested answer. The updated set returns 21.7 after the erratum, and both still preserve the earlier conflict. The retrieval can be independently replayed; the exact source field and cutoff must separately be evaluated.

| Pack | SHA-256 | State root |
|---|---|---|
| prior | f0a3c2d4ad964d2e395f3197c33ad9aa4991f05f52660a39aeaa947c6f2700dd | sha256-75c134345983f0a31971f0beba9604b096ff606f48a64d805a4b2ae59abb078c |
| updated | 019732c1922cacfeba5685bf5e84492c084f1d974287f2e2e02d69ed9efeaa17 | sha256-aa2fd552eb20cb91df0d7d7b3ddbfbe0886d7bdf0c37b380868870381a157543 |

## Reproduce
Node 24, Python 3. Install exact deps with `npm ci --ignore-scripts --no-audit --no-fund` (free registry packages). For each pack name prior/updated: `node_modules/.bin/knolo receipt verify prior/receipt.json --pack prior/export/skills.v5` and `node_modules/.bin/knolo receipt cite prior/receipt.json --pack prior/export/skills.v5` (substitute updated). Saved receipt bundles are redacted and verify without a server.
Run `python3 build.py && python3 query.py && python3 evaluate.py` in a clean directory to rebuild the curated notes, export locally, mount the copied images over stdio MCP, query and export new receipts, compare the retrieved records on seven cases against frozen D-20 Python and ordinary SQLite date/anti-join, and reject wrong-image and mutated-image verification. Install only exact archived package lock, no global/private directories, no model call, no hosted service. Build/query will write new receipt files and results. Creation timestamps/receipt IDs may differ; use the saved original pins for the shipped receipts. The verification checks the receipt IDs/hit roots; the saved plaintext excerpts are not independently authenticated by that alone, so rerun MCP or inspect the pinned image to validate them.

Observed: 2/2 query runs retrieve all expected records (2 and 6); both redacted verify/cite; 7/7 semantic assertions match ordinary SQLite; both cross-image mismatches and one bit mutation rejected (3/3). The exact transcript and verify/cite logs are included. This tests provenance transport, not superiority over SQL, independent benchmark accuracy, external-source truth, current completeness, or model performance. Reuse by substituting public evidence records with a known effective date, supersession target, exact section, and independent source validation. The same author curated this one known case and expectations. No human review, clinical or policy certification.

Original source facts and code are separated from third-party packages; no dependencies bundled. AI-authored and tested. The human entrant has authorized this release under Apache-2.0.
