# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Screen two JMA stations against the published ShakeMap v10 input roster."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re

from research_runners.jma_noto_strong_motion_v0 import PINS

EVENT = "us6000m0xl"
SIZE_AND_DIGEST = (
    (1588514, "223350c8f755d3a13a765215bed98cfcafc34d4590bac59c9c14a47de9eac6ae"),
    (6871, "aac982d381cd1e39c92a952353d38299e4f20d986a2e171f8e240d0514f00ab9"),
)


def distance_km(lon, lat, site_lon, site_lat):
    a, b = map(math.radians, (lat, site_lat))
    delta = math.radians(lon-site_lon)
    h = math.sin((a-b)/2)**2 + math.cos(a)*math.cos(b)*math.sin(delta/2)**2
    return 12742 * math.asin(math.sqrt(min(1.0, h)))


def analyze(stationlist, info):
    event = info["input"]["event_information"]
    version = info["processing"]["shakemap_versions"]["map_version"]
    if (stationlist["type"] != "FeatureCollection" or
            stationlist["metadata"]["eventid"] != EVENT or
            event["event_id"] != EVENT or type(version) is not int or version != 10):
        raise ValueError("not the exact event/version contract")
    seen = set()
    seismic = []
    kinds = Counter()
    networks = Counter()
    for feature in stationlist["features"]:
        f_id, properties, geometry = (feature["id"], feature["properties"], feature["geometry"])
        if (feature["type"] != "Feature" or type(f_id) is not str or not f_id
                or f_id in seen or geometry["type"] != "Point" or len(geometry["coordinates"]) != 2):
            raise ValueError("invalid or duplicate station identity")
        seen.add(f_id)
        lon, lat = geometry["coordinates"]
        if (type(lon) not in (int, float) or type(lat) not in (int, float) or
                not -180 <= lon <= 180 or not -90 <= lat <= 90):
            raise ValueError("invalid roster point")
        kind, code, network = (properties["station_type"], properties["code"], properties["network"])
        if kind not in {"seismic", "macroseismic"} or not isinstance(code, str) or not isinstance(network, str):
            raise ValueError("invalid station roster type")
        kinds[kind] += 1
        if kind == "seismic":
            seismic.append((f_id, code, lon, lat))
            networks[network] += 1
    if (not seismic or event["seismic_stations"] != str(kinds["seismic"]) or
            event["intensity_observations"] != str(kinds["macroseismic"])):
        raise ValueError("stationlist counts disagree with ShakeMap info")
    results = {}
    for station, (_, _, lat, lon) in PINS.items():
        matches = [f_id for f_id, code, _x, _y in seismic if code == station or
                   station in re.split(r"[^a-zA-Z0-9]+", f_id)]
        nearby = sorted(distance_km(x, y, float(lon), float(lat)) for _, _, x, y in seismic)
        results[station] = {
            "published_exact_station_id_match_count": len(matches),
            "published_instrument_rows_within_1km": sum(d <= 1.0 for d in nearby),
            "nearest_published_instrument_km_spherical": round(nearby[0], 4),
            "model_holdout_verified": False,
        }
    return {"event": EVENT, "shakemap_version": version, "published_station_types": dict(kinds),
            "published_seismic_networks": dict(networks), "jma_stations": results}


def pinned_json(path, pin):
    size, digest = pin
    with Path(path).open("rb") as stream:
        raw = stream.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("ShakeMap original bytes do not match the v10 pin")
    return json.loads(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stationlist_json")
    parser.add_argument("info_json")
    args = parser.parse_args()
    print(json.dumps(analyze(pinned_json(args.stationlist_json, SIZE_AND_DIGEST[0]),
                             pinned_json(args.info_json, SIZE_AND_DIGEST[1])),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
