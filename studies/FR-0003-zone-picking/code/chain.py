# Adapted from bin/generate_multiphase.py and
# batchingheuristics/instances/multiphase_generator.py.
# Copyright (c) 2023 Zalando SE
# Copyright (c) 2026 Alexander Grosz, Leander Schnaars
# MIT License
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Write a seeded MULTI item and order stream."""

import argparse
from pathlib import Path
import random

import numpy as np


# (SKU, chain items, zones, max orders per batch, min items per phase,
# initial stock, initial orders)
SIZES = {
    "tiny": (1_000, 5_000, 3, 15, 100, 2_000, 300),
    "small": (3_333, 30_000, 10, 30, 500, 10_000, 500),
    "medium": (33_333, 300_000, 50, 50, 2_500, 100_000, 5_000),
    "medium-longbatch": (33_333, 300_000, 50, 250, 2_500, 100_000, 5_000),
    "medium-fewzones": (33_333, 300_000, 10, 50, 2_500, 100_000, 5_000),
    "medium-fewerzones": (33_333, 300_000, 3, 50, 2_500, 100_000, 5_000),
    "large": (333_333, 3_000_000, 100, 50, 25_000, 1_000_000, 50_000),
    "large-fewzones": (333_333, 3_000_000, 10, 50, 25_000, 1_000_000, 50_000),
    "large-fewerzones": (333_333, 3_000_000, 3, 50, 25_000, 1_000_000, 50_000),
}
ORDER_SIZES = [2] * 100 + [3] * 50 + [4] * 20 + [5] * 5 + [6] * 2
INT32 = np.dtype("<i4")
WRITE_BLOCK = 65_536


def write_chain(output, size, seed):
    sku_count, item_count, zone_count, max_batch, min_phase, init_items, init_orders = SIZES[size]
    rng = random.Random(seed)
    volumes = np.fromiter(
        (round(rng.gammavariate(2.0, 20.0)) for _ in range(sku_count)),
        dtype=INT32,
        count=sku_count,
    )
    coordinates = list(range(-50, 0)) + list(range(1, 50))
    zones = range(zone_count)
    skus = range(sku_count)

    items = np.empty((item_count, 5), dtype=INT32)
    for item_id in range(item_count):
        aisle = rng.choice(coordinates)
        row = rng.choice(coordinates)
        zone = rng.choice(zones)
        sku = item_id if item_id < sku_count else rng.choice(skus)
        items[item_id] = (item_id, sku, row, aisle, zone)

    permutation = np.arange(item_count, dtype=INT32)
    rng.shuffle(permutation)
    lengths = bytearray()
    start = 0
    while start < item_count:
        length = min(item_count - start, rng.choice(ORDER_SIZES))
        end = start + length
        # Reverse within the group now so a full reversal preserves its order.
        permutation[start:end] = permutation[start:end][::-1]
        lengths.append(length)
        start = end

    header = np.array(
        (sku_count, item_count, len(lengths), zone_count, max_batch,
         min_phase, init_items, init_orders),
        dtype=INT32,
    )
    output.write(header.tobytes())
    output.write(volumes.tobytes())
    output.write(np.frombuffer(lengths, dtype=np.uint8)[::-1].astype(INT32).tobytes())
    reveal_order = permutation[::-1]
    for start in range(0, item_count, WRITE_BLOCK):
        output.write(items[reveal_order[start:start + WRITE_BLOCK]].tobytes())
    del items, permutation, reveal_order

    extras = np.random.default_rng(seed)
    # The reference stores its first coordinate draw as row for extra items.
    rows = extras.choice(coordinates, size=init_items)
    aisles = extras.choice(coordinates, size=init_items)
    extra_zones = extras.choice(zone_count, size=init_items)
    extra_skus = extras.choice(sku_count, size=init_items)
    for start in range(0, init_items, WRITE_BLOCK):
        end = min(start + WRITE_BLOCK, init_items)
        block = np.empty((end - start, 5), dtype=INT32)
        block[:, 0] = np.arange(-1 - start, -1 - end, -1, dtype=INT32)
        block[:, 1] = extra_skus[start:end]
        block[:, 2] = rows[start:end]
        block[:, 3] = aisles[start:end]
        block[:, 4] = extra_zones[start:end]
        output.write(block.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", choices=SIZES)
    parser.add_argument("seed", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("seed must be non-negative")
    with args.output.open("xb") as output:
        write_chain(output, args.size, args.seed)


if __name__ == "__main__":
    main()
