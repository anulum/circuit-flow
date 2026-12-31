# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# CIRCUIT-FLOW — wire schema validation for the hosted schemas
"""Exercise the schema table, the hosted schemas' golden cases, the offline references and the refusals."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from functools import partial
from pathlib import Path
from typing import cast

import pytest

from flow_schemas import (
    AUTONOMY_ENVELOPE_SCHEMA_ID,
    EMT_SCHEMA_ID,
    ENTITY_REFERENCE_SCHEMA_ID,
    ENVELOPE_SCHEMA_ID,
    EXIT_INVALID,
    EXIT_UNAVAILABLE,
    EXIT_USAGE,
    EXIT_VALID,
    HOSTED_SCHEMA_IDS,
    MAX_BYTES,
    MAX_DEPTH,
    OPERATION_PROFILE_SCHEMA_ID,
    ROOT,
    SCHEMA_TABLE,
    URI_PREFIX,
    PinnedSchema,
    SchemaIssue,
    SchemaUnavailableError,
    main,
    pinned_bytes,
    validate,
)

SCHEMA_ID = "circuit_flow.run_plan.v1"
SCHEMA_RELATIVE = SCHEMA_TABLE[SCHEMA_ID].relative
SCHEMA_PATH = ROOT / SCHEMA_RELATIVE
SCHEMA_SHA256 = SCHEMA_TABLE[SCHEMA_ID].sha256
EMT_SCHEMA_RELATIVE = SCHEMA_TABLE[EMT_SCHEMA_ID].relative
EMT_SCHEMA_PATH = ROOT / EMT_SCHEMA_RELATIVE
EMT_SCHEMA_SHA256 = SCHEMA_TABLE[EMT_SCHEMA_ID].sha256
EMT_SCHEMA_URI = URI_PREFIX + EMT_SCHEMA_ID
validate_plan = partial(validate, SCHEMA_ID)

GOLDEN = Path(__file__).parent / "fixtures" / f"{SCHEMA_ID}.golden_cases.json"
CASES = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"]
EXPECTED: dict[str, tuple[SchemaIssue, ...]] = {
    case["case_id"]: tuple(SchemaIssue(**issue) for issue in case["expected_issues"])
    for case in CASES
}


def _case(case_id: str) -> bytes:
    """Return one golden case's input bytes.

    Parameters
    ----------
    case_id : str
        The case's identifier in the golden cases.

    Returns
    -------
    bytes
        The case input.
    """
    case = next(case for case in CASES if case["case_id"] == case_id)
    return json.dumps(case["input"]).encode()


def test_every_pinned_file_is_its_pinned_bytes() -> None:
    """Each table entry's file hashes to its pin, names itself, and the vendor copies are the expected set.

    The digests are computed from the files here; the CIRCUIT-CORE vendor copies are byte-identical to
    CIRCUIT-CORE tree ``094982f4499c``, whose own table pins the same digests.
    """
    for schema_id, entry in SCHEMA_TABLE.items():
        data = (ROOT / entry.relative).read_bytes()
        assert hashlib.sha256(data).hexdigest() == entry.sha256
        assert json.loads(data)["$id"] == URI_PREFIX + schema_id
    vendor = {schema_id for schema_id, entry in SCHEMA_TABLE.items() if entry.vendor}
    assert vendor == {
        ENVELOPE_SCHEMA_ID,
        ENTITY_REFERENCE_SCHEMA_ID,
        AUTONOMY_ENVELOPE_SCHEMA_ID,
        OPERATION_PROFILE_SCHEMA_ID,
        EMT_SCHEMA_ID,
    }
    assert all(
        SCHEMA_TABLE[schema_id].relative.parent == Path("schemas") / "vendor"
        for schema_id in vendor
    )
    envelope = (ROOT / SCHEMA_TABLE[ENVELOPE_SCHEMA_ID].relative).read_text(encoding="utf-8")
    assert EMT_SCHEMA_URI + "#/properties/source_ref" in envelope
    assert "source_ref" in json.loads(EMT_SCHEMA_PATH.read_bytes())["properties"]


def test_every_reference_target_is_a_pinned_dependency_id() -> None:
    """Each external ``$ref`` names a table entry the referring schema may use; no entry is unused."""
    used: set[str] = set()
    for schema_id, entry in SCHEMA_TABLE.items():
        text = (ROOT / entry.relative).read_text(encoding="utf-8")
        assert json.loads(text)["$id"] == URI_PREFIX + schema_id
        targets = {
            ref.split("#", 1)[0].removeprefix(URI_PREFIX)
            for ref in re.findall(r'"\$ref": "([^"]+)"', text)
            if not ref.startswith("#")
        }
        assert targets == set(entry.references)
        used |= targets
    assert used | set(HOSTED_SCHEMA_IDS) == set(SCHEMA_TABLE)


def test_the_golden_cases_admit_eight_forms_and_refuse_thirty_seven() -> None:
    """Every refusal case names the rule it exercises, and the case identifiers are unique."""
    outcomes = [case["expected_schema"] for case in CASES]
    assert outcomes.count("accept") == 8
    assert outcomes.count("refuse") == 37
    assert len({case["case_id"] for case in CASES}) == len(CASES)
    assert all(case["rule"] for case in CASES)


@pytest.mark.parametrize("case", CASES, ids=[case["case_id"] for case in CASES])
def test_each_golden_case_yields_exactly_its_expected_issues(case: dict[str, object]) -> None:
    """An ``accept`` case gives no issue, and a ``refuse`` case gives exactly the issues it names.

    Parameters
    ----------
    case : dict[str, object]
        One golden case and its expected schema outcome.
    """
    case_id = str(case["case_id"])
    issues = validate_plan(_case(case_id))
    assert issues == EXPECTED[case_id]
    assert (issues == ()) is (case["expected_schema"] == "accept")


def test_every_refusal_case_states_at_least_one_issue() -> None:
    """A refusal case's expectation is never empty, and an accepted case's always is."""
    for case in CASES:
        assert (EXPECTED[case["case_id"]] == ()) is (case["expected_schema"] == "accept")


def test_schema_issues_carry_no_text_from_the_plan() -> None:
    """A refused member's name and value appear in the pointer at most, never in a message."""
    document = json.loads(_case("no-model-plan"))
    document["zz-plan-member-zz"] = "zz-plan-value-zz"
    document["envelope"]["envelope_schema"] = "zz-envelope-id-zz"
    issues = validate_plan(json.dumps(document).encode())
    assert {issue.keyword for issue in issues} == {"additionalProperties", "const"}
    assert all("zz-" not in issue.message for issue in issues)


