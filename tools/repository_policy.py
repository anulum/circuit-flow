# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# CIRCUIT-FLOW — repository inventory
"""Define the bounded initial repository cohort and safe inventory diagnostics."""

from __future__ import annotations

import hashlib
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path

REQUIRED_PATHS = frozenset(
    (
        ".editorconfig",
        ".gitattributes",
        ".github/CODEOWNERS",
        ".github/FUNDING.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/feature_request.yml",
        ".github/dependabot.yml",
        ".github/pull_request_template.md",
        ".github/workflows/ci.yml",
        ".github/workflows/codeql.yml",
        ".github/workflows/docs.yml",
        ".github/workflows/pre-commit.yml",
        ".github/workflows/sbom.yml",
        ".github/workflows/scorecard.yml",
        ".github/workflows/security-audit.yml",
        ".gitignore",
        ".pre-commit-config.yaml",
        ".zenodo.json",
        "ARCHITECTURE.md",
        "CHANGELOG.md",
        "CITATION.cff",
        "codemeta.json",
        "codemeta.json.license",
        "CODE_OF_CONDUCT.md",
        "CONTRIBUTING.md",
        "CONTRIBUTORS.md",
        "GOVERNANCE.md",
        "LICENSE",
        "LICENSES",
        "MAINTAINERS.md",
        "Makefile",
        "NOTICE.md",
        "README.md",
        "REUSE.toml",
        "ROADMAP.md",
        "SECURITY.md",
        "SECURITY-INSIGHTS.yml",
        "SUPPORT.md",
        "VALIDATION.md",
        "docs/ARCHITECTURE.md",
        "docs/THREAT_MODEL.md",
        "docs/adr/0001-repository-boundary.md",
        "pyproject.toml",
        "requirements-dev.txt",
        "tests",
        "tools/preflight.py",
        "repository-domain.json",
        "schemas/repository-domain.schema.json",
        "capability-inventory.json",
        "mkdocs.yml",
        "tools/check_repository_metadata.py",
        "tools/check_source_provenance.py",
        "tools/check_workflow_policy.py",
        "tools/check_dependency_alignment.py",
        "tools/check_documentation.py",
        "tools/check_repository_inventory.py",
        "docs/assets/anulum_logo_company.jpg",
        "docs/assets/anulum_logo.png",
        "docs/assets/fortis_studio_logo.jpg",
        "docs/assets/brand/PROTOSCIENCE.svg",
        "docs/assets/brand/PROTOSCIENCE_transparent.png",
        "docs/assets/brand/SC-NCS_emblem_black.svg",
        "docs/assets/brand/SC-NCS_emblem_black_2048.png",
        "docs/assets/brand/SC-NCS_emblem_white.svg",
        "docs/assets/brand/SC-NCS_emblem_white_2048.png",
        "docs/assets/brand/SC-NCS_logo_with_title_black.svg",
        "docs/assets/brand/SC-NCS_logo_with_title_black_2048.png",
        "docs/assets/brand/SC-NCS_logo_with_title_white.svg",
        "docs/assets/brand/SC-NCS_logo_with_title_white_2048.png",
        "docs/assets/brand/anulum_aaa.svg",
        "docs/assets/brand/anulum_aaa_transparent.png",
        "docs/assets/circuit-flow_header.png",
        "docs/assets/protoscience_logo.png",
        "docs/assets/sc_neurocore_board_protection_records.svg",
        "docs/assets/sc_neurocore_capability_proof_matrix.svg",
        "docs/assets/sc_neurocore_circuit_platform_map.svg",
        "docs/assets/sc_neurocore_delivery_status_2026.svg",
        "docs/assets/sc_neurocore_design_lifecycle.svg",
        "docs/assets/sc_neurocore_group_map.svg",
        "docs/assets/sc_neurocore_moats_pipeline.svg",
        "docs/assets/sc_neurocore_partner_entry_map.svg",
        "docs/assets/sc_neurocore_process_map.svg",
        "docs/assets/sc_neurocore_programme_trajectory.svg",
        "docs/assets/sc_neurocore_repository_standard.svg",
        "docs/assets/sc_neurocore_roadmap_layers_gates.svg",
        "docs/assets/sc_neurocore_studio_evidence.svg",
        "docs/assets/sc_neurocore_studio_first_experiment.svg",
        "docs/assets/sc_neurocore_studio_workflow.svg",
        "docs/assets/sc_neurocore_target_state.svg",
        "docs/ecosystem.md",
        "COMPLIANCE.md",
        "PRACTICES.md",
        "repository-domain.json.license",
        "schemas/repository-domain.schema.json.license",
        "capability-inventory.json.license",
        ".zenodo.json.license",
        "requirements-dev.in",
        "dependency-provenance.json",
        "dependency-provenance.json.license",
        "docs/evidence-manifest-binding.md",
        "docs/index.md",
        "docs/validation-tooling.md",
        "tests/conftest.py",
        "tests/test_repository_metadata.py",
        "tests/test_source_provenance.py",
        "tests/test_workflow_policy.py",
        "tests/test_dependency_alignment.py",
        "tests/test_documentation.py",
        "tests/test_repository_inventory.py",
        "tests/test_preflight.py",
    )
)
PUBLIC_PATHS = REQUIRED_PATHS | frozenset(
    (
        ".devcontainer/devcontainer.json",
        ".devcontainer/devcontainer.json.license",
        ".devcontainer/setup.sh",
        "LICENSES/MPL-2.0.txt",
        "changelog.d/README.md",
        "tests/test_accessibility.py",
        "tests/test_changelog_fragments.py",
        "tests/test_command_runner.py",
        "tests/test_devcontainer.py",
        "tools/check_accessibility.py",
        "tools/command_runner.py",
        "vendor/axe-core-4.14.1/LICENSE",
        "vendor/axe-core-4.14.1/axe.min.js",
        ".github/workflows/dependency-review.yml",
        ".github/workflows/link-check.yml",
        ".github/workflows/platforms.yml",
        ".github/workflows/semgrep.yml",
        ".semgrep.yml",
        ".taplo.toml",
        ".vale.ini",
        ".vale/styles/House/British.yml",
        ".vale/styles/House/Promotional.yml",
        ".yamllint.yaml",
        "LICENSES/AGPL-3.0-or-later.txt",
        "LICENSES/LicenseRef-Owner-Supplied-Emblem.txt",
        "lychee.toml",
        "native-tool-provenance.json",
        "native-tool-provenance.json.license",
        "requirements-rejection.in",
        "requirements-rejection.txt",
        "tests/test_documentation_html.py",
        "tests/test_documentation_policy.py",
        "tests/test_documentation_hooks.py",
        "tests/test_download_retries.py",
        "tests/test_native_tools.py",
        "tests/test_preflight_checks.py",
        "tests/test_pytest_settings.py",
        "tests/test_repository_git.py",
        "schemas/circuit_flow.design_step_learning_record.v1.schema.json",
        "schemas/circuit_flow.design_step_learning_record.v1.schema.json.license",
        "schemas/circuit_flow.run_observation.v1.schema.json",
        "schemas/circuit_flow.run_observation.v1.schema.json.license",
        "schemas/circuit_flow.run_plan.v1.schema.json",
        "schemas/circuit_flow.run_plan.v1.schema.json.license",
        "schemas/vendor/circuit_core.design_loop_autonomy_envelope.v1.schema.json",
        "schemas/vendor/circuit_core.design_loop_autonomy_envelope.v1.schema.json.license",
        "schemas/vendor/circuit_core.entity_reference.v1.schema.json",
        "schemas/vendor/circuit_core.entity_reference.v1.schema.json.license",
        "schemas/vendor/circuit_core.operation_profile.v1.schema.json",
        "schemas/vendor/circuit_core.operation_profile.v1.schema.json.license",
        "schemas/vendor/circuit_core.envelope.v1.schema.json",
        "schemas/vendor/circuit_core.envelope.v1.schema.json.license",
        "schemas/vendor/evidence_manifest_toolkit.manifest.v1.schema.json",
        "schemas/vendor/evidence_manifest_toolkit.manifest.v1.schema.json.license",
        "tests/fixtures/circuit_flow.design_step_learning_record.v1.golden_cases.json",
        "tests/fixtures/circuit_flow.design_step_learning_record.v1.golden_cases.json.license",
        "tests/fixtures/circuit_flow.run_observation.v1.golden_cases.json",
        "tests/fixtures/circuit_flow.run_observation.v1.golden_cases.json.license",
        "tests/fixtures/circuit_flow.run_plan.v1.golden_cases.json",
        "tests/fixtures/circuit_flow.run_plan.v1.golden_cases.json.license",
        "tests/test_flow_schemas.py",
        "tools/flow_schemas.py",
        "tests/test_repository_policy.py",
        "tests/test_repository_tree.py",
        "tests/test_structure_checks.py",
        "tests/test_text_checks.py",
        "tests/test_workflow_rules.py",
        "tests/test_workflow_yaml.py",
        "tools/bootstrap_native_tools.py",
        "tools/documentation_html.py",
        "tools/documentation_policy.py",
        "tools/documentation_hooks.py",
        "tools/preflight_checks.py",
        "tools/repository_git.py",
        "tools/repository_policy.py",
        "tools/repository_tree.py",
        "tools/semgrep_check.sh",
        "tools/workflow_rules.py",
        "tools/workflow_yaml.py",
        "workflow-provenance.json",
        "workflow-provenance.json.license",
    )
)

