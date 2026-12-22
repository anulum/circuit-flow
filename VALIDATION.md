<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
CIRCUIT-FLOW — repository foundation
-->

# Validation

This checkout's repository foundation is under qualification. Another repository's tests or coverage do not qualify it.

**Qualified here:** the run plan schema `circuit_flow.run_plan.v1`, the run observation schema `circuit_flow.run_observation.v1` and the design-step learning record schema `circuit_flow.design_step_learning_record.v1`. A qualified owned schema means its wire bytes are hosted, digest-pinned and pass their golden witnesses; that is structural qualification, not runtime evidence.

The binding to the evidence-manifest spine is documentation and a guard on spine ids; no spine record is qualified here.

**Not qualified here:**

- DAG dispatch, crash quarantine or merge re-verification;
- lineage withdrawal or custody integration.

## Maintained scope

The Python repository controls and their dedicated tests are enrolled in:

- Ruff linting and formatting;
- strict mypy;
- native NumPy-style documentation;
- statement and branch coverage.

**Coverage target:** full meaningful coverage of every maintained source file.

**Test surface:** each repository control exposes a public entry point tested on both success and refusal paths.

## Local and CI entry points

- **Environment:** the selected interpreter and hash-locked dependencies in [Contributing](CONTRIBUTING.md).
- **Named make targets:** inspect their declared local scopes only.
- **Full runs:** full `make ci` and `make preflight` belong in CI or in an admitted pre-push environment.
- **Partial preflight:** records omitted checks as not run and never clears whole-repository acceptance.
- **Public CI:** runs on public material only.

## Evidence limits

- **Orchestration.** A completed run observation records tool execution; sign-off belongs to Circuit Acceptance.
- **Near-duplicates.** Structural screening reduces but cannot eliminate semantic paraphrase.
- **Workflows.** A static workflow policy check is not hosted execution.

**The maintained repository controls do not establish:**

- domain correctness or physical sign-off;
- a release or DOI;
- hosted acceptance.
