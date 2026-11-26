<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
CIRCUIT-FLOW — binding to the evidence-manifest spine
-->

# Evidence-manifest binding

The evidence-manifest spine belongs to EVIDENCE-MANIFEST-TOOLKIT. CIRCUIT-FLOW hosts no spine record; it is a
consumer, and this page states how its three records meet the spine.

## What FLOW records carry

Every FLOW record embeds the CIRCUIT-CORE common envelope. Its source references, and every sealed input, output,
checkpoint, quarantined output and failure locus in the run plan, run observation and learning record, are the
envelope's `source_entry`: the spine manifest's `source_ref` (digest, byte length, media type and digest basis) with a
retention lease or an explicit absence. FLOW resolves that reference through a byte-identical copy of the manifest
schema in `schemas/vendor/`, pinned by digest like every other vendor copy.

A run's evidence manifest is the toolkit's record, not FLOW's. It names the run plan, each run observation and each
learning record as subjects by their digests. Assembling those subjects belongs to the flow dispatcher at run time and
is not part of this repository yet.

## Which spine ids FLOW cites

Spine schemas are cited only by their full, prefixed ids. The toolkit refuses a bare `manifest.v1` or
`signed_statement.v1` as an invalid schema. The spine ids, read from the toolkit's shipped schemas at its main
`079b476`, are:

- `evidence_manifest_toolkit.manifest.v1`, cited today through the vendored copy;
- `evidence_manifest_toolkit.signed_statement.v1`;
- `evidence_manifest_toolkit.registry_snapshot.v1`;
- `evidence_manifest_toolkit.trust_snapshot.v1`;
- `evidence_manifest_toolkit.group_certificate.v1`;
- `evidence_manifest_toolkit.adapter_conformance.v1`.

Only the manifest is cited today. The others are vendored when a FLOW record first refers to one, because an unused
vendor copy is refused by the repository's reference test. Signed statements, and with them hardware and
post-quantum signing, stay out until a FLOW record carries one.

## The guard

`tests/test_flow_schemas.py` holds the spine ids above as a constant. It checks every schema under `schemas/` and every golden fixture under `tests/fixtures/`: each
spine reference names one of those ids and resolves to a vendored, pinned copy, and no string value anywhere names a
bare spine id (an id above without its `evidence_manifest_toolkit.` prefix), in a `urn:gotm:schema:` reference or as a plain id. The check matches
whole identifiers, so the prefixed ids pass and a bare one fails.
