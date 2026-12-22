"""Independent four-bit arithmetic and trace scoring."""
from itertools import product

OPS = ("ADD", "SUB", "AND", "OR", "SLT", "RES5", "RES6", "RES7")

def signed(x):
    # 1000..1111 represent -8..-1.
    return x if x < 8 else x - 16

def expected(op, a, b):
    if op == 0:
        return (a + b) % 16
    if op == 1:
        return (a - b) % 16
    if op == 2:
        return a & b
    if op == 3:
        return a | b
    if op == 4:
        return int(signed(a) < signed(b))
    return 0

def score(trace):
    """Use the vector key, never line number. Fail on unknown or missing data."""
    seen = {}
    for line in trace.splitlines():
        if not line.startswith("VECTOR "):
            continue
        _, op, a, b, bits = line.split()
        key = int(op), int(a), int(b)
        if not (0 <= key[0] < 8 and 0 <= key[1] < 16 and 0 <= key[2] < 16):
            raise ValueError("Out-of-range vector")
        seen[key] = bits.lower() if key not in seen else "duplicate"
    rows = []
    for op, a, b in product(range(8), range(16), range(16)):
        want = format(expected(op, a, b), "04b")
        got = seen.get((op, a, b), "missing")
        if got in ("missing", "duplicate"):
            status = got
        elif len(got) != 4 or set(got) - set("01"):
            status = "unknown"
        else:
            status = "pass" if got == want else "mismatch"
        rows.append(dict(op=OPS[op], a=a, b=b, a_signed=signed(a), b_signed=signed(b),
                         expected=want, actual=got, status=status))
    return rows