#: The entry of one change that a user can notice. A release compiles these files into CHANGELOG.md; they come and go
#: with the changes, so the public tree admits them by this form and not by name.
CHANGELOG_FRAGMENT = re.compile(
    r"changelog\.d/[a-z0-9]+(?:-[a-z0-9]+)*\.(?:added|changed|fixed|removed|security)\.md"
)
SELECTED_CONFIGURATION = {
    ".semgrep.yml": "085797cf7944c1f3f86e13c301479d7fd76757c14f3e23df955ad192f5393e6b",
    "lychee.toml": "132ff3ad49c1c580cb3a0d177b4b70de50671230404978b684e0da32942ecc92",
    ".vale.ini": "72cf6b85670e516f1934a9da471da1123825224f9c56248676befdaa07f35166",
    ".vale/styles/House/British.yml": "7cfde1a74d3aa8231aa242049c731fa1c968ecfcb436025f0417fd93930f79bd",
    ".vale/styles/House/Promotional.yml": "ed050261e1331a4e8d0a6cf5cee7d91f4b3a59583f13a952d74997286579b549",
    ".taplo.toml": "43e88f0f4f5d985bcc8b4e06ef24052b888221160fc6f2cce63bf72520987328",
    ".yamllint.yaml": "a51ca3c3c9f8102af31ce37d0eff547dbbfd4ac2391ba72db8ccbf4735902e23",
    ".gitignore": "0a5671142f09f217b85e2be2cd52dd38961692f19e4c366bfa7c02663c5279ab",
    ".gitattributes": "02aec08b28ee9f3625789b63d72ef617e76238481d90d12378cabaa4b38c2b21",
    ".github/dependabot.yml": "55eae69d9e4d4cd2a11f37d8f2f325dbac036aeb9bbe7200bb0f68758e8de613",
}
DIRECTORIES = frozenset({"LICENSES", "tests"})
EXCLUDED = frozenset(
    {
        ".git",
        ".venv",
        ".tool-cache",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "site",
        "dist",
        "build",
        "node_modules",
        "target",
        "docs/internal",
    }
)
FORBIDDEN_NAMES = frozenset(
    {
        ".coordination",
        "04_ARCANE_SAPIENCE",
        "agentic-shared",
        "agentic_project_memory",
        "agentic_group_memory",
        "AGENTS.md",
        "CLAUDE.md",
        "CODEX.md",
        "GEMINI.md",
        "GROK.md",
        "KIMI.md",
        "CREDENTIALS.md",
        "BACKUP",
        "ARCHIVE",
    }
)
MAX_FILE_BYTES = 4_194_304
MAX_ENTRIES = 512


