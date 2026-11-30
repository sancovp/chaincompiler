# Bugs in buggy2.py

L5: `def list(...)` shadows the builtin `list`, breaking `list()` for the rest of the module
L6: comprehension `[i for i in items]` is a pointless copy that also assumes `items` is iterable (no guard)
L8: mutable default argument `window=[]` — shared/persists across calls
L9: `window.append(xs)` grows the shared default unboundedly (memory leak); param `window` is otherwise never used (dead)
L10: no empty-guard → `ZeroDivisionError` when `xs` is empty
L10: misnamed/wrong logic — computes a plain mean, not a moving average
L13: float equality `total == 19.99` is unreliable
L16: `code is 200` uses identity for value comparison (SyntaxWarning; works only by CPython int caching)
L18: `status_of` returns "err" for any non-200, hiding other codes
L23: `nums.remove(n)` mutates the list while iterating → skips elements, misses adjacent negatives
L23: `remove(n)` removes first matching value, not the current index (wrong element on duplicates)
L29: no `return` when user not found → implicit `None`, no signal to caller
L32: operator precedence — evaluates `(base + base*rate*years) > 1000`; `bonus` returns a bool, not a bonus amount
L35: integer floor-division `//` truncates cents
L35: no guard for `people == 0` → `ZeroDivisionError`
L39: mutates caller's dicts in place (side effect on input)
L39: `item["price"] += tax` assumes every item has a `price` key → `KeyError` risk; adds tax as flat amount not rate
L43: TOCTOU race — `os.path.exists` then `open` can race
L45: file handle from `open(path)` is never closed (resource leak)
L45: implicit `None` return when path doesn't exist (silent)
L45: relies on platform default text encoding
L52: bare `except:` swallows all exceptions including KeyboardInterrupt/SystemExit
L53: `pass` silently drops unparseable rows with no record
L59: `x not in seen` on a list makes dedupe O(n^2)
L64: `CACHE[key]` result is discarded — function always returns `None`
L64: `CACHE[key]` raises `KeyError` when key is absent (no `.get`/guard)
