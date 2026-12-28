"""Validate visit order, inventory and travel cost."""

import argparse
import json
from pathlib import Path


DEPOT = (0, 0)


def _object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object.")
    return value


def _array(value, label):
    if not isinstance(value, list):
        raise ValueError(f"{label} must be an array.")
    return value


def _nonnegative_int(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer.")
    return value


def _distance(start, end, height):
    x1, y1 = start
    x2, y2 = end
    if x1 == x2:
        return abs(y1 - y2)
    via_front = y1 + y2
    via_back = (height - y1) + (height - y2)
    return abs(x1 - x2) + min(via_front, via_back)


def _check_matrix(matrix, positions, height, depot=DEPOT):
    matrix = _array(matrix, "matrix")
    points = [depot, *positions]
    if len(matrix) != len(points):
        raise ValueError("matrix must have one row for the depot and each SKU.")
    for row_id, start in enumerate(points):
        row = _array(matrix[row_id], f"matrix[{row_id}]")
        if len(row) != len(points):
            raise ValueError(f"matrix[{row_id}] must have one column for the depot and each SKU.")
        for column_id, end in enumerate(points):
            label = f"matrix[{row_id}][{column_id}]"
            supplied = _nonnegative_int(row[column_id], label)
            distance = _distance(start, end, height)
            if supplied != distance:
                raise ValueError(f"{label} contains {supplied}, expected grid distance {distance}.")


def verify(data, plan):
    """Return cost in ticks or raise ValueError."""
    data = _object(data, "Input")
    plan = _object(plan, "Plan")
    height = _nonnegative_int(data.get("height"), "height")
    service = _nonnegative_int(data.get("service"), "service")
    time_limit = _nonnegative_int(data.get("limit"), "limit")
    load_limit = _nonnegative_int(data.get("load"), "load")
    items = _array(data.get("items"), "items")
    routes = _array(plan.get("routes"), "routes")
    declared_cost = _nonnegative_int(plan.get("cost"), "cost")
    if height == 0:
        raise ValueError("height must be positive.")

    positions = []
    capacity = []
    stock = []
    reserve = []
    arrivals = []
    demand = []
    for item_id, item in enumerate(items):
        label = f"items[{item_id}]"
        item = _object(item, label)
        x = _nonnegative_int(item.get("x"), f"{label}.x")
        y = _nonnegative_int(item.get("y"), f"{label}.y")
        cap = _nonnegative_int(item.get("cap"), f"{label}.cap")
        initial_stock = _nonnegative_int(item.get("stock"), f"{label}.stock")
        initial_reserve = _nonnegative_int(item.get("reserve"), f"{label}.reserve")
        if y > height:
            raise ValueError(f"{label}.y must lie between 0 and height.")
        if initial_stock > cap:
            raise ValueError(f"{label}.stock exceeds slot capacity.")

        positions.append((x, y))
        capacity.append(cap)
        stock.append(initial_stock)
        reserve.append(initial_reserve)
        for field, series in (("arrivals", arrivals), ("demand", demand)):
            field_label = f"{label}.{field}"
            values = _array(item.get(field), field_label)
            if len(values) != len(routes):
                raise ValueError(f"{field_label} must have one value per cycle.")
            series.append([
                _nonnegative_int(value, f"{field_label}[{period}]")
                for period, value in enumerate(values)
            ])

    depot=(_nonnegative_int(data.get('depot_x',0),'depot_x'),0)
    if "matrix" in data:
        _check_matrix(data["matrix"], positions, height, depot)

    total_cost = 0
    for period, route in enumerate(routes):
        route = _array(route, f"routes[{period}]")
        for item_id, deliveries in enumerate(arrivals):
            reserve[item_id] += deliveries[period]

        visited = set()
        previous = depot
        route_cost = 0
        route_load = 0
        for visit, item_id in enumerate(route):
            item_id = _nonnegative_int(item_id, f"routes[{period}][{visit}]")
            if item_id >= len(items):
                raise ValueError(f"Cycle {period}, unknown SKU identifier {item_id}.")
            if item_id in visited:
                raise ValueError(f"Cycle {period}, duplicate visit to SKU {item_id}.")
            visited.add(item_id)

            quantity = capacity[item_id] - stock[item_id]
            if quantity > reserve[item_id]:
                raise ValueError(f"Cycle {period}, insufficient reserve for SKU {item_id}.")
            reserve[item_id] -= quantity
            stock[item_id] = capacity[item_id]
            route_load += quantity
            position = positions[item_id]
            route_cost += _distance(previous, position, height) + service
            previous = position

        route_cost += _distance(previous, depot, height)
        if route_load > load_limit:
            raise ValueError(f"Cycle {period}, load {route_load} exceeds limit {load_limit}.")
        if route_cost > time_limit:
            raise ValueError(f"Cycle {period}, route cost {route_cost} exceeds limit {time_limit}.")
        total_cost += route_cost

        for item_id, needs in enumerate(demand):
            stock[item_id] -= needs[period]
            if stock[item_id] < 0:
                raise ValueError(f"Cycle {period}, negative forward stock for SKU {item_id}.")

    if declared_cost != total_cost:
        raise ValueError(f"Declared cost {declared_cost} differs from computed cost {total_cost}.")
    return total_cost


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="instance JSON file")
    parser.add_argument("plan", type=Path, help="plan JSON file")
    args = parser.parse_args()
    try:
        with args.data.open(encoding="utf-8-sig") as file:
            data = json.load(file)
        with args.plan.open(encoding="utf-8-sig") as file:
            plan = json.load(file)
        print(verify(data, plan))
    except (OSError, ValueError) as error:
        parser.exit(1, f"Validation failed. {error}\n")


if __name__ == "__main__":
    main()
