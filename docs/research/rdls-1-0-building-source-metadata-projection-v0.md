<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# RDLS 1.0 metadata-only building-source projection

This is a narrow offline adapter for the existing OpenCatastrophe dataset
manifest owner, not a model, new registry or complete RDLS export. The
[official schema reference](https://docs.riskdatalibrary.org/en/1.0/reference/schema/)
identifies the [version-pinned schema](https://docs.riskdatalibrary.org/en/1__0__0/rdls_schema.json).
The VM could not download that URL (HTTP 403); the independently retrieved
[upstream 1.0 source schema](https://github.com/GFDRR/rdl-standard/blob/a19e8f8e459440155ee6bf59af9073ad89f03834/schema/rdls_schema.json)
has the same canonical `$id`, is Draft 2020-12, 90,992 bytes, Git blob
`3bc34c8a044db79aa4bcba50ec225a4aa3f8d7f1`, SHA-256
`85584d8d39c9c4525f3d64c2a8734df7ddc8d40d9d7c3fb1842f55fbb759302d`.
No assertion of byte equality with the inaccessible documentation-hosted
schema and no upstream schema copy are made.

Two actual stored metadata-only manifests are used:

| Registry source ID | Version | Source license ceiling | Manifest canonical SHA-256 |
| --- | --- | --- | --- |
| google.open-buildings.v3 | v3 | CC-BY-4.0 | db6ff338442670a9ea86f7032c10215065dbd3aa2670a6d01b24281dd5786468 |
| microsoft.globalml-building-footprints | unknown, rolling | CDLA-Permissive-2.0 | 001bab4d45977e62ebf549b6fa721f54a24a53381a39de4c6b5ebbb99dd95368 |

The existing validator enforces metadata publication rights and privacy; the
adapter reuses the canonical manifest hash and restricts publisher mapping
to these two reviewed provider/source roles. It does not equate providers
with creators or invent maintainers. The original manifest retains license
conditions, spatial/temporal descriptions, exact variables and units and
retrieval date. None of those free-text extents are parsed into asserted
country lists, bounding boxes, exact resource dates or global completeness.
The source page is not treated as a downloaded dataset resource.

The RDLS draft has four missing required fields: contact_point, creator,
spatial and resources. The version is omitted for the rolling Microsoft
source. Original vendor imagery is not covered; neither raw/derived sharing
under the repository review nor model input is approved. A building detection
is not a legally verified asset, insurance exposure, value or loss.

Run offline from repository root:

```sh
python -m scripts.export_rdls_manifest_partial_v0 manifests/google.open-buildings.v3.json
python -m scripts.export_rdls_manifest_partial_v0 manifests/microsoft.globalml-building-footprints.json
```

An optional `--rdls-schema /path/to/pinned/rdls_schema.json` requires the exact
upstream SHA above and locally installed jsonschema; no automatic download or
new runtime dependency. The routine rejects changed bytes, corrupt present
fields, or a complete record falsely represented as a partial draft. A
successful optional check reports **expected_missing_required_only**, not
conformance; without the schema no validation is claimed.

Four repository tests exercise both actual manifests, unknown rights and
roles, wider review/raw presence and an unpinned schema rejection. Independent
offline validation with jsonschema 4.26.0 and the fetched exact upstream
schema (normal and optimized Python) found exactly the four missing fields on
each draft; an invalid risk-data type failed the check. No raw data or model
execution was needed.