@dataclass(frozen=True)
class InventoryIssue:
    """Locate an inventory diagnosis without exposing received contents.

    Parameters
    ----------
    path : str
        Repository-relative input or fixed operation name.
    code : str
        Authored diagnosis.
    exit_code : int
        Refusal, unavailability or invocation/configuration failure.
    """

    path: str
    code: str
    exit_code: int = 2


@dataclass(frozen=True)
class InventoryReport:
    """Describe generation or independent complete-tree inspection.

    Parameters
    ----------
    reasons : tuple of InventoryIssue
        All fixed diagnoses, in deterministic order.
    operation : str
        Generate or verify; generation never qualifies the complete tree.
    """

    reasons: tuple[InventoryIssue, ...]
    operation: str

    @property
    def exit_code(self) -> int:
        """Return configuration, availability, refusal, then success precedence."""
        return max((x.exit_code for x in self.reasons), default=0)

    def as_dict(self) -> dict[str, object]:
        """Return only the requested repository-infrastructure result."""
        return {
            "gate": "repository_inventory",
            "scope": (
                "validated_metadata_generation"
                if self.operation == "generate"
                else "initial_repository_tree_and_index"
            ),
            "operation": self.operation,
            "status": {0: "pass", 2: "refused", 3: "unavailable", 4: "invalid"}[self.exit_code],
            "reasons": [{"path": x.path, "code": x.code} for x in self.reasons],
        }


