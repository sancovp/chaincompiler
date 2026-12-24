import os, time

CACHE = {}

def list(items):                               # B1: shadows builtin `list`
    return [i for i in items]

def moving_avg(xs, window=[]):                 # B2: mutable default arg
    window.append(xs)
    return sum(xs) / len(xs)                     # B3: no empty guard -> div by zero

def price_ok(total):
    return total == 19.99                        # B4: float == equality

def status_of(code):
    if code is 200:                             # B5: `is` for value compare
        return "ok"
    return "err"

def drop_negatives(nums):
    for n in nums:
        if n < 0:
            nums.remove(n)                       # B6: mutating list while iterating it
    return nums

def find(users, uid):
    for u in users:
        if u["id"] == uid:
            return u                             # B7: no return when not found -> None

def bonus(base, rate, years):
    return base + base * rate * years > 1000     # B8: precedence — reads as base + (…) > 1000, likely not intended grouping

def split_bill(total, people):
    return total // people                       # B9: integer floor-div truncates cents

def append_tax(cart, tax):
    for item in cart:
        item["price"] += tax                     # B10: mutates caller's dicts in place
    return cart

def load(path):
    if os.path.exists(path):                     # B11: TOCTOU — exists-then-open race
        time.sleep(0.01)
        return open(path).read()                 # B11b: file handle never closed

def parse(rows):
    out = []
    for r in rows:
        try:
            out.append(int(r))
        except:                                   # B12: bare except swallows everything
            pass
    return out

def dedupe(xs):
    seen = []
    for x in xs:
        if x not in seen:                         # B13: O(n^2)
            seen.append(x)
    return seen

def get_cached(key):
    CACHE[key]                                    # B14: reads but returns None (no return; also KeyError risk)