def test_a_wrong_source_reference_is_refused_through_the_emt_reference() -> None:
    """A sealed input is checked against the pinned EMT source reference, resolved offline."""
    document = json.loads(_case("no-model-plan"))
    document["steps"][0]["inputs"][0]["sealed_source"]["ref"] = "not a source reference"
    issues = validate_plan(json.dumps(document).encode())
    assert any(issue.pointer == "/steps/0/inputs/0" for issue in issues)


def test_an_unknown_member_is_located() -> None:
    """A refusal names the keyword and the location it applies to."""
    issues = validate_plan(_case("unknown-member"))
    assert any(issue.keyword == "additionalProperties" for issue in issues)


_UNSAFE = "an integer outside the IEEE 754 safe range"


@pytest.mark.parametrize(
    ("data", "keyword", "message"),
    [
        (b"\xff", "json", "the bytes are not UTF-8"),
        (b"\xed\xa0\x80", "json", "the bytes are not UTF-8"),
        (b"{", "json", "the bytes are not exactly one JSON value"),
        (b"\xef\xbb\xbf{}", "json", "the bytes are not exactly one JSON value"),
        (b'{"a": 1, "a": 2}', "json", "an object member name repeats"),
        (b'{"a": NaN}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": -Infinity}', "json", "NaN and Infinity are not JSON"),
        (b'{"a": "\\ud800"}', "json", "a string holds a lone surrogate"),
        (b'{"\\udc00": 1}', "json", "a string holds a lone surrogate"),
        (b'{"a": 9007199254740992}', "limit", _UNSAFE),
        (b'{"a": -9007199254740992}', "limit", _UNSAFE),
        (b"1" + b"0" * 5000, "limit", _UNSAFE),
        (b'{"a": 1e400}', "limit", "a number outside the binary64 range"),
        (b'{"a": -1e400}', "limit", "a number outside the binary64 range"),
        (b"[" * 70 + b"]" * 70, "limit", "nesting deeper than 64"),
        (b"[" * MAX_BYTES, "limit", "nesting too deep to parse"),
    ],
    ids=[
        "not-utf8",
        "encoded-surrogate",
        "truncated",
        "byte-order-mark",
        "repeated-member",
        "nan",
        "negative-infinity",
        "lone-surrogate-value",
        "lone-surrogate-name",
        "above-safe",
        "below-safe",
        "beyond-conversion",
        "overflow",
        "negative-overflow",
        "too-deep",
        "beyond-parser-depth",
    ],
)
def test_input_the_schema_cannot_see_is_one_authored_root_issue(
    data: bytes, keyword: str, message: str
) -> None:
    """Input that is not strict, bounded JSON is one root issue in authored words; nothing raises.

    Parameters
    ----------
    data : bytes
        The refused input.
    keyword : str
        The expected keyword, ``json`` or ``limit``.
    message : str
        The expected authored message.
    """
    assert validate_plan(data) == (SchemaIssue("", keyword, message),)


