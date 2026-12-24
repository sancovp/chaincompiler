# SamayaReviewer findings — buggy2.py

L5: `def list(...)` shadows the builtin `list`, breaking any later `list(...)` call
L8: mutable default arg `window=[]` — shared/accumulates across calls
L9: appends whole `xs` to `window` each call, growing shared state; window is never used to compute anything
L10: `sum(xs)/len(xs)` has no empty-guard → ZeroDivisionError on empty `xs`
L10: function is named `moving_avg` but ignores `window` entirely — returns plain mean, not a moving average
L13: `total == 19.99` float equality comparison — unreliable
L16: `code is 200` uses identity `is` for integer value comparison
L23: `nums.remove(n)` mutates the list while iterating it → skips elements / wrong removals
L29: `find` has no return when uid not matched → implicitly returns None (silent failure)
L32: `bonus` operator precedence — evaluates `(base + base*rate*years) > 1000`, not the intended grouping
L35: `total // people` floor-division truncates cents
L35: no guard on `people == 0` → ZeroDivisionError (unlabeled edge case)
L39: `item["price"] += tax` mutates the caller's dict objects in place (aliasing side effect)
L43: TOCTOU race — `os.path.exists` then `open` is not atomic
L45: file handle from `open(path)` never closed (resource leak)
L45: `load` returns None when path does not exist (silent failure)
L52: bare `except:` swallows all exceptions including KeyboardInterrupt/SystemExit
L59: `x not in seen` on a list makes `dedupe` O(n^2)
L64: `CACHE[key]` result is discarded — function always returns None, and raises KeyError on missing key
