# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded offline archive preflight for JRC GHS-OBAT German CountryStats."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile
import xml.etree.ElementTree as ET

SOURCE = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_OBAT_GLOBE_R2024A/GHS_OBAT_COUNTRYSTATS_GLOBE_R2024A/V1-0/GHS_OBAT_STATS_DEU_E2020_R2024A_V1_0.zip"
MAX_ARCHIVE = 5_000_000
MAX_EXPANDED = 40_000_000
MAX_MEMBERS = 512
MAX_REL_BYTES = 262_144
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def checked_members(z):
    members = z.infolist()
    if not 1 <= len(members) <= MAX_MEMBERS:
        raise ValueError("unexpected archive member count")
    if sum(m.file_size for m in members) > MAX_EXPANDED:
        raise ValueError("archive expansion exceeds budget")
    seen = set()
    for m in members:
        name = m.filename
        path = PurePosixPath(name)
        if (not name or name.casefold().rstrip("/") in seen or path.is_absolute()
                or any(part in ("", ".", "..") for part in name.rstrip("/").split("/"))
                or "\\" in name or ":" in name or m.flag_bits & 1
                or stat.S_ISLNK(m.external_attr >> 16)):
            raise ValueError("unsafe or duplicate archive member")
        seen.add(name.casefold().rstrip("/"))
    return members


def check_relationships(book, entries):
    for member in entries:
        if not member.filename.lower().endswith(".rels"):
            continue
        if member.file_size > MAX_REL_BYTES:
            raise ValueError("workbook relationship XML exceeds budget")
        raw = book.read(member)
        try:
            text = raw.decode("utf-8-sig")
            if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper() or "\x00" in text:
                raise ValueError("unreviewed workbook relationship XML")
            root = ET.fromstring(text)
        except (UnicodeError, ET.ParseError) as exc:
            raise ValueError("invalid workbook relationship XML") from exc
        if root.tag != REL_NS + "Relationships":
            raise ValueError("unexpected workbook relationship namespace")
        for rel in root:
            target = rel.get("Target", "")
            if (rel.tag != REL_NS + "Relationship" or rel.get("TargetMode") not in (None, "Internal")
                    or not target or ":" in target or target.startswith("//") or "\\" in target
                    or "externalLink" in rel.get("Type", "") or "vbaProject" in rel.get("Type", "")):
                raise ValueError("unreviewed external or macro workbook relationship")


def inspect_archive(raw):
    if not 0 < len(raw) <= MAX_ARCHIVE:
        raise ValueError("archive byte budget exceeded or empty")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members = checked_members(z)
        workbooks = [m for m in members if m.filename.lower().endswith(".xlsx") and not m.is_dir()]
        if not workbooks:
            raise ValueError("expected at least one XLSX workbook")
        if z.testzip() is not None:
            raise ValueError("outer member CRC mismatch")
        summaries = []
        total_inner_expanded = 0
        for member in workbooks:
            data = z.read(member)
            with zipfile.ZipFile(io.BytesIO(data)) as book:
                entries = checked_members(book)
                total_inner_expanded += sum(m.file_size for m in entries)
                if total_inner_expanded > MAX_EXPANDED:
                    raise ValueError("combined workbook expansion exceeds budget")
                names = {m.filename for m in entries}
                if not {"[Content_Types].xml", "xl/workbook.xml"} <= names:
                    raise ValueError("missing workbook structure")
                if any("vbaproject" in n.lower() or n.lower().startswith("xl/externallinks/") for n in names):
                    raise ValueError("unreviewed macros or external workbook links")
                check_relationships(book, entries)
                if book.testzip() is not None:
                    raise ValueError("workbook member CRC mismatch")
                summaries.append({"sha256": hashlib.sha256(data).hexdigest(),
                                  "bytes": len(data), "member_count": len(entries)})
    return {"candidate_source_url": SOURCE, "archive_bytes": len(raw),
            "archive_sha256": hashlib.sha256(raw).hexdigest(),
            "archive_member_count": len(members), "workbooks": summaries,
            "research_only": True, "provider_origin_verified": False,
            "scientific_values_verified": False, "model_input_approved": False}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", required=True, type=Path)
    args = cli.parse_args()
    try:
        with args.archive.open("rb") as stream:
            result = inspect_archive(stream.read(MAX_ARCHIVE + 1))
    except (OSError, ValueError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
        cli.error(str(exc))
    print(json.dumps(result, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