def test_values_within_the_bounds_reach_schema_validation() -> None:
    """Booleans, null, the safe integer limits and finite numbers raise no json or limit issue."""
    data = b'{"a": true, "b": 9007199254740991, "c": -9007199254740991, "d": 1.5e300, "e": null}'
    issues = validate_plan(data)
    assert issues
    assert all(issue.keyword not in ("json", "limit") for issue in issues)


@pytest.mark.parametrize(
    ("max_bytes", "max_depth"),
    [(0, 1), (MAX_BYTES + 1, 1), (1, 0), (1, MAX_DEPTH + 1)],
    ids=["no-bytes", "more-bytes", "no-depth", "more-depth"],
)
def test_the_bounds_may_only_be_tightened(max_bytes: int, max_depth: int) -> None:
    """A bound that is not positive or that loosens the default is a programming error.

    Parameters
    ----------
    max_bytes : int
        The byte bound passed.
    max_depth : int
        The depth bound passed.
    """
    with pytest.raises(ValueError, match="only be tightened"):
        validate_plan(b"{}", max_bytes=max_bytes, max_depth=max_depth)


def test_a_tightened_depth_applies() -> None:
    """A caller may lower the depth bound."""
    assert validate_plan(b"[[1]]", max_depth=2) == (
        SchemaIssue("", "limit", "nesting deeper than 2"),
    )


def test_an_oversized_plan_is_refused_before_parsing() -> None:
    """A plan above the byte bound is refused without being parsed."""
    assert validate_plan(b"{}", max_bytes=1) == (SchemaIssue("", "limit", "more than 1 bytes"),)


def _copied_root(tmp_path: Path) -> Path:
    """Copy every pinned schema file of the table into a private repository root.

    Parameters
    ----------
    tmp_path : Path
        The private directory.

    Returns
    -------
    Path
        The copied root.
    """
    root = tmp_path / "root"
    for entry in SCHEMA_TABLE.values():
        (root / entry.relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / entry.relative, root / entry.relative)
    return root


def test_an_exact_copy_of_the_schemas_validates_the_same(tmp_path: Path) -> None:
    """A root holding byte-identical copies admits the same plan.

    Parameters
    ----------
    tmp_path : Path
        Holds the copied root.
    """
    assert validate_plan(_case("no-model-plan"), root=_copied_root(tmp_path)) == ()


def test_a_changed_pinned_schema_is_unavailable(tmp_path: Path) -> None:
    """A copy of the run plan schema with one changed byte is refused before any plan is read.

    Parameters
    ----------
    tmp_path : Path
        Holds the copied root with the changed schema.
    """
    root = _copied_root(tmp_path)
    (root / SCHEMA_RELATIVE).write_bytes(SCHEMA_PATH.read_bytes() + b"\n")
    with pytest.raises(SchemaUnavailableError, match="differs from its pinned digest"):
        validate_plan(_case("no-model-plan"), root=root)


def test_a_missing_pinned_schema_is_unavailable(tmp_path: Path) -> None:
    """A schema file that cannot be read is unavailable.

    Parameters
    ----------
    tmp_path : Path
        A directory without the file.
    """
    with pytest.raises(SchemaUnavailableError, match="cannot be read"):
        pinned_bytes(tmp_path / "absent.json", SCHEMA_SHA256)


def _run(arguments: list[str], root: Path | None = None) -> tuple[int, str]:
    """Run the command line and capture its output.

    Parameters
    ----------
    arguments : list[str]
        The command-line arguments.
    root : Path | None
        Another repository root, or None for this repository.

    Returns
    -------
    tuple[int, str]
        The exit status and the printed output.
    """
    out = io.StringIO()
    status = main(arguments, stdout=out) if root is None else main(arguments, stdout=out, root=root)
    printed = out.getvalue()
    assert printed.endswith("\n") and printed.count("\n") == 1
    canonical = json.dumps(json.loads(printed), sort_keys=True, separators=(",", ":"))
    assert printed == canonical + "\n"
    return status, printed


def test_the_command_line_reports_a_valid_plan(tmp_path: Path) -> None:
    """A valid plan exits 0 with canonical JSON naming no issue.

    Parameters
    ----------
    tmp_path : Path
        Holds the plan file.
    """
    plan_file = tmp_path / "plan.json"
    plan_file.write_bytes(_case("no-model-plan"))
    status, output = _run([SCHEMA_ID, str(plan_file)])
    assert status == EXIT_VALID
    assert json.loads(output) == {"issues": [], "schema_id": SCHEMA_ID, "valid": True}


def test_the_command_line_reports_an_invalid_plan(tmp_path: Path) -> None:
    """An invalid plan exits 1 and lists its located issues.

    Parameters
    ----------
    tmp_path : Path
        Holds the plan file.
    """
    plan_file = tmp_path / "plan.json"
    plan_file.write_bytes(_case("missing-autonomy-envelope"))
    status, output = _run([SCHEMA_ID, str(plan_file)])
    assert status == EXIT_INVALID
    outcome = json.loads(output)
    assert outcome["valid"] is False
    assert outcome["issues"] == [
        {"keyword": "required", "message": 'lacks "autonomy_envelope_ref"', "pointer": ""}
    ]


