#!/usr/bin/env python3
"""Checks this week's flyer deals and adds them to deals.json.

    python3 check.py new.json          check, then update deals.json
    python3 check.py new.json --dry    only check

new.json: {"nf": {"from": "2027-01-01", "to": "2027-01-07",
                  "deals": [["bananas", "Bananas", 0.69, 1, "lb", 0], ...]}, ...}
Each deal: [item name, product as advertised, price, amount, unit, 1 if a store card is needed].
A store with a problem is left as it was, so one bad flyer can't spoil the rest.
"""
import datetime as dt, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
STORES = {"nf", "fc", "ss", "gt", "fb", "wm", "me", "lo", "so", "lg", "tt", "fa"}
UNITS = {"g": ("w", 1), "kg": ("w", 1000), "lb": ("w", 453.6), "oz": ("w", 28.35), "ml": ("v", 1), "l": ("v", 1000), "each": ("e", 1)}
TODAY = dt.datetime.now(ZoneInfo("America/Toronto")).date()


def per(d):
    kind, times = UNITS[d[4]]
    return kind, d[2] / (d[3] * times)


def deal(d):
    if not isinstance(d, list) or len(d) != 6:
        raise ValueError("needs 6 values")
    name, product, price, amount, unit, card = d
    name, product = str(name).strip(), str(product).strip()
    if not name or not product or len(name) > 60 or len(product) > 110 or any(c in name + product for c in "<>{}`"):
        raise ValueError("bad name")
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not 0.1 <= price <= 150:
        raise ValueError(f"price {price!r}")
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not 0 < amount <= 20000 or unit not in UNITS:
        raise ValueError(f"size {amount!r} {unit!r}")
    return [name, product, round(float(price), 2), amount, unit, 1 if card else 0]


def main():
    new, old = json.loads(Path(sys.argv[1]).read_text()), json.loads((HERE / "deals.json").read_text())
    usual = {}
    for f in list(old.values()) + list(new.values()):
        for d in f.get("deals", []):
            try:
                k, p = per(deal(d)); usual.setdefault((d[0].lower(), k), []).append(p)
            except (ValueError, TypeError, IndexError, KeyError, AttributeError):
                pass
    took = 0
    for s, f in new.items():
        try:
            if s not in STORES: raise ValueError("unknown store")
            a, b = dt.date.fromisoformat(f["from"]), dt.date.fromisoformat(f["to"])
            # up to 3 days early is fine, unless it would push out a flyer that's still on
            now = old.get(s); clear = not now or now["to"] <= TODAY.isoformat() or now["from"] == f["from"]
            if not (b >= TODAY and a <= TODAY + dt.timedelta(days=3 if clear else 1) and 2 <= (b - a).days <= 15): raise ValueError(f"dates {a} to {b}")
            good, seen = [], set()
            for d in f["deals"]:
                try:
                    d = deal(d); k, p = per(d); mid = sorted(usual[(d[0].lower(), k)]); mid = mid[len(mid) // 2]
                    if len(usual[(d[0].lower(), k)]) >= 3 and not mid / 4 <= p <= mid * 4: raise ValueError(f"${d[2]} is far from usual")
                    if tuple(d[1:]) in seen: continue
                    seen.add(tuple(d[1:])); good.append(d)
                except (ValueError, TypeError) as e:
                    print(f"  left out of {s}: {d} ({e})")
            if len(good) < 5: raise ValueError(f"only {len(good)} good deals")
            old[s] = {"from": f["from"], "to": f["to"], "deals": good[:80]}; took += 1
            print(f"{s}: {len(good)} deals, {a} to {b}")
        except (ValueError, TypeError, KeyError) as e:
            print(f"{s}: NOT updated, {e}")
    live = [s for s, f in old.items() if f["to"] >= TODAY.isoformat()]
    print(f"Updated {took} stores. Current flyers: {', '.join(live) or 'none'}")
    if took and "--dry" not in sys.argv:
        (HERE / "deals.json").write_text(json.dumps(old, ensure_ascii=False, separators=(",", ":")))
    sys.exit(0 if took else 1)


main()
