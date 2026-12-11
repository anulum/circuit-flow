<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
CIRCUIT-FLOW — repository foundation
-->

# Changelog

## [Unreleased]

Repository foundation and validation tooling are being prepared. There is no released package, flow dispatcher, run-observation recorder, crash-quarantine runner, registered record format, learning-record emitter or hosted service.

### Added

- The binding to the evidence-manifest spine, documented in `docs/evidence-manifest-binding.md`: FLOW records carry
  spine source references through the CORE envelope, a run's manifest is the toolkit's record naming the plan,
  observations and learning records by digest, and spine schemas are cited only by their prefixed ids. A guard test
  refuses any spine id without its prefix anywhere under `schemas/` or in the golden fixtures, matching whole
  identifiers, and
  requires every spine reference to name a listed id with a vendored, pinned copy. No spine record is qualified here.
- The design-step learning record wire schema `circuit_flow.design_step_learning_record.v1`: the learning record of one executed run-plan
  step, with its observation, operation and learning role, input and output digests, tools and model, the operator
  agent with its harness and data-classed context bundle, the generating autonomy envelope of a model-produced step,
  any outward payload, every verifier's verdict pinned by digest, the failure locus a failed verdict keeps, the seven
  rights fields with the compartment that decides the data class, the custody key, kind and model data class or the
  reason the bytes are not ingested, the design family with its canonical form or the lab or fab device,
  public-benchmark membership, the never-train and secret-bearing marks, external provenance and, on a successor, a
  withdrawal with one of seven causes. Compartment C is never trained on or ingested, compartment D trains only into
  an adapter bound to one technology profile, benchmark and secret-bearing material is never trained on, and
  secret-bearing, C and D material never leaves. The custody's class is the rights' class, C and D rights sit in
  the envelope's compartments, material without training rights is never trained on, permissive public material
  carries no TDM reservation while our own does not stop training, and a context bundle never lowers the step's
  class. Sixty-four golden cases witness it; with it every record schema
  this repository planned is hosted and qualified, and the architecture document and README no longer call them
  planned.
- The run observation wire schema `circuit_flow.run_observation.v1`: the content-addressed receipt of one attempt of one run-plan
  step, with its outcome, its idempotency key (inputs by id and digest, operation digest, environment digest), the
  outputs of a completed attempt or the quarantined partial outputs of any other, checkpoints, the attempt it
  resumes, the verifier's verdict, the failure, the execution locality with its isolation attestation or cloud
  transfer, times, resource usage with any inference, and any fall-back to the no-model implementation. Nothing
  resumes silently: a later attempt names the attempt it resumes, and resuming a physical step needs a person's
  reconciliation approval. Compartment-D work runs only in the air-gapped enclave, and external cloud compute carries
  no compartment-C or -D data. Forty-four golden cases witness it, and it moves from the planned to the qualified
  owned schemas.
- The run plan wire schema `circuit_flow.run_plan.v1` and its offline validator `tools/flow_schemas.py`, on the
  CIRCUIT-CORE template with byte-identical vendor copies of the CORE envelope, entity reference and design-loop
  autonomy envelope schemas and of the evidence manifest schema. A plan binds each step's operation profile by
  digest, its implementation, dependencies, inputs, sandbox resource limits and verifier role, the autonomy envelope
  it runs inside and, for a model-assisted plan, its one hosted model; a no-model plan runs every step through its
  no-model implementation, a required verifier runs no model, the deterministic reference of a promotion study is a
  no-model plan with its reference kind and per-item caps, a compartment-D plan gives every step no network, and a
  merge of sibling design views re-runs the required verifiers. A plan never names its admission. Forty-five golden
  cases witness it, and it moves from the planned to the qualified owned schemas. referencing becomes a direct
  development dependency.

### Security

- The development lock moves virtualenv to 21.14.13, which fixes PYSEC-2026-4402 (GHSA-cx6f-vjhg-g3cc, CVE-2026-115586): its bash activation script could copy an unescaped `--prompt` value into PS1. virtualenv is a transitive development tool only. The dependency receipt records the new wheel, its metadata and the dependency edge that selects it, and every pinned digest follows the changed files. No other package moves.

### Changed