def test_the_command_line_refuses_nesting_beyond_the_parser_as_invalid(tmp_path: Path) -> None:
    """Input nested beyond what the parser can follow exits 1 with one limit issue, not a crash.

    Parameters
    ----------
    tmp_path : Path
        Holds the plan file.
    """
    plan_file = tmp_path / "plan.json"
    plan_file.write_bytes(b"[" * MAX_BYTES)
    status, output = _run([SCHEMA_ID, str(plan_file)])
    assert status == EXIT_INVALID
    assert json.loads(output)["issues"] == [
        {"keyword": "limit", "message": "nesting too deep to parse", "pointer": ""}
    ]


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["-h"],
        [SCHEMA_ID, "plan.json", "extra"],
        ["other.schema.v1", "plan.json"],
        [SCHEMA_ID, "absent.json"],
    ],
    ids=["no-arguments", "no-help", "extra-argument", "unknown-schema", "unreadable-file"],
)
def test_the_command_line_refuses_a_usage_error(arguments: list[str], tmp_path: Path) -> None:
    """Missing or extra arguments, a help request, another schema id or an unreadable file exit 2.

    Parameters
    ----------
    arguments : list[str]
        The arguments, relative to a private directory.
    tmp_path : Path
        The private directory.
    """
    located = [str(tmp_path / a) if a.endswith(".json") else a for a in arguments]
    status, output = _run(located)
    assert status == EXIT_USAGE
    assert json.loads(output)["error"] in {
        "usage: flow_schemas.py SCHEMA_ID FILE",
        "unknown schema id",
        "the record file cannot be read",
    }


def test_the_command_line_reports_an_unavailable_schema(tmp_path: Path) -> None:
    """A changed EMT manifest copy exits 3.

    Parameters
    ----------
    tmp_path : Path
        Holds the copied root with the changed EMT manifest copy, and the plan.
    """
    root = _copied_root(tmp_path)
    emt = root / EMT_SCHEMA_RELATIVE
    emt.write_bytes(emt.read_bytes().replace(b"claims", b"claimz", 1))
    plan_file = tmp_path / "plan.json"
    plan_file.write_bytes(_case("no-model-plan"))
    status, output = _run([SCHEMA_ID, str(plan_file)], root=root)
    assert status == EXIT_UNAVAILABLE
    assert "pinned digest" in json.loads(output)["error"]


def test_the_tool_runs_as_a_program(tmp_path: Path) -> None:
    """Run as a program, the tool validates a plan file and exits with its status.

    Parameters
    ----------
    tmp_path : Path
        Holds the plan file.
    """
    plan_file = tmp_path / "plan.json"
    plan_file.write_bytes(_case("no-model-plan"))
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "coverage",
            "run",
            "--branch",
            "--parallel-mode",
            "--source=tools",
            str(Path(__file__).resolve().parents[1] / "tools" / "flow_schemas.py"),
            SCHEMA_ID,
            str(plan_file),
        ],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == EXIT_VALID, result.stderr
    assert json.loads(result.stdout)["valid"] is True


def test_every_hosted_schema_has_its_golden_cases() -> None:
    """Each hosted schema id has a golden file, and the table hosts exactly these schemas."""
    assert HOSTED_SCHEMA_IDS == (
        "circuit_flow.run_plan.v1",
        "circuit_flow.run_observation.v1",
        "circuit_flow.design_step_learning_record.v1",
    )
    for schema_id in HOSTED_SCHEMA_IDS:
        golden = Path(__file__).parent / "fixtures" / f"{schema_id}.golden_cases.json"
        assert json.loads(golden.read_text(encoding="utf-8"))["schema_id"] == schema_id


@pytest.mark.parametrize(
    "schema_id",
    [EMT_SCHEMA_ID, ENVELOPE_SCHEMA_ID, AUTONOMY_ENVELOPE_SCHEMA_ID, "circuit_flow.unknown.v1"],
)
def test_an_unhosted_schema_id_is_a_programming_error(schema_id: str) -> None:
    """Validation refuses an id the repository does not host, the vendor copy included.

    Parameters
    ----------
    schema_id : str
        An id outside ``HOSTED_SCHEMA_IDS``.
    """
    with pytest.raises(ValueError, match="not hosted here"):
        validate(schema_id, b"{}")


def test_the_command_line_refuses_the_vendor_schema_id(tmp_path: Path) -> None:
    """The vendor copy is a dependency, not a hosted schema, so its id is a usage error.

    Parameters
    ----------
    tmp_path : Path
        Holds the record file.
    """
    record = tmp_path / "record.json"
    record.write_bytes(b"{}")
    out = io.StringIO()
    assert main([EMT_SCHEMA_ID, str(record)], stdout=out) == EXIT_USAGE
    assert json.loads(out.getvalue()) == {"error": "unknown schema id"}


