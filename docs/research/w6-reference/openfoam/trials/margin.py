"""
K = 30's margin (the owner's choice, 2026-11-28), and K = 100's (2026-12-01): a
capped case's levels 0 to 4 with the registered settings but the limiter's K
(30 unless K=<K> is given), run as the registered
runner runs a check (ofref.run_registered, then ofref.run_level4): levels 0 to
3 coarsest first, a level 1 to 3 that fails R3's shock or boundary checks
sending the case to a domain 1.25 times wider (at most twice, the earlier
attempt kept as <root>.try1, .try2), then level 4 from level 3.

    python3 -I margin.py <root> <shape> <calibers> <ratio> <mach> [K=<K>]

LADDER_DEADLINE (seconds since the epoch): stop at a save before then (exit 3);
run the same command again to go on.
"""
import os, sys
sys.path.insert(0, "/home/user/bowshock/docs/research/w6-reference")
import w6ref, ofref

base, shape = sys.argv[1], sys.argv[2]
cal, ratio, mach = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
K = int(sys.argv[6].split("=", 1)[1]) if len(sys.argv) > 6 and sys.argv[6].startswith("K=") else 30
ST = dict(ofref.REGISTERED, grad=f"cellVenkatakrishnan Gauss linear {K}")  # the one change
deadline = float(os.environ["LADDER_DEADLINE"]) if "LADDER_DEADLINE" in os.environ else None


def show(recs, w):
    for rec in recs:
        ax = rec.get("axisTotalPressure", [float("nan")])
        print(f"widen {w} L{rec['level']}: exit {rec['exit']} it {rec.get('iterations')} logRes {rec.get('logRes', float('nan')):.2f} "
              f"converged {rec.get('converged')} stalled at {rec.get('stalledAt')} drag {rec.get('drag', float('nan')):.7f} "
              f"range {rec.get('dragRangeLastQuarter', float('nan')):.1e} outer |Cp| {rec.get('outerMaxAbsCp', float('nan')):.1e} "
              f"axis p0 at wall {ax[0] - 1:+.3%}"
              + (f" | regions {rec['change']['regions']:.3e} vertex {rec['change']['vertex']:.3e}" if "change" in rec else ""), flush=True)


try:
    w = ofref.attempts(base)
    while True:
        spec = w6ref.capped_spec(shape, cal, ratio, mach, w)
        widen = False
        for top in (1, 2, 3, 4):
            recs = ofref.run_case(dict(spec, levels=top), base, ST, ofref.PROCESSES, deadline)
            last = recs[-1]
            if last.get("exit") != 0:
                show(recs, w)
                print(f"level {last['level']} failed (exit {last.get('exit')})", flush=True)
                sys.exit(1)
            if last["level"] >= 1 and ofref.boundary_failures(last):
                print(f"level {last['level']} fails R3's checks: {ofref.boundary_failures(last)}", flush=True)
                widen = True
                break
        if not widen or w == 2:
            break
        show(recs, w)
        os.rename(base, f"{base}.try{w + 1}")
        w += 1
    if widen:
        show(recs, w)
        print("R3's checks still fail after two widenings: no level 4", flush=True)
        sys.exit(2)
    recs = ofref.run_case(dict(spec, first_level=4, levels=5), base, ST, ofref.PROCESSES, deadline)
    show(recs, w)
except ofref.Deadline as e:
    print("window closing:", e, flush=True)
    sys.exit(3)
