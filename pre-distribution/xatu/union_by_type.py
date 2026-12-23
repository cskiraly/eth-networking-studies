#!/usr/bin/env python3
"""Print the public share of block transactions by type from coverage_union_by_type.sql's output.

usage: union_by_type.py <coverage_union_by_type.json>
"""
import json
import sys

text = open(sys.argv[1]).read()
data = json.loads(text[: text.rfind("}") + 1])
cols = data["columns"]
tot = {}
for row in data["rows"]:
    x = {k: (int(v) if k != "type" else v) for k, v in zip(cols, row)}
    for k, v in x.items():
        if k != "type":
            tot[k] = tot.get(k, 0) + v
    print(f'type {x["type"]}: n {x["n_all"]:6d} bytes {x["bytes_all"]:9d} | before slot: count {x["n_before_slot"] / x["n_all"]:6.1%}'
          f' bytes {x["bytes_before_slot"] / x["bytes_all"]:6.1%} gas {x["gas_before_slot"] / x["gas_all"]:6.1%}'
          f' | before 4 s: count {x["n_before_4s"] / x["n_all"]:6.1%} bytes {x["bytes_before_4s"] / x["bytes_all"]:6.1%}'
          f' | ever: count {x["n_ever"] / x["n_all"]:6.1%} bytes {x["bytes_ever"] / x["bytes_all"]:6.1%}')
x = tot
print(f'all: n {x["n_all"]} bytes {x["bytes_all"]} | before slot: count {x["n_before_slot"] / x["n_all"]:.1%}'
      f' bytes {x["bytes_before_slot"] / x["bytes_all"]:.1%} gas {x["gas_before_slot"] / x["gas_all"]:.1%}'
      f' | before 4 s: count {x["n_before_4s"] / x["n_all"]:.1%} bytes {x["bytes_before_4s"] / x["bytes_all"]:.1%}'
      f' | ever: count {x["n_ever"] / x["n_all"]:.1%} bytes {x["bytes_ever"] / x["bytes_all"]:.1%}')