@pytest.mark.parametrize(("max_bytes", "max_depth"), [(True, 1), (1, True)], ids=["bytes", "depth"])
def test_a_boolean_bound_is_refused(max_bytes: int, max_depth: int) -> None:
    """A boolean is not a bound, although Python counts it as an integer.

    Parameters
    ----------
    max_bytes : int
        The byte bound under test.
    max_depth : int
        The depth bound under test.
    """
    with pytest.raises(ValueError, match="only be tightened"):
        validate(SCHEMA_ID, b"{}", max_bytes=max_bytes, max_depth=max_depth)


@pytest.mark.parametrize(
    "content", [b'{"$id": "urn:gotm:schema:other.v1"}', b"true"], ids=["other-id", "not-object"]
)
def test_a_pinned_schema_that_does_not_name_itself_is_unavailable(
    content: bytes, tmp_path: Path
) -> None:
    """A table entry whose pinned bytes carry another id, or no object, cannot be used.

    Parameters
    ----------
    content : bytes
        The pinned bytes of the stand-in entry.
    tmp_path : Path
        Holds the copied root.
    """
    root = _copied_root(tmp_path)
    stand_in = Path("schemas") / "stand_in.schema.json"
    (root / stand_in).write_bytes(content)
    table = dict(SCHEMA_TABLE)
    table["stand_in.v1"] = PinnedSchema(
        stand_in, hashlib.sha256(content).hexdigest(), (), vendor=True
    )
    with pytest.raises(SchemaUnavailableError, match="does not carry its own schema id"):
        validate(SCHEMA_ID, b"{}", root=root, table=table)


def test_the_command_line_stops_reading_one_byte_beyond_the_bound(tmp_path: Path) -> None:
    """The command line reads at most one byte beyond the bound and does not wait for the end.

    A writer sends one byte more than the bound through a named pipe and keeps it open; a reader
    that waited for the end of the stream would block until the writer is released.

    Parameters
    ----------
    tmp_path : Path
        Holds the named pipe.
    """
    pipe = tmp_path / "record.json"
    os.mkfifo(pipe)
    release = threading.Event()

    def write_and_hold() -> None:
        """Write one byte beyond the bound, then hold the pipe open until released."""
        with pipe.open("wb") as stream:
            stream.write(b" " * (MAX_BYTES + 1))
            stream.flush()
            release.wait(60)

    writer = threading.Thread(target=write_and_hold)
    writer.start()
    out = io.StringIO()
    statuses: list[int] = []
    reader = threading.Thread(
        target=lambda: statuses.append(main([SCHEMA_ID, str(pipe)], stdout=out))
    )
    reader.start()
    reader.join(30)
    stopped_reading = not reader.is_alive()
    release.set()
    reader.join()
    writer.join()
    assert stopped_reading
    assert statuses == [EXIT_INVALID]
    assert json.loads(out.getvalue())["issues"] == [
        {"keyword": "limit", "message": f"more than {MAX_BYTES} bytes", "pointer": ""}
    ]


ALL_GOLDEN = [
    (schema_id, case)
    for schema_id in HOSTED_SCHEMA_IDS
    for case in json.loads(
        (Path(__file__).parent / "fixtures" / f"{schema_id}.golden_cases.json").read_text(
            encoding="utf-8"
        )
    )["cases"]
]


@pytest.mark.parametrize(
    ("schema_id", "case"), ALL_GOLDEN, ids=[f"{sid}:{case['case_id']}" for sid, case in ALL_GOLDEN]
)
def test_every_hosted_golden_case_yields_exactly_its_expected_issues(
    schema_id: str, case: dict[str, object]
) -> None:
    """Every golden case of every hosted schema gives exactly its expected issues.

    Parameters
    ----------
    schema_id : str
        The hosted schema the case belongs to.
    case : dict[str, object]
        One golden case and its expected schema outcome.
    """
    issues = validate(schema_id, json.dumps(case["input"]).encode())
    expected_issues = cast(list[dict[str, str]], case["expected_issues"])
    assert issues == tuple(SchemaIssue(**issue) for issue in expected_issues)
    assert (issues == ()) is (case["expected_schema"] == "accept")
    if case["expected_schema"] == "refuse":
        assert case["rule"]


