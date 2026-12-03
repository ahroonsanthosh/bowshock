"""Amendment 4: checkMesh on a blind check's grids, levels 0 to 3, widened 0 to 2 times, as the registered runner writes them:
    python3 -I a4mesh.py <out dir> <calibers> <mach>"""
import sys, os, re, json
sys.path.insert(0, "/home/user/bowshock/docs/research/w6-reference")
import w6ref, ofref
out, cal, M = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rows = []
for w in (0, 1, 2):
    spec = dict(w6ref.sharp_spec("ogive", cal, M, w), flatTo=ofref.FLAT_TO)
    for level in range(4):
        d = os.path.join(out, f"w{w}L{level}")
        os.makedirs(d, exist_ok=True)
        nose, x, r, marks = w6ref.grid(spec, level)
        ofref.write_polymesh(d, x, r, marks)
        ofref.write_case(d, spec, ofref.REGISTERED, ofref.REGISTERED["iters"][level])
        assert ofref._foam("checkMesh", d, "log.checkMesh") == 0
        t = open(os.path.join(d, "log.checkMesh")).read()
        sk = float(re.findall(r"Max skewness = ([0-9.eE+-]+)", t)[-1])
        no = float(re.findall(r"Mesh non-orthogonality Max: ([0-9.eE+-]+)", t)[-1])
        sev = re.findall(r"Number of severely non-orthogonal \(> 70 degrees\) faces: (\d+)", t)
        rows.append(dict(widen=w, level=level, ok="Mesh OK." in t, skew=sk, nonorth=no, severe=int(sev[-1]) if sev else 0))
        print(json.dumps(rows[-1]), flush=True)
json.dump(rows, open(os.path.join(out, "mesh.json"), "w"))