- The archive metadata titles the record "SC NEUROMORPHIC COMPUTING SYSTEMS Circuit Flow", so it names the group the repository belongs to; only the title changes.
- The open Dependabot updates are adopted: the development lock moves mkdocs-material to 9.8.1, mypy to 2.4.1, pre-commit to 4.7.0, uv to 0.13.10 and zizmor to 1.32.0 and adds ast-serialize 0.13.1; the workflows pin astral-sh/setup-uv at v10.4.0 and github/codeql-action at v4.39.5; CI installs uv 0.13.10, the locked version. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The open Dependabot updates are adopted: the development lock moves mkdocs-material to 9.8.2 and zizmor to 1.33.1. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The open Dependabot updates are adopted: the development lock moves filelock to 4.3.0. The move to filelock 4.3.0 fixes the open security advisories Dependabot reports for it (five medium and 25 low). The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The README shows the repository's header image, one badge block (CI, GitHub Sponsors, Buy Me a Coffee, the licence, REUSE, OpenSSF Best Practices), the group map linking `docs/ecosystem.md`, the page the group shares, a Standards section, and the PROTOSCIENCE, ANULUM and Fortis Studio logos at fixed heights; the brand marks are kept in `docs/assets/brand/`. `COMPLIANCE.md` and `PRACTICES.md` state, from measured facts, the standards and practices the repository implements and those planned.
- The brand marks and logos are the shared brand kit's files: their metadata is the house set (title, author, description, copyright, comment) with no tool name, and every repository of every group carries the same bytes. The decoded images are unchanged. The ANULUM logo, the Fortis Studio logo and the ANULUM company logo are owner-supplied marks like the others: `REUSE.toml` places them under `LicenseRef-Owner-Supplied-Emblem` instead of the repository licence, and that licence text names them. Every pinned size and digest follows.
- The source release v0.1.0 is archived on Zenodo. The README shows its DOI (10.5281/zenodo.24983918, all versions), `CITATION.cff` carries the version, the release date and both DOIs, and `COMPLIANCE.md` marks Semantic Versioning as implemented. The documentation policy accepts this one DOI and still refuses every other.
- The open Dependabot updates are adopted: the development lock moves cyclonedx-bom to 9.0.2, markdown to 3.11.4, pytest to 9.2.0 and types-markdown to 3.11.4.20261128; the workflows pin astral-sh/setup-uv at v10.4.2. The dependency and workflow receipts record what moved, and every pinned digest follows the changed files.
- The open Dependabot updates are adopted: the development lock moves types-markdown to 3.11.4.20261206. The dependency receipt records what moved, and every pinned digest follows the changed files.
- `codemeta.json` describes the repository in the CodeMeta vocabulary: name, version, DOI, licence, author, repository and keywords, read from `CITATION.cff`, `.zenodo.json` and `repository-domain.json`. A test fails when the files disagree, and the repository policy requires the file and its licence sidecar.
- The documentation workflow publishes the validated documentation on GitHub Pages. Its validation job keeps read-only permissions and uploads the site it built; a new `pages` job, run only for a push to `main`, deploys that site with the pinned `actions/deploy-pages` and is the only job that holds `pages: write` and `id-token: write`. The workflow policy admits exactly that job and that upload, and refuses any other permission, environment, trigger, runner, action pin or input; `workflow-provenance.json` records both actions.

### Fixed

- Tightened all 52 end-of-input anchors across the three hosted `circuit_flow.*.v1` wire schemas from `$` to `(?![\s\S])` and refreshed all four vendored `circuit_core.*.v1` copies (`envelope.v1`, `entity_reference.v1`, `operation_profile.v1`, `design_loop_autonomy_envelope.v1`) byte-identically from CIRCUIT-CORE tree `094982f4499c`, preventing Python regular-expression validators from admitting strings with a trailing line feed while preserving the ECMA-262 v1 contract. Re-pinned all seven changed SHA-256 digests in `tools/flow_schemas.py`, updated the vendored source notes in `docs/validation-tooling.md` and `schemas/vendor/*.license`, and added runtime trailing LF/CR/CRLF refusal tests and a schema-AST bare-`$` anchor lint test in `tests/test_flow_schemas.py`. The vendored EVIDENCE-MANIFEST-TOOLKIT manifest schema is unchanged.