#: The evidence-manifest spine ids, read from EVIDENCE-MANIFEST-TOOLKIT's shipped schemas at main ``079b476``.
SPINE_SCHEMA_IDS = frozenset(
    {
        "evidence_manifest_toolkit.manifest.v1",
        "evidence_manifest_toolkit.signed_statement.v1",
        "evidence_manifest_toolkit.registry_snapshot.v1",
        "evidence_manifest_toolkit.trust_snapshot.v1",
        "evidence_manifest_toolkit.group_certificate.v1",
        "evidence_manifest_toolkit.adapter_conformance.v1",
    }
)
_SPINE_PREFIX = "evidence_manifest_toolkit."
_BARE_SPINE_ID = re.compile(
    r"(?<![a-z0-9_.])(?:"
    + "|".join(
        re.escape(spine_id.removeprefix(_SPINE_PREFIX)) for spine_id in sorted(SPINE_SCHEMA_IDS)
    )
    + r")(?![a-z0-9_])"
)


def _strings(value: object) -> list[str]:
    """Return every string value inside a parsed JSON document.

    Parameters
    ----------
    value : object
        A parsed JSON value.

    Returns
    -------
    list[str]
        The strings, in document order.
    """
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for item in value.values() for s in _strings(item)]
    if isinstance(value, list):
        return [s for item in value for s in _strings(item)]
    return []


def _bare_spine_ids(document: object) -> list[str]:
    """Return the string values that name a bare spine id rather than its prefixed form.

    Parameters
    ----------
    document : object
        A parsed JSON schema.

    Returns
    -------
    list[str]
        Each offending string value.
    """
    return [s for s in _strings(document) if _BARE_SPINE_ID.search(s)]


def test_spine_ids_are_cited_only_in_their_prefixed_form() -> None:
    """No schema or golden fixture names a bare spine id; every spine reference names a vendored, listed id."""
    paths = [*(ROOT / "schemas").rglob("*.json"), *(ROOT / "tests" / "fixtures").glob("*.json")]
    for path in sorted(paths):
        document = json.loads(path.read_text(encoding="utf-8"))
        assert _bare_spine_ids(document) == [], path
        for value in _strings(document):
            if value.startswith(URI_PREFIX + "evidence_manifest_toolkit."):
                spine_id = value.removeprefix(URI_PREFIX).split("#", 1)[0]
                assert spine_id in SPINE_SCHEMA_IDS, (path, spine_id)
                assert SCHEMA_TABLE[spine_id].vendor, spine_id


@pytest.mark.parametrize(
    ("value", "bare"),
    [
        ("urn:gotm:schema:manifest.v1#/properties/source_ref", True),
        ("urn:gotm:schema:evidence_manifest_toolkit.manifest.v1#/properties/source_ref", False),
        ("signed_statement.v1", True),
        ("evidence_manifest_toolkit.signed_statement.v1", False),
        ("evidence_manifest_toolkit.manifest.v10", False),
        ("urn:gotm:schema:trust_snapshot.v1", True),
        ("adapter_conformance.v1", True),
        ("evidence_manifest_toolkit.group_certificate.v1", False),
    ],
    ids=[
        "bare-urn",
        "prefixed-urn",
        "bare-plain",
        "prefixed-plain",
        "other-version",
        "bare-trust-snapshot",
        "bare-adapter-conformance",
        "prefixed-group-certificate",
    ],
)
def test_the_bare_spine_id_check_matches_whole_identifiers(value: str, bare: bool) -> None:
    """A bare spine id is found in a reference or a plain value; a prefixed one is not.

    Parameters
    ----------
    value : str
        A string value a schema might hold.
    bare : bool
        Whether it names a bare spine id.
    """
    assert (_bare_spine_ids({"$ref": value}) != []) is bare


def _bare_dollar_positions(pattern: str) -> tuple[int, ...]:
    """Return indices of unescaped ``$`` anchors outside ``[...]`` character classes.

    Parameters
    ----------
    pattern : str
        A regular expression string from a JSON Schema ``pattern`` or ``patternProperties`` key.

    Returns
    -------
    tuple[int, ...]
        Zero-based character offsets of every bare ``$`` anchor.
    """
    positions: list[int] = []
    in_class = False
    class_start = -1
    index = 0
    length = len(pattern)
    while index < length:
        character = pattern[index]
        if character == "\\" and index + 1 < length:
            index += 2
            continue
        if in_class:
            if character == "]" and not (
                index == class_start + 1
                or (index == class_start + 2 and pattern[class_start + 1] == "^")
            ):
                in_class = False
            index += 1
            continue
        if character == "[":
            in_class = True
            class_start = index
            index += 1
            continue
        if character == "$":
            positions.append(index)
        index += 1
    return tuple(positions)


