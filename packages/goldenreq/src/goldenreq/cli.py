"""cli.py — `goldenreq file | list | accept | reject` (argparse, stdlib only)."""
from __future__ import annotations

import argparse
import json
import sys

from .effects import PACK_GRADES, askable_grade
from .queue import KINDS, file_request, list_pending
from .verdict import accept, reject


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="goldenreq",
                                description="the acceptance gate for goldenization — nothing self-promotes")
    p.add_argument("--queue", default=None, help="queue JSONL path ($GOLDENREQ_QUEUE_PATH)")
    sub = p.add_subparsers(dest="cmd", required=True)

    fp = sub.add_parser("file", help="file a request: all a gauge may do toward a promotion")
    fp.add_argument("kind", choices=KINDS)
    fp.add_argument("candidate", help="what is to be promoted (a KB note, a rule, a skill folder, an agent's folder)")
    fp.add_argument("--requester", required=True, help="who asks")
    fp.add_argument("--promotion", default="", help="the promotion asked for; for pack-grade-bump, the grade")
    fp.add_argument("--evidence", action="append", default=[], help="a receipt; give it once per receipt")

    lp = sub.add_parser("list", help="list pending requests (the handler's inbox)")
    lp.add_argument("--json", action="store_true", help="emit raw JSON lines")

    ap = sub.add_parser("accept", help="accept a request → fire its promotion effect")
    ap.add_argument("request_id")
    ap.add_argument("--by", required=True, help="ruling actor (human:<who> / model:<id>)")
    ap.add_argument("--reason", default="")
    ap.add_argument("--db", default=None, help="rule-adopt: the rulecatcher store, when the candidate names ids alone")
    ap.add_argument("--canonical", default=None,
                    help="template-promote: the canonical set's folder ($GOLDENREQ_CANONICAL)")

    ap.add_argument("--held", default=None, choices=PACK_GRADES,
                    help="pack-grade-bump: the grade the candidate's pack entry holds now")

    rp = sub.add_parser("reject", help="reject a request (reason = hard negative)")
    rp.add_argument("request_id")
    rp.add_argument("--by", required=True, help="ruling actor (human:<who> / model:<id>)")
    rp.add_argument("--reason", required=True)

    args = p.parse_args(argv)

    if args.cmd == "file":
        if not args.requester.split(":", 1)[-1].strip():
            print("error: a request names who asks (--requester)", file=sys.stderr)
            return 1
        if args.kind == "pack-grade-bump":
            try:
                askable_grade(args.promotion or None)
            except ValueError as e:
                print(f"error: {e} (--promotion)", file=sys.stderr)
                return 1
        candidate = args.candidate
        if args.kind == "mint-grant":             # an agent's folder, wherever the handler later rules from
            from pathlib import Path
            candidate = str(Path(candidate).expanduser().resolve())
        print(file_request(args.kind, candidate, args.evidence, args.promotion or args.kind, args.requester,
                           queue_path=args.queue))
        return 0

    if args.cmd == "list":
        pending = list_pending(args.queue)
        if args.json:
            for r in pending:
                print(json.dumps(r, sort_keys=True))
        elif not pending:
            print("no pending requests")
        else:
            for r in pending:
                print(f"{r['request_id']}  {r['kind']:<16}  {r['candidate_id']}  "
                      f"→ {r['requested_promotion']}  (by {r['requester']}, "
                      f"{len(r.get('evidence', []))} receipt(s))")
        return 0

    try:
        if args.cmd == "accept":
            targets = {k: v for k, v in (("db", args.db), ("canonical", args.canonical), ("held", args.held)) if v}
            v = accept(args.request_id, args.by, args.reason, queue_path=args.queue, effect_kwargs=targets)
        else:
            v = reject(args.request_id, args.by, args.reason, queue_path=args.queue)
    except (ValueError, FileNotFoundError, ImportError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(json.dumps(v, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