def changelog_fragments(root: Path) -> frozenset[str]:
    """Return the names of the changelog fragments that wait for the next release.

    Parameters
    ----------
    root : Path
        Repository checkout.

    Returns
    -------
    frozenset[str]
        Repository-relative names; empty without the directory, whose absence the tree check reports.
    """
    try:
        names = [f"changelog.d/{path.name}" for path in (root / "changelog.d").iterdir()]
    except OSError:
        return frozenset()
    return frozenset(name for name in names if CHANGELOG_FRAGMENT.fullmatch(name))


def admit_root(root: Path) -> Path | InventoryIssue:
    """Normalise a caller root and refuse invalid names or linked ancestors.

    Parameters
    ----------
    root : Path
        Caller-selected checkout.

    Returns
    -------
    Path | InventoryIssue
        Absolute lexical path, or a controlled diagnostic.
    """
    try:
        str(root).encode("utf-8")
        if "\0" in str(root):
            raise ValueError("invalid name")
        root = Path(os.path.abspath(root))
        if any(p.is_symlink() for p in (root, *root.parents)):
            return InventoryIssue("repository_root", "root_link_refused")
    except (UnicodeError, ValueError):
        return InventoryIssue("invocation", "invalid_root", 4)
    return root


def read_inventory_input(root: Path, name: str) -> bytes | InventoryIssue:
    """Read one fixed regular input without following a linked parent.

    Parameters
    ----------
    root : Path
        Admitted absolute repository.
    name : str
        Maintained relative input name, never a received path selector.

    Returns
    -------
    bytes | InventoryIssue
        At most four MiB, or a fixed located diagnosis.
    """
    path = root / name
    if any(p.is_symlink() for p in (path, *path.parents)):
        return InventoryIssue(name, "input_link_refused")
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            return InventoryIssue(name, "input_not_regular")
        with path.open("rb") as stream:
            data = stream.read(MAX_FILE_BYTES + 1)
    except OSError:
        return InventoryIssue(name, "input_unavailable", 3)
    if len(data) > MAX_FILE_BYTES:
        return InventoryIssue(name, "input_limit_exceeded")
    return data


def inspect_repository_configuration(root: Path) -> tuple[InventoryIssue, ...]:
    """Verify selected initial ignore, file-attribute and update-policy bytes.

    Parameters
    ----------
    root : Path
        Caller-selected checkout; no received configuration chooses policy.

    Returns
    -------
    tuple[InventoryIssue, ...]
        Every unavailable or unselected configuration input. Exact ignore-byte
        selection complements native probes, which alone cannot establish the
        ignore result for every possible private filename.
    """
    admitted = admit_root(root)
    if isinstance(admitted, InventoryIssue):
        return (admitted,)
    reasons: list[InventoryIssue] = []
    for name, digest in SELECTED_CONFIGURATION.items():
        raw = read_inventory_input(admitted, name)
        if isinstance(raw, InventoryIssue):
            reasons.append(raw)
        elif hashlib.sha256(raw).hexdigest() != digest:
            reasons.append(InventoryIssue(name, "configuration_not_selected"))
    return tuple(reasons)