def _schema_patterns(node: object, pointer: str = "") -> list[tuple[str, str]]:
    """Collect every ``pattern`` value and ``patternProperties`` key from a parsed schema AST.

    Parameters
    ----------
    node : object
        The current JSON value in the schema tree.
    pointer : str
        The RFC 6901 pointer leading to ``node``.

    Returns
    -------
    list[tuple[str, str]]
        Pairs of ``(schema_pointer, regex_pattern)`` in traversal order.
    """
    found: list[tuple[str, str]] = []
    if isinstance(node, dict):
        for key, value in node.items():
            escaped = key.replace("~", "~0").replace("/", "~1")
            child_pointer = f"{pointer}/{escaped}"
            if key == "pattern" and isinstance(value, str):
                found.append((child_pointer, value))
            elif key == "patternProperties" and isinstance(value, dict):
                for prop_pattern, prop_schema in value.items():
                    prop_escaped = prop_pattern.replace("~", "~0").replace("/", "~1")
                    prop_pointer = f"{child_pointer}/{prop_escaped}"
                    found.append((prop_pointer, prop_pattern))
                    found.extend(_schema_patterns(prop_schema, prop_pointer))
            else:
                found.extend(_schema_patterns(value, child_pointer))
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            found.extend(_schema_patterns(item, f"{pointer}/{idx}"))
    return found


def _bare_dollar_offenders(schema_id: str, schema: object) -> list[tuple[str, str, str]]:
    """Return every pattern in ``schema`` that carries a bare ``$`` anchor.

    Parameters
    ----------
    schema_id : str
        Identifier of the schema under inspection.
    schema : object
        Parsed JSON schema AST.

    Returns
    -------
    list[tuple[str, str, str]]
        Triples ``(schema_id, schema_pointer, pattern)`` for every offending pattern.
    """
    return [
        (schema_id, schema_pointer, pattern)
        for schema_pointer, pattern in _schema_patterns(schema)
        if _bare_dollar_positions(pattern)
    ]


def test_bare_dollar_scanner_distinguishes_anchors_from_literals() -> None:
    """The schema pattern lint catches bare ``$`` anchors while allowing literals and lookaheads."""
    assert _bare_dollar_positions(r"^[a-z]+$") == (7,)
    assert _bare_dollar_positions(r"(a|$)") == (3,)
    assert _bare_dollar_positions(r"^[a-z]+(?![\s\S])") == ()
    assert _bare_dollar_positions(r"^[A-Za-z0-9_$.-]+(?![\s\S])") == ()
    assert _bare_dollar_positions(r"^[]$]+(?![\s\S])") == ()
    assert _bare_dollar_positions(r"^[^]$]+(?![\s\S])") == ()
    assert _bare_dollar_positions(r"^price\$[0-9]+(?![\s\S])") == ()
    synthetic = {
        "patternProperties": {
            r"^bad$": {"pattern": r"^ok(?![\s\S])"},
        },
        "properties": {"name": {"pattern": r"^also_bad$"}},
    }
    assert _bare_dollar_offenders("synthetic.v1", synthetic) == [
        ("synthetic.v1", "/patternProperties/^bad$", r"^bad$"),
        ("synthetic.v1", "/properties/name/pattern", r"^also_bad$"),
    ]


def test_hosted_and_vendored_circuit_schemas_contain_no_bare_dollar_anchors() -> None:
    """Hosted CIRCUIT-FLOW schemas and vendored CIRCUIT-CORE copies contain zero bare ``$`` anchors."""
    offenders: list[tuple[str, str, str]] = []
    checked = 0
    for schema_id, entry in SCHEMA_TABLE.items():
        if schema_id == EMT_SCHEMA_ID:
            continue
        schema = json.loads((ROOT / entry.relative).read_bytes())
        patterns = _schema_patterns(schema)
        checked += len(patterns)
        offenders.extend(_bare_dollar_offenders(schema_id, schema))
    assert checked > 0
    assert offenders == []


def _accept_case(schema_id: str, case_id: str) -> dict[str, object]:
    """Return a deep copy of one accepted golden case for a hosted schema.

    Parameters
    ----------
    schema_id : str
        The hosted schema identifier.
    case_id : str
        The accepted golden case identifier.

    Returns
    -------
    dict[str, object]
        A fresh JSON object matching the schema before mutation.
    """
    golden = Path(__file__).parent / "fixtures" / f"{schema_id}.golden_cases.json"
    cases = json.loads(golden.read_text(encoding="utf-8"))["cases"]
    case = next(c for c in cases if c["case_id"] == case_id)
    assert case["expected_schema"] == "accept"
    return cast(dict[str, object], json.loads(json.dumps(case["input"])))


