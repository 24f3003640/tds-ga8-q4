"""
TDS 2026 Sep GA8 Q4 - Formaliser's Gauntlet
Instance Token: FG-0A2C646982
Reconciled Brief (Sections A-H):
- Section G waives Section F: J1 is cleared for M2, M5, M6.
- Section E is a distractor (not a hard rule).
- Section E2: M1 runs exactly 3 jobs.
"""
from z3 import Optimize, Int, Sum, Or, sat

INSTANCE_TOKEN = "FG-0A2C646982"

JOBS = [f"J{i}" for i in range(1, 19)]
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]
LINE_IDX = {m: i + 1 for i, m in enumerate(LINES)}

COSTS = {
    "J1":  {"M1": 12, "M2": 1,  "M3": 12, "M4": 12, "M5": 8,  "M6": 8},
    "J2":  {"M1": 1,  "M2": 7,  "M3": 12, "M4": 9,  "M5": 7,  "M6": 12},
    "J3":  {"M1": 8,  "M2": 10, "M3": 10, "M4": 8,  "M5": 11, "M6": 2},
    "J4":  {"M1": 11, "M2": 10, "M3": 11, "M4": 2,  "M5": 12, "M6": 10},
    "J5":  {"M1": 9,  "M2": 12, "M3": 1,  "M4": 8,  "M5": 13, "M6": 11},
    "J6":  {"M1": 2,  "M2": 13, "M3": 13, "M4": 9,  "M5": 8,  "M6": 7},
    "J7":  {"M1": 10, "M2": 1,  "M3": 9,  "M4": 10, "M5": 8,  "M6": 7},
    "J8":  {"M1": 7,  "M2": 11, "M3": 2,  "M4": 11, "M5": 9,  "M6": 10},
    "J9":  {"M1": 7,  "M2": 1,  "M3": 11, "M4": 7,  "M5": 9,  "M6": 9},
    "J10": {"M1": 9,  "M2": 8,  "M3": 10, "M4": 12, "M5": 13, "M6": 3},
    "J11": {"M1": 2,  "M2": 10, "M3": 11, "M4": 7,  "M5": 8,  "M6": 13},
    "J12": {"M1": 8,  "M2": 8,  "M3": 13, "M4": 13, "M5": 1,  "M6": 8},
    "J13": {"M1": 7,  "M2": 12, "M3": 3,  "M4": 12, "M5": 8,  "M6": 8},
    "J14": {"M1": 12, "M2": 9,  "M3": 9,  "M4": 12, "M5": 1,  "M6": 9},
    "J15": {"M1": 8,  "M2": 11, "M3": 10, "M4": 3,  "M5": 10, "M6": 13},
    "J16": {"M1": 10, "M2": 1,  "M3": 7,  "M4": 2,  "M5": 11, "M6": 12},
    "J17": {"M1": 12, "M2": 1,  "M3": 8,  "M4": 10, "M5": 11, "M6": 13},
    "J18": {"M1": 13, "M2": 13, "M3": 11, "M4": 9,  "M5": 11, "M6": 1},
}

# Reconciled Section B + G (J1 includes M2)
ELIGIBLE = {
    "J1":  ["M2", "M5", "M6"],
    "J2":  ["M1", "M2"],
    "J3":  ["M4", "M6"],
    "J4":  ["M3", "M4", "M6"],
    "J5":  ["M3", "M6"],
    "J6":  ["M1", "M4", "M5"],
    "J7":  ["M2", "M4"],
    "J8":  ["M1", "M3", "M5"],
    "J9":  ["M2", "M4", "M6"],
    "J10": ["M1", "M2", "M5", "M6"],
    "J11": ["M1", "M2", "M3", "M5"],
    "J12": ["M1", "M2", "M3", "M5"],
    "J13": ["M2", "M3", "M4"],
    "J14": ["M5", "M6"],
    "J15": ["M1", "M4", "M5", "M6"],
    "J16": ["M2", "M4"],
    "J17": ["M1", "M2", "M3", "M4"],
    "J18": ["M4", "M6"],
}

SEPARATIONS = [("J15", "J5"), ("J2", "J3"), ("J10", "J13"), ("J11", "J9"), ("J2", "J8")]
PRECEDENCE = [("J15", "J10"), ("J2", "J4"), ("J6", "J1"), ("J11", "J16")]

def solve():
    opt = Optimize()
    assign = {j: Int(j) for j in JOBS}

    for j in JOBS:
        opt.add(Or([assign[j] == LINE_IDX[m] for m in ELIGIBLE[j]]))

    # Section A: capacity <= 4 per line
    for m in LINES:
        opt.add(Sum([assign[j] == LINE_IDX[m] for j in JOBS]) <= 4)

    # Section E2: M1 runs exactly 3 jobs
    opt.add(Sum([assign[j] == LINE_IDX["M1"] for j in JOBS]) == 3)

    # Section C: separations
    for a, b in SEPARATIONS:
        opt.add(assign[a] != assign[b])

    # Section D: precedence (strictly lower tier number)
    for a, b in PRECEDENCE:
        opt.add(assign[a] < assign[b])

    # Total cost
    total_cost = Sum([
        Sum([((assign[j] == LINE_IDX[m]) * COSTS[j][m]) for m in ELIGIBLE[j]])
        for j in JOBS
    ])
    opt.minimize(total_cost)

    assert opt.check() == sat, "Infeasible!"
    model = opt.model()
    sol = {j: f"M{model[assign[j]].as_long()}" for j in JOBS}
    obj = sum(COSTS[j][sol[j]] for j in JOBS)
    return sol, obj

if __name__ == "__main__":
    import json
    sol, obj = solve()
    print(json.dumps({"assignment": sol, "objective": obj}, indent=2))
