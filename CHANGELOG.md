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