@pytest.mark.parametrize("ending", ["\n", "\r", "\r\n"], ids=["lf", "cr", "crlf"])
def test_hosted_and_vendored_patterns_refuse_trailing_line_endings(ending: str) -> None:
    """Trailing LF, CR and CRLF are refused on hosted CIRCUIT-FLOW and vendored CIRCUIT-CORE fields.

    Parameters
    ----------
    ending : str
        The trailing line terminator appended to a valid field value.
    """
    plan_doc = _accept_case("circuit_flow.run_plan.v1", "no-model-plan")
    steps = cast(list[dict[str, object]], plan_doc["steps"])
    steps[0]["step_id"] = str(steps[0]["step_id"]) + ending
    plan_issues = validate("circuit_flow.run_plan.v1", json.dumps(plan_doc).encode())
    assert any(i.pointer == "/steps/0/step_id" and i.keyword == "pattern" for i in plan_issues)

    vendored_ref_doc = _accept_case("circuit_flow.run_plan.v1", "no-model-plan")
    ref = cast(dict[str, object], vendored_ref_doc["autonomy_envelope_ref"])
    ref["entity_id"] = str(ref["entity_id"]) + ending
    ref_issues = validate("circuit_flow.run_plan.v1", json.dumps(vendored_ref_doc).encode())
    assert any(
        i.pointer == "/autonomy_envelope_ref/entity_id" and i.keyword == "pattern"
        for i in ref_issues
    )

    obs_doc = _accept_case("circuit_flow.run_observation.v1", "completed-step")
    ended = cast(dict[str, object], obs_doc["ended_at"])
    ended["utc"] = str(ended["utc"]) + ending
    obs_issues = validate("circuit_flow.run_observation.v1", json.dumps(obs_doc).encode())
    assert any(i.pointer == "/ended_at/utc" and i.keyword == "pattern" for i in obs_issues)

    vendored_env_doc = _accept_case("circuit_flow.run_observation.v1", "completed-step")
    env = cast(dict[str, object], vendored_env_doc["envelope"])
    created = cast(dict[str, object], env["created_at_with_quality"])
    created["utc"] = str(created["utc"]) + ending
    env_issues = validate("circuit_flow.run_observation.v1", json.dumps(vendored_env_doc).encode())
    assert any(
        i.pointer == "/envelope/created_at_with_quality/utc" and i.keyword == "pattern"
        for i in env_issues
    )

    learn_doc = _accept_case(
        "circuit_flow.design_step_learning_record.v1", "deterministic-own-step"
    )
    custody = cast(dict[str, object], learn_doc["custody"])
    custody["content_digest"] = str(custody["content_digest"]) + ending
    learn_issues = validate(
        "circuit_flow.design_step_learning_record.v1", json.dumps(learn_doc).encode()
    )
    assert learn_issues != ()


def test_a_bare_dollar_only_ends_a_pattern_of_the_copied_manifest_schema() -> None:
    """The validator reads a last ``$`` as the end of the text; no pinned pattern has one elsewhere."""
    found = [
        offender
        for schema_id, entry in SCHEMA_TABLE.items()
        for offender in _bare_dollar_offenders(
            schema_id, json.loads((ROOT / entry.relative).read_bytes())
        )
    ]
    assert {schema_id for schema_id, _, _ in found} == {EMT_SCHEMA_ID}
    for _, schema_pointer, pattern in found:
        assert schema_pointer.endswith("/pattern")
        assert _bare_dollar_positions(pattern) == (len(pattern) - 1,)


@pytest.mark.parametrize(
    ("schema_id", "case_id", "pointer"),
    [
        (
            "circuit_flow.run_plan.v1",
            "deterministic-reference",
            "/study/sealed_items_ref/ref/digest",
        ),
        (
            "circuit_flow.run_plan.v1",
            "deterministic-reference",
            "/study/sealed_items_ref/ref/byte_length",
        ),
        (
            "circuit_flow.run_observation.v1",
            "completed-step",
            "/outputs/0/source/ref/digest",
        ),
    ],
)
def test_the_command_line_refuses_a_line_feed_behind_a_copied_pattern(
    schema_id: str, case_id: str, pointer: str, tmp_path: Path
) -> None:
    """A digest or a length with a line feed behind it exits 1, although the copied schema says ``$``.

    Parameters
    ----------
    schema_id : str
        The hosted schema that refers to the copied manifest schema.
    case_id : str
        An accepted golden case of that schema.
    pointer : str
        The text that gets the line feed.
    tmp_path : Path
        Holds the record file.
    """
    golden = Path(__file__).parent / "fixtures" / f"{schema_id}.golden_cases.json"
    cases = json.loads(golden.read_text(encoding="utf-8"))["cases"]
    record = next(case["input"] for case in cases if case["case_id"] == case_id)
    record_file = tmp_path / "record.json"
    record_file.write_text(json.dumps(record), encoding="utf-8")
    assert _run([schema_id, str(record_file)])[0] == EXIT_VALID

    *path, last = pointer[1:].split("/")
    node = record
    for token in path:
        node = node[int(token) if isinstance(node, list) else token]
    node[last] += "\n"
    record_file.write_text(json.dumps(record), encoding="utf-8")
    status, output = _run([schema_id, str(record_file)])
    assert status == EXIT_INVALID
    issues = json.loads(output)["issues"]
    assert {(issue["pointer"], issue["keyword"]) for issue in issues} == {(pointer, "pattern")}
