#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Bounded hash-pinned NOAA acquisition. Keep raw bytes outside Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.request import Request, urlopen
from pair_predictions import OBS_URL, PRED_URL, OBS_SHA, PRED_SHA

LIMIT = 32768

def acquire(url, expected, opener=urlopen):
    if not url.startswith("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"):
        raise ValueError("unapproved endpoint")
    req = Request(url, headers={"User-Agent": "OpenCatastrophe-data-source-validation/1.0", "Accept": "application/json"})
    with opener(req, timeout=15) as response:
        if response.geturl() != url:
            raise ValueError("redirect or changed endpoint")
        data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("oversized source response")
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError("original SHA256 mismatch: expected %s got %s" % (expected, actual))
    if not isinstance(json.loads(data), dict):
        raise ValueError("unexpected JSON root")
    return data

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".noaa-", delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def run(directory, opener=urlopen):
    obs = acquire(OBS_URL, OBS_SHA, opener)
    pred = acquire(PRED_URL, PRED_SHA, opener)
    from pair_predictions import pair
    result = pair(obs, pred)
    atomic_write(directory / "observations.json", obs)
    atomic_write(directory / "predictions.json", pred)
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path, help="Private output directory; never Git")
    print(json.dumps(run(parser.parse_args().output_dir), indent=2))
