# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Optional bounded original NOAA TIFF alpha probe: two exact source blocks.

Never run from offline tests or import side effects. No original image bytes
are written to disk, Git or output; only derived numbers and hash receipts.
The live CLI is deliberately opt-in and its failure is NOT source admission.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import urllib.request
import zlib
from typing import Any, Callable

from research_runners.noaa_michael_stac_preflight_v0 import (
    STACPreflightError, preflight as stac_preflight,
)
from research_runners.noaa_michael_tiff_header_v0 import (
    _table, _vals, _LIVE_HEADER_LEN, preflight as header_preflight,
)

SOURCE_ID = "20181011aC0853300w302100n"
ROOT = "https://coastalimagery.blob.core.windows.net/digitalcoast/HurricaneMichael_2018_8883/"
STAC_URL = ROOT + "stac/" + SOURCE_ID + ".json"
TIFF_URL = ROOT + SOURCE_ID + ".tif"
# Exact original reply observed in run 47940190308/job 147051355396.
PINNED_ALIAS_STAC_SIZE = 7193
PINNED_ALIAS_STAC_SHA256 = "739704157f338571c19b606b08298d0be3d15b0863e351d9d44e7a3b28b76a46"
TARGETS = (324, 344)
BYTES_CAP = 1024 * 1024
CANONICAL_WIDTH = 9340
CANONICAL_HEIGHT = 9340
PATTERN = re.compile(r"^bytes (\d+)-(\d+)/(\d+)$")


class SourceAlphaProbeError(ValueError):
    """Original source bytes cannot support the proposed limited conclusion."""


def measure_alpha(
    encoded: bytes, *, valid_width: int = 512, valid_height: int = 512,
) -> dict[str, Any]:
    """Decode Deflate with Adler32 verification and TIFF Predictor=2 alpha.

    The four 8-bit channels are pixel-interleaved; predictor differences are
    reversed independently for each sample, at each row boundary. The alpha
    band is the fourth sample, as independently established from TIFF tags.
    """
    if (type(encoded) is not bytes or not 1 <= len(encoded) <= BYTES_CAP
        or type(valid_width) is not int or not 1 <= valid_width <= 512
        or type(valid_height) is not int or not 1 <= valid_height <= 512):
        raise SourceAlphaProbeError("invalid bounded original block bytes or valid pixel dimensions")
    try:
        decompressor = zlib.decompressobj()
        raw = decompressor.decompress(encoded, 512 * 512 * 4 + 1)
    except zlib.error as exc:
        raise SourceAlphaProbeError("original Deflate/Adler32 decode failed") from exc
    if (len(raw) != 512 * 512 * 4 or not decompressor.eof
        or decompressor.unused_data or decompressor.unconsumed_tail):
        raise SourceAlphaProbeError("original decoded raster is truncated, oversize, or has trailing bytes")
    zero = positive = opaque = 0
    min_col, max_col, min_row, max_row = 512, -1, 512, -1
    for row in range(valid_height):
        last_alpha = 0
        row_start = row * 512 * 4
        for col in range(512):
            last_alpha = (last_alpha + raw[row_start + col * 4 + 3]) & 255
            if col >= valid_width:
                continue
            if last_alpha == 0:
                zero += 1
            else:
                positive += 1
                opaque += last_alpha == 255
                min_col, max_col = min(min_col, col), max(max_col, col)
                min_row, max_row = min(min_row, row), max(max_row, row)
    if zero + positive != valid_width * valid_height:
        raise SourceAlphaProbeError("alpha pixel census inconsistent")
    return {
        "valid_pixels": valid_width * valid_height,
        "alpha_zero_pixels": zero,
        "alpha_nonzero_pixels": positive,
        "alpha_opaque_pixels": opaque,
        "nonzero_alpha_pixel_extent_xy_in_block": (
            [min_col, min_row, max_col, max_row] if positive else None
        ),
        "full_image_alpha_mask_verified": False,
        "source_damage_annotation_proven_independent": False,
        "fema_point_on_visible_pixel_proven": False,
        "model_input_admitted": False,
    }


