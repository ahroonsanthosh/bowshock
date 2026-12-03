"""Amendment 2's bend (the change of slope of the grid line through the tip's shock at x = L/8) for the sharp checks: python3 -I a4bend.py"""
import sys, math
sys.path.insert(0, "/home/user/bowshock/docs/research/w6-reference")
import w6ref
for name, shape, cal, M in [("V1-cone3M1.3", "cone", 3, 1.3), ("V1-cone3M3", "cone", 3, 3.0), ("V3-ogive3M1.98", "ogive", 3, 1.98),
                     ("B-ogive3M1.35", "ogive", 3, 1.35), ("B-ogive3M3", "ogive", 3, 3.0), ("B-ogive5M1.3", "ogive", 5, 1.3), ("B-ogive5M2", "ogive", 5, 2.0), ("B-ogive5M3", "ogive", 5, 3.0),
                     ("B2-ogive4M1.3", "ogive", 4, 1.3), ("B2-ogive4M2", "ogive", 4, 2.0), ("B2-ogive4M3", "ogive", 4, 3.0), ("B2-ogive3M2.5", "ogive", 3, 2.5), ("B2-ogive5M1.6", "ogive", 5, 1.6)]:
    s = dict(w6ref.sharp_spec(shape, cal, M, 0), flatTo=0.125)
    L = s["L"]; X = L + s["Lcyl"]; a = s["a"]
    xb = 0.125 * L
    tip = math.atan(w6ref.R / L) if shape == "cone" else 2 * math.atan(w6ref.R / L)
    _, beta = w6ref.cone_cp(M, tip)
    # body radius and slope at xb
    if shape == "cone":
        low, dlow = xb * math.tan(tip), math.tan(tip)
    else:
        rho = (w6ref.R**2 + L**2) / (2 * w6ref.R)
        low = math.sqrt(rho**2 - (L - xb)**2) + w6ref.R - rho
        dlow = (L - xb) / math.sqrt(rho**2 - (L - xb)**2)
    slope = (s["Rout"] - s["Rin"]) / (X + a)
    high = s["Rin"] + slope * (xb + a)
    rs = xb * math.tan(math.radians(beta))
    u = (rs - low) / (high - low)
    before = math.atan(dlow * (1 - u)); after = math.atan(dlow * (1 - u) + slope * u)
    print(name, "u %.3f bend %.1f deg" % (u, math.degrees(after - before)))
