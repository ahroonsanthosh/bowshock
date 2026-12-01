"""
The registered level record's field checks on one save of a level 4 cycle
trial (l4x.py's runs), as ofref.run_case's record has them: reconstructs the
save if it is not yet, then the wall's face drag, the outer boundary's |Cp|,
the outlet's least Mach, the shock's reach, the stagnation numbers, R3's
boundary failures, and the change from level 3's wall. Writes the wall's
faces as the record's wall.csv to <out> and prints the record.

    python3 -I l4xcheck.py <case> <time> <shape> <calibers> <ratio> <mach> <level 3 wall.csv> <out wall.csv> [widen]
"""
import json, os, sys
sys.path.insert(0, "/home/user/bowshock/docs/research/w6-reference")
import w6ref, ofref

case, t = sys.argv[1], sys.argv[2]
shape, cal, ratio, mach = sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
l3, out = sys.argv[7], sys.argv[8]
widen = int(sys.argv[9]) if len(sys.argv) > 9 else 0
spec = w6ref.capped_spec(shape, cal, ratio, mach, widen)
nose, x, r, marks = w6ref.grid(spec, 4)
ni, nj = x.shape[0] - 1, x.shape[1] - 1
tdir = os.path.join(case, t)
if not os.path.isdir(tdir):
    code = ofref._foam(f"reconstructPar -time {t}", case, "log.reconstruct")
    if code != 0:
        raise SystemExit(f"{case}: reconstructPar failed ({code})")
faces = ofref.wall_faces(tdir, x, r, marks, mach)
p0 = ofref.wall_total_pressure(tdir, x, r, marks, mach)
with open(out, "w") as f:
    f.write('"x0","r0","x1","r1","Pressure_Coefficient","p0_over_pitot"\n')
    for row, q in zip(faces, p0):
        f.write(",".join(f"{v:.17e}" for v in (*row, q)) + "\n")
rec = {"time": int(t), "ni": ni, "nj": nj, "wallSha256": ofref.file_hash(out),
       "drag": ofref.faces_drag(faces), "solutionSha256": ofref.solution_hash(tdir)}
rec.update(ofref.boundary_check(tdir, x, r, marks, mach))
s = ofref.stagnation(tdir, ni, nj, mach)
rec.update({"pitotCp": s["pitotCp"], "wallCellTotalPressure": s["wallCellTotalPressure"],
            "axisTotalPressure": s["axisTotalPressure"]})
rec["change"] = ofref.faces_changes(ofref.read_wall(l3), faces, spec["L"], w6ref.region_start(spec))
rec["boundaryFailures"] = ofref.boundary_failures(rec)
print(json.dumps(rec))