def fetch_range(
    start: int, size: int, *, if_match: str | None = None,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> tuple[bytes, str | None, int]:
    """HTTP206 only, one original tile URL and exact byte limits.

    Detects a drifting ETag when supplied and refuses mismatched response
    Content-Range or byte lengths. A successful partial range is NOT a full
    file checksum. Opener injection allows fully offline synthetic tests.
    """
    if (type(start) is not int or type(size) is not int or not 0 <= start
        or not 1 <= size <= BYTES_CAP or start + size > 1_000_000_000):
        raise SourceAlphaProbeError("source request outside strict bounded byte range")
    headers = {
        "User-Agent": "OpenCatastropheData-SourceResearch/0.1 (metadata-only)",
        "Range": f"bytes={start}-{start + size - 1}",
        "Accept-Encoding": "identity",
    }
    if if_match is not None:
        # The original Azure CDN sometimes returns an opaque ASCII ETag
        # token without quotes. Preserve exact origin bytes; reject controls,
        # spaces, delimiters and any possibility of HTTP-header injection.
        if (type(if_match) is not str or not
            re.fullmatch(r'[A-Za-z0-9_./:"-]{1,200}', if_match)):
            raise SourceAlphaProbeError("untrusted source ETag")
        headers["If-Match"] = if_match
    request = urllib.request.Request(TIFF_URL, headers=headers, method="GET")
    try:
        with opener(request, timeout=20) as response:
            if response.getcode() != 206 or response.geturl() != TIFF_URL:
                raise SourceAlphaProbeError("source HTTP206/origin mismatch")
            match = PATTERN.fullmatch(response.headers.get("Content-Range", ""))
            if not match:
                raise SourceAlphaProbeError("original source Content-Range absent or malformed")
            from_byte, to_byte, total = map(int, match.groups())
            if (from_byte, to_byte) != (start, start + size - 1) or total < start + size:
                raise SourceAlphaProbeError("source byte scope or total length contradicts response")
            etag = response.headers.get("ETag")
            if if_match is not None and etag != if_match:
                raise SourceAlphaProbeError("source ETag changed between range requests")
            chunk = response.read(size + 1)
            if len(chunk) != size:
                raise SourceAlphaProbeError("original HTTP response byte size mismatch")
            return chunk, etag, total
    except SourceAlphaProbeError:
        raise
    except Exception as exc:
        raise SourceAlphaProbeError("NOAA original remote range inaccessible") from exc


# Only exact, repository-owned validator messages may leave the workflow log.
# Never print exception repr, source JSON, IDs, URLs or arbitrary provider values.
_STAC_FAILURE_CODES = {
    "STAC item lacks mandatory provider fields": "missing_required_fields",
    "not a reviewed STAC 1.0.0/1.1.0 feature": "unsupported_feature_version",
    "tile ID not in reviewed NOAA Michael naming family": "tile_identity",
    "bbox must be four WGS84 numbers": "bbox_shape",
    "invalid bbox envelope": "bbox_envelope",
    "tile outside published NOAA Michael geographic envelope": "bbox_region",
    "expected polygon spatial tile metadata": "geometry_type",
    "polygon coordinates absent or unexpectedly complex": "geometry_rings",
    "tile polygon must be a closed rectangle": "geometry_closure",
    "tile ring must contain coordinate pairs": "geometry_pairs",
    "tile geometry envelope disagrees with bbox": "geometry_bbox",
    "missing STAC temporal and rights properties": "properties_shape",
    "unverified acquisition date or source collection interval": "acquisition_interval",
    "reviewed STAC item license value changed: verify provider": "license_identifier",
    "tile image asset missing": "asset_missing",
    "asset TIFF projection not as publicly inspected": "asset_projection",
    "unreviewed asset origin, query or file path": "asset_origin",
    "unexpected asset access parameters": "asset_parameters",
    "invalid bounded GeoTIFF raster dimensions": "raster_dimensions",
    "unexpected optical color and alpha channels": "optical_bands",
    "raster band metadata unverified": "raster_bands",
    "missing affine raster reference": "transform_shape",
    "unexpected affine grid scale/orientation": "transform_orientation",
    "raster geotransform disagrees with declared bbox": "transform_bbox",
    "official STAC item self-link missing": "self_link",
}


def stac_failure_code(error: STACPreflightError) -> str:
    """Map only repository-owned validation failures to non-sensitive codes."""
    message = str(error)
    if message in _STAC_FAILURE_CODES:
        return _STAC_FAILURE_CODES[message]
    if message.startswith("properties.datetime must ") or message.startswith("start_datetime must ") or message.startswith("end_datetime must "):
        return "temporal_format"
    if message.startswith("bbox must be ") or message.startswith("polygon coordinate must be ") or message.startswith("proj:transform must be "):
        return "numeric_field"
    return "unclassified_validation_failure"


def transform_diagnostic(asset: dict[str, Any], bbox: Any) -> dict[str, bool]:
    """Report only structural comparisons, never raw geographic coordinates."""
    transform, shape = asset.get("proj:transform"), asset.get("proj:shape")
    def numbers(value, length):
        if type(value) is not list or len(value) != length:
            return False
        try:
            return all(type(x) in (int, float) and math.isfinite(x) for x in value)
        except OverflowError:
            return False
    valid = numbers(transform, 6)
    valid_shape = (type(shape) is list and len(shape) == 2
                   and all(type(x) is int and 1 <= x <= 20000 for x in shape))
    valid_bbox = numbers(bbox, 4)
    result = {"transform_six_finite_numbers": valid,
              "transform_valid_shape": valid_shape,
              "transform_valid_bbox": valid_bbox}
    for label in ("gdal", "matrix"):
        orientation = matches = False
        if valid:
            vals = transform if label == "gdal" else [
                transform[i] for i in (2, 0, 1, 5, 3, 4)]
            x, dx, rx, y, ry, dy = vals
            orientation = (0 < dx < 0.001 and -0.001 < dy < 0
                           and abs(rx) < 1e-12 and abs(ry) < 1e-12)
            if orientation and valid_shape and valid_bbox:
                rows, cols = shape
                matches = all(abs(a-b) <= 1e-4 for a,b in zip(
                    (x, y + rows*dy, x + cols*dx, y), bbox))
        result[label + "_orientation_matches"] = orientation
        result[label + "_bbox_matches"] = matches
    return result


def stac_failure_fingerprint(raw: bytes, item: Any) -> dict[str, Any]:
    """Bounded, non-content diagnostic for an unaccepted original STAC reply.

    Only allowlisted schema tokens are disclosed; unknown provider strings,
    URLs, IDs, JSON bodies and source image bytes are never logged.
    """
    if type(raw) is not bytes or len(raw) > 200_000:
        raise SourceAlphaProbeError("invalid STAC diagnostic byte scope")
    def token(value: Any, allowed: tuple[str, ...]) -> str:
        return value if type(value) is str and value in allowed else "<unrecognized>"
    obj = item if type(item) is dict else {}
    assets = obj.get("assets")
    asset_map = assets if type(assets) is dict else {}
    tile_id = obj.get("id")
    expected_asset = SOURCE_ID
    # Only bounded structural facts: never provider asset keys, hrefs or IDs.
    # An expected-key match is not source, rights or raster admission.
    exact_asset = next(iter(asset_map.values())) if len(asset_map) == 1 else None
    projection = exact_asset if type(exact_asset) is dict else {}
    # Emit only allowlisted comparisons, never raw projection strings or URLs.
    return {
        **transform_diagnostic(projection, obj.get("bbox")),
        "sole_asset_media_type_exact_tiff": projection.get("type") == "image/tiff",
        "sole_asset_media_type_tiff_with_parameters": (
            type(projection.get("type")) is str
            and projection["type"].split(";", 1)[0].strip() == "image/tiff"
            and projection["type"] != "image/tiff"
        ),
        "sole_asset_epsg_integer_4326": type(projection.get("proj:epsg")) is int and projection["proj:epsg"] == 4326,
        "sole_asset_epsg_string_4326": projection.get("proj:epsg") == "4326",
        "sole_asset_proj_code_epsg_4326": projection.get("proj:code") == "EPSG:4326",
        "sole_asset_proj_code_present": "proj:code" in projection,
        "sole_asset_proj_epsg_present": "proj:epsg" in projection,
        "asset_container_type": (
            "dict" if type(assets) is dict else
            "list" if type(assets) is list else
            "missing" if assets is None else "other"
        ),
        "asset_count_bucket": (
            "0" if not asset_map else "1" if len(asset_map) == 1
            else "2-10" if len(asset_map) <= 10 else "11+"
        ),
        "expected_asset_key_present": expected_asset in asset_map,
        "sole_asset_href_matches_expected_tiff": (
            len(asset_map) == 1 and
            type(next(iter(asset_map.values()))) is dict and
            next(iter(asset_map.values())).get("href") == TIFF_URL
        ),
        "item_id_matches_expected_tile": (
            type(tile_id) is str and tile_id == expected_asset
        ),
        "stac_response_sha256": hashlib.sha256(raw).hexdigest(),
        "stac_response_bytes": len(raw),
        "json_top_level_type": type(item).__name__ if type(item) in
            (dict, list, str, int, float, bool, type(None)) else "other",
        "type": token(obj.get("type"), ("Feature", "Collection", "FeatureCollection")),
        "stac_version": token(obj.get("stac_version"), ("1.0.0", "1.1.0")),
        "stac_gate_passed": False,
        "source_admitted": False,
    }


def normalize_pinned_stac_alias(raw: bytes) -> tuple[Any, bool]:
    """Normalize only the exact independently observed single-asset reply."""
    item = json.loads(raw)
    if (len(raw) != PINNED_ALIAS_STAC_SIZE
        or hashlib.sha256(raw).hexdigest() != PINNED_ALIAS_STAC_SHA256
        or type(item) is not dict or item.get("id") != SOURCE_ID
        or item.get("stac_version") != "1.1.0"):
        return item, False
    assets = item.get("assets")
    if type(assets) is not dict or len(assets) != 1 or SOURCE_ID in assets:
        return item, False
    asset = next(iter(assets.values()))
    if type(asset) is not dict or asset.get("href") != TIFF_URL:
        return item, False
    # Exact original SHA, single href and integer EPSG gate the projection.
    # Run 47942537442 confirmed a parameterized image/tiff media type.
    # The media-type essence is unchanged; do not normalize other MIME types
    # or accept a changed projection. Preserve the original receipt hash.
    media = asset.get("type")
    if (type(media) is str and media.split(";", 1)[0].strip() == "image/tiff"
            and type(asset.get("proj:epsg")) is int and asset["proj:epsg"] == 4326):
        asset = {**asset, "type": "image/tiff"}
    projected = {**item, "assets": {SOURCE_ID: asset}}
    # Run 47944075687/job 147064816350 proved that the exact original
    # uses matrix order and agrees with both bbox axes. Convert the
    # representation only when GDAL order fails and matrix order agrees.
    # The caller STILL runs the complete strict preflight; a downstream
    # rejection must not mask this independently verified conversion.
    diag = transform_diagnostic(asset, item.get("bbox"))
    if (not diag["gdal_orientation_matches"]
            and diag["matrix_orientation_matches"]
            and diag["matrix_bbox_matches"]):
        a, b, c, d, e, f = asset["proj:transform"]
        projected = {**projected, "assets": {SOURCE_ID: {
            **asset, "proj:transform": [c, a, b, f, d, e]}}}
    return projected, True


def run_bounded_original_probe() -> dict[str, Any]:
    """Opt-in online original source audit; never called in test discovery."""
    request = urllib.request.Request(
        STAC_URL, headers={"User-Agent": "OpenCatastropheData-SourceResearch/0.1"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as resp:
            if resp.geturl() != STAC_URL or resp.getcode() != 200:
                raise SourceAlphaProbeError("STAC source URI or status drift")
            raw = resp.read(200_001)
    except Exception as exc:
        raise SourceAlphaProbeError("original NOAA STAC item inaccessible") from exc
    if len(raw) > 200_000:
        raise SourceAlphaProbeError("unbounded source STAC JSON")
    try:
        item, alias_normalized = normalize_pinned_stac_alias(raw)
    except (ValueError, TypeError) as exc:
        raise SourceAlphaProbeError("source STAC JSON not parseable") from exc
    try:
        # The independently retrieved, SHA-pinned original declares the
        # nested same-tile self URI, while acquisition used the flat URI.
        # Neither URI is rewritten; declared link != verified resolution.
        stac_preflight(item, allow_pinned_nested_self=alias_normalized)
    except STACPreflightError as exc:
        fingerprint = stac_failure_fingerprint(raw, item)
        fingerprint["validation_failure_code"] = stac_failure_code(exc)
        raise SourceAlphaProbeError(
            "original STAC gate rejected; diagnostic=" +
            json.dumps(fingerprint, sort_keys=True)
        ) from exc
    # Exact original IFD inspection: tag 325 contains 361 LONG values
    # at byte 3318; exclusive end 4762. One bounded HTTP206 prefix read.
    # No full-file download or relaxation of the default offline 4KiB gate.
    header, etag, total = fetch_range(0, _LIVE_HEADER_LEN)
    identity = header_preflight(header, item, allow_pinned_nested_self=alias_normalized,
                                allow_live_prefix=True)
    if identity["tile_id_from_stac_only"] != SOURCE_ID:
        raise SourceAlphaProbeError("original source TIFF id drift")
    tags = _table(header, allow_live_prefix=True)
    if _vals(header, tags, 317, 3) != (2,) or _vals(header, tags, 338, 3) != (2,):
        raise SourceAlphaProbeError("TIFF predictor/straight-alpha sample profile drift")
    if [identity["raster_height_pixels"], identity["raster_width_pixels"]] != [
        CANONICAL_HEIGHT, CANONICAL_WIDTH,
    ]:
        raise SourceAlphaProbeError("original source tile shape drift")
    offsets, lengths = _vals(header, tags, 324, 4), _vals(header, tags, 325, 4)
    if total < identity["minimum_original_file_bytes_from_main_ifd"]:
        raise SourceAlphaProbeError("server total file length contradicts original TIFF IFD")
    reports = []
    for index in TARGETS:
        payload, next_etag, next_total = fetch_range(
            offsets[index], lengths[index], if_match=etag,
        )
        if next_total != total or (etag and next_etag != etag):
            raise SourceAlphaProbeError("original object size or ETag changed")
        row, col = divmod(index, 19)
        vw = min(512, CANONICAL_WIDTH - col * 512)
        vh = min(512, CANONICAL_HEIGHT - row * 512)
        report = measure_alpha(payload, valid_width=vw, valid_height=vh)
        reports.append({
            "original_tiff_block_index": index,
            "source_compressed_block_sha256": hashlib.sha256(payload).hexdigest(),
            "source_compressed_byte_count": lengths[index],
            "source_byte_range": [offsets[index], offsets[index] + lengths[index] - 1],
            **report,
        })
    return {
        "profile": "noaa_michael_live_two_source_block_alpha_v0",
        "original_source_id": SOURCE_ID,
        "original_stac_sha256": hashlib.sha256(raw).hexdigest(),
        "pinned_stac_asset_key_alias_normalized": alias_normalized,
        "declared_stac_self_link_resolution_verified": False,
        "declared_stac_self_link_matches_fetch_uri": any(
            type(link) is dict and link.get("rel") == "self" and link.get("href") == STAC_URL
            for link in item["links"]),
        "original_first_ifd_sha256": hashlib.sha256(header).hexdigest(),
        "original_first_ifd_range_bytes": len(header),
        "http206_reported_total_file_length": total,
        "source_etag_present": bool(etag),
        "full_original_asset_sha256_verified": False,
        "fema_point_alpha_pixel_intersection_verified": False,
        "original_asset_rights_admitted": False,
        "block_reports": reports,
        "model_input_admitted": False,
    }


def main() -> int:
    # JSON summary contains NO original source bytes or point coordinates.
    try:
        result = run_bounded_original_probe()
    except SourceAlphaProbeError as exc:
        print("NOAA_ORIGINAL_ALPHA_PROBE_BLOCKED: " + str(exc))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
