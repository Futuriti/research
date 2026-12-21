"""Sprawdź rozwiązanie benchmarku F1.

Uruchom: python verify.py input.bin output.jsonl

Przy poprawnym rozwiązaniu program wypisuje jeden obiekt JSON na stdout.
Tablice phase_costs, phase_items i phase_orders opisują kolejne fazy.
Pola total_cost, total_items i total_orders są sumami tych tablic.
Open_orders obejmuje ujawnione i niezrealizowane zamówienia. Pola
open_order_age_mean i open_order_age_max podają wiek po ostatniej fazie,
przed zwiększeniem wieku o jeden. Jeśli otwartych zamówień brak, mają wartość
null. Przy błędzie program wypisuje przyczynę na stderr i zwraca kod 1.
"""

import argparse
import json
import os
import sys
from collections import Counter

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np


MIN_ROW = -50
MAX_CONTAINER_VOLUME = 1000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_instance(path):
    word_size = np.dtype("<i4").itemsize
    header_len = 8
    file_size = os.stat(path).st_size
    require(
        file_size >= header_len * word_size and file_size % word_size == 0,
        "Niepoprawna długość pliku danych",
    )
    words = np.memmap(path, dtype="<i4", mode="r")
    sku_count, item_count, order_count, _zones, limit, minimum, initial_items, initial_orders = (
        words[:header_len].tolist()
    )
    require(np.all(words[:header_len] >= 0), "Ujemna wartość w nagłówku danych")
    require(initial_orders <= order_count, "Za dużo zamówień początkowych")
    single = initial_items == 0 and initial_orders == order_count
    volumes_end = header_len + sku_count
    lengths_end = volumes_end + order_count
    items_end = lengths_end + 5 * (item_count + initial_items)
    require(items_end <= len(words), "Brakuje rekordów w pliku danych")

    volumes = words[header_len:volumes_end]
    lengths = words[volumes_end:lengths_end]
    require(np.all(lengths > 0), "Zamówienia muszą mieć co najmniej jedną pozycję")
    offsets = np.empty(order_count + 1, dtype=np.int64)
    offsets[0] = 0
    np.cumsum(lengths, out=offsets[1:])
    items = words[lengths_end:items_end].reshape(-1, 5)
    if single:
        require(items_end + offsets[-1] == len(words), "Niepoprawna długość listy SKU zamówień")
        requested_skus = words[items_end:]
        chain_end, extra_count = item_count, 0
    else:
        require(items_end == len(words) and offsets[-1] == item_count, "Niepoprawna długość łańcucha")
        requested_skus = items[:item_count, 1]
        chain_end = int(offsets[initial_orders])
        extra_count = initial_items - chain_end
        require(extra_count >= 0, "Początkowy zapas nie pokrywa pozycji początkowych zamówień")

    return (
        single, volumes, items, requested_skus, offsets, limit, minimum,
        chain_end, extra_count, item_count, initial_orders,
    )


def distance(row, aisle, next_row, next_aisle, last_row):
    if aisle == next_aisle:
        return abs(row - next_row)
    through_middle = abs(row) + abs(next_row)
    if min(row, next_row) < 0 < max(row, next_row):
        return abs(aisle - next_aisle) + through_middle
    border = abs(MIN_ROW) if row < 0 else last_row
    return abs(aisle - next_aisle) + min(through_middle, 2 * border - through_middle)


