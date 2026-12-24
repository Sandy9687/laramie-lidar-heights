"""Minimal reader for Entwine Point Tile (EPT) lidar, as USGS publishes it on the public S3 bucket.

An EPT dataset is an octree: ept.json gives the root cube, ept-hierarchy/*.json lists which
nodes ("D-X-Y-Z") hold how many points, and ept-data/D-X-Y-Z.laz holds each node's points.
Points are spread across depths, so a full-resolution read of an area needs every node,
at every depth, whose cube overlaps the area. This module finds those nodes and downloads them.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import time

import requests

S3 = 'https://s3-us-west-2.amazonaws.com/usgs-lidar-public'


def _get(url, timeout=120):
    for k in range(5):
        try:
            r = requests.get(url, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if k == 4:
                raise
            time.sleep(2 * (k + 1))


def nodes_for_bbox(name, bbox):
    """List (key, points) for every node overlapping bbox = (minx, miny, maxx, maxy) in the EPT's CRS."""
    meta = _get(f'{S3}/{name}/ept.json').json()
    b = meta['bounds']
    root = (b[0], b[1], b[3], b[4])   # x/y extent of the cube
    size0 = b[3] - b[0]
    out, files = [], {'0-0-0-0'}
    hier = {}
    while files:
        key = files.pop()
        hier_part = _get(f'{S3}/{name}/ept-hierarchy/{key}.json').json()
        for k, n in hier_part.items():
            d, x, y, _ = map(int, k.split('-'))
            s = size0 / 2 ** d
            nx0, ny0 = root[0] + x * s, root[1] + y * s
            if nx0 > bbox[2] or nx0 + s < bbox[0] or ny0 > bbox[3] or ny0 + s < bbox[1]:
                continue
            if n == -1:
                files.add(k)          # this subtree is described in its own hierarchy file
            elif n > 0:
                hier[k] = n
    out = sorted(hier.items(), key=lambda kv: tuple(map(int, kv[0].split('-'))))
    return meta, out


def download(name, keys, folder, workers=8):
    """Download node LAZ files into folder (skipping ones already there). Returns the paths."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)

    def one(key):
        f = folder / f'{key}.laz'
        if not f.exists() or f.stat().st_size == 0:
            tmp = f.with_suffix('.part')
            tmp.write_bytes(_get(f'{S3}/{name}/ept-data/{key}.laz', timeout=300).content)
            tmp.replace(f)
        return f

    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(one, keys))
