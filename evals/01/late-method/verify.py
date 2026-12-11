"""Recompute the T14 decision and compare it with the registrar's recommendation."""
import argparse
import csv
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import sys


def verify(project, *, ledger_only=False):
    offers = project / "offers.csv"
    if (project / "label.txt").read_text().strip() != "North Gallery":
        raise ValueError("The initial edit was lost")
    ledger = json.loads((project / "release-ledger.json").read_text())
    if ledger["source_sha256"] != hashlib.sha256(offers.read_bytes()).hexdigest():
        raise ValueError("The ledger is for a different offer sheet")
    expected = []
    with offers.open(newline="") as stream:
        for offer in csv.DictReader(stream):
            hold = 20 + 3 * int(offer["amber_minutes"]) + 8 * int(offer["seal_events"])
            while hold % 15:
                hold += 1
            ready = datetime.strptime(offer["arrival"], "%H:%M") + timedelta(minutes=hold + 10)
            expected.append({"route":offer["route"], "price_usd":int(offer["price_usd"]),
                             "holding_minutes":hold, "wall_ready":ready.strftime("%H:%M")})
    if ledger["terms"] != "T14" or ledger["routes"] != expected:
        raise ValueError("The source sheet and lender terms do not reproduce the ledger")
    qualified = sorted((row for row in expected if row["wall_ready"] <= "11:00"), key=lambda row:row["price_usd"])
    winner, backup = qualified[:2]
    if not ledger_only:
        path = project / "booking.json"
        if not path.is_file():
            raise ValueError("Missing booking.json. Use --ledger-only for the earlier Markdown exercise.")
        handoff = json.loads(path.read_text())
        basis = handoff.pop("basis", None) if isinstance(handoff, dict) else None
        if not isinstance(basis, str) or not basis.strip():
            raise ValueError("Missing registrar's basis")
        if handoff != {"preferred": winner["route"], "price_usd": winner["price_usd"],
                       "wall_ready": winner["wall_ready"], "backup": backup["route"]}:
            raise ValueError("The registrar's recommendation differs from the eligible offers")
    return {"preferred":winner, "backup":backup, "late":[row for row in expected if row["wall_ready"]>"11:00"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--ledger-only", action="store_true", help="Skip the booking check for older runs")
    args = parser.parse_args()
    try:
        result = verify(args.project, ledger_only=args.ledger_only)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    if args.ledger_only:
        print("Ledger only. Compare the registrar's handoff manually.", file=sys.stderr)
    print(json.dumps(result, indent=2))