def measure_batch(
    batch, available_orders, chain_end, extra_start, extra_end, order_done, item_done,
    offsets, requested_skus, items, volumes, max_orders, last_row,
):
    require(type(batch) is list and len(batch) == 2, "Partia musi zawierać zamówienia i trasy")
    orders, routes = batch
    require(type(orders) is list and type(routes) is list, "Zamówienia i trasy muszą być listami")
    require(len(orders) <= max_orders, f"Partia zawiera ponad {max_orders} zamówień")

    requested = Counter()
    for order in orders:
        require(
            type(order) is int and 0 <= order < available_orders,
            f"Niedostępne zamówienie {order}",
        )
        require(not order_done[order], f"Powtórne użycie zamówienia {order}")
        order_done[order] = True
        order_skus = requested_skus[offsets[order]:offsets[order + 1]]
        requested.update(order_skus.tolist())

    cost = 0
    picked = 0
    assigned = Counter()
    for route in routes:
        require(type(route) is list, "Trasa musi być listą sztuk")
        route_zone = None
        volume = 0
        row, aisle = 0, 0
        for item in route:
            require(
                type(item) is int and (0 <= item < chain_end or extra_start <= item < extra_end),
                f"Niedostępna sztuka {item}",
            )
            require(not item_done[item], f"Powtórne pobranie sztuki {item}")
            item_done[item] = True
            sku, next_row, next_aisle, zone = items[item, 1:].tolist()
            require(0 <= sku < len(volumes), f"Niepoprawny SKU sztuki {item}")
            if route_zone is None:
                route_zone = zone
            require(zone == route_zone, "Trasa łączy różne strefy")
            volume += int(volumes[sku])
            cost += distance(row, aisle, next_row, next_aisle, last_row)
            row, aisle = next_row, next_aisle
            assigned[sku] += 1
        require(volume <= MAX_CONTAINER_VOLUME, f"Trasa przekracza objętość {MAX_CONTAINER_VOLUME}")
        cost += distance(row, aisle, 0, 0, last_row)
        picked += len(route)
    require(assigned == requested, "Pobrane sztuki nie odpowiadają SKU i licznościom partii")
    return cost, picked, len(orders)


def verify(instance, output):
    (
        single, volumes, items, requested_skus, offsets, max_orders, minimum,
        chain_end, extra_count, item_count, available_orders,
    ) = read_instance(instance)
    order_done = np.zeros(len(offsets) - 1, dtype=np.bool_)
    item_done = np.zeros(len(items), dtype=np.bool_)
    extra_end = item_count + extra_count
    last_row = 50 if single else 49
    phase_costs, phase_items, phase_orders = [], [], []
    revealed = [available_orders]

    with open(output, encoding="utf-8") as solution:
        for number, line in enumerate(solution, start=1):
            try:
                if number > 1:
                    require(not single, "Instancja jednofazowa musi mieć dokładnie jedną fazę")
                    chain_end += phase_items[-1]
                    require(chain_end <= item_count, "Łańcuch ma za mało sztuk do uzupełnienia zapasu")
                    available_orders = int(np.searchsorted(offsets[1:], chain_end, side="right"))
                    revealed.append(available_orders)
                phase = json.loads(line)
                require(type(phase) is list, "Faza musi być listą partii")
                cost, picked, completed = 0, 0, 0
                for batch in phase:
                    batch_cost, batch_picked, batch_completed = measure_batch(
                        batch, available_orders, chain_end, item_count, extra_end, order_done, item_done,
                        offsets, requested_skus, items, volumes, max_orders, last_row,
                    )
                    cost += batch_cost
                    picked += batch_picked
                    completed += batch_completed
                require(picked >= minimum, f"Pobrano {picked} sztuk, wymagane minimum to {minimum}")
            except ValueError as error:
                raise ValueError(f"Faza {number}: {error}") from error
            phase_costs.append(cost)
            phase_items.append(picked)
            phase_orders.append(completed)
            del phase

    require(phase_costs, "Plik rozwiązania nie zawiera faz")
    open_orders, age_sum, max_age = 0, 0, None
    start = 0
    for arrival, end in enumerate(revealed):
        remaining = end - start - int(np.count_nonzero(order_done[start:end]))
        if remaining:
            age = len(phase_costs) - 1 - arrival
            open_orders += remaining
            age_sum += remaining * age
            if max_age is None:
                max_age = age
        start = end

    return {
        "mode": "single" if single else "multi",
        "feasible": True,
        "phase_costs": phase_costs,
        "phase_items": phase_items,
        "phase_orders": phase_orders,
        "total_cost": sum(phase_costs),
        "total_items": sum(phase_items),
        "total_orders": sum(phase_orders),
        "open_orders": open_orders,
        "open_order_age_mean": age_sum / open_orders if open_orders else None,
        "open_order_age_max": max_age,
    }


def main():
    parser = argparse.ArgumentParser(description="Sprawdź rozwiązanie benchmarku F1")
    parser.add_argument("instance")
    parser.add_argument("solution")
    args = parser.parse_args()
    try:
        result = verify(args.instance, args.solution)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(result, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
