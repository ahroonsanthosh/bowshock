# W6's independent reference for capped noses (work in progress)

The route 0014 10.7 (an) names for rounded nose tips: an independent
Euler solver for the forward region of capped noses, where W6's fitted
solver captures an embedded recompression shock behind the cap and its
earlier reference (a march of characteristics, which has no internal
shock) lay 2.6% to 3.6% of the drag below it (W6 README section 7, on
`claude/wip/w6-build`). Nothing has run on a W6 case, and nothing is
served: every capped nose stays refused.

The chosen code is SU2 v8.1.0, an external open-source CFD code (official
release `SU2-v8.1.0-linux64.zip` from github.com/su2code/SU2, SHA-256
`45589fdeb8185f1ccc4eebfa22dfbe00d5cb422ccfa2360e97647c1ae1b7d302`): axisymmetric Euler,
shock capturing through the bow shock and any embedded shock, on grids
made here. It shares no code, grid or geometry with bowshock's solver.

SU2's route ended at its checks (V5 at Mach 2 failed R5, below). The
owner then chose a second independent solver in SU2's place: OpenFOAM 13
(the OpenFOAM Foundation's package `openfoam13`, version 20260624), its
density-based solver `shockFluid` on wedge meshes of the same grids,
with a two-stage time step and a gradient limiter built here
(`openfoam/`). It shares no code with bowshock's solver either. Its
set-up trials and its registration are below.

## Files

| File | What it is |
| --- | --- |
| `w6ref.py` | The tool: the capped-nose geometry written here from its definition (W6 README section 1); H grids for sharp noses and C grids for capped ones, nested (each level halves every spacing by sampling the same mappings); SU2's mesh and configuration; the registered settings (`SETTINGS`, `capped_spec`, `sharp_spec`); each level after the first started from the level below (`seed_restart`); the nose's pressure drag integrated here from SU2's surface pressures (trapezoid rule in r^2, on the base area); the change of the drag's distribution between levels (`dist_change`); the boundary checks |
| `judge.py` | The verdict, as registered below, from the committed records only |
| `ofref.py` | The OpenFOAM runner: the tool's grids as wedge meshes (`write_polymesh`), the case files (`write_case`), the level loop (`run_case`: each level from the one below by `mapFields` after a hash check, resumed from its last save after a deadline, the stall rule), the drag from the wall's faces and its changes between levels (`faces_drag`, `faces_changes`), the boundary checks, and the registered settings and runs (`REGISTERED`, `run_registered`, `run_level4`) |
| `ofjudge.py` | OpenFOAM's verdict, as its registration below says, from the committed records only (it reuses `judge.py`'s estimate and checks) |
| `ofqueue.sh` | OpenFOAM's registered runs in turn inside one two-hour window (`ofref.py case` for each; a finished run is not run again, a stopped one goes on from its last save) |
| `runs-of/` | OpenFOAM's registered runs, as they finish as they finish: per run and level `record.json` (with the level's start, seed, limit, builds and files' hashes), `monitor.csv` (the residual and drag every tenth iteration) and `wall.csv` (the wall's faces, their Cp and total pressure), each written when its level finishes; OpenFOAM's working files are not kept (`runs-of/.gitignore`) |
| `runs-of-K10/` | OpenFOAM's registered runs at K = 10, moved unchanged from `runs-of/` by Amendment 4 (the same three records per level); judged under K = 10 in the sections below, and not judged now |
| `openfoam/` | The solver module `shockFluidHeun` (`shockFluid` with Heun's two-stage step) and the gradient scheme `cellVenkatakrishnanGrad` (Venkatakrishnan's limiter with its smoothing term), with their build steps; `trials/` holds the set-up trials' scripts |
| `queue.sh` | SU2's cases in order inside one two-hour background window; a case goes on from its first unfinished level (each finished level keeps its record, `L*/record.json`, with the hashes of the case's spec and of the level's solution file, both checked before the next level starts from it; a level whose SU2 was killed keeps none), one process per case (a lock the tool and SU2 hold), and no level starts that the window could not see finish (a start condition only) |
| `trials-r2/` | Revision 2's trials (below): `trial.py` runs each candidate setting on the trial case and applies the trial rules; `runs/` holds the records, as `runs/` does for the registered cases. `w6ref.py` takes two optional settings for them (`grad`, `limiterIter`); without them it writes SU2's file byte for byte as before |
| `fitted/lane.sh` | The fitted solver's families that W6 left without nj = 80, run with W6's own runners on the lanes' frozen source (ae794e4) |
| `fitted/lanes-results.jsonl` | W6's lane records, copied unchanged from `claude/wip/w6-build` bf3c739 (`docs/research/w6-build/results/lanes/results.jsonl`, git blob 3bf6e11, SHA-256 `e5f218a9...`) |
| `geometry-check/` | This geometry against W6's own (`src/geometry/nose.ts` at `claude/wip/w6-build` bf3c739, SHA-256 `e738b187...`, run as it is by `w6geom.ts`): the tangent ogive and the Von Karman nose, 3, 4 and 5 calibers, r_n/R 0.03, 0.05, 0.10 and 0.15, 401 stations each. `compare.out`: the parent's length within 1.8e-14, the offset 5.7e-15, the tangent point 7.7e-16, the radius 4.0e-15 (calibers). `gridq.py`, `gridq.out`: every cell's area positive on five levels for three trial cases (the first C grid, since replaced: trial 2 below) |

## The tool's set-up trials (2026-11-21, before any registration)

Made to choose the settings, on a sharp cone (exact by Taylor-Maccoll)
and on one capped tangent ogive deliberately off W6's case list (4
calibers, r_n/R 0.08, Mach 2), whose fitted value nobody has computed, so
that no comparison with W6's solver was seen. Kept in the session's
scratchpad, summarised here:

1. Roe's scheme, adaptive CFL up to 100, on the first C grid (lines
   straight to a far parabola): diverged. Fixed CFL 1, first order:
   converged. The grid's lines near the cap were skewed (corner cosine up
   to 0.97 inside the shock layer).
2. The C grid rebuilt with lines along the wall's normals to an outer
   boundary at a + k s (polar about the cap): skew cosine 0.24 or less
   around the cap and in the shock layer. Sharp noses moved to an H grid.
   Each level now solved first order from the free stream, then second
   order restarted: converges to 1e-11 in 600 to 1,200 iterations.
3. The sharp cone at Mach 2 (9.46 deg; exact Cp 0.0955290, the tool's
   Taylor-Maccoll agreeing with the project's to 1.2e-10): the surface
   pressure converges pointwise (within 0.03% of exact from x = 1 back on
   the third level), but the integrated drag converges at about first
   order and lies 1.4% low there, nearly all of it in the last cells before
   the cone-cylinder corner, where the expansion smears upstream. A corner
   artefact: W6's noses meet the cylinder tangentially. Neither a larger
   limiter coefficient (1 for 0.05) nor clustering at the tip helped (the
   latter made it worse). The sharp cone is therefore a pointwise check,
   not a drag check.
4. Roe's scheme on the capped ogive: the stagnation region's pressure
   converged to about 1.55, 7% below the exact pitot value (1.6573) at
   Mach 2, on every level: a known failure of some flux schemes behind a
   strong, grid-aligned bow shock. HLLC on the same grid: 1.6545 (0.17%
   low) on the second level, its drag within 2.6e-6 of Roe's. AUSM+-up2
   and SLAU2 did not converge in 17,000 iterations. HLLC is the scheme.
5. HLLC on the capped ogive, levels 0 to 2 (64 x 32 to 256 x 128 cells;
   13 s, 85 s, 388 s on 4 threads; residuals to 1e-11; bow shock inside
   the domain, |Cp| on the outer boundary 2e-6 or less; outlet Mach 1.94
   or more): drag 0.0586772, 0.0587251, 0.0586856. The changes (+4.8e-5,
   -3.9e-5, about 0.08%) change sign, so the drag is not yet in the
   range where Richardson's estimate applies. The wall streamline carries
   a numerical error that shrinks slowly: its total pressure 2.4% below
   the pitot value and its total enthalpy 2% high on level 2 (2.5% to 3%
   and 2% to 2.5% on level 1), where in the exact flow both are the pitot
   values all along the wall. The stagnation vertex's Cp: 1.7177, 1.6545,
   1.6353 (exact 1.6573). Level 3: trial 8.

6. A level started from the converged level below (`seed_restart`: the
   grids nest, so each coarse vertex is a fine one and the vertices
   between take the means of their neighbours), second order from the
   start: level 1 of the capped ogive so gives the drag of level 1 from the
   free stream within 2.8e-12 (0.0587251015942 against 0.0587251015971),
   in about half the time. Every level after the first is so started.
7. The drag's parts on levels 0 to 2 of the same run: ahead of x = 0.3,
   0.0090072, 0.0091379, 0.0093128 (rising); behind it 0.0496700,
   0.0495872, 0.0493728 (falling). The total's small changes are partly
   these cancelling. The change of the wall's pressure integrated without
   cancellation (`dist_change`: the integral of |Cp_fine - Cp_coarse|
   d(r^2) / R^2 over the nose) is 5.8e-4 from level 0 to 1 and 3.1e-4
   from 1 to 2, about first order, spread along the nose (from 1 to 2:
   7.6e-5 on the cap, 3.8e-5 from its end to x = 0.1, 2.5e-5 to 0.3, 7.4e-5
   to 1, 3.5e-5 to 2, 4.7e-5 to 4). So an uncertainty taken from the
   total alone could be too small; the registration bounds it by this
   change as well.
8. Level 3 of the same run, started from level 2 (22 minutes on 2
   threads, residual 1e-11 in 1,708 iterations, the shock at 0.69 of the
   lines at most): drag 0.0586582, so 0.0587251, 0.0586856, 0.0586582 on
   levels 1 to 3, changes -3.9e-5 and -2.7e-5 (observed order 0.53). The
   stagnation vertex's Cp 1.6431 (0.86% below pitot; it turned back up).
   The distribution's change from level 2 to 3 is 1.95e-4 (ratio 0.64 to
   the one before): near the cap it fell fivefold (7.6e-5 to 1.5e-5), but
   from x = 0.6 to 2 the difference between levels 2 and 3 oscillates
   along the wall (wavelength about 0.25 to 0.3 calibers, amplitude up to
   8e-4 in Cp), waves between the bow shock and the wall that nearly cancel
   in the drag (their signed sum -1.9e-5) but count in full in the
   distribution's change. By R4 below this run's U_su2 is 3.4e-4, 0.58% of
   its drag (U_total alone would be 7.7e-5). Since a reference has to
   separate gaps of about 3% (the first march's) and the allowance below
   carries U_su2 in full, the limit for a reference is set at 1% of the
   drag, with level 4 as the fallback above it, rather than level 4 on
   every case (about eight times level 3's cost). (Superseded after the
   review: the regional measure, trial 9 and R4.) The drags of trials 5 to
   8 were integrated to the last vertex ahead of L, not to L (the bug the
   review found); on this grid that left out 1.6e-6 of the base area.
9. Mach 1.3 (an ogive of 4 calibers, r_n/R 0.10, off the list), levels 0
   to 2, the settings of the first form: the domain holds (the shock's
   reach 0.71, 0.71, 0.68; |Cp| on the outer boundary 5e-6, 1e-8, 2e-11;
   outlet Mach 1.27 to 1.25); drag 0.0619752, 0.0625085, 0.0624740; the
   vertex-level change 1.54e-3 and 9.67e-4 (ratio 0.63), spread along the
   whole nose, the aft part included (Cp at x = 3 moved from -0.02868 to
   -0.02975), while the signed change from level 1 to 2 is 3.4e-5; the
   stagnation vertex 6.3%, 2.4%, 1.0% above pitot. Summed over regions
   (doubling from the tangent point, then at most half a caliber: R4) the
   change is 1.10e-3 and 4.70e-4 (ratio 0.43), and on trial 8's Mach 2 run
   1.14e-4 and 5.94e-5 (ratio 0.52), so still counting trial 7's
   cancellation (its signed change 2.4e-7). Proposed to the reviewer, who
   accepted it on conditions (R4).
10. Mach 3 (the same nose): level 1 did not converge: 20,000 iterations,
   the residual between 1e-4.6 and 1e-6, the drag swinging by 6.3e-4 of
   its value over the last quarter (a limit cycle); level 2, started from
   it, converged to 1e-11 in 1,074 iterations.
11. The limiter on that level 1, restarted from level 0: Venkatakrishnan's
   coefficient 0.5 converges (3,038 iterations); Wang's variant (scaled by
   the solution's range) and coefficient 5 do not (the drag swinging by
   8.8e-4 and 2.4e-2 of its value).
12. Coefficient 0.5 on Mach 1.3, 2 and 3 (levels 0 to 2): every level 1 and
   2 converges (Mach 3's level 0 swings by 1.6e-4); the regional changes
   fall at ratios 0.41, 0.33, 0.30. The tool's integral, closed at L,
   against SU2's own axisymmetric force: 0.15% to 0.17% apart on level 1,
   a quarter of that on level 2, 7e-5 on trial 8's level 3 (the
   quadratures differ at second order). But the stagnation streamline:
   its total pressure, uniform along the axis between shock and wall, is
   at Mach 2 0.15% above pitot on level 1 and 2.5% below on level 2 (the
   stagnation vertex 3.1% below), growing with refinement; at Mach 3 1.4%
   below and at Mach 1.3 0.8% above on level 2. With coefficient 0.05
   (trial 8) it was 0.7% below on level 3. The deficit is confined near
   the axis: from r = 0.01 out the wall's Cp agrees within 0.4% between
   every setting and level (about 0.03% of the drag), and U_cap (R4)
   counts it about tenfold.
13. Coefficient 0.25 at Mach 2: levels 1 and 2 converge; the stagnation
   vertex 1.25% and 2.5% below pitot, also growing. So every coefficient
   tried leaves level 2's stagnation streamline 1.3% to 3.1% low, and 0.05
   the least, the only one seen to recover on level 3. The coefficient is
   0.05 (R3), most accurate at the stagnation point; its limit cycles
   (trial 10, 0.063% of the drag) are carried as an iterative error. At
   Mach 3, 0.25 stalls on level 1 too (the drag swinging by 4.7e-4 of its
   value), so another coefficient is no cure, and a case is never rerun
   with one (R3).

## Registration (2026-11-21, revised after its review the same day; before any check below and any W6 case runs on SU2)

Made after the set-up trials above, which ran on a sharp cone and on
capped tangent ogives off W6's case list, and before anything below
runs. Its first form (commit 65c8443a) was reviewed independently (the
review: next section) and revised to it, with the further set-up trials 9
to 13; the revision is re-reviewed before anything runs. Anything changed
after that is added as a dated note saying what changed and whether any
result had been seen. `judge.py` computes the verdict exactly as written
here; the settings are `SETTINGS`, `capped_spec` and `sharp_spec` in
`w6ref.py`, both as committed with this registration.

**R1. The quantity.** The nose's pressure drag coefficient on the base
area (cap included; the cylinder adds none), gamma 1.4, inviscid, zero
incidence: the integral of Cp d(r^2) / R^2 from the tip to the nose's
end, closed there at r = R (`wall_to`: Cp taken linearly in x between
the wall's vertices either side of x = L). W6's geometry (its section 1;
this tool's within 2e-14 of it), with two calibers of cylinder behind, as
W6's lanes.

**R2. The cases.** W6 section 3's, unchanged: for the tangent ogive and
for the Von Karman nose, the eight corners of 3 and 5 calibers, r_n/R
0.03 and 0.15, Mach 1.3 and 3, and the four interior points (5, 0.05,
2), (3, 0.15, 2), (5, 0.05, 1.3), (5, 0.05, 3): 24 cases.

**R3. SU2's runs.** For every run: HLLC, MUSCL with Venkatakrishnan's
limiter, coefficient 0.05 (trials 10 to 13), implicit Euler stepping, CFL
1 adapting up to 10, each level to an RMS density residual of 1e-11 in at
most 8,000 iterations (converged levels took 270 to 3,100). A level used
that stops at the limit instead counts only if its drag (SU2's force on
the base area) ranges over at most 0.1% of its value in its last quarter
of iterations and the means of its last two eighths differ by at most a
quarter of that range (a cycle, not a slow drift); that range is then its
iterative error, the levels' ranges are added to U_su2 and they make the
rates of R4 less favourable (Amendment 1, below, adds a second way for
such a level to count). Four
nested levels: level 0 (64 x 32 cells on a C grid) first order from the
free stream, then second order; levels 1, 2 and 3 (512 x 256) each
started from the level below (trial 6), and none otherwise (the tool
stops if the level below is missing). C grids for capped noses: along the
wall the first cell of level 0 a quarter of the tip radius (3 to 4 cells
on the cap there, 28 to 39 on level 3); the outer boundary at a + k s
from the wall, a = 4 times Billig's standoff (0.143 r_n exp(3.24 / M^2)),
k = 1.5 / sqrt(M^2 - 1). H grids for the sharp noses of the checks
(`sharp_spec`). The largest corner skew (cosine) is 0.86 to 0.87 on the
Mach 1.3 grids, 0.62 to 0.65 at Mach 2, 0.44 to 0.47 at Mach 3 (trial 2's
0.24 holds around the cap only). On each level used: |Cp| on the outer
boundary at most 1e-6; the bow shock's reach (the outermost vertex with
|Cp| above 1e-3, as a fraction of its grid line) at most 0.9; the least
Mach number on the outlet above 1; every cell's area positive; the tool's
drag within 0.5% of SU2's own axisymmetric force on the wall (CD on a
reference area of 1, over pi R^2) on level 1, a quarter of that on each
level after (the quadratures differ at second order, trial 12), except
on the sharp cone, which meets its cylinder at a corner where the two
differ on every level (V1(b) tests the integral there against the exact
drag). A case that fails the shock's or the
boundary's checks is run again in full with a and k (H grid: the outer
line's rise) times 1.25, at most twice, each rerun in the run's folder and
the earlier attempt kept beside it as `<run>.try1`, `.try2` (`judge.py`
accepts a widened run only with its earlier attempts, each failing those
checks); the tool never overwrites a run. Any other failure (a level used
that neither converges nor meets the iterative rule, the force check) has
no rerun: the case gives no reference.

**R4. SU2's value and uncertainty.** The value D is the drag on level 3.
From the drags D1, D2, D3 on levels 1 to 3, and the changes of the drag's
distribution between them (`changes`, on the finer level's segments, the
coarser level's Cp linear in r^2, both closed at x = L):
- from the total: e12 = D2 - D1, e23 = D3 - D2; with the levels'
  iterative ranges s1, s2, s3 (R3; zero where a level converged), a12 =
  |e12| - s1 - s2 and a23 = |e23| + s2 + s3; if e12 and e23 have the same
  sign and a23 < a12, p = log2(a12 / a23) and U_total = 1.25 a23 /
  (2^min(p, 2) - 1); otherwise U_total = 3 max(|e12| + s1 + s2, a23);
- from the distribution, by regions (trials 7 to 9; the review's
  conditions): the regions are [0, x0] with x0 the cap's tangent point (L
  / 128 on a sharp nose), then each next region's end twice the last end
  but at most half a caliber further, to L (`regions`); a segment belongs
  to the region holding its midpoint in x; V is the sum over regions of
  |the change of the drag integral in the region| (cancellation inside a
  region, none between regions; the cap is one region, so on it, and on
  the hemisphere of V5 whose whole nose is cap, only the vertex-level
  measure below sees cancellation). With V12 - s1 - s2 and V23 + s2 + s3,
  rho = their ratio; if rho < 1, U_dist = (V23 + s2 + s3) r / (1 - r)
  with r = max(rho, 0.5) (the rest of a geometric series, never taken
  faster than first order); otherwise no reference;
- the same change without any cancellation (the sum of every segment's
  |change|), taken the same way, must fall too: its ratio below 1, or no
  reference;
- the cap's term (the review's 1.3): U_cap = the larger of |Cp0 /
  Cp_pitot - 1| on the two finest levels used (it changes sign between
  levels, trial 8), times the cap's drag (the integral to the tangent
  point) on the finest, with Cp0 the stagnation vertex's;
- U_su2 = max(U_total, U_dist) + U_cap + the iterative errors of the
  levels used (R3; zero for a level that converged).
A case gives a reference if every level used converges and passes R3's
checks, V2 holds on its finest level used, both ratios are below 1, max(U_total,
U_dist) is at most 0.5% of D and U_su2 at most 1% of D. If it fails only
on the ratios or these limits, level 4 (1024 x 512, `w6ref.py level4`) is
run once from level 3 and R4 is applied to levels 2 to 4; level 4 is used
nowhere else (but in V4).

**R5. The checks,** before any W6 case runs. All must pass, or no W6 case
runs and the route goes back to the owner.
- V1, sharp cones (H grid), 3 calibers (9.46 deg), Mach 1.3 and 3: (a) on
  level 3, the wall's Cp at every vertex from x = L/3 to 0.8 L within 0.1%
  of the Taylor-Maccoll value (the tip's region and the corner's smearing,
  trial 3, outside that); (b) the drag up to the last vertex of level 1 at
  or ahead of 0.8 L (a vertex of every level), with R4 applied to it,
  within its U_su2 of the exact value (Taylor-Maccoll's Cp times r^2 /
  R^2 there), within R4's limits.
- V2, the stagnation point: on level 3 of every capped run, the
  stagnation vertex's Cp within 3% of the Rayleigh pitot value (a gross
  check of the bow shock's strength; its measured error is in U_su2
  through U_cap); run on the off-list capped ogive (4 calibers, r_n/R
  0.08) at Mach 1.3, 2 and 3, and on every W6 case as part of R4.
- V3, the tangent ogive of NACA TN 3716 (3 calibers, sharp, H grid), Mach
  1.98: the drag within its U_su2 (R4) of the method of characteristics'
  0.0988034 (0006, converged to 1e-7), within R4's limits.
- V4, R4 itself on capped noses (the review's condition (a)): level 4 of
  V2's runs at Mach 2 and 1.3. With D3, U(1 to 3), D4, U(2 to 4) and r the
  ratio R4 used on levels 1 to 3: |D4 - D3| at most (1 - r) times
  max(U_total, U_dist) from levels 1 to 3, and D4 +- U(2 to 4) inside D3
  +- U(1 to 3).
- V5, a blunt drag on the C grid (blocking only): the hemisphere-cylinder
  at Mach 2 and 3 against the project's fitted values (0006: 0.788934,
  band 0.023%; 0.849320, band 0.010%): R3's checks pass, both of R4's
  ratios are below 1, and the difference is within U_su2 plus that band;
  R4's 0.5% and 1% limits are not applied
  (on a hemisphere U_cap is the stagnation error times the whole drag).
  The difference against the grid part alone is reported too, a measure
  of how much U_cap over-counts. Agreement licenses nothing; a
  disagreement stops the route.
V1(b) and V3 test R4 on sharp flows on H grids; V4 and V5 on capped
flows on C grids. Both solvers capture the embedded shock with
finite-volume HLLC schemes: different codes, grids and limiters, a
similar method; the checks with exact answers above have no embedded
shock.

**R6. The fitted solver's side.** W6 section 3, as W6's
`analysis/references.mjs` computes it, with the review's changes: the
drags on nj = 20, 40 and 80, every grid converged and passing the page's
checks; if the three are monotone, p from them capped at 2 (not finite:
2), D_proc = T80 - (T40 - T80) / (2^p - 1), U_proc = 1.25 |T40 - T80| /
(2^p - 1); if not monotone, the page's rule for oscillation: D_proc =
T80, U_proc the range of the three; an order finite and not above 0 gives
no reference. The eleven families W6 left without nj = 80, and the
hold-out's four (R7), are fitted by W6's own runners on the lanes'
frozen source (`fitted/lane.sh`), started on 2026-11-21 under W6 section
3's own registration (2026-10-26), which fixes how they run; they see
nothing of SU2. Their nj = 20 and 40 refits must reproduce the lanes'
drags within 1e-9 of their value (so far they do to every digit:
0.091072746574589664, 0.090914484667827256, 0.072716489695764344,
0.072594667719958761). **The departure, accepted by the review:** the
3-caliber ogive at 0.15, Mach 1.3, whose nj = 80 fit oscillated within
0.100929446 to 0.100929543 (about 1e-6 of its drag) from 6,000 to 28,000
iterations (W6 section 4), is counted with that whole range added to its
U_proc and to its miss (R7), only from the lanes' own record and only if
that record's drag lies in the range; it is named in the verdict, and if
it sets the largest miss or disagrees the allowance is given without it
too. The page keeps refusing any fit that does not settle.

**R7. The comparison and the allowance.** For each case with both:
delta = D_proc - D_su2.
- Agreement, reported for every case: |delta| <= U_proc + U_su2. A case
  that disagrees counts like any other (its miss sets the allowance), and
  the label says how many disagree.
- The miss, against the far end of SU2's interval: m = (|delta| + U_su2 +
  the oscillation's range, R6) / D_su2.
- The allowance (W6 section 3's rule): A = twice the largest m over every
  case of both shapes, rounded up at two significant figures, and for each
  shape at least its sharp nose's allowance (7e-5 for the ogive, 8e-4 for
  the Von Karman nose). It applies to capped noses only. The factor 2 is
  a convention; the hold-out below measures it.
- Each case's band, D_proc +- (U_proc + A D_proc), contains SU2's
  interval by construction unless D_proc is under half of D_su2: reported
  as a consistency check, not a test.
- Rounded tips are served only if A is at most 2% of the drag; above that
  the owner decides, with the numbers (W6 section 11 (c)).
- The hold-out, after the verdict, off W6's list: the ogive of 4 calibers,
  r_n/R 0.08, at Mach 1.3, 2 and 3 (SU2 from V2's runs, R4 as for any
  case) and the Von Karman nose of 4 calibers, 0.08, at Mach 1.3 and 2
  (their own SU2 runs, `runs/H-vk4rn0.08M1.3` and `M2`); each fitted by
  R6. Each band with A must contain SU2's interval; if one does not, or a
  hold-out case gives no reference on either side, that shape goes to the
  owner.

**R8. The served region.** For each shape, the outline (convex hull) in
calibers, r_n/R and Mach of the cases that give a reference on both
sides; a hull with no extent in one of the three serves nothing; tips
below r_n/R 0.03 stay refused. If any of the shape's registered cases
that does not give a reference on both sides lies inside or on that
outline, the shape is not served (the hardest cases are the likeliest to
drop out). Outside it a capped nose is refused with the reason. The label
says: the model's own error (inviscid against measured) is not in the
band, as for every nose without a measured box; the allowance was set
from the fitted solver's three-grid extrapolations (nj = 20 to 80) while
the page serves four or five grids, whose bands on capped noses no
reference has checked (W6 section 3's nj = 160 families are not run
here); and how many cases disagree.

**R9. The order.** (1) This revision reviewed again, by the same
reviewer (done: the re-review below, its changes made); (2) V1 to V5; (3)
the 24 cases on SU2 and the hold-out's Von Karman runs; the fitted
families (running); (4) `judge.py`'s verdict,
recorded with every case and the hold-out, then reviewed; (5) only if it
serves: W6's geometry and capped families brought to the main line, the
page's tip-radius input (0014 P4), the refusal lifted inside the outline,
the label, the refusal audit run again, each reviewed.

### Amendment 1 (2026-11-21, after V5 at Mach 2's level 2; the owner's decision)

Made after a result, and said so. V5 at Mach 2's level 2 stopped at
8,000 iterations with an RMS density residual of 1.03e-11 against the
target 1e-11. Its drag ranged over 3.4e-9 of its value in the last
quarter, but the means of its last two eighths differ by 0.48 of that
range against R3's 0.25 (the checks, below). The drift is real, not
round-off: the means of its eight eighths change by 1.77e-8, 7.43e-9,
3.07e-9, 1.27e-9 over the last four, each 0.420, 0.413, 0.413 of the one
before, while the residual falls by 0.412 per 1,000 iterations. It is the slow drift
R3's test was written to catch, decaying with the residual, and the
geometric remainder puts the level within about 1e-9 of its drag of its
limit. R3's test is relative to the range with no floor, so it refuses a
drift this small. The owner chose to amend the rule, reviewed before use,
rather than stop the route or rerun the case. When it was made, V5 at
Mach 2's level 3 and V5 at Mach 3, V2, V4 and every W6 case had not run;
V3 and V1 had passed without it (every one of their levels converged on
its residual), and it changes neither.

The rule, applied to every level of every run: a level used that stops
at its limit and fails R3's rule also counts if
- its drag's range over its last quarter and the difference of the means
  of its last two eighths are each at most 1e-8 of its drag;
- its RMS density residual is at most 1e-10, a decade from the target;
- the drift is not growing: the difference of the last two eighths' means
  is at most that of the two eighths before them, read from the level's
  committed `history.csv` (whose last two eighths must be the record's).
Its iterative error is then the range plus 8,000 times that difference:
an eighth's drift (1,000 iterations) going on, undecayed, for a thousand
more runs of 8,000 iterations. It is a bound for a drift that does not
grow, which the third condition asks; at the floor it is at most 8e-5 of
the drag, a sixtieth of R4's 0.5%. On V5 at Mach 2's level 2 it is
1.29e-5 of the drag, against a geometric remainder (the drift's own
decay, 0.413 per eighth, summed) of 9e-10, 1.1e-9 of the drag. It stands
in R4's rates and in U_su2 as R3's range does (`judge.py`, `SETTLED`). A
level that meets R3's own rule keeps R3's error. Because a larger U_su2
makes a check easier to pass, every check that compares with U_su2 (V1,
V3, V4, V5) passes only if it passes both with the charge and with such
levels charged only their range, and both are reported (`both_ways`);
R7 keeps the full charge.

**Its review** (2026-11-21, independent, given the code and the data):
PASS WITH CHANGES. Required, all made: the residual condition; the
not-growing condition from the committed history; the checks not to pass
on the charge; the reason above corrected (the first form called the
drift round-off); each level's record tied to the case's spec (below).
Optional, made: no record for a level whose SU2 was killed by a signal;
a lock held by the tool and SU2 for the case's folder; the level below's
solution file checked against the hash in its record before seeding; the
charge stated as a bound for a non-growing drift, with the remainder
beside it; the level budget stated as a start condition only; V5 at Mach
2's stagnation deficit recorded before its level 3 finished (the checks,
below). Declined: scaling the floor by SU2's force rather than the tool's
drag (R3's own branch uses the tool's; the two differ by 2.3e-4 of the
drag on this level, which moves the floor by that fraction). The
review found the resumption itself sound, and the three recovered
records bit-identical with everything derivable from their files. The
changes went back to the same reviewer: **confirmed** (2026-11-21), every
required change doing what was asked, `judge.py --checks-only` reproducing
V1 and V3 exactly with and without the charge, and nothing in the main
path broken. Amendment 1 is in force from then.

## The review of the first form (2026-11-21)

An independent review (Fable, given the code and the text, not the
author's conclusions) of commit 65c8443a: **PASS WITH CHANGES**, nothing
to run until its required changes are in. What it found, and what was
done:

1. _The drag integral stopped short of the base_ (blocking, a bug):
   `nose_drag` and `dist_change` kept the wall's vertices up to x = L and
   so ended at the last one ahead of L; no vertex lies at L on the C grids
   (spaced in arc length), so up to 2.3% of the base area was left out on
   level 0, 0.46% on level 1 and 0.07% on level 3 of some registered
   grids (the trials' grids happened to leave out about 2e-6). It biased
   D and inflated e12, shrinking U_total. Fixed (`wall_to`), and the
   tool's drag is now checked against SU2's own force on every level.
2. _The cap's measured stagnation error was not in U_su2._ Added (U_cap).
3. _Nothing tested R4 on a capped flow._ Added V4 (level 4 on two capped
   runs) and V5 (the hemisphere-cylinder).
4. _The regional measure_ (proposed in an addendum after trial 9):
   accepted on conditions, all adopted: the vertex-level ratio stays a
   gate, the regions are fixed in the tool for sharp noses too, regions
   are at most half a caliber, the grid part's limit is 0.5% and U_su2's
   1%.
5. _A failed case inside the served outline was served._ R8 now stops the
   shape.
6. _judge.py_: it took one run of each check as all of them, judged the
   cases when the checks failed, gave no single decision, did not check
   each run's spec against the registered one, used level 4 whenever it
   existed, took R6's departure as a run-time switch and left the
   oscillation out of the miss. All fixed.
7. _A hold-out for the allowance's factor 2:_ added (R7).
8. _The three-grid caveat_ on the label: added (R8).
9. Smaller: the cap's cell counts and the skew at Mach 1.3 corrected;
   minArea and the seeded start checked; no silent defaults in the
   configuration; runs never overwritten; the refits' tolerance; the
   oscillatory rule for a non-monotone fitted triple; the containment
   check relabelled.

Not adopted: tightening V2 to 1.5% (its error now enters U_su2 in full
through U_cap, so V2 stays a gross check); W6's nj = 160 families (15 to
50 CPU hours each; the caveat stands on the label instead).

## The re-review of the revision (2026-11-21)

The same reviewer, of commit 3a93703d: **PASS WITH CHANGES**, five
required, all made before anything ran: (1) the force check exempts the
sharp cone (its corner); (2) V5 is judged as its text says, without R4's
limits; (3) the iterative rule gained the drift guard and the
least-favourable rates; (4) U_cap takes the larger stagnation error of the
two finest levels; (5) a rerun is accepted only with its earlier attempt
kept and failing the registered trigger, and reruns with another limiter
coefficient were removed altogether (V2, V4 and V5 never ran at one, and
trial 13 shows another coefficient does not cure the cycles). Optional,
done: the order's guard against equal coarse drags, V1's failures given
as failures, a Von Karman hold-out at Mach 1.3, each case's settings in
the verdict, R7's word on a hold-out without a reference, and R4's notes
on the cap as one region and on the finest level used.
Its confirmation of those changes found one more hole, fixed: with R4's
limits off for V5, a ratio of 1 or more made U_su2 infinite and V5 would
pass any difference; V5 now needs both ratios below 1. A level is now
taken as converged on its residual alone, before the iteration count.

## The checks (R5), as they finish

Judged by `judge.py`'s functions, exactly as registered:

| Check | Value | Exact | Error | U_su2 | Error / U | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| V3, TN 3716 ogive, Mach 1.98 | 0.0988785 | 0.0988034 | +7.5e-5 (+0.076%) | 2.5e-4 (0.25%) | 0.30 | pass |
| V1(b), cone to 0.8 L, Mach 1.3 | 0.0754283 | 0.0754683 | -4.0e-5 | 1.06e-4 (0.14%) | 0.38 | pass |
| V1(b), cone to 0.8 L, Mach 3 | 0.0474205 | 0.0474416 | -2.1e-5 | 3.5e-5 (0.07%) | 0.60 | pass |
| V5, hemisphere-cylinder, Mach 2 | 0.7896048 | 0.788934 (fitted) | +6.7e-4 (+0.085%) | 0.0513 (6.5%) | 0.013 | **fail**: the vertex-level change grows (ratio 1.81) |

V1(a): the worst wall vertex from L/3 to 0.8 L is 4.5e-4 (Mach 1.3) and
4.2e-4 (Mach 3) from Taylor-Maccoll, against 1e-3: pass. V3's drags on
levels 1 to 3 are 0.0988049, 0.0988886, 0.0988785 (not monotone, so
U_total = 3 times the larger change); the cones' converge at orders 1.75
and 1.43. Still to come: V5 (hemisphere, Mach 3), V2 (the capped
ogive, Mach 1.3, 2, 3) and V4 (level 4 of two of them). V5 at Mach 2
failed (below), so by R5 no W6 case runs.

V5 at Mach 2 fails R3 on level 2, before its level 3 has finished. Level 1
converged (residual 1e-11 in 4,427 iterations). Level 2 stopped at the
8,000-iteration limit with an RMS density residual of 1.03e-11 (the
registered target is 1e-11), so R3's iterative rule decides it: its drag
ranged over 2.7e-9 (3.4e-9 of its value) in the last quarter, well inside
0.1%, but the means of the last two eighths differ by 1.27e-9, 0.48 of the
range, against the registered 0.25. The level does not count, so V5 at
Mach 2 fails "R3's checks pass" and, by R5, no W6 case runs and the route
goes back to the owner. The drift is real and decaying with the
residual (0.413 per 1,000 iterations), about 1e-9 of the drag from its
limit, a millionth of R4's 0.5% grid limit; R3's test is relative to the
range with no floor. Under R3 as registered the route stops here; the
owner chose Amendment 1 (above), reviewed, which counts the level with an
iterative error of 1.29e-5 of its drag. The case's level 3 then runs on
from level 2 as it would have (levels 0 to 2 are not run again; their
records, printed when they finished, match their files on disk exactly).

Recorded before V5 at Mach 2's level 3 finished (the review's point 12):
its stagnation vertex's Cp is 1.6059, 1.5717 and 1.5583 on levels 0 to 2
against Rayleigh's pitot value 1.6573, that is 3.1%, 5.2% and 6.0% low,
growing with refinement; near the axis the wall sits at 1.54 to 1.56. V2's
3% test applies to every capped run on its finest level used and is one
of V5's hard checks (`su2_case`), so unless level 3 comes back to within
3% (Cp at least 1.6076), V5 at Mach 2 fails on it, whatever Amendment 1
says, and by R5 the route goes back to the owner. Were it to pass, U_cap
on the hemisphere (whose whole nose is cap) would be about 6% of the drag
and the agreement within U_su2 would say little; the difference against
the grid part alone is the informative number.

V5 at Mach 2's level 3 (512 x 256, 6,139 s) did not converge. Its RMS
density residual fell to about 1e-6 by iteration 1,500; from iteration
3,000 to the 8,000-iteration limit it cycled between 1e-6.5 and 1e-7.7
(the target is 1e-11). Its
drag ranged over 1.44e-4 (1.8e-4 of its value) in the last quarter, with
the means of the last two eighths 9.9e-7 apart, so R3 counts the level
and charges that range. Amendment 1 plays no part: only level 2 needed
it, and with or without its charge the verdict is the same. Near the
axis the wall's pressure moved by up to 0.10 in Cp from level 2 (r/R
below 0.2), and the stagnation vertex went from 6.0% below the pitot
value to 2.5% above it (1.6988 against 1.6573). In steady inviscid flow
that vertex sits at the pitot value exactly, so level 3's final state is
not a steady solution there. V2's 3% test passes on it, by overshooting.

R5 then decides V5 at Mach 2. The registered measure of the pointwise
change of the wall's drag distribution (no cancellation) was 5.21e-3 from
level 1 to 2 and 9.24e-3 from level 2 to 3: a ratio of 1.81, where both
of R4's ratios must be below 1. The regional ratio is 0.20. **V5 at Mach
2 fails, and by R5 no W6 case runs and the route goes back to the
owner.** Its drag, 0.789605, is 0.085% from the fitted solver's 0.788934:
the drag itself agrees, but the agreement licenses nothing (R5), and the
grid sequence does not show the convergence R4 needs to measure SU2's
error on a blunt cap. U_su2 would be 0.0513 (6.5% of the drag), almost
all of it U_cap (0.0472). Of the pointwise change from level 2 to 3, 26%
is at r/R below 0.2 and 35% at r/R 0.7 to 0.9. Level 3 ran under the
tool as it was before records carried hashes; its record matches the
case's result exactly, and its two hashes were added from its files, as
for levels 0 to 2.

## Revision 2: the trials for a fix (2026-11-21, after V5 at Mach 2 failed; the owner's decision)

Written down, and committed, before any of these runs. The owner chose to
look for a setting that removes the failure, rather than stop the route.
Nothing below changes a check, a limit or a rule: whatever setting is
chosen is registered as revision 2, reviewed independently, and then every
check (V1 to V5) runs again from the start under it, in a fresh folder,
the first runs kept as they are. No candidate runs on a check case or a W6
case, and no fitted value is looked at.

What failed. On V5 at Mach 2 the error starts at the bow shock on the
axis: the total pressure just behind it is 4.8% low on level 2 and 2.3%
high on level 3, and is carried unchanged along the axis to the nose (the
stagnation vertex reads it). Off the axis, in the subsonic region behind
the shock, total pressure below the pitot value (which no streamline
can have) reaches 6.2% low on level 2 and 2.4% on level 3. Trials 4 and 11 to 13 already
tried Roe's scheme (7% low), AUSM+-up2 and SLAU2 (no convergence) and
Venkatakrishnan's coefficients 0.25, 0.5 and 5 and Wang's variant; every
one left the stagnation streamline wrong and growing with refinement.

The trial case T: the hemisphere-cylinder of V5 at Mach 2.5, on the grids
the registration builds for it (`capped_spec`), levels and iteration
limits as registered. The candidates (`trials-r2/trial.py`), each
changing only the flux scheme, the limiter or the gradients:

| | Setting |
| --- | --- |
| S0 | the registered one (HLLC, Venkatakrishnan 0.05, weighted least-squares gradients): the control |
| S1 | HLLC, Van Albada's limiter (SU2's edge form) |
| S2 | HLLC, Venkatakrishnan 0.05, Green-Gauss gradients |
| S3 | HLLC, Nishikawa's R3 limiter (coefficient 0.05) |
| S4 | HLLC, Venkatakrishnan 0.05, the limiter frozen after 2,000 iterations of each run |
| S5 | JST (central, its own dissipation, no limiter) |
| S6 | modified Steger-Warming flux splitting, Venkatakrishnan 0.05 |

The screen, on levels 0 to 2 of every candidate: each level converges to
SU2's residual target (1e-11) within its limit, with no rule for a level
stopped at the limit; R3's other checks on levels 1 and 2; the stagnation
vertex within 3% of the pitot value on level 2 and its error no larger
than on level 1; the vertex-level change from level 1 to 2 smaller than
from 0 to 1.

Level 3 runs for the control if it passes the screen, and for at most two
other candidates that pass it, those with the smallest stagnation error
on level 2. Level 3 passes if it converges to 1e-11 within 8,000
iterations; R3's other checks hold; the stagnation vertex is within 3%
and its error no larger than on level 2; and both of R4's ratios on
levels 1 to 3 are below 1, with R4's hard checks passing (its 0.5% and 1%
limits not applied, as for V5).

The choice: of the candidates other than the control that pass level 3,
the one with the smallest U_su2 (R4 on levels 1 to 3). If none passes, or
the control passes level 3 too (so T could not tell a fix from the
registered setting), the route goes back to the owner.

### The trials, as they finish

Corrections, made before the candidate concerned had a result: S5 as
first written ran JST with MUSCL on, which SU2 refuses for a central
scheme (level 0's second stage stopped on that error at once). It is now
MUSCL off, and the tool gives a central scheme the same second stage on
level 0 as the others (`w6ref.CENTRAL`; nothing changes for any other
setting). The first attempt is kept as `trials-r2/runs/S5.try1`.

Every candidate so far fails R3's outer-boundary check on level 1 of T
(|Cp| there 3.8e-6 to 8.7e-5, against 1e-6; level 2 passes it): T's
domain at Mach 2.5, not the setting. R3's remedy is a rerun with the
outer boundary widened (a and k times 1.25), and that is applied here: a
candidate that fails the screen on nothing else is rerun so, as R3 says,
before it is judged.

| | Level 0, 1, 2 residual reached | Stagnation error, levels 0, 1, 2 | Vertex-level ratio | Screen |
| --- | --- | --- | --- | --- |
| S0 | 1e-4.6 (limit), 1e-11, 1e-10.5 (limit) | -3.0%, -4.5%, -5.4% | 0.58 | fail: levels 0 and 2 not converged; stagnation beyond 3% and growing |
| S1 | 1e-11, 1e-11, 1e-9.5 (limit) | -1.2%, +0.7%, -1.9% | 0.30 | fail: level 2 not converged; stagnation error growing |
| S3 | 1e-11, 1e-11, 1e-5.6 (limit) | -3.6%, -5.5%, -5.9% | 0.74 | fail: level 2 not converged; stagnation beyond 3% and growing |
| S2 | 1e-4.7 (limit), 1e-11, 1e-10.6 (limit) | -3.1%, -4.5%, -5.4% | 0.55 | fail: as the control (levels 0 and 2 not converged; stagnation beyond 3% and growing) |
| S5 | 1e-11, 1e-11, 1e-11 (38, 1,333 and 1,813 iterations) | +7.2%, +5.7%, +4.7% | 0.35 | fail: stagnation beyond 3% on level 2 (falling, by about a fifth a level); its wider shock also fails R3's boundary checks on levels 1 and 2 (it reaches the outer boundary: \|Cp\| 1.1e-3 and 2.4e-5 there) |
| S4 | 1e-11, 1e-11, 1e-10.95 (limit) | -3.1%, -4.5%, -5.4% | 0.59 | fail: level 2 not converged; stagnation beyond 3% and growing |
| S6 | SU2 diverged (NaN) in level 0's second stage | | | fail |

**No candidate passes the screen.** None runs level 3, nothing is chosen
(`trial.py judge`: `chosen` null), and by the rule above the route goes
back to the owner. With every upwind scheme and limiter tried, here and in
trials 4 and 11 to 13, SU2's axisymmetric solution leaves the total
pressure on the stagnation streamline wrong. With Venkatakrishnan-type
limiting (S0, S2, S3, S4) the error grows with refinement, to 5.4% low on
level 2. Van Albada's limiter (S1) keeps it within 2%, but its level 2
does not converge and the error still grows. JST (S5) converges on every
level, but its error is 4.7% high on level 2, falling by about a fifth a
level. The drag moves less: on level 2 the candidates lie between
0.827213 (S5) and 0.831601 (S1), 0.53% apart (0.27% without S5). That
spread between schemes on one grid is as large as R4's whole 0.5% grid
limit.

The control fails the screen, as V5 at Mach 2 failed: T shows the same
fault.

## The second solver: OpenFOAM's set-up trials (2026-11-22 and 23, before any registration)

OpenFOAM 13 (`openfoam13` 20260624), its density-based solver
`shockFluid` (the Kurganov-Tadmor central-upwind flux, local time
stepping), inviscid (viscosity 0), on wedge meshes of the tool's own
grids (`ofref.py`: the 2D grid turned by +-2.5 degrees about the axis,
the cells against the axis prisms with no face on it, so no source term
in 1/r; OpenFOAM's `checkMesh` passes the C and the H grids; not, as
V1 found, the cone's H grid at Mach 1.3: Amendment 2).
Non-dimensional as OpenFOAM's tutorials (p = 1, T = 1, speed of sound 1).
Per iteration, from OpenFOAM's own function objects (it refuses compiled
code when run as root): the RMS over cells of d(rho)/dt under the local
time step, and the drag (the wall's pressure force along x, from
(p - 1) x-hat against the wall's area vectors). Items 1 to 9 are on T,
the hemisphere at Mach 2.5, which is no check case; the later items name
their cases (the sharp cone at Mach 2, the capped ogive of 4 calibers at
r_n/R 0.10 at Mach 1.3 and 3, both on no list, and from item 16 V5's
hemisphere at Mach 2 and 3 on levels 0 to 2).

1. OpenFOAM's usual settings (van Leer reconstruction, Courant number
   0.5): level 0's drag settles within 1.9e-4 but its residual stops at
   1e-0.26. Run time-accurately (one global time step) the same: a
   periodic swing (period 0.085) in the supersonic flow behind the
   shoulder, density 1.5% to 3% there, the subsonic nose region still
   (3e-5). Not the outer boundary (widened 1.56 and 2.44 times: no
   change), not the step (Courant 0.2 and 0.1, van Albada's limiter, the
   Tadmor flux: no change). First-order reconstruction converges to
   1e-11.5 in 9,000 iterations. The cause: OpenFOAM's limited
   reconstructions blend to linear interpolation in smooth flow, where
   the face states then agree and the flux adds no dissipation; with the
   forward-Euler step that is unstable, and the limiter caps the growth.
2. Upwind-biased second order (`linearUpwind` from limited cell
   gradients: minmod, Venkatakrishnan, cubic): level 0's drag steadies to
   1e-6 to 3e-7; the residual still stops near 1e-0.9 (a slow, odd-even
   swing in the shock layer behind the hemisphere-cylinder junction; the
   wall barely moves). Two outer passes a step (a two-stage scheme,
   stable on the imaginary axis): no change on level 0. Unlimited
   gradients diverge at once.
3. Levels 0 to 2 (Venkatakrishnan's gradient limiter, each level started
   from the one below by `mapFields`): **the stagnation region converges
   as SU2's did not.** The wall's first cell (half a cell from the
   stagnation point) -0.38%, -0.02%, +0.17% from the pitot value; the
   total pressure along the axis next to the wall +0.70%, +0.28%,
   +0.22%, at mid-gap +1.16%, +0.75%, +0.47%, all falling with
   refinement (SU2's control on the same levels: -3.0%, -4.5%, -5.4%).
   The drag 0.8287583 and 0.8269291 on levels 0 and 1 (steady to 3e-7 and
   3e-8); level 2 is not steady: its drag wanders between 0.822 and 0.832,
   the motion almost all (97%) on the cylinder near the outlet (x 2.3 to
   2.4), density changing by order 1 an iteration there.
4. The drag's scale (found here, before any use): a wall face of the
   wedge is flat, so its area along x is (r2^2 - r1^2) sin(2a)/2 where the
   body's ring is pi (r2^2 - r1^2). The body's drag is the wedge's times
   2 pi / sin(2a) (72.0915 at a = 2.5 degrees), not 360 / 2a (72), which
   is 0.127% less; checked on the mesh (its wall faces' area along x so
   scaled is pi R^2 to 4e-16). The drags in item 3 were taken the old way;
   times 1.00127 they are 0.8298113 and 0.8279797.
5. Level 2's swing is the forward-Euler step's: two outer passes a step
   (each restarts from the step's start with the latest fluxes, so the
   update is y - dt R(y - dt R(y)), amplification 1 + z + z^2: stable on
   the imaginary axis for |z| < 1, but only down to z = -1 on the real
   axis, so the Courant number goes to 0.3; at 0.5 it failed in 12
   iterations). Level 2 so, from level 1: its drag steady to 6.8e-9 of
   its value from about iteration 6,000 (0.8285365), the residual still
   stopping at 1e-1.78 (a swing inside, not on the wall). The stagnation
   region as with one pass (+0.16%, +0.22%). Drags on levels 0 to 2:
   0.8298113, 0.8279797, 0.8285365 (changes -1.83e-3, +5.57e-4; levels 0
   and 1 with one pass at Courant 0.5).
6. The wall's measures on faces (`ofref.wall_faces`, `faces_drag`,
   `faces_changes`, `boundary_check`): the drag as the sum of each face's
   Cp times its d(r^2)/R^2 equals OpenFOAM's own force on level 2 to 8
   digits. On T's levels 0 to 2 the change of the drag's distribution is
   7.55e-3 then 1.63e-3 face by face (ratio 0.22) and 1.84e-3 then
   5.55e-4 by region (ratio 0.30); SU2's control on the same levels:
   0.58 face by face, with its stagnation point failing. |Cp| in the
   cells against the outer boundary 4e-10 or less, the shock's reach 0.88
   at most, the outlet's Mach number 2.14 or more.
7. Level 3 with the two-pass step, from level 2: it failed at iteration
   76 (negative temperature), the state at 75 showing it growing over a
   few iterations in cells on the hemisphere at about 51 degrees (x 0.17,
   r 0.39), just off the wall. The two-pass step is not a combination of
   forward-Euler steps, so it does not keep the states positive as one
   forward-Euler step with limited reconstruction does; started from a
   level 2 field interpolated onto level 3 it overshot. Next: one pass at
   a Courant number of 0.2 (the long-wave growth of item 1 scales with its
   square).
8. One pass at Courant 0.2, level 2 from level 1: its drag 0.82853652,
   steady to 5.7e-9, the same to 8 digits as with the two-pass step (the
   steady discrete solution does not depend on how it is reached); the
   residual stops near 1e-0.77, the swing inside again, not on the wall.
9. The wedge's angle: level 1 at half-angles 2.5 and 0.5 degrees (points
   at (r cos a, +-r sin a)): drags 0.82797962 and about 0.82841 (the
   second still settling, within 1e-5), 0.05% apart. The cause is
   geometric: each flat face then sits r (1 - cos a) inside its radius and
   tilts, an error of order a^2. With the points on the planes z = +-y tan a
   at y = r instead, every face's width is 2 tan a times its distance from
   the axis, so every area, volume and the sides' pressure force are
   exactly those of the axisymmetric finite volume for an angle of 2 tan a
   (the drag's factor pi / tan a; checked on the mesh to 1e-16). Item 4's
   factor is superseded. Level 1 so at 2.5 degrees (one pass, Courant
   0.2): 0.82841486, where the old placement gave 0.82797962 at 2.5 and
   about 0.82841 at 0.5 degrees. With the new placement at 0.5 degrees
   (90,000 iterations, the thinner wedge's smaller local step):
   0.82840698, settling by 1e-8 a 5,000 iterations. The two angles now
   differ by 9.5e-6 of the drag (from 5.3e-4 with the old placement), the
   stagnation cell the same to 5 digits (Cp 1.71799, axis total pressure
   1.00173 of pitot). The half-angle stays 2.5 degrees.
10. The sharp cone at Mach 2 on the H grid (the old placement): level 0
   converges to a residual of 1e-6.96, levels 1 and 2 stop near 1e-2.4 and
   1e-1.8 with their drags steady to 2.7e-6 and 1.1e-5 (from the wall's
   faces: 0.0947050, 0.0949138, 0.0949438; level 2's 0.0947632 first given
   here had been read with the corrected wedge's factor, cos^2 a too
   small). The wall's Cp from L/3 to 0.8 L against Taylor-Maccoll
   (0.0955290), as fractions of it: worst face 6.7e-4, 1.1e-3, 1.7e-3 on
   levels 0 to 2, mean +1.9e-4, -8.4e-4, -1.3e-3: growing, where V1 asks
   1e-3 on level 3 and SU2 gave 4.5e-4. The old placement's error is of
   order a^2 (2e-3), so the cone was run again on the corrected wedge:
   level 0 converges (residual 1e-6.94), level 1's drag steady to 2.6e-6;
   their worst faces 2.2e-3 and 8.1e-4 of the exact value, means +1.7e-3
   and +6.7e-4: now falling with refinement (ratio 0.37). Level 2 (40,000
   iterations, residual 1e-1.85, drag 0.0950884 within 1.1e-5 over its
   last quarter): worst face 9.9e-4, mean +2.5e-4. But level 2's wall is
   not steady: from one saved state to the next (5,000 iterations) a wave
   of about 1e-3 of Cp, some ten faces long, moves along the wall, where
   level 1's wall changes by 1e-4 between saves and level 0 converges.
   Its worst face is the wave's crest, so V1(a), 0.1% at every vertex of
   level 3, would be decided by the unsteadiness, not by the grid.
11. The capped ogive of 4 calibers, r_n/R 0.10, at Mach 1.3 (off every
   list; SU2's trial 9): level 0's drag not steady (range 1e-3 of it, the
   residual 1e-3.8), level 1 converged (residual 1e-7.35, drag 0.0625783
   steady to 7.7e-7). Its stagnation cell +1.28% and +0.77% from pitot on
   levels 0 and 1 (SU2: +6.3%, +2.4%, +1.0% on levels 0 to 2). Level 2:
   converged (residual 1e-4.1, drag 0.0623504 steady to 3.4e-8); the
   stagnation cell +0.43%; the axis's total pressure next to the wall
   +6.3%, +1.85%, +0.59% on levels 0 to 2, at mid-gap +2.8%, +2.2%, +1.4%:
   all falling. Drags on levels 1 and 2: 0.0625783, 0.0623504 (SU2's
   0.0625085, 0.0624740). (Its levels on the corrected wedge.)
12. T's level 3 (the old placement), single pass, Courant 0.2, from level
   2: no failure; after 9,949 iterations its drag still moves by about
   2e-5 (0.82906 to 0.82910), the residual near 1e0.3; about 70
   iterations a minute on 2 processes beside other runs, four times
   slower a cell than level 0. The monitors (eight function objects, six
   of them whole-field operations) now run every tenth iteration.
   At 19,000 iterations its drag (from the wall's faces) 0.82906, swinging
   within 8e-5 over the last 5,000; the residual still near 1e0.3. The
   stagnation region is still settling: the wall's first cell +0.61%,
   +0.29%, +0.23% from pitot at iterations 5,000, 10,000 and 15,000, the
   axis's total pressure next to the wall +0.56%, +0.28%, +0.22%. Level 2
   had settled by 20,000 (+0.162% and +0.218% from then to 30,000, to 3
   digits). Measured on the levels as they stand (level 3 at 15,000): the
   drag's change between levels 1 and 2 is +5.55e-4, between levels 2 and
   3 +5.20e-4, nearly all of the latter between 10 and 40 degrees from
   the axis, where level 3 is still settling; the regional ratio 0.94, the
   face-by-face ratio 0.46. Not judged until level 3 has settled. It did
   not settle: at iterations 20,000, 22,556, 25,000 and 30,000 the wall's
   first cell +0.190%, +0.192%, +0.290%, +0.265% from pitot, the drag
   0.829016, 0.829013, 0.829025, 0.829024; at 30,000 the changes between
   levels 2 and 3 +4.88e-4 by region (ratio 0.88 to levels 1 and 2) and
   7.11e-4 face by face (ratio 0.44). As on the cone's level 2, the finest
   level wanders instead of converging. Of the
   stagnation numbers, part is the old placement's: on level 1 the
   corrected wedge gives +0.173% on the axis where the old gave +0.280%.
13. Where the cone's flow moves: between saved states the pressure
   changes most (1e-3 of it) in the cells of the captured oblique shock,
   and from there across the shock layer to the wall. Other gradient
   limiters on the cone's level 1 (corrected wedge, from level 0, 30,000
   iterations, Courant 0.2), against Venkatakrishnan's (k = 1: residual
   1e-2.43, wall change between saves 1.1e-4 of Cp, mean error +6.7e-4,
   worst 8.1e-4): Venkatakrishnan's with k = 0.5 (bounds widened by the
   neighbours' range) 1e-2.07, 9.9e-5, +1.5e-3, 1.8e-3; k = 0.8 1e-2.07,
   9.3e-5, +1.5e-3, 1.8e-3; the cubic limiter (r_t 1.5) 1e-2.31, 1.0e-4,
   +1.4e-3, 1.5e-3. None settles the wall and each doubles the error.
   (OpenFOAM accepts the multi-directional limiter only with minmod.) The
   cause is the step, not the limiter: OpenFOAM's linearUpwind from the
   cell gradient is, in one dimension on a uniform grid, Fromm's scheme,
   and one forward-Euler step of it is unstable for long waves at any
   Courant number nu (its squared amplification 1 + nu^2 theta^2 - nu
   theta^4 / 4 to leading order in the wave number theta; at most 1.0048
   a step at nu = 0.2, 1.089 at 0.5, computed over all theta), so
   wherever the limiter is off the flow grows until the limiter acts, a
   limit cycle; the limiter's threshold of SU2's version would leave more
   of the flow unlimited, not less. A two-stage strong-stability-
   preserving step (Heun's) damps every wave of Fromm's scheme up to nu =
   0.9 at least (computed; 1.22 at nu = 1.1) and keeps a state positive
   whenever one forward-Euler step does. OpenFOAM's two passes
   (item 5) are not that step. `shockFluidHeun` (openfoam/, beside this
   file) is shockFluid with one change: with two outer passes, the second
   pass's mass, momentum and energy fluxes are the means of the first
   pass's and its own, which is Heun's step exactly, the local time step
   fixed through it and no intermediate state formed (the two-pass
   failure of item 7 was a negative temperature in such a state). With
   one pass it is shockFluid.
14. Heun's step on the cone's level 1 (as item 13): at Courant 0.2 the
   residual stops at 1e-2.48, at 0.5 at 1e-2.46, the wall changing by
   5e-5 to 9e-5 between saves, the errors as before; so the step was not
   the cause. With Heun's step at 0.5: unlimited gradients 1e-2.19,
   minmod 1e-2.27, Tadmor's flux 1e-2.97 (mean error +1.0e-3); first
   order converges (1e-11.17 by 12,000 iterations, mean error +1.7e-2).
   The multi-directional limiters (forward Euler): cell-based (minmod)
   1e-1.55, face-based 1e-1.95, means +1.6e-3 and +1.7e-3. In every case
   the flow moves most in the captured shock's cells. The cause:
   `linearUpwindV`, the reconstruction of the momentum, is not the
   gradient's extrapolation alone. It drops the correction when it points
   against the face's difference and cuts it to linear interpolation
   when it is longer (OpenFOAM's `linearUpwindVTemplates.C`), a switch
   on many faces even with unlimited gradients, and linear interpolation
   is item 1's unstable central value. With the plain `linearUpwind`
   (each component from its limited gradient, as for rho and T):
   Venkatakrishnan's limiter and Heun's step at Courant 0.5 reach
   1e-10.7 by 12,000 iterations; unlimited, 1e-10.5; Venkatakrishnan's
   with OpenFOAM's own one-pass step at Courant 0.2, 1e-8.3 at 19,500
   and falling (1e-10.4 at 30,000). The Venkatakrishnan runs give the
   same drag to 8 digits (0.09498568): one steady discrete solution,
   reached two ways. Its wall from L/3 to 0.8 L: worst face 3.2e-5 of
   the Taylor-Maccoll value, mean +1.1e-6 (with `linearUpwindV`, 8.1e-4
   and +6.7e-4); unlimited, 3.2e-4 and +3.1e-4. Heun's step costs 1.45
   times a pass and reaches 1e-8 in about 0.6 of the one-pass step's time.
15. That scheme (`linearUpwind` for rho, the momentum and T from
   Venkatakrishnan-limited gradients, Heun's step at 0.5, each level
   stopped once the residual has been at or below 1e-10 for 50
   iterations), the corrected wedge:
   - the cone at Mach 2, levels 0 to 2 (level 0 from the free stream):
     converged in 14,694, 9,906 and 5,183 iterations; drags 0.0947372,
     0.0949857, 0.0950441 (changes +2.49e-4, +5.84e-5, ratio 0.23); the
     wall from L/3 to 0.8 L against Taylor-Maccoll, worst face 4.5e-4,
     3.2e-5, 7.6e-5 of it, means +3.9e-4, +1.1e-6, -5.2e-5.
   - T, levels 0 to 2: converged in 7,110, 9,610 and 16,470 iterations;
     drags 0.8280565, 0.8272772, 0.8285204 (changes -7.79e-4,
     +1.243e-3); the wall's first cell -0.43%, -0.06%, +0.30% from
     pitot; the axis's total pressure next to the wall +0.66%, +0.24%,
     +0.35%. Along the axis from the wall to the shock the total pressure
     rises (level 2: +0.35% at the wall, +0.61% a third of the way out,
     +0.87% at 0.6, +2.65% in the cells just behind the shock; level 0
     +2.6%, level 1 +1.6% there), where the exact flow has pitot's value
     all along: the captured bow shock leaves too little entropy on the
     stagnation streamline, and the excess just behind it does not fall
     with refinement. The old scheme's profile is the same within 0.3%.
     Between levels 0 and 1 the drag's distribution changes by up to 1%
     of Cp (minus from 10 to 50 degrees, plus from 50 to 90, cancelling
     in the total), between levels 1 and 2 by up to 0.35% (plus almost
     everywhere). Level 3: item 16.
   - the capped ogive at Mach 1.3 (4 calibers, cap ratio 0.10), levels 0
     to 2: level 0 stopped at its 30,000-iteration limit at 1e-8.94
     (drag range over the last quarter 1.2e-8), levels 1 and 2 converged
     (20,193 and 20,805 iterations); drags 0.0626185, 0.0623083,
     0.0622263 (changes -3.08e-4, -8.31e-5); the regional changes 6.54e-4
     and 2.75e-4 (ratio 0.42), the vertex changes 9.83e-4 and 4.97e-4
     (ratio 0.51); the wall's first cell +1.24%, +0.80%, +0.49% from
     pitot; the axis's total pressure next to the wall +6.4%, +1.9%,
     +0.6%, halfway out +2.9%, +2.2%, +1.4%.
16. T's level 3 (512 x 256, from level 2 by mapFields) does not
   converge on that scheme. Its residual fell to 1e-1.64 by iteration
   4,000, rose to 1e-1.0 by 4,250, and from there to 8,000 cycled between
   1e-1.0 and 1e-1.3 with a period of about 250 iterations. The drag
   swung between 0.82897 and 0.82939 (range 4.8e-4 of it per 1,000
   iterations, mean 0.82922; from 3,000 to 4,000 the range was 4.8e-5).
   The motion fills the subsonic layer between the bow shock and the
   hemisphere from about 25 to 40 degrees from the axis: |d rho/dt| up
   to 3 (in rho_inf = 1.4 units) in the cells against the wall, the wall's
   pressure there changing by 0.15% between saves 134 iterations apart,
   and the shock moving by a cell at 20 degrees. The run was stopped at
   iteration 8,100.
   OpenFOAM's `Venkatakrishnan` gradient limiter is the bare function of
   r, (r^2 + 2r)/(r^2 + r + 2) (`VenkatakrishnanGradientLimiter.H`),
   without the smoothing term eps^2 = (K h)^3 of Venkatakrishnan's paper
   (J. Comput. Phys. 118, 1995). That term is there because without it
   the limiter acts in smooth flow and at smooth extrema and stalls or
   cycles a steady solver. `cellVenkatakrishnanGrad` (openfoam/, beside
   this file) is OpenFOAM's `cellLimitedGrad` with the full form: for
   each face, psi = (d1^2 + eps^2 + 2 d1 d2)/(d1^2 + 2 d2^2 + d1 d2 +
   eps^2), the least over the faces, capped at 1, per component, with h
   the square root of the cell's wedge-face area. With K = 0 its
   gradients equal `cellLimited<Venkatakrishnan> Gauss linear 1`'s to
   round-off on T's converged level 1 (largest difference 3.9e-16 of the
   largest gradient, for rho, U and T). With K = 5 they differ in 85% of
   the cells (by up to 0.8%, 1.4% and 2.0% of the largest gradient):
   OpenFOAM's limiter is active almost everywhere, not only at the shock.
   Restarts of level 3 from its oscillating save (iteration 5,000), one
   core each:
   - unlimited gradients: the residual falls steadily (1e-0.58 at 6,000,
     1e-1.53 at 8,000, 1e-2.03 at 9,500, about 0.4 decades per 1,000
     iterations). OpenFOAM's limiter with its coefficient 0.5 (bounds
     widened by the neighbours' whole range) is the same run to 10
     digits: at 0.5 the limiter almost never acts.
   - `cellVenkatakrishnan` at K = 3 and K = 10: still cycling between
     1e-0.9 and 1e-1.3 after 1,750 iterations (K = 10 resumed for longer;
     K = 30 running).
   Where OpenFOAM's limiter acts at the two saves 134 iterations apart
   (its gradients against unlimited ones, the same states): limited
   (psi < 0.999) in 90 to 100% of the cells from 25 to 40 degrees, but
   switching (psi changing by more than 0.05) in at most 1 of them below
   the shock, against 266 to 336 per field in the shock's band (j 120 to
   144) there; the many switches ahead of the shock are round-off in the
   uniform stream. The cycle is the shock and the limiter's switching
   together, which eps cannot reach (a shock's jump is far above eps).
   Unlimited gradients cannot start from the free stream: T and the
   hemisphere at Mach 3 both stop at iteration 7 on a negative
   temperature in the flux. But at level 3 the unlimited flow (residual
   1e-1.9, iteration 9,000) is much nearer the exact stagnation flow than
   the limited one (cycling, iteration 5,000): the axis's total pressure
   at the wall -0.15% from pitot against +0.31%, a third of the way out
   -0.14% against +0.39%; the wall's total pressure at 5, 10, 20, 30
   degrees -0.01%, +0.08%, +0.11%, +0.06% against +0.54%, +0.49%, +0.29%,
   +0.13%. The bare limiter clips the smooth extremum at the stagnation
   point (first order there), and that is most of item 15's excess on
   the axis; eps is meant to stop exactly that. The unlimited shock has
   wiggles (the axis's pressure 4.5% under the free stream just ahead of
   it, 2 to 3% over and under behind it).
   `cellVenkatakrishnan` at K = 10 starts from the free stream at Mach 3
   (the hemisphere, level 0, through the registered runner `run_case`):
   converged to 1e-10.8 in 7,830 iterations, drag 0.8472382, the axis's
   total pressure at the wall -0.06% from pitot. Its wall cell's Cp is
   1.13% under pitot: the cell's centre is off the stagnation point, a
   geometric offset of a cell-centred code, so the first cell's total
   pressure on the axis, not its Cp, is the measure of the stagnation
   error here.
   Longer restarts of level 3 (the drag's range over the last 1,000
   iterations, of the drag; the mean): OpenFOAM's limiter 4.8e-4,
   0.82922; K = 10, 3.7e-4 to 4.6e-4, 0.82924 (still cycling at 8,260);
   K = 10 at Courant 0.25, 3.7e-4 to 4.9e-4 (a smaller step does not
   damp it); K = 30, 1.3e-4 to 2.0e-4, 0.82931 (residual wandering from
   1e-1.2 to 1e-2.1); unlimited, converging (1e-2.53 at its 11,000-
   iteration limit, drift 3e-5), 0.83003. eps shrinks the cycle but does
   not remove it.
   Two stages (the limiter to form the shock, then unlimited gradients to
   convergence; `startGrad` in `run_case`): T's level 0 converges (K = 10
   to 1e-10, then unlimited from iteration 6,670 to 1e-10.38 at 24,370,
   drag 0.8280155, the axis's total pressure at the wall -0.18%), but the
   hemisphere at Mach 3 blows up (negative temperature) in the unlimited
   stage even from its converged limited level 0, and a finer level
   seeded from the one below blows up within 27 iterations unlimited at
   both Mach numbers. Unlimited gradients are not robust to Mach 3, and K
   large enough to switch the limiter off at a coarse level's shock
   (eps grows with h) would fail the same way. So the limiter stays; a
   level that cycles is taken by R3's iterative rule, its range added to
   the uncertainty. Which limiter is the more accurate is being measured
   on the hemisphere at Mach 3 and 2 (V5's fitted values), levels 0 to 2,
   OpenFOAM's (K = 0) and K = 10. T at K = 10 so far: levels 0 and 1
   converged, drags 0.8294371 and 0.8277655, the axis's total pressure at
   the wall +0.89% and +0.42% (OpenFOAM's limiter: +0.66%, +0.24%).
   The hemisphere, levels 0 to 2 (one core each; V5's fitted values were
   looked at here, so V5's levels 0 to 2 are no longer blind; its level
   3 has not run under OpenFOAM and does not before the registration):

   | | Mach 3, OpenFOAM's | Mach 3, K = 10 | Mach 2, OpenFOAM's | Mach 2, K = 10 |
   | --- | --- | --- | --- | --- |
   | level 0 | 0.8463366 | 0.8472382 | 0.7883133 | 0.7900539 |
   | level 1 | 0.8465908 | 0.8467179 | 0.7871743 | 0.7882961 |
   | level 2 | 0.8477898 | 0.8478176 | 0.7879624 (cycling) | 0.7881798 |
   | level 2 against the fitted value | -0.180% | -0.177% | -0.124% | -0.096% |

   Every level converged to 1e-10 but OpenFOAM's limiter's level 2 at
   Mach 2: its residual fell to 1e-3.8 by iteration 4,500 and from 5,500
   on cycles about 1e-2.2 (to 21,600 so far); its drag over the cycle
   ranges over 1.8e-5 (2.3e-5 of it), the mean above. That is T's level 3
   cycle, a level earlier. With K = 10 the shock is not monotone on the
   coarse levels: ahead of it, in the last column of cells (the outlet's
   corner, where the bow shock comes nearest the outer boundary), Cp is
   1e-4 to 6e-4 for a few cells on levels 1 and 2 (OpenFOAM's limiter:
   1e-14 one cell ahead of the shock), so R3's outer-boundary check
   (|Cp| at most 1e-6) fails at Mach 3 on levels 0 and 1 (3.9e-3, 1.0e-4;
   level 0's shock reach 0.96 against 0.9) and at Mach 2 on levels 0 and
   1 (2.0e-4, 1.3e-6); OpenFOAM's limiter gives about 1e-13 on every
   level. eps = (K h)^1.5 grows with the cell, and the outer cells are
   the largest. The wall's total pressure (pitot's value all along the
   wall in the exact flow), means over bands of angle from the axis (0-5,
   5-15, 15-30, 30-45, 45-60, 60-75, 75-90 degrees), level 2 at Mach 3:
   OpenFOAM's +0.41%, +0.27%, +0.05%, -0.24%, -0.19%, -0.32%, -0.90%;
   K = 10 +0.44%, +0.30%, +0.07%, -0.22%, -0.19%, -0.33%, -0.90%; at
   Mach 2, K = 10: +0.79%, +0.63%, +0.32%, -0.14%, -0.42%, -0.54%,
   -1.29%. In every band the error about halves from level 1 to 2 (first
   order), with either limiter.
   OpenFOAM's limiter's cycling level 2 at Mach 2, stopped at iteration
   47,610 (still cycling about 1e-2.2): over its last quarter the drag
   ranges over 1.8e-5 (2.3e-5 of it) and the means of its last two
   eighths differ by 7.7e-9 (4e-4 of the range): R3's iterative rule
   takes it, with an iterative error of 2.3e-5 of the drag.
   The capped ogive (4 calibers, r_n/R 0.10, off W6's list), K = 10:
   - Mach 1.3, levels 0 to 2: 0.0626688 (level 0 at its 30,000-iteration
     limit, residual 1e-9.03), 0.0623104, 0.0622429 (converged in 20,380
     and 15,650 iterations); OpenFOAM's limiter (item 15) 0.0626185,
     0.0623083, 0.0622263: they differ by 2.7e-4 of the drag on level
     2. The axis's total pressure at the wall +6.8%, +1.9%, +0.63% from
     pitot (OpenFOAM's limiter +6.4%, +1.9%, +0.6%). The outer boundary's
     |Cp| 6.4e-7, 2.2e-7, 6.8e-12 (within R3's 1e-6).
   - Mach 3, levels 0 and 1, both limiters: level 0 converged (14,200
     and 14,370 iterations), level 1 stopped at its 40,000-iteration
     limit at 1e-9.88 and 1e-9.91 (falling slowly, not cycling); drags
     0.0554738, 0.0554158 (K = 10) and 0.0554287, 0.0553667 (OpenFOAM's);
     the axis's total pressure at the wall +8.6%, +3.8% and +8.5%, +3.7%.
     The outer boundary's |Cp| at most 6.4e-7 with either.
   - Mach 3, level 2: OpenFOAM's limiter stalls, its residual about
     1e-3.2 from iteration 8,000 to 16,640 (stopped there; its drag over
     that stretch 0.0553863, ranging over 2.6e-7 of it, so the motion is
     away from the wall); K = 10 converges steadily (1e-5.5 at 14,000,
     about 0.35 decades per 1,000 iterations), then stalls (item 17).
   **The limiter chosen: `cellVenkatakrishnan` at K = 10.** It converges
   where OpenFOAM's limiter cycles or stalls (the hemisphere at Mach 2 and
   this ogive at Mach 3, both on level 2); the two give the same drags
   (within 2.8e-4 of the drag on every level 2 above) and the same wall
   total pressure. Its cost: the shock's wiggles on the hemisphere's
   coarse levels fail R3's outer-boundary check, which R3 answers with a
   wider domain; that remedy is being tried on the hemisphere at Mach 3.
   The runner (`ofref.run_case`) now leaves the iteration limits out of
   its hash: each level keeps its own limit in its `start.json` and
   record and is checked against it when resumed, so a case can be given
   more levels (`openfoam/trials/rehash.py` moved the trial cases made
   before this to the new hash, after checking each against the old one).
17. Level 3, the wider domain and a stall rule (2026-11-23, K = 10).
   - The ogive at Mach 3: level 2's residual fell to 1e-9.5 by iteration
     29,000 and then stayed between 1e-9.45 and 1e-9.6 (to 39,100 so
     far), its drag fixed to 1.2e-12 of itself over the last 10,000
     iterations; level 1 had stopped at its limit the same way (1e-9.88,
     drag range 3.6e-12 of it). A stall half a decade above the target,
     not a cycle: the drag does not move. Resumed under the stall rule
     (below), it stopped at the 45,000 save (the first save the resumed
     run passed), residual 1e-9.56, drag 0.0554166 ranging over 1.3e-12
     of itself in its last quarter; `ofjudge.level_checks` accepts it by
     R3's iterative rule. Level 3 started from it.
   - The hemisphere at Mach 3 on the domain widened once (a and k times
     1.25, as R3's remedy): level 1's outer |Cp| 4.3e-9 (1.0e-4 before),
     the shock's reach 0.72; level 0's 9.1e-6 (still above 1e-6; level 0
     is not a level used, and the runner widens only for levels 1 on).
     Widened, level 1 did not converge: its residual sits about 1e-6.8 to
     its 40,000-iteration limit while its drag ranges over 1.7e-10 of
     itself (R3's iterative rule takes it); unwidened it converged in
     11,970. Its drag 0.8467342 against 0.8467179 unwidened (1.9e-5 of
     it).
   - A stall rule, so that a stalled level stops before its limit
     (`ofref.stall_test`; `ofjudge.stall_held` checks it again from the
     committed history): from half its limit on, at each save, if every
     residual record of its last quarter is at most 1e-9 and its drag's
     range over that quarter and the difference of its last two eighths'
     means are each at most 1e-9 of its drag. On the histories above it
     would have stopped the ogive at Mach 3's level 2 at 35,000 of 60,000
     and level 1 at 20,000 of 40,000, and not the ogive at Mach 1.3's
     level 0 (its drag still moving by 2e-7 of itself at its limit). The
     judge's check, tried on level 2's history to 35,030, accepts the
     stop at 35,000 and refuses it recorded at 30,000 (where the rule
     does not hold yet: residuals above 1e-9 in its last quarter), at
     35,010 (not a save), with no save, or under a limit of 80,000 (35,000
     is then before half of it).
   - The ogive at Mach 1.3's level 3 (512 x 256, two processes, from
     level 2): its residual fell about a quarter of a decade per 1,000
     iterations (1e-5.47 at 12,340, 1e-8.34 at 23,760) to about 1e-10 by
     31,000, and then stayed between 1e-9.97 and 1e-10.02, at the target
     itself, its drag fixed to 1e-12 of itself. It met the target's five
     records in a row at 38,540 (converged): drag 0.0622265099. The stall
     rule would not have stopped it at the 35,000 save (its last quarter
     there still held residuals up to 1e-8.97); on its whole history to
     38,540 the rule holds (residuals at most 1e-9.60 over the last
     quarter, the drag's range 7.8e-12 of it).
     On levels 1 to 3 the estimate (O4, below) gives D = 0.0622265 and U =
     1.75e-4, 0.28% of D: the regional change 1.49e-4 then 5.6e-5 (ratio
     0.38, order 2.04, monotone), the face-level change 2.68e-4 then
     1.98e-4 (ratio 0.74), U_cap 1.19e-4 (level 2's E; level 3's 6.7e-5),
     no iterative error; V2's measures +0.58% (the axis's first cell) and
     +1.44% (the worst cap face). The case is on no list.
   - The ogive at Mach 3's level 3 (from level 2's stop at 45,000): its
     residual fell about 0.3 decades per 1,000 iterations (1e-5.26 at
     9,640, 1e-8.33 at 20,000) to a floor near 1e-9.24 by 24,000 (between
     1e-9.19 and 1e-9.28 after), its drag fixed to 1e-12 of itself. The
     stall rule, run by the runner under the trial's level 3 limit of
     40,000, stopped it at the 35,000 save (it ran to 35,010):
     `ofjudge.stall_held` accepts the stop from the committed history,
     and `level_checks` takes the level by R3's iterative rule, its range
     5.4e-14 (1e-12 of the drag). Drag 0.0554199320. On levels 1 to 3 the
     estimate gives D = 0.0554199 and U = 1.26e-4, 0.23% of D: the
     regional change 9.17e-5 then 4.64e-5 (ratio 0.51), the face-level
     change 2.37e-4 then 1.12e-4 (ratio 0.47); the drag's own change grew
     (+7.3e-7 then +3.4e-6, so U_total = 3 times the larger, 1.0e-5,
     below U_dist 4.7e-5); U_cap 7.9e-5 (level 2's E; level 3's 5.4e-5),
     the iterative error 3e-13; V2's measures +0.47% (the axis's first
     cell) and +1.76% (the worst cap face; level 2's +2.76%). The case is
     on no list.
   - The residual's floor rises about 0.3 decades a level on that case
     (1e-9.85, 1e-9.56 and 1e-9.24 on levels 1 to 3, the drag fixed on
     each), as round-off in d(rho)/dt does when the local time step
     halves with the cells; the ogive at Mach 1.3's level 3 sits at
     1e-10.0. So level 4 at Mach 3 may sit above 1e-9, where neither the
     stall rule nor Amendment 1's residual condition can hold (O3 below).
     On the trials' histories once the drag had stopped moving, R3's
     drift came to 0.005 to 0.29 of the range.
   - A level 4 trial on the ogive at Mach 1.3 (524,288 cells, four
     processes, from level 3, under the registered limit of 100,000) is
     running, for level 4's iteration limit.
   - The runner's two-process levels now start `mpirun --bind-to none`:
     by default each `mpirun` binds its ranks to cores 0 and 1, so two
     level 3s at once shared two cores at half speed each and left two
     idle (the trials' level 3s ran so from 06:30 to 09:55). Where a
     process runs does not change what it computes.
   - The monitor's start rows: a level, and each resumed run of it,
     writes a row at the iteration it starts from, before any step, where
     d(rho)/dt is 0 (1e-150 in the history). The runner kept those rows,
     and where a run resumed from a save at a multiple of 10 iterations
     its row replaced the one the run before had written there, so the
     stall rule's "every residual at most 1e-9" could have passed on a
     row whose residual was above it. `ofref._joined` now leaves each
     start's own row out. No trial resumed at a multiple of 10 (they
     resumed at 12,341, 15,225, 42,815 and the like), and the stall
     rule's results above are the same without those rows.

## OpenFOAM's registration (2026-11-23, before any check ran on OpenFOAM; reviewed independently, its changes made and confirmed the same day)

Made after OpenFOAM's set-up trials (the section above, items 1 to 17),
which ran on T (the hemisphere at Mach 2.5, no check case), the sharp cone
at Mach 2 (no check case: V1's cones are at Mach 1.3 and 3), the capped
tangent ogive of 4 calibers at r_n/R 0.10 (off every list) at Mach 1.3 and
3, and the hemisphere of V5 at Mach 2 and 3 on levels 0 to 2 (at Mach 3
also on the domain widened once, levels 0 and 1: item 17). V5's fitted
values were looked at there, the limiter was chosen with those runs in
view (item 16), and O4's cap term and V2's test of every cap face were
written after the hemisphere's wall total pressures and its drags'
differences from the fitted values had been seen. On its levels 1 and 2,
E (O4) came to 0.96% and 0.52% of the drag at Mach 2 and 0.50% and 0.24%
at Mach 3, against level 2's differences from the fitted values of
-0.096% and -0.177%; its worst cap face (the last one) was -3.57% and
-2.07% (Mach 2) and -2.43% and -1.39% (Mach 3) of pitot's Cp on levels 1
and 2. So V5 passing through U_cap was foreseeable, and V5's verdict
also reports its difference against its grid part alone
(`againstGridPart`). V5 widens at both Mach numbers (R3's outer check
fails on level 1 at Mach 2 too: |Cp| 1.28e-6 on H2K10's), so its judged
runs are on domains the trials ran only at Mach 3, levels 0 and 1
(H3K10w1): **at Mach 2 every level of V5's judged run is blind, at Mach 3
levels 2 and 3**. Nothing at or above level 3 has run on a check case,
and no W6 case has run on OpenFOAM. OpenFOAM replaces SU2 as the independent solver (the owner's
choice after SU2's revision 2 failed). Every rule of the registration above
(R1 to R9, with Amendment 1) holds unless this section changes it; where it
names SU2, read OpenFOAM. The SU2 runs are kept as they are and are used for
nothing below. This section is reviewed independently before any check
runs; anything changed after that is a dated note saying what changed and
whether any result had been seen. `ofjudge.py` computes the verdict exactly
as written here, from the records `ofref.run_case` writes; the code is
`ofref.py`, `w6ref.py` (the grids, unchanged; `ofref.py`'s
`registered_build` and `FLAT_TO` and `w6ref.py`'s H grid as Amendment 2
changes them, both committed at 3ede549f), `openfoam/shockFluidHeun`
and `openfoam/cellVenkatakrishnanGrad`, all as committed with this
section.

**O1 (R1). The quantity**, from OpenFOAM's wall faces: the sum over the
wall's faces of the face's cell's Cp times (r1^2 - r0^2) / R^2
(`ofref.faces_drag`). The cylinder's faces add nothing (r constant); the
face across x = L (no grid has a vertex there) closes the integral at
r = R, as R1's closure does. That sum is OpenFOAM's own force on the wall
(its `wallForce` function object) on the base area, to round-off (item 6
of the trials: 1e-16).

**O3 (R3). OpenFOAM's runs.** For every run:
- OpenFOAM 13 (`openfoam13` 20260624), `foamRun` with the solver module
  `shockFluidHeun` (`shockFluid` with Heun's two-stage step:
  `nOuterCorrectors 2`); the Kurganov-Tadmor flux (`Kurganov`); local time
  stepping (`localEuler`, `maxCo 0.5`, `rDeltaTSmoothingCoeff 0.02`);
  `linearUpwind` reconstruction of rho, U and T from gradients
  `cellVenkatakrishnan Gauss linear 10` (Venkatakrishnan's limiter with
  eps^2 = (10 h)^3, trials item 16). Inviscid, a perfect gas with gamma
  1.4, non-dimensional (p = 1, T = 1, speed of sound 1, U = M along x),
  the free stream fixed on the outer boundary, zero gradient on the
  outlet, slip on the wall, wedge patches 2.5 degrees either side of the
  axis (`ofref.write_case`, `write_polymesh`).
- The grids are R3's (`capped_spec`, `sharp_spec`, unchanged; the H
  grids as Amendment 2 changes them), turned into wedges; every level's
  `checkMesh` must report "Mesh OK.".
- Level 0 from the free stream; levels 1, 2 and 3 (and 4) each from the
  level below by `mapFields`, after the runner checks the level below's
  solution on disk against the hash in its record. One process on levels
  0 to 2, two on level 3, four on level 4 (`scotch`).
- The residual: the root mean square over the cells of d(rho)/dt under
  the local time step, over rho_inf, recorded every tenth iteration (the
  row a run, or a resumed run, writes at the iteration it starts from,
  before any step, is no residual and is left out: `ofref._joined`). A
  level converges when five records in a row (50 iterations) of one run
  are at or below 1e-10, every record read (not only the last five at a
  poll); it is then saved and stopped, and its record keeps the fifth
  record's iteration (`convergedAt`). `ofjudge.py` takes a level as
  converged only if its committed `monitor.csv` holds those five records
  in a row ending at `convergedAt` (`converged_held`); a level whose
  record says so but whose monitor does not is judged as one that did not
  converge. Iteration limits: 30,000,
  40,000, 60,000, 60,000 and 100,000 on levels 0 to 4. In the trials
  (items 16 and 17) levels 0 to 2 converged within 7,500 to 20,400
  iterations or stalled (the rule stops the slowest, the ogive at Mach 3's
  level 2, at 35,000 of 60,000); the ogive's level 3 met the target at
  38,540 at Mach 1.3 and stalls from the 35,000 save at Mach 3. Level 4's
  allows level 3's doubled again, as level 3's were about level 2's
  doubled (15,650 to 38,540 at Mach 1.3). A level 4 trial on the ogive at
  Mach 1.3 (off every list) runs under it before any level 4 runs on a
  check case; if that trial has neither converged nor stalled by 100,000,
  no level 4 runs and the limit goes back to review. That trial is a
  near neighbour of V4's own case (r_n/R 0.10 against 0.08) and finishes
  before V4 runs: its result changes nothing in this section but this
  limit, and V4's two tests applied to it (levels 1 to 3 against 2 to 4)
  are recorded whatever they give.
- The stall rule: from half its limit on, at each save (every 5,000
  iterations), a level is also saved and stopped if, on its monitor up to
  that save, every residual record of its last quarter is at most 1e-9
  and its drag's range over that quarter and the difference of the means
  of its last two eighths are each at most 1e-9 of its drag, a tenth of
  Amendment 1's bound (`ofref.stall_test`). The record keeps the save
  (`stalledAt`), and `ofjudge.py` checks the rule again on the committed
  `monitor.csv` up to it. Such a level counts as one stopped at its
  limit, below, measured on its whole history (to the iteration it
  stopped at, a few past the save). The rule only saves time: a level
  whose drag has held to 1e-9 for a quarter of its run, with its residual
  within a decade of the target throughout, is charged by the rules below
  as it would be at its limit. One addition for such a level: if it fails
  both R3's drift test and Amendment 1's test that the drift is not
  growing (on a drag fixed to round-off, each a matter of chance), it
  still counts, with Amendment 1's charge (its range plus 8,000 times its
  drift), provided its range and drift are within Amendment 1's 1e-8 of
  its drag: the charge is then at most about 8e-5 of its drag (about 8e-6
  where they hold to the stall rule's own 1e-9, as at the save).
- The residual's floor: once a level's drag has stopped moving, its
  residual stays at a floor that rises about 0.3 decades a level (the
  ogive at Mach 3: 1e-9.85, 1e-9.56 and 1e-9.24 on levels 1 to 3; at Mach
  1.3, 1e-10.0 on level 3), as it would if it were round-off in d(rho)/dt
  under a local time step that halves with the cells (not established:
  the review estimates round-off two decades lower, so it may be the
  limiter's chatter; either way the drag does not move). It was measured
  at r_n/R 0.10 only; W6's smaller caps (0.03) have smaller cells there and
  may sit higher. A level whose floor is above 1e-9 (level 4 at Mach 3 may
  be) meets neither the stall rule nor Amendment 1's residual condition:
  it runs to its limit and counts only by R3's iterative rule. On the
  trials' histories once their drag had stopped moving, that rule's drift
  came to 0.005 to 0.29 of the range, so such a level can be refused with
  its drag fixed to 1e-11 of itself. No rule is loosened for it.
- A level stopped at its limit counts by R3's iterative rule (the drag's
  range over its last quarter at most 0.1% of it, the means of its last
  two eighths within a quarter of that range; the range is its iterative
  error) or by Amendment 1 (with the residual within a decade of
  OpenFOAM's target: at most 1e-9; the history is the level's
  `monitor.csv`). The record's iterative measures are over the level's
  own iterations from its start; `ofjudge.py` computes them again from
  `monitor.csv` (refusing a record that differs from it), and takes a
  level as stopped at its limit only if `monitor.csv` reaches the limit.
  Amendment 1's factor of 8,000 eighths is kept as a number, though an
  eighth here is 4,000 to 7,500 iterations (more than SU2's: the charge
  errs large).
- The build and the records: each level's record keeps every run's build
  (OpenFOAM's build string, `13-18870c24d21c`, and the SHA-256 of the two
  libraries built here as installed: `ofref.REGISTERED_BUILD`), its
  number of processes, and the SHA-256 of its `monitor.csv` and
  `wall.csv`. `ofjudge.py` refuses a level made with another build or
  another number of processes, whose files are not the record's, or
  whose seed is not the level below's recorded solution. If this machine
  is lost, the libraries rebuilt from the committed sources are added to
  `REGISTERED_BUILD` by a dated note before they run anything. A solver
  on one process stopped by a signal from outside leaves no record (the
  level goes on from its last save). On two or four processes (levels 3
  and 4) it may not: a SIGTERM sent to `mpirun` (V3's first-grid level 3)
  made it return 1, as it does when the solver fails (OpenFOAM's
  `MPI_Abort` with 1), and the runner recorded an ordinary failure; a
  SIGKILL, which cannot be caught, ends `mpirun` by the signal itself,
  which the runner treats as a stop from outside. Such a level is stopped by stopping the runner
  (`ofref.py`) first and then `mpirun`, so that no runner is left to
  write a record (corrected under Amendment 2's review; the code is
  unchanged). The case's lock is passed to the solver, so a second runner
  cannot start on a case whose solver still runs.
- On each level used, R3's checks, measured on the cells: |Cp| at most
  1e-6 in every cell against the outer boundary; the bow shock's reach at
  most 0.9 (per grid line from the wall, the outermost cell with |Cp|
  above 1e-3, its centre's distance from the wall over the line's
  length); the least Mach number in the cells against the outlet above 1;
  "Mesh OK."; the face drag and OpenFOAM's force within 1e-9 of the drag
  (the same sum, in place of SU2's force check). A case that fails the
  shock's or the boundary's checks is rerun in full with a and k (H grid:
  the outer line's rise) times 1.25, at most twice, the earlier attempt
  kept beside it, as R3 says.

**O4 (R4). The value and uncertainty.** As R4, on faces
(`ofref.faces_changes`), to the nose's end closed at r = R as the drag
is. The regional change is the change of the drag integral in each
region exactly: the finer level's faces nest two to one in the coarser's
(checked; a run whose faces do not nest fails), so each coarser face's
change is its two finer faces' Cp d(r^2) / R^2 less its own, each
coarser face in the region holding its centre in x; summed over the
regions, the changes give the drag's change exactly, as R4's vertex form
does on nested grids. The face-level change (R4's vertex measure) stays
point by point: the coarser level's face Cp taken linearly in r^2 at the
finer level's face centres, the sum over the finer faces of |the change|
times d(r^2) / R^2 (taken against the coarser face's own value, it would
mostly measure the slope across a face, and its ratio would sit near
one half however the grid converged). The cap's
term is measured on the wall instead of at one point, since a
cell-centred code has no value at the stagnation point (trials item 16:
the stagnation cell's centre is off the axis): in the exact flow the
wall's streamline crosses the bow shock where it is normal, so the
wall's total pressure is the pitot value all along the cap; on level k,

    E_k = the sum over the cap's wall faces (centre at x <= x_t, the
          tangent point) of |p0 / p0_pitot - 1| times p / q_inf times
          (r1^2 - r0^2) / R^2,

with p0 the face's cell's total pressure and p its pressure: the drag the
cap would gain or lose if each face's pressure were off by its total
pressure's error. E is taken at cell centres, which lie off the wall's
streamline, where the exact total pressure is above pitot's by about
0.1% to 0.2% at the cap's end on levels 2 and 3 (the review's estimate):
that part of E errs large. U_cap = the larger of E on the two finest
levels used.
U = max(U_total, U_dist) + U_cap + the iterative errors, as R4; R4's
limits (0.5% and 1% of D) and level 4's fallback unchanged.

**O5 (R5). The checks**, before any W6 case runs; as R5, with:
- V1(a): on level 3, the Cp of every wall face whose centre is from x =
  L/3 to 0.8 L within 0.1% of the Taylor-Maccoll value. V1(b): the drag
  to the last face end of level 1 at or ahead of 0.8 L (a vertex of every
  level), with O4 applied to it.
- V2: on the finest level used of every capped run, in R5's terms (the
  error over pitot's Cp, 3%): the total pressure of the wall's cell on
  the axis, and of every cap face's cell, each within 3% of pitot's Cp
  of the pitot value, that is |p0 - p0_pitot| at most 0.03 (p0_pitot -
  p_inf) (`ofjudge.cp_factor`: a total pressure's relative error times
  1.58 at Mach 1.3, 1.21 at Mach 2, 1.09 at Mach 3).
- V3, V4: as R5 (V4's level 4 on four processes). As in `judge.py`, V4
  takes each estimate whatever its ratios, so it can pass with a ratio at
  or above 1 (R4's own gate still refuses such a case).
- V5: as R5 (and Amendment 1). Its levels run again in the registered
  folder (the trials' records are not used); each level the trials ran
  on the same domain is reported against the trial's drag (`ofjudge`'s
  `TRIAL_V5`: H2K10's levels 0 to 2 at Mach 2; at Mach 3 H3K10b's levels
  0 to 2 for the first attempt and H3K10w1's levels 0 and 1 for the
  widened one). The same build on the same inputs gives the same drag
  only to within the level's iterative range: where a converged level
  stops depends on when the runner's poll sees its five records, and a
  resumed run's path on the save it resumed from (the runner's own test,
  the ogive at Mach 3's level 0 resumed from its 5,000 save, ended 4.1e-12
  of the drag from its trial, within the two runs' ranges of 7.7e-12). A
  difference above the sum of the two levels' drag ranges over their last
  quarters (each run may stop anywhere in its own range), or 1e-12 of the
  drag if that is larger, fails V5 (the code or its inputs are not the
  trials'). R3's boundary check sends V5
  to a wider domain at both Mach numbers (level 1's outer |Cp| is above
  1e-6 at Mach 2 and 3), and it is rerun so, as for any case: the first
  attempt keeps levels 0 and 1, and V5 is judged on the widened run.

**The gas's constants.** The molar mass 11640.3 (`ofref.write_case`, with OpenFOAM's
gas constant) gives gamma 1.399997 and a free-stream density of 1.400006
against 1.4, which moves Cp by about 4e-6 of itself: about 500 times
below the smallest U the trials give, so it is left as it is and stated
here.

**O6 to O8 (R6 to R8)**: unchanged (the fitted solver's side, the
comparison, the allowance, the hold-out, the served region, the label).

**O9 (R9). The order.** (1) This section, `ofref.py` and `ofjudge.py`
reviewed independently, the review's changes made and confirmed; (2) V1
to V5 on OpenFOAM (`python3 -I ofref.py case <reference dir> <name>`,
V4's level 4 by `ofref.py level4`), judged by `ofjudge.py --checks-only`;
if any fails, no W6 case runs and the route goes back to the owner;
(3) the 24 cases and the hold-out's Von Karman runs on OpenFOAM; (4)
`ofjudge.py`'s verdict, recorded with every case and the hold-out, then
reviewed; (5) only if it serves: R9's (5), unchanged.

### Amendment 2 (2026-11-24, after V1 at Mach 1.3 failed `checkMesh`; the owner's decision; reviewed independently, its changes made and confirmed the same day)

Made after a result, and said so. V1 at Mach 1.3 failed O5's rule that
every level's `checkMesh` report "Mesh OK.": the cone's H grid at Mach
1.3 has a largest skewness of 4.63 against OpenFOAM's limit of 4, on
every level (OpenFOAM's checks, below). The cause is the grid's shape.
The outer line rises at 61.6 degrees at Mach 1.3 (it is set at 1.5
times the reach of the cone's shock), so the grid's lines of constant x
meet it at 28.4 degrees; near the tip, where those lines are packed
toward the tip, the cells against it are thin. OpenFOAM 13's skewness
of a boundary face is its cell centre's offset along the face over the
larger of 0.4 times the centre's distance from the face and the distance
from the face's centre to its farthest corner in that direction. So 2.5
cot of the angle is a ceiling, reached where the cells against the
boundary are more than about 11 times as tall as wide, as they are only
near the tip, and the same on every level: here 2.5 cot 28.4 degrees =
4.63. On the first grids the ceiling is 3.75 tan(beta) times
1.25^widen: 4.63 (V1 at Mach 1.3), 2.84 (V3), 1.47 (V1 at Mach 3), and
7.23 for V1 at Mach 1.3 widened twice. The inflow boundary's corner with the outer
line (151.6 degrees inside the domain) gives the same on three faces.
The owner chose to keep the rule and change the grid, reviewed before
use, rather than relax the rule or stop the route. When it was made, V5
(Mach 2 and 3) and V2 at Mach 1.3 had passed, V2 at Mach 2 and V3 were on
their level 3, and V1 at Mach 3, V2 at Mach 3, V4's level 4 and every W6
case had not run.

The change, to OpenFOAM's H grids only (the sharp noses of V1 and V3:
`ofref.registered_build` adds `flatTo` = 1/8 to their spec, and
`w6ref.h_grid` uses it): the outer boundary is horizontal from the
inflow to x = L/8, at the outer line's height there, and the registered
line from there on.
- Behind x = L/8 every grid point is where it was.
- Ahead of it the lines of constant x are taller, at the tip by 1.46 (V1
  at Mach 1.3), 1.25 (V1 at Mach 3) and 1.36 (V3) times (widened twice,
  1.53, 1.33 and 1.45), tapering to 1 at L/8; so the cells against the
  nose's first eighth are that much taller.
- Ahead of the tip, in the free stream, the inflow boundary is 2.22, 1.11
  and 1.60 high instead of 0.6 (widened twice, up to 3.13).
- The attached shock stays well below the horizontal part: at x = L/8 it
  is at r = 0.46 (V1 at Mach 1.3), 0.15 (Mach 3) and 0.28 (V3, its tip's
  cone), against 2.22, 1.11 and 1.60.
- It changes the flow region too, not only the free stream. Every grid
  line along the body bends at x = L/8: its slope changes by the outer
  line's slope times the line's fraction of the column's height (so 61.6
  degrees at the top on V1 at Mach 1.3); where the lines cross the shock
  the bend is 17.9 degrees (V1 at Mach 1.3), 2.6 (Mach 3) and 6.6 (V3).
  On the first grid the cone's lines were straight from the tip to L. The
  changed region is 27 of level 0's 56 columns, which lie wholly ahead of
  L/8 (8 ahead of the tip, 19 on the nose), and the one the bend crosses
  (its left side moved); it is the same region on every level. It carries
  2.6% of the drag V1(b) measures and 14.5% of V3's. On the first grids it
  held 9% and 12% of the regional changes between levels 1 and 2 and
  levels 2 and 3 of V1, and 37% and 32% of those between levels 0 and 1
  and levels 1 and 2 of V3 (U uses the changes between levels 1 and 2
  and between 2 and 3; V3's level 3 never finished on the first grid). O4
  measures its effect as for any grid.
- SU2's H grids (`judge.registered`, which has no `flatTo`) and every C
  grid (every capped run: V2, V4, V5, every W6 case and the hold-out) are
  unchanged, point for point.

L/8 is the shortest of L/32, L/16 and L/8 for which every level of the
three H grids, widened 0, 1 or 2 times, passes `checkMesh` (L/16 fails
on V1 at Mach 1.3 widened twice, level 1, at 4.04). It was chosen
from `checkMesh` alone: no flow has run on any new grid. From the registered
code (`ofref.registered_build`, `w6ref.grid` and `ofref.write_polymesh`,
as the runner calls them), every level 0 to 3 of each, widened 0 to 2
times, reports "Mesh OK.", with these largest skewnesses (OpenFOAM's
limit 4) and non-orthogonalities (degrees):

| H grid | Widened 0 times | Once | Twice |
| --- | --- | --- | --- |
| V1, cone, Mach 1.3 | 1.87 to 2.32; 61.5 | 1.94 to 2.67; 66.5 | 2.04 to 2.96; 70.9 |
| V1, cone, Mach 3 | 0.88 to 0.99; 30.4 | 1.08 to 1.21; 36.2 | 1.28 to 1.44; 42.5 |
| V3, ogive, Mach 1.98 | 1.45 to 1.58; 48.6 | 1.68 to 1.81; 54.8 | 1.80 to 2.19; 60.5 |

(Skewness over levels 0 to 3; the largest non-orthogonality on any
level.) On the first grid V1 at Mach 1.3's skewness was 4.63 on every
level. On V1 the non-orthogonality is the first grid's: it is largest
far from the nose, behind L/8, where nothing changed. On V3 it is now
largest at the bend (x about 0.44, r about 1.6), and slightly below the
first grid's (47.80 against 47.86 on level 0). Widened twice, V1 at Mach
1.3 has faces above 70 degrees (27 on level 0), which `checkMesh` counts
but passes ("Non-orthogonality check OK."); they are in the free stream,
2.6 to 5.8 times as far from the axis as the shock at their x.

What it does to the runs. A record's hash includes `flatTo`, so no
level made on the first grid can count on the new one. V1 at Mach 1.3's
run on the first grid is kept as `runs-of/V1-cone3M1.3.grid1`, and V3's
as `runs-of/V3-ogive3M1.98.grid1`: its levels 0 to 2 converged, and its
level 3 was stopped from outside at 1,571 iterations once this change
was decided (a SIGTERM to its `mpirun`, which then returned 1; the runner
recorded that as an ordinary failure, so that level's record says exit
1; it is not a failure of the solver, and the run is not judged). Both
run again from level 0 on the new grids and are judged on those runs; V1 at Mach 3 runs on it for the
first time. The reruns are final: if V1 or V3 fails on the new grids, it
fails, and there is no further grid. The checks that passed (V5 at Mach
2 and 3, V2 at Mach 1.3) and every capped run are untouched.

Why V3 and V1 at Mach 3 too. Their first grids pass `checkMesh` as
registered (unwidened): V3 at 2.84 (3.55 widened once), V1 at Mach 3 at 1.47 (2.30
widened twice). They are included so that every H grid
follows one rule, and V3 also because its first grid fails if R3 widens
it twice (4.44 on level 1). So V3's first run was set aside by this
choice, after its levels 0 to 2 had been committed (7b204333). Their
drags were seen when committed, but not set against TN 3716's value
until the review: 0.0989250, 0.0988056 and 0.0987729, that is +0.123%,
+0.002% and -0.031% of 0.0988034 (for information, not a verdict: V3 is
judged on levels 1 to 3, with U from them, and its level 3 had not
finished).
V3 is judged by the same rules, in one attempt on the new grid with no
grid after it; but the new grid changes V3's error and its U, and
whether it is easier or harder to pass cannot be known before it runs.

**Its review** (2026-11-24, independent, given the code, the data and
the registration): PASS WITH CHANGES. The code change was found correct:
every cell positive on all 45 new grids (levels 0 to 4, widened 0 to 2);
x unchanged everywhere and r bit-identical wherever x is at least L/8;
the flat top marked farfield; SU2's H grids and all 248 C grids (31
names) bit-identical; `settings_hash` changed for V1 and V3 at every
widening, so no first-grid record matches; `.grid1` folders ignored by
the runner and the judge. Its `checkMesh` runs on eight of the table's grids matched it digit for
digit (and reproduced the first grid's 4.6306 and L/16's 4.0446);
thirteen more of the table's entries (levels 0 to 2) it reproduced with its own
copy of OpenFOAM 13's formulas, which matched `checkMesh` to 1e-7. Required, all made: the facts about V3 and
V1 at Mach 3 and the reason they are included (above); O3's sentence on
a solver stopped from outside, which was false on two or four processes
(O3, corrected, with the safe way to stop a level); what changes in the
flow region (above); four figures and statements corrected (the inflow
height at Mach 3, L/16's 4.04, the widened figures, the non-orthogonality
on V3) and the code's commit named in the registration's list of code.
Optional, taken: the reruns stated final; the skewness explanation
completed; V3's first-grid levels reported for information; the State
section updated. Declined: a smooth bend instead of the sharp one (it
would change more columns and need new evidence, and is not clearly
better); fixing the runner's handling of a signalled `mpirun` now (a
real failure in parallel also makes `mpirun` return 1, so the code
cannot tell them apart by the exit code; the gap can only make a level
fail wrongly, never pass, and the corrected O3 says how to stop a level
without it). The changes went back to the same reviewer twice: the
first time NOT CONFIRMED, with three claims stronger than the evidence
and five wordings (all corrected: V3's new test neither known easier nor
harder; the SIGTERM named; which entries it had reproduced how; which
level pairs U uses; both amended files named; "as registered"; the
bend's slope; the columns); the second time **confirmed** (2026-11-24),
with one count of its own corrected (thirteen entries, not ten) and two
optional wordings taken ("never finished"). Amendment 2 is in force from
then.

### Amendment 3 (2026-11-24, after V3 failed on Amendment 2's grid; the owner's decision; reviewed independently, its changes made and confirmed the same day)

Made after a result, and said so. V3 failed O5 on Amendment 2's grid:
level 3's drag, 0.0987726, is 3.08e-5 (0.031%) below the method of
characteristics' 0.0988034, 1.94 times its U of 1.59e-5 (OpenFOAM's
checks, below). Looked at after the verdict, the shortfall builds up on
the front half of the ogive, where the wall cells' total pressure is low
by an error that halves with each level (first order). The rates
measured on levels 1 to 3 said otherwise: the total drag's changes fell
from 3.4e-5 to 1.2e-7 (order 8.2), the distribution's by regions by a
ratio of 0.15 and by faces by 0.27. U's grid part, the larger of U_total
and U_dist, covered about half the error. The owner chose to amend U,
with its reason stated before any new run, to test the amended U on
checks whose results nobody has seen, and to have it reviewed
independently before use, rather than stop the route or first run V3's
level 4. When it was made, V5 (Mach 2 and 3), V2 at Mach 1.3 and 2 and
V1 at Mach 1.3 had passed and V3 had failed; V2 at Mach 3 was on its
level 3; V1 at Mach 3, V4's level 4 and every W6 case had not run.

**Change 1, the factor of safety.** In every OpenFOAM estimate (the
checks, the W6 cases and the hold-out), both terms of R4's grid part
take a factor of safety of 3 (`ofjudge.FS`):
- U_dist = 3 (V23 + s2 + s3) r / (1 - r), with r = max(rho, 0.5) and the
  iterative ranges s2, s3 as before; registered with no factor.
- U_total, where the total drag is monotone: 3 (|e23| + s2 + s3) /
  (2^min(p, 2) - 1), registered with 1.25; where it is not monotone, 3
  times the larger change, as registered.
- U_grid = max(U_total, U_dist), as before.

The reason. R4's U_dist at r = 0.5 is in effect a first-order grid
convergence index on the distribution's change with a factor of safety
of 1, and its monotone U_total one with a factor of 1.25. Roache's grid
convergence index (P. J. Roache, J. Fluids Eng. 116 (1994) 405-413;
Verification and Validation in Computational Science and Engineering,
1998) takes 1.25 only where three or more grids confirm the order of
convergence, and 3 where they do not. V3 shows that levels 1 to 3 can
measure rates far from the error's own, and nothing in a run's three
levels says whether they have, so neither term's order is confirmed
here, and both take 3.

What was decided after V3's failure, with its result in view: that a
factor is needed at all; that it goes on the grid part, where V3 failed
(V3's U_total was 4.9e-8, so a factor there alone could not have
helped); and that it is 3 and not 1.25, knowing that 3 covers V3's
difference (which needs more than 1.94) and 1.25 does not. The value 3
is the convention's, not tuned to V3; but because these choices were
made in view of V3, V3's pass under the amendment (its difference is
0.65 of its amended U, 4.76e-5) is not evidence for it. The blind checks
(change 2) are.
- U_cap, U_iter and R4's limits are unchanged. U_cap is measured
  directly on levels 2 and 3 (the cap's total pressure against pitot's),
  not from a rate. The limits now apply to the larger U_grid and so
  refuse more: a W6 case whose U_grid passes 0.5% of its drag goes to
  R4's fallback (level 4) or gives no reference.
- V4. Its step test keeps the registered grid part ((1 - r) times R4's
  own max(U_total, U_dist)): the factor could only loosen it. Its
  containment (D4 +- U(2 to 4) inside D3 +- U(1 to 3)) must hold with the
  registered U and with the amended U. The factor can make the
  containment looser or stricter (stricter where levels 2 to 4 give the
  larger U_dist, the slowing V4 exists to catch), so taking both keeps
  V4 never looser than registered and also tests the amended intervals a
  level-4 fallback is served with.
- The checks judged before the amendment, judged again under it, both
  ways (V2 is not judged on U):

  | Check | U registered | U amended | Difference / U, registered and amended | Verdict |
  | --- | --- | --- | --- | --- |
  | V1 at Mach 1.3 | 1.01e-5 | 3.02e-5 | 0.48 and 0.16 | pass |
  | V3 (not evidence) | 1.59e-5 | 4.76e-5 | 1.94 and 0.65 | fail, then pass |
  | V5 at Mach 2 (grid part) | 1.06e-3 | 1.13e-3 | 0.44 and 0.42 (of the grid part plus the band) | pass |
  | V5 at Mach 3 (grid part) | 1.41e-3 | 3.39e-3 | 0.57 and 0.24 (of the grid part plus the band) | pass |

What it costs.
- U's grid part is 3 times wider where U_dist sets it, 2.4 to 3 times
  where a monotone U_total does, and 1 to 3 times where a non-monotone
  U_total does (V5 at Mach 2's, 1.06 times). On runs already seen: U on the V2 runs
  (which are hold-out cases) goes from 0.21% to 0.39% of the drag at Mach
  1.3 and from 0.19% to 0.34% at Mach 2; on the set-up trials' capped
  ogive (r_n/R 0.10) from 0.277% to 0.447% at Mach 1.3 and from 0.248% to
  0.460% at Mach 3, its grid part from 0.085% to 0.256% and from 0.106%
  to 0.318%. All of these are within R4's limits (0.5% and 1%). More W6
  cases may need level 4 or give no reference.
- R7's tests between the fitted solver and OpenFOAM carry OpenFOAM's U,
  so they loosen with it. R7's agreement test, |delta| at most U_proc +
  U_of, is easier to pass. The allowance A, twice the largest miss
  (|delta| + U_of + oscillation) / D, grows with U_of, so the served
  bands widen. The hold-out's test, |D_proc - D_of| + U_of at most U_proc
  + A D_proc, tolerates a larger |delta| wherever U_of sets the worst
  miss: with every U_of three times larger and U dominating the misses,
  about three times larger. These tests can then only detect larger
  errors in the fitted solver. That is the price of a reference whose
  error is larger than first measured: the registered tests leaned on
  values of U_of that V3 shows can understate OpenFOAM's error by about
  2 times, so they claimed more than the evidence supports.

**Change 2, the blind checks.** Five new checks, run on OpenFOAM after
this amendment is confirmed, so that nobody has seen their results when
it is made: sharp tangent ogives on V3's H grid (`w6ref.sharp_spec`,
with Amendment 2's flat outer boundary; `ofref.BLIND`), with V3's
settings, levels, processes and boundary rules (R3, widened at most
twice). Each is judged as V3 is (`ofjudge.check_blind`): the drag on
levels 1 to 3 within its U, as amended, of the method of
characteristics' forebody pressure drag, within R4's limits, both ways.
Each one's difference is also reported over the registered U, for
information (`errorOverU`, `errorOverURegistered`).

| Check | Calibers | Mach | Tip half-angle; its shock; Mach on the tip cone | MOC drag on 320, 640, 1280 intervals | Reference (extrapolated) |
| --- | --- | --- | --- | --- | --- |
| B-ogive3M1.35 | 3 | 1.35 | 18.92 deg; 54.57 deg; 1.04 | 0.107659652, 0.107659938, 0.107660006 | 0.107660028 |
| B-ogive3M3 | 3 | 3 | 18.92 deg; 28.63 deg; 2.34 | 0.089916377, 0.089916521, 0.089916551 | 0.089916561 |
| B-ogive5M1.3 | 5 | 1.3 | 11.42 deg; 51.69 deg; 1.16 | 0.042818246, 0.042818119, 0.042818105 | 0.042818100 |
| B-ogive5M2 | 5 | 2 | 11.42 deg; 31.83 deg; 1.80 | 0.039655123, 0.039655440, 0.039655526 | 0.039655554 |
| B-ogive5M3 | 5 | 3 | 11.42 deg; 22.61 deg; 2.65 | 0.036658935, 0.036659129, 0.036659179 | 0.036659195 |

- Chosen to cover W6's bodies and Mach numbers where the method of
  characteristics gives an exact drag: the tangent ogives of 3 and 5
  calibers at Mach 1.3, 2 and 3. W6's Von Karman noses come to an
  infinite slope at a sharp tip, so their shock stands off and the method
  cannot start. The 3-caliber ogive at Mach 1.3 has subsonic flow behind
  its tip's shock (Mach 0.99 on the tip cone); the project's method
  refuses Mach 1.32 and marches Mach 1.35, which takes its place as the
  closest to W6's Mach 1.3. (The first draft took Mach 1.5, saying it was
  the nearest the method could march; the review found that false, and
  the check was moved to Mach 1.35 before anything ran.) The 3-caliber
  ogive at Mach 2 is V3 itself, and two of the five are V3's body at
  other Mach numbers.
- What they do not test. Nothing in this amendment tests whether the
  amended U covers the error on a capped or blunt nose: V5 passed under
  the registered U, so it cannot fail on a larger one; V4's step keeps
  the registered terms, and its containment under the amended U tests
  how U behaves at level 4, not whether it covers the error; and V2 does
  not use U. The blind checks do not test U_cap, the largest term
  on W6-like caps (1.19e-4 against a registered grid part of 5.3e-5 on
  the trials' capped ogive at Mach 1.3). They run on H grids with
  Amendment 2's bend, not on W6's C grids; their shocks are attached at a
  sharp tip, not detached ahead of a subsonic cap; and none is a Von
  Karman nose. They test the amended grid part on the flow where V3 found
  it too small.
- The references are the project's method of characteristics (0006,
  `src/validation/characteristics.ts`, the code the page's fitted solver
  is held to), run by `moc-references.test.ts` on 320, 640 and 1280
  intervals from a start line at 1e-3 L. The changes fall by 3.7 to 4.9
  per halving (second order, as in 0006), and by 8.6 on the 5-caliber
  ogive at Mach 1.3, whose changes are 1.3e-7 and 1.5e-8. The reference
  is the second-order extrapolation from 640 and 1280 intervals, which
  differs from the 1280 value by at most 2.9e-8. Moving the start line to
  2.5e-4 L changes the 640-interval drags by 5.6e-9 to 1.8e-8, and
  extrapolating at the observed order instead of second order moves the
  references by at most 4e-9: the references are good to about 5e-8. The
  same run gives V3's reference as a control: 0.098803408, against the
  registered 0.0988034. The reference's own error is not added to U
  (that would only loosen the check).
- The grids pass `checkMesh` ("Mesh OK.") on every level 0 to 3, on the
  first domain and widened once and twice (`checkMesh` on each grid as
  `ofref.write_polymesh` writes it). The largest skewness (the lowest to
  the highest over levels 0 to 3) and the largest non-orthogonality in
  degrees:

  | Check | Widened 0 times | Once | Twice |
  | --- | --- | --- | --- |
  | B-ogive3M1.35 | 1.87 to 2.47; 64.5 | 1.92 to 2.79; 69.1 | 2.02 to 3.04; 73.0 |
  | B-ogive3M3 | 1.12 to 1.26; 39.2 | 1.32 to 1.48; 45.6 | 1.61 to 1.67; 51.9 |
  | B-ogive5M1.3 | 1.39 to 1.75; 62.1 | 1.47 to 2.10; 67.1 | 1.52 to 2.40; 71.3 |
  | B-ogive5M2 | 0.94 to 1.02; 42.8 | 1.11 to 1.18; 49.2 | 1.26 to 1.40; 55.4 |
  | B-ogive5M3 | 0.84 to 0.90; 31.9 | 0.84 to 0.91; 37.9 | 0.98 to 1.05; 44.2 |

  Amendment 2's bend (the change of slope where the grid's lines cross
  the tip's shock at x = L/8, measured as Amendment 2 measured 17.9, 2.6
  and 6.6 degrees for V1 at Mach 1.3, V1 at Mach 3 and V3) is 17.8 degrees
  on B-ogive3M1.35, 3.0 on B-ogive3M3, 24.3 on B-ogive5M1.3, 8.9 on
  B-ogive5M2 and 4.1 on B-ogive5M3; B-ogive5M1.3's is sharper than any
  grid Amendment 2 looked at. Widened twice, B-ogive3M1.35 and
  B-ogive5M1.3 have faces above 70 degrees of non-orthogonality (110,
  479, 1,958 and 8,027 on levels 0 to 3 of the first; 26, 157, 745 and
  3,103 of the second), which `checkMesh` counts but passes. Every one is
  at least 2.25 times
  as far from the axis as the tip cone's shock line (the ogive's own
  shock lies inside that line), in the free stream.
- Five checks can show the amended U failing; their passing is evidence
  for it, not proof.

**Change 3, what decides.**
- Before any W6 case runs, every check must pass, judged with the
  amended U (V4 as change 1 says): V1 to V5, with V4's level 4, and the
  five blind checks.
- A blind check that gives no reference fails, with no rerun, no level 4
  and no other grid: that covers an R3 failure after widening twice, a
  ratio at or above 1, R4's limits under the amended U, and any other
  failure (as V3's rerun was final under Amendment 2).
- All five blind checks run and are reported, whatever the first ones
  give.
- If any blind check fails, the route goes back to the owner. No rule,
  of U or of anything else, changed in view of the blind checks' results
  may be judged on them; any later rule needs new checks whose results
  are unseen when it is made.
- V1 at Mach 3 may finish while this amendment is under review. Nothing
  in it changes in view of V1 at Mach 3's result, which is judged under
  the amendment as confirmed.
- The blind checks run in the lane V3 used, and in the other lane once
  V2 and V1 at Mach 3 have finished; the level 4 trial and V4's level 4
  follow, then the W6 cases and the hold-out.

The code: `ofjudge.py` (`FS`, the factor in `of_case`, `BLIND_MOC`,
`check_blind`, V4's two containments), `ofref.py` (`BLIND`,
`registered_build`) and `moc-references.test.ts`.

Its review. An independent review of the first draft (README and code at
3f0f5bba) reran the references, seven of the grids through `checkMesh`
and the judge on a copy of the committed runs, and found no B- run
anywhere. It passed the draft with changes. Required, all made above:
V4's containment under the amended U as well as the registered (the
draft said the factor could only loosen V4, which is false for the
containment, and contradicted change 3); the reason for the factor
stated with what was decided in view of V3, and the reason for leaving
U_total's monotone branch at 1.25 corrected or the factor applied to it
too (the second taken, as the convention cited requires); the
draft's false statement that Mach 1.5 was the nearest the method could
march (moved to Mach 1.35, which it marches); what the blind checks do
not test, said plainly; the amendment's effects on R7's tests, the
allowance and the hold-out; and the failure path made complete (no
reference is a failure; all five run and are reported; no rule changed
in view of their results is judged on them). Suggested, all taken: the
grids' bends and severely non-orthogonal faces; the references'
remaining error; the cost in numbers already seen; U_dist written
exactly; the State section; V5's two grid-part ratios; V1 at Mach 3
during the review; both ratios for the blind checks; the source for the
convention. Its confirmation (of the text and code at c3faf041) found
every change made and every number it reran matching, and confirmed
the amendment. Its five optional fixes are taken too: this paragraph's
account of the U_total change; the cost of the factor where U_total sets
the grid part; the severely non-orthogonal faces of levels 0 and 1; the
blind checks' two ratios in the judge's output; and the State section.

### Amendment 4 (2026-12-03, after the K = 100 margin test passed; the owner's decision; a draft, to be reviewed independently before use)

Made after results, and said so. The owner chose the K = 100 margin
test (2026-12-01) on terms set before it ran: if it passed, this
amendment (K = 100 on every level and run) is drafted and reviewed
independently before use; then every check runs again (V1 to V5, with
V4's level 4) and five new blind checks are made, their answers unseen.
It passed on 2026-12-03 (OpenFOAM's checks, the K = 100 margin test).
When it was made, under K = 10 V1 to V3, V5 and Amendment 3's five
blind checks had passed (V3 and V1 at Mach 3 under Amendment 3), V4's
level 4 and every W6 case had not run, and no check, blind check or W6
case had run at any K but 10.

**Change 1, the limiter.** O3's gradients are `cellVenkatakrishnan
Gauss linear 100` (Venkatakrishnan's limiter with eps^2 = (100 h)^3)
on every level, 0 to 4, of every run: the checks, the blind checks, the
W6 cases and the hold-out. Nothing else in O3 changes
(`ofref.REGISTERED`, whose settings' hash changes with it, as every
record's must).

The reason. On the level 4 trial's capped ogive at Mach 1.3 (r_n/R
0.10), level 4 at K = 10 reached its limit of 100,000 having neither
converged nor stalled: it cycled, its residual between 1e-1.46 and
1e-1.34 and its drag swinging by up to 5e-7 either way (8e-6 of
itself). By the registration no level 4 runs, V4's or R4's fallback,
until a level 4 trial converges or stalls by 100,000 (O3), so V4 could
not be judged and no W6 case could run. A smaller step does not damp
the cycle (it belongs to the spatial scheme), and a larger K does: on
that trial K = 20 still cycled and K = 30 converged to its residual
floor (the trials on level 4's cycle, above). On K = 30's margin test
(the 4-caliber ogive at r_n/R 0.03, W6's smallest cap, at Mach 1.3,
levels 0 to 4 from the start) level 4 at K = 30 cycled to its limit.
From that cycling state K = 60 still cycled and K = 100 ended the
cycle (the larger-K trial). Run from the start as the registered runner
runs a check, K = 100's levels 0 to 4 on the same case did what the
scheme needs: levels 2 to 4 counted under the registered rules and
level 4 stalled at 55,000 iterations (the K = 100 margin test).

What was decided with what in view. K = 100 was chosen after K = 30's
margin test and the larger-K trial, on the margin test's one case; the
test that passed it had its terms set before it ran. No check, blind
check or W6 case has run at K = 100: nothing in this amendment was
chosen in view of any of their results at K = 100. Its margin is
thin: K = 100 is 1.67 times the largest K seen to cycle (60, on the
one case), and its level 4's residual sat 0.105 decades inside the
stall rule's 1e-9.

What it costs, and what it does not show.
- It moves every level's drag. From K = 10 to 30 the screening cases'
  levels 1 and 2 moved by up to 1.0e-3 of the drag and level 0 by up
  to 3.4e-3 (the K = 30 screening, above); from K = 30 to 100 the
  margin case's levels 1 to 4 moved by 1.3e-7, 1.4e-5, 9.8e-6 and
  3.2e-7 of it (that last against K = 30's cycle's mean). Whether the
  levels converge toward the exact drag as well at K = 100 as at K = 10
  is what the checks below measure; nothing yet does.
- Less limiting means larger overshoots at shocks, most on the coarse
  levels, where eps (which grows as (K h)^1.5) is largest. K = 100's
  eps is 31.6 times K = 10's on the same cell and 6.1 times K = 30's.
  K = 30 was screened from the free stream on five cases, Mach 3's
  hemisphere among them, and every level 1 and 2 converged; K = 100 has
  run from the free stream only on the margin case, at Mach 1.3. The
  set-up trials found that unlimited gradients do not survive Mach 3
  (item 16). So K = 100 may fail to start a coarse level at Mach 3
  (V5's hemisphere is the hardest case); a check that fails that way
  fails (change 3).
- It does not show that every level 4 settles. The margin case's level
  4 floor was 1e-9.16, on W6's smallest cap at Mach 1.3; the
  registration notes that floors rise about 0.3 decades a level and may
  differ with the cap and the Mach number. A level 4 whose floor is
  above 1e-9 runs to its limit and counts only by R3's iterative rule,
  as registered (O3).
- A restart is not exact. When a container restart cut a window short,
  the rerun from the save before it differed from the lost run's records
  by up to 0.07 decades in the residual and 1.2e-12 of the drag (the K =
  100 margin test, above). Every level that runs over more than one
  window carries differences of that size; a stall decision closer than
  that to the rule's 1e-9 could go either way.
- Time: every check runs again, the five earlier blind checks too, and
  V4's level 4 on two cases (V2's at Mach 1.3 and 2); the margin case's
  level 4 alone took about 95,000 s of solver time on four processes.

**Change 2, which checks run.** Everything runs again at K = 100 from
the free stream, judged exactly as before (R1 to R9, Amendments 1 to 3)
except as change 3 says:
- V1 (Mach 1.3 and 3), V2 (Mach 1.3, 2 and 3), V3 and V5 (Mach 2 and
  3), each widened as R3 says; V4, with level 4 of V2 at Mach 1.3 and 2.
- Amendment 3's five blind checks, which are checks under its change 3.
  Their K = 10 results have been seen, so they are no longer blind, but
  they are exact tests and K = 100 was not chosen in view of them; they
  must pass as before.
- Five new blind checks, whose results nobody has seen: sharp tangent
  ogives on V3's H grid with Amendment 2's flat outer boundary
  (`ofref.BLIND2`), judged as Amendment 3's are (`ofjudge.check_blind`),
  against the method of characteristics' forebody pressure drag
  (`moc-references.test.ts`, as for Amendment 3's).

  | Check | Calibers | Mach | Tip half-angle; its shock; Mach on the tip cone | MOC drag on 320, 640, 1280 intervals | Reference (extrapolated) |
  | --- | --- | --- | --- | --- | --- |
  | B2-ogive4M1.3 | 4 | 1.3 | 14.25 deg; 53.25 deg; 1.10 | 0.064761794, 0.064761859, 0.064761871 | 0.064761875 |
  | B2-ogive4M2 | 4 | 2 | 14.25 deg; 33.42 deg; 1.73 | 0.059353152, 0.059353515, 0.059353607 | 0.059353638 |
  | B2-ogive4M3 | 4 | 3 | 14.25 deg; 24.66 deg; 2.54 | 0.054483681, 0.054483878, 0.054483926 | 0.054483941 |
  | B2-ogive3M2.5 | 3 | 2.5 | 18.92 deg; 31.63 deg; 1.98 | 0.093688340, 0.093688589, 0.093688649 | 0.093688668 |
  | B2-ogive5M1.6 | 5 | 1.6 | 11.42 deg; 40.10 deg; 1.44 | 0.041306874, 0.041307201, 0.041307283 | 0.041307310 |

  - Chosen by a rule, before any of them ran: the 4-caliber ogive (the
    fineness between W6's 3 and 5 that no sharp check has used) at W6's
    three Mach numbers, and one each of 3 and 5 calibers at a Mach
    number between W6's (3 calibers at 2.5, 5 calibers at 1.6; which
    took which was an arbitrary choice, made before either ran). With
    Amendment 3's five and V3, the sharp ogives then cover 3, 4 and 5
    calibers at seven Mach numbers from 1.3 to 3. These five were the only
    candidates computed: none was replaced after its reference, its
    grids or anything else about it was seen.
  - The references: the same code and run as Amendment 3's, which
    reproduced Amendment 3's five references and V3's control
    (0.098803408) to every digit. The changes fall by 3.9 to 5.3 per
    halving (second order); the extrapolation is at most 3.1e-8 from the
    1280-interval drag; moving the start line to 2.5e-4 L changes the
    640-interval drags by 1.7e-9 to 1.0e-8; extrapolating at the
    observed order instead moves them by at most 1.4e-9. They are good to
    about 5e-8, as Amendment 3's.
  - The grids pass `checkMesh` ("Mesh OK.") on every level 0 to 3, on
    the first domain and widened once and twice (`checkMesh` on each grid
    as `ofref.write_polymesh` writes it, `openfoam/trials/a4mesh.py`,
    which reproduces Amendment 3's figures for B-ogive5M1.3). The largest skewness (the
    lowest to the highest over levels 0 to 3) and the largest
    non-orthogonality in degrees:

    | Check | Widened 0 times | Once | Twice |
    | --- | --- | --- | --- |
    | B2-ogive4M1.3 | 1.58 to 2.05; 63.4 | 1.64 to 2.44; 68.2 | 1.83 to 2.78; 72.2 |
    | B2-ogive4M2 | 1.08 to 1.21; 44.6 | 1.31 to 1.41; 50.9 | 1.47 to 1.60; 57.0 |
    | B2-ogive4M3 | 0.83 to 0.90; 34.5 | 0.98 to 1.09; 40.6 | 1.15 to 1.29; 47.0 |
    | B2-ogive3M2.5 | 1.23 to 1.38; 42.6 | 1.47 to 1.59; 49.0 | 1.69 to 1.83; 55.2 |
    | B2-ogive5M1.6 | 1.17 to 1.26; 51.5 | 1.31 to 1.48; 57.5 | 1.41 to 1.81; 63.0 |

    Amendment 2's bend (measured as Amendment 3 measured it,
    `openfoam/trials/a4bend.py`, which reproduces its eight figures) is 21.9 degrees on B2-ogive4M1.3, 7.6
    on B2-ogive4M2, 3.6 on B2-ogive4M3, 4.2 on B2-ogive3M2.5 and 14.4 on
    B2-ogive5M1.6, none sharper than B-ogive5M1.3's 24.3. Widened twice,
    B2-ogive4M1.3 has faces above 70 degrees of non-orthogonality (79,
    327, 1,373 and 5,579 on levels 0 to 3), which `checkMesh` counts but
    passes.
  - What they do not test, as Amendment 3's do not: U on a capped or
    blunt nose, U_cap, W6's C grids, a detached shock ahead of a
    subsonic cap, a Von Karman nose. They test the scheme at K = 100,
    and U's grid part, on flows where the exact drag is known.

**Change 3, what decides.**
- Before any W6 case runs, every check of change 2 must pass at K = 100:
  V1 to V5 with V4's level 4, Amendment 3's five blind checks and the
  five new ones. Their verdicts under K = 10 are kept, in the sections
  below, as history; they decide nothing now. Amendment 3's change 3
  applies to all ten blind checks (a blind check that gives no reference
  fails, with no rerun, no level 4 and no other grid; all run and are
  reported whatever the first give).
- V5's reproduction test (O5: each level's drag against the set-up
  trials' on the same domain) compared runs made with the same settings.
  The trials ran at K = 10, so at K = 100 the comparison is not a
  reproduction: it is reported, for information (what K moved), and not
  judged. V5's other tests are unchanged.
- If any check fails, the route goes back to the owner; no rule changed
  in view of the results at K = 100 may be judged on them, and any later
  rule needs new checks whose results are unseen when it is made.
- Order: V5 at Mach 3 first, then V5 at Mach 2, where K = 100 is least
  tried (change 1), so that a failure there is found before the rest
  run; then the other checks and the blind checks, two at a time as
  before; then V4's level 4; then the W6 cases and the hold-out.

The records. The K = 10 runs move, unchanged, from `runs-of/` to
`runs-of-K10/` (where the sections below name `runs-of/` for a K = 10
run, read `runs-of-K10/`); `runs-of/` then holds the K = 100 runs as
they finish.
`ofjudge.py` judges only records whose settings' hash is the registered
one, so it cannot judge a K = 10 record as a K = 100 one.

The code: `ofref.py` (`REGISTERED`'s `grad`, `BLIND2`,
`registered_build`), `ofjudge.py` (`BLIND_MOC`'s five new references,
the ten blind checks in the verdict, V5's reproduction reported and not
judged at K = 100) and `moc-references.test.ts` (the five new cases);
`openfoam/trials/a4mesh.py` and `a4bend.py` check the new grids.

## The review of OpenFOAM's registration (2026-11-23)

An independent review of the section above, `ofref.py`, `ofjudge.py` and
the OpenFOAM modules as committed at b7bee1d0, before any check ran. It
read the trials' records and tested the judge on them; it ran no
OpenFOAM. Verdict: **pass with changes**, nothing to run until they are
made and confirmed. Each change below is made in the section above and
the code, and goes back to the reviewer for confirmation.

Required:
1. Convergence was read from the monitor's last five rows at each poll,
   and the record's flag again from the last five rows when the solver
   stopped: the ogive at Mach 1.3's level 3 first had five rows in a row
   at or below 1e-10 at 34,170 and ran on, and a converged level could
   have been recorded as not converged (and refused). Now every row is
   read, the record keeps `convergedAt`, and the judge takes convergence
   only from five rows in a row in `monitor.csv` ending there; it also
   recomputes the iterative measures from `monitor.csv` for R3's rule
   (before, only Amendment 1's branch checked them) and checks a stop at
   the limit against it.
2. The regional change on faces took the coarser level's face values at
   the finer faces' centres, whose sum is not the drag's change, and it
   came out smaller than the exact change in places (the hemisphere at
   Mach 2, levels 1 to 2: 6.1e-5 against 1.16e-4). It is now the change
   of each region's drag integral, from the nested faces (O4). On the
   trial ogives the estimate becomes U = 1.72e-4 (0.277% of D; ratio
   0.35) at Mach 1.3 and 1.38e-4 (0.248%; ratio 0.54) at Mach 3, against
   item 17's 0.282% and 0.228%. The face-level change stays point by
   point (O4 says why). This moves V5's ratio gate on levels the trials
   have seen; V5's judged runs are now on widened domains (below).
3. V2 measured total pressure against pitot's total pressure, which is
   looser than R5's Cp against pitot's Cp by 1.58 at Mach 1.3, 1.21 at
   Mach 2 and 1.09 at Mach 3. It is now in R5's terms (O5). On the trial
   ogives' level 3: 0.91% and 2.29% (Mach 1.3), 0.51% and 1.92% (Mach 3)
   for the axis's wall cell and the worst cap face.
4. Blindness: the section now says that O4's cap term and V2's test of
   every cap face were written after the hemisphere's wall total
   pressures and its differences from the fitted values were seen (with
   the numbers), and that the level 4 trial changes nothing but level 4's
   limit, with V4's two tests on it recorded whatever they give.
5. `python3 -I ofref.py` did not find `w6ref` (the script's folder is off
   the path under -I); it now puts its own folder on the path.
6. Nothing tied a run to the libraries built: each record now keeps every
   run's build (OpenFOAM's build string and the two libraries' SHA-256)
   and its number of processes, and the judge requires the registered
   ones (O3). The installed libraries were checked against the committed
   sources by the review.

The runner's changes were tried on a live run before going back to the
reviewer (the ogive at Mach 3's level 0, off every list, in the
scratchpad): its solver killed by a signal left no record, and the level
resumed from its last save; the first try caught a fault in the new
convergence scan (it stopped reading after its first poll, and the level
ran on to a stall stop at 20,000 past a five-row run ending at 13,680),
fixed in 5b815d82; on the second, killed after its 5,000 save and
resumed, it converged with `convergedAt` 13,670, the record carrying its
build, processes and files' hashes, and `converged_held` accepting it.

Optional, taken: a level the stall rule stopped counts with Amendment 1's
charge if both drift tests fail on its round-off (O3); the seed's hash
against the level below's solution, and the SHA-256 of `monitor.csv` and
`wall.csv`, checked by the judge; a solver stopped by a signal from
outside leaves no record (true on one process only: O3, corrected under
Amendment 2); the case's lock held by the solver; the
monitor's two tables paired by iteration; the wall's cell on the axis
recorded outright for V2; V5 widens at Mach 2 too (level 1's outer |Cp|
1.28e-6), so its judged run there is blind on every level; a V5 level
that does not give its trial's drag (to within the sum of the two runs'
iterative ranges, or 1e-12 of the drag) fails V5; the widening in
each verdict row; the notes on E at cell centres, Amendment 1's 8,000
eighths, the floor's cause (not established), the gas's constants (4e-6
in Cp), and V4 taking estimates whatever their ratios, as `judge.py`
does.

Optional, not taken: a trial of the residual's floor on a small cap
(0.03). A cap whose level 3 sits above 1e-9 runs to its limit and counts
only by R3's rule, which can refuse it but never accept a wrong value;
the section says so.

The review also found sound: the settings item by item against O3; Heun's
step and the limiter in the modules; O1 (the faces' drag and OpenFOAM's
force agree to 1.4e-12 or better on every trial level); item 17's
numbers, reproduced from the records; U_cap at 1.5 to 2 times R4's
form applied to the axis cell; the stall rule and its check; R3's rule
on OpenFOAM's histories (of 134 truncations it accepts, one charged a
range the later drag left, at iteration 2,000, none near the limits);
the widening and its kept attempts; `TRIAL_V5`; resumption after a
deadline; V1, V3 to V5, both ways, the hold-out and the verdict as
`judge.py` has them; and the blindness as disclosed (the trials' cases,
an empty `runs-of/`, SU2's records only for V1, V3 and V5).

The confirmation (the same reviewer, at cb710884, from the code and the
text): all six required changes confirmed; the two changes that loosen
something taken as acceptable (a stall-stopped level's charge: the test
it waives is chance on round-off and the charge stays, both ways; V5's
tolerance: a pass condition the reviewed section did not have, sound for
its cause). One wording fix (O3's bound on that charge is about 8e-5 of
the drag under the code's 1e-8 condition, not 8e-6) and one suggestion
(V5's tolerance on the sum of the two ranges, not the larger), both made.
Also noted, harmless: `converged_held` accepts any five-row window ending
at `convergedAt`, not only the first; a fast level runs some rows past
its `convergedAt` before OpenFOAM rereads its control file. With that,
the registration is in force and the checks may run (O9's (2)).

## OpenFOAM's checks (O5), as they finish

Run by `ofqueue.sh` in two lanes (V5 at Mach 2, then V2 at Mach 1.3, V1
at Mach 1.3 and V3; V5 at Mach 3, then V2 at Mach 2 and 3 and V1 at Mach
3), each level's record, `monitor.csv` and `wall.csv` committed in
`runs-of/` as it finishes. Judged by `ofjudge.py --checks-only`, exactly as
registered; the verdict file is not kept.

| Check | Value | Fitted | Difference | U | Difference / U (grid part) | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| V5, hemisphere-cylinder, Mach 2 | 0.7883893 | 0.788934 | -5.4e-4 (-0.069%) | 6.05e-3 (0.77%) | 0.087 (0.44) | pass |
| V5, hemisphere-cylinder, Mach 3 | 0.8484715 | 0.849320 | -8.5e-4 (-0.100%) | 3.68e-3 (0.43%) | 0.23 (0.57) | pass |

- V5 at Mach 2 (2026-11-23). R3's boundary check sent it to the domain
  widened once: the first attempt's level 1 had |Cp| 1.3e-6 against the
  outer boundary (kept as `runs-of/V5-hemisphereM2.try1`). Its levels 0
  and 1 give H2K10's drags to 7.7e-13 and 1.2e-12. Widened, levels 1 to
  3 have |Cp| 5.4e-10, 1.6e-13 and 1.8e-13 against the outer boundary and
  converged (to 1e-10) at 11,060, 18,560 and 26,420 iterations, so no
  iterative error is charged. The drags on levels 1 to 3, 0.7885211,
  0.7881666 and 0.7883893, are not monotone, so U_total is 3 times the
  larger change of the drag (3.5e-4, from level 1 to 2): U_grid 1.06e-3
  (0.13%); the ratios are 0.63 (regions) and 0.47 (faces). U_cap is
  4.99e-3 (E on level 2; 2.76e-3 on level 3): the cap's wall total
  pressure is off by at most 2.1% on level 2 and 1.2% on level 3. The
  difference is within U plus the fitted band, and within the grid part
  alone; the same both ways. **Pass.**
- V5 at Mach 3 (2026-11-24). Widened once too: the first attempt's
  level 1 had |Cp| 1.0e-4 against the outer boundary (kept as
  `runs-of/V5-hemisphereM3.try1`). That attempt's levels 0 and 1 give
  H3K10b's drags to 1.8e-13 and 3.4e-14, and the widened run's give
  H3K10w1's to 1.3e-13 and 3.7e-14. Widened, levels 1 to 3 have |Cp|
  4.3e-9, 7.2e-14 and 7.7e-14 against the outer boundary. Level 2
  converged at 16,110 iterations. Levels 1 and 3 ran to their limits
  (40,000 and 60,000) and count by R3's iterative rule: level 1 as in its
  trial (residual about 1e-6.8, drag range 1.4e-10); level 3 with its
  residual flat at about 1e-3.25 from about 7,000 iterations on, while its
  drag ranged over 5.9e-13 in its last quarter (drift 4.8e-15). U_iter is
  1.4e-10. Level 3's residual (looked at after the run, in its last
  save's d(rho)/dt) is chatter on the bow shock at about x = 0.23, r =
  0.72, where the flow behind the shock is at Mach 1.6: every cell whose
  density moves by more than 1e-8 per unit pseudo-time is in supersonic
  flow (x at least 0.14), and on the wall the motion reaches 1e-8 only
  from x = 0.54 on, on the cylinder, which carries no drag (at most
  3.7e-9 on the hemisphere's faces). The drags on levels 1 to 3,
  0.8467342, 0.8478016 and 0.8484715, are monotone (order 0.67): U_grid
  1.41e-3 (0.17%); the ratios are 0.63 (regions) and 0.40 (faces). U_cap
  is 2.27e-3 (E on level 2; 8.7e-4 on level 3): the cap's wall total
  pressure is off by at most 1.5% on level 2 and 0.87% on level 3. The
  difference is within U plus the fitted band, and within the grid part
  alone; the same both ways. **Pass.**
- Both V5 drags are below the fitted values, by 0.069% at Mach 2 and
  0.100% at Mach 3, each within its grid part.

V2 is judged on the finest level used (level 3): the total pressure of
the wall's cell on the axis, and of every cap face's cell, against
pitot's, each within 3% of pitot's Cp.

| Check | Axis's first cell (of pitot's Cp) | Worst cap face (of pitot's Cp) | Verdict |
| --- | --- | --- | --- |
| V2, capped ogive, Mach 1.3 | +0.57% (+0.91%) | +1.44% (+2.28%) | pass |
| V2, capped ogive, Mach 2 | +0.90% (+1.10%) | +2.08% (+2.53%) | pass |
| V2, capped ogive, Mach 3 | +0.47% (+0.51%) | +1.77% (+1.93%) | pass |

- V2 at Mach 1.3 (2026-11-24). Level 0 ran to its limit (30,000
  iterations, residual 1e-6.45); it is not a level used. Levels 1 and 2
  converged at 23,430 and 19,630 iterations. Level 3's residual fell to
  about 1e-9.87 by 33,000 iterations and stayed there; the stall rule
  stopped it at 40,000 (every residual of its last quarter at or below
  1e-9, its drag's range 4.6e-13 and drift 8.4e-14, against a bound of
  6.2e-11). |Cp| against the outer boundary is 9.2e-8, 4.3e-11 and
  7.6e-13 on levels 1 to 3. On level 3 the axis's first cell's total
  pressure is 0.57% above pitot's, and the 38 cap faces are within 1.44%;
  the worst is the second face from the axis. That face was also the
  worst on level 2, at 2.14% (3.39% of pitot's Cp, which would fail; V2 is
  judged on the finest level used). The axis's first cell is 6.7%, 1.9%,
  0.62% and 0.57% off on levels 0 to 3. The drags on levels 1 to 3,
  0.0624216, 0.0623564 and 0.0623407, are V4's, judged once its level 4
  has run. **Pass.**
- V2 at Mach 2 (2026-11-24). Levels 0 and 1 converged at 19,570 and
  15,220 iterations. Levels 2 and 3 stopped by the stall rule at 30,000
  (half their limit, the first save it is tested at), with residuals
  flat at about 1e-9.75 and 1e-9.42: every residual of their last
  quarter at or below 1e-9, their drags' ranges 1.6e-13 and 2.0e-13 and
  drifts 2.9e-15 and 4.2e-14, against a bound of 5.9e-11. |Cp| against
  the outer boundary is 6.1e-11, 1.0e-13 and 1.3e-13 on levels 1 to 3.
  On level 3 the axis's first cell's total pressure is 0.90% above
  pitot's, and the 38 cap faces are within 2.08%. On level 2 the worst
  cap face was 3.13% (3.81% of pitot's Cp, which would fail; V2 is
  judged on the finest level used). The axis's first cell is 9.5%, 3.9%,
  1.12% and 0.90% off on levels 0 to 3. The drags on levels 1 to 3,
  0.0586348, 0.0586151 and 0.0586148, are V4's, judged once its level 4
  has run. **Pass.**
- V2 at Mach 3 (2026-11-24). Every level's `checkMesh` reports "Mesh
  OK." (largest skewness 0.62 to 0.66). Level 0 converged at 17,230
  iterations. Levels 1 to 3 stopped by the stall rule at half their
  limits (20,000, 30,000 and 30,000 iterations), with residuals flat at
  about 1e-9.74, 1e-9.46 and 1e-9.13: every residual of their last
  quarter at or below 1e-9, their drags' ranges 2.2e-13, 7.0e-14 and
  6.4e-14 and drifts 1.1e-14, 6e-16 and 2.0e-15, against a bound of
  5.4e-11. |Cp| against the outer boundary is 3.2e-11, 4.2e-14 and
  5.5e-14 on levels 1 to 3. On level 3 the axis's first cell's total
  pressure is 0.47% above pitot's, and the 38 cap faces are within 1.77%.
  On level 2 the worst cap face was 2.77% (3.02% of pitot's Cp, which
  would fail; V2 is judged on the finest level used). The axis's first
  cell is 8.6%, 3.8%, 0.58% and 0.47% off on levels 0 to 3. The drags on
  levels 1 to 3 are 0.0542385, 0.0542265 and 0.0542224 (V4 is not run at
  Mach 3). **Pass.**

V1 at Mach 1.3 failed on its first grid, on the mesh, not on the flow.
Under Amendment 2 it was rerun on the changed grid, and passes; that run
is its verdict. V1 at Mach 3 ran on Amendment 2's grid after Amendment 3
was in force, and is judged under it.

| Check | V1(a): worst face's Cp off Taylor-Maccoll (limit 0.1%) | V1(b): drag to x = 2.3126 | Verdict |
| --- | --- | --- | --- |
| V1, cone, Mach 1.3, first grid | 0.0062% (79 faces) | not judged: no level's `checkMesh` reports "Mesh OK." | fail (set aside by Amendment 2) |
| V1, cone, Mach 1.3, Amendment 2's grid | 0.0059% (79 faces) | 0.0754731 against the exact 0.0754683: 4.8e-6 (0.0064%), U 1.0e-5 (0.013%) | pass |
| V1, cone, Mach 3, Amendment 2's grid | 0.019% (79 faces) | 0.0474360 against the exact 0.0474416: -5.6e-6 (-0.0118%), U 7.2e-6 (0.0151%; registered 2.4e-6) | pass (0.78 of U; 2.35 of the registered U) |

- V1 at Mach 1.3 on Amendment 2's grid (2026-11-24). Every level's
  `checkMesh` reports "Mesh OK.": the largest skewness is 2.18, 1.87,
  2.32 and 1.94 on levels 0 to 3, and the largest non-orthogonality 60.7
  to 61.5 degrees. Levels 0 to 3 converged at 21,930, 16,050, 7,560 and
  8,140 iterations, with |Cp| against the outer boundary 2.8e-8,
  8.3e-13, 1.2e-12 and 1.7e-12. V1(a): on level 3 the 79 faces from L/3
  to 0.8L are within 0.0059% of the cone's Taylor-Maccoll Cp (0.1270).
  V1(b): the drags to x = 2.3126 on levels 1 to 3, 0.0755102, 0.0754823
  and 0.0754731, are monotone (order 1.61); U is the change of the
  drag's distribution by regions from level 2 to 3, 1.0e-5 (0.013%; ratio
  0.32, taken as 0.5), and no iterative error is
  charged. The difference from the exact 0.0754683 is 4.8e-6 (0.0064%),
  0.48 of U; the same both ways. **Pass.** The first grid's figures
  (below) were 0.0062% and 0.0754730: the grid change, ahead of the
  cone's shock, moved level 3's drag to x = 2.3126 by 6.8e-8 (9e-7 of
  itself), against U of 1.0e-5.
- V1 at Mach 1.3 on the first grid (2026-11-24). Level 0 ran to its limit (30,000
  iterations, residual 1e-6.04); levels 1 to 3 converged at 27,680, 9,810
  and 8,490 iterations, with |Cp| 1.2e-12 or less against the outer
  boundary. O5 requires every level's `checkMesh` to report "Mesh OK.";
  on this grid it reports "Failed 1 mesh checks" on every level: the
  largest skewness is 4.63 against OpenFOAM's limit of 4, on 11, 22, 45
  and 92 faces of levels 0 to 3. So V1(b) is not judged and V1 at Mach
  1.3 fails. **Fail.** The registration's statement that `checkMesh`
  passes the H grids was not true of this one.
- What the skewed faces are (looked at after the verdict, on level 1).
  All 22 are boundary faces where the free stream is fixed: 19 on the
  outer line, from x = -0.01 to 0.08 (r 1.50 to 1.67), where the grid's
  lines across the flow meet that line, which is steep at Mach 1.3 (62
  degrees to the axis); and 3 on the inflow boundary just below its
  corner with the outer line (x = -0.5, r 0.54 to 0.59). They are ahead of
  the cone's shock: the flow in the four cells nearest each is the free
  stream to 1e-9 in pressure and temperature. The same `checkMesh` passes
  every level of the cone at Mach 3 (largest skewness 1.47) and of V3's
  ogive (2.84).
- For information only, not a verdict: with the mesh test set aside,
  V1(b) gives 0.0754730 against the exact 0.0754683, a difference of
  4.7e-6 (0.0063%), within U = 9.6e-6 (0.013%; monotone, order 1.64); the
  same both ways.
- V1 at Mach 3 on Amendment 2's grid (2026-11-25). Every level's
  `checkMesh` reports "Mesh OK.": the largest skewness is 0.88, 0.95, 0.97
  and 0.99 on levels 0 to 3. Levels 0 to 2 converged at 7,140, 5,420 and
  3,220 iterations. Level 3's residual reached about 1e-9.83 by 4,000
  iterations and stayed there; the stall rule stopped it at 30,000 (half
  its limit; every residual of its last quarter at or below 1e-9, its
  drag's range 1.9e-13 and drift 5.8e-16, against a bound of 8.0e-11).
  |Cp| against the outer boundary is 1.2e-13, 2.5e-13 and 5.1e-13 on
  levels 1 to 3. V1(a): on level 3 the 79 faces from L/3 to 0.8L are
  within 0.019% of the cone's Taylor-Maccoll Cp (0.0798). V1(b): the
  drags to x = 2.3126 on levels 1 to 3, 0.0474407, 0.0474370 and
  0.0474360, are monotone (order 2.03), so U_total is 9.3e-7 (3.9e-7
  registered). The change of the drag's distribution by regions from
  level 2 to 3 is 2.39e-6 (ratio 0.33, taken as 0.5), so U_dist is 7.16e-6 (2.39e-6
  registered); level 3's iterative error, 1.9e-13 (its drag's range), is
  charged, and U is 7.16e-6 (0.0151%). The difference from the exact
  0.0474416 is -5.6e-6 (-0.0118%), 0.78 of U; the same both ways.
  **Pass.** Under the registered U (2.39e-6) the difference would be 2.35
  of it, a fail: this check is a second case, after V3, where the
  registered U is too narrow and Amendment 3's covers the difference. It
  ran only after Amendment 3 was in force, so its result played no part
  in choosing it, but it is not one of the amendment's five blind
  checks.
- V1 at Mach 3's level 3 was killed twice by restarts of the machine
  (2026-11-25, about 00:36 and 01:39 UTC), each time without a save. Each
  time it went on from its last regular save (20,000, then 25,000
  iterations), as after a window's end, and redid the iterations past
  it: about 4,500, then 2,500. Over the redone iterations the resumed
  run's drag matches the killed run's to 1.9e-12 and 1.7e-12 of itself,
  and its residual to 0.024 and 0.016 decades. The level's monitor holds
  the resumed runs' rows (a later start's row replaces an earlier one at
  the same iteration), ending at 30,000, the record's iterations.

V3 fails, on Amendment 2's grid. By O5 no W6 case runs and the route goes
back to the owner; by Amendment 2 the rerun is final.

| Check | Drag | Exact (MOC, 0006) | Difference | U | Difference / U | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| V3, TN 3716 ogive, Mach 1.98, Amendment 2's grid | 0.0987726 | 0.0988034 | -3.08e-5 (-0.031%) | 1.59e-5 (0.016%) | 1.94 | **fail** |

- V3 on Amendment 2's grid (2026-11-24). Every level's `checkMesh`
  reports "Mesh OK.": the largest skewness is 1.45, 1.51, 1.55 and 1.58
  on levels 0 to 3. Levels 0 to 3 converged at 10,180, 7,900, 4,500 and
  5,100 iterations, with |Cp| against the outer boundary 3.0e-9,
  2.7e-13, 6.7e-13 and 8.1e-13. The drags on levels 1 to 3, 0.0988067,
  0.0987728 and 0.0987726, are monotone, but their changes (3.4e-5, then
  1.2e-7) give an order of 8.2, so U_total is only 4.9e-8, and U is the
  change of the drag's distribution by regions from level 2 to 3, 1.59e-5
  (0.016%; ratio 0.15, taken as 0.5). No iterative error is charged and R4's limits pass. The
  difference from the method of characteristics' 0.0988034 is -3.08e-5
  (-0.031%), 1.94 times U; the same both ways. **Fail.**
- The grid change is not the cause: on the first grid, levels 0 to 2
  gave +0.123%, +0.002% and -0.031% of 0.0988034 (Amendment 2, for
  information); on the new grid, +0.125%, +0.003% and -0.031%.
- Where the difference is (looked at after the verdict, for information
  only). The MOC's own wall pressures (its march on 1,280 intervals,
  integrated over the ogive's radius) give 0.0988034 to every digit.
  Against their running total, level 3's drag falls short from x = 0.05
  L on: by 1.6e-6 at 0.05 L, 1.3e-5 at 0.2 L and 3.0e-5 at 0.5 L, and
  about the same from there to the base. Over the same stretch (0.2 L
  to 0.5 L) the wall cells' total pressure is below its exact value
  (behind the shock of the 18.9 degree tip cone) by 0.37% to 0.41%,
  0.21% to 0.22% and 0.11% to 0.12% on levels 1 to 3. It halves with
  each level, first order, which is consistent with an entropy error
  from the shock captured at the sharp tip (not established).
  The total drag hides it: levels 2 and 3 differ by 1.2e-7 in total,
  but their running totals differ by up to 7.6e-6 along the nose, so the
  errors cancel in the sum. U from levels 1 to 3 covers about half of
  the difference. SU2's V3 (above) was +0.076% with a U of 0.25%.
- Under Amendment 3 (the owner's decision after this failure, in force
  since): V3's U is 4.76e-5 and its difference 0.65 of it, so V3 now
  passes as judged; by the amendment's own terms that pass is not
  evidence for it, and the five blind checks decide.

### The blind checks (Amendment 3), as they finish

Each is judged as V3 is, under Amendment 3, on levels 1 to 3, against
the method of characteristics' forebody pressure drag (Amendment 3's
table). The difference is also given over the registered U, for
information.

| Check | Drag | Exact (MOC) | Difference | U | Difference / U | Difference / registered U | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-ogive5M1.3, 5-caliber tangent ogive, Mach 1.3 | 0.0428258 | 0.0428181 | +7.66e-6 (+0.018%) | 5.88e-5 (0.137%) | 0.13 | 0.39 | pass |
| B-ogive3M1.35, 3-caliber tangent ogive, Mach 1.35 | 0.1076642 | 0.1076600 | +4.15e-6 (+0.0039%) | 1.69e-4 (0.157%) | 0.025 | 0.074 | pass |
| B-ogive3M3, 3-caliber tangent ogive, Mach 3 | 0.0898434 | 0.0899166 | -7.32e-5 (-0.081%) | 1.43e-4 (0.159%) | 0.51 | 0.91 | pass |
| B-ogive5M3, 5-caliber tangent ogive, Mach 3 | 0.0366504 | 0.0366592 | -8.82e-6 (-0.024%) | 2.27e-5 (0.062%) | 0.39 | 0.93 | pass |
| B-ogive5M2, 5-caliber tangent ogive, Mach 2 | 0.0396556 | 0.0396556 | +1.2e-10 (+0.0000003%) | 2.42e-5 (0.061%) | 0.000005 | 0.000015 | pass |

All five pass, under the amended U and also under the registered one
(the largest differences are 0.51 and 0.93 of them). The amended U has
been in force since Amendment 3 was confirmed and stays so; five checks
are evidence for it, not proof, and they do not test U_cap (see
Amendment 3).

- B-ogive5M1.3 (2026-11-24). Every level's `checkMesh` reports "Mesh
  OK.": the largest skewness is 1.39, 1.51, 1.64 and 1.75 on levels 0 to
  3. Levels 0 to 3 converged at 23,980, 17,710, 9,050 and 8,470
  iterations, with |Cp| against the outer boundary 3.3e-8, 1.7e-12,
  1.1e-12 and 3.2e-12. The drags on levels 1 to 3, 0.0428952, 0.0428419
  and 0.0428258, are monotone (changes 5.3e-5, then 1.6e-5; order 1.73),
  so U_total is 2.10e-5 (8.7e-6 registered). The change of the drag's
  distribution by regions from level 2 to 3 is 1.96e-5 (ratio 0.27, taken as 0.5),
  so U_dist is 5.88e-5 (1.96e-5 registered), and U is U_dist, 5.88e-5
  (0.137%). There is no cap and no iterative error is charged; R4's
  limits pass. The difference from the method of characteristics'
  0.0428181 is +7.66e-6 (+0.018%), 0.13 of U and 0.39 of the registered
  U; the same both ways. **Pass.**
- B-ogive3M1.35 (2026-11-24). Every level's `checkMesh` reports "Mesh
  OK.": the largest skewness is 2.28, 1.87, 2.47 and 1.94 on levels 0 to
  3. Levels 0 to 3 converged at 19,120, 15,570, 9,880 and 9,480
  iterations, with |Cp| against the outer boundary 4.7e-9, 1.2e-12,
  1.3e-12 and 2.1e-12. The drags on levels 1 to 3, 0.1078301, 0.1077120
  and 0.1076642, are monotone (changes 1.18e-4, then 4.8e-5; order 1.30),
  so U_total is 9.77e-5 (4.07e-5 registered). The change of the drag's
  distribution by regions from level 2 to 3 is 5.63e-5 (ratio 0.32, taken as 0.5),
  so U_dist is 1.69e-4 (5.63e-5 registered), and U is U_dist, 1.69e-4
  (0.157%). There is no cap and no iterative error is charged; R4's
  limits pass. The difference from the method of characteristics'
  0.1076600 is +4.15e-6 (+0.0039%), 0.025 of U and 0.074 of the
  registered U; the same both ways. **Pass.**
- B-ogive3M3 (2026-11-25). Every level's `checkMesh` reports "Mesh
  OK.": the largest skewness is 1.12, 1.21, 1.24 and 1.26 on levels 0 to
  3. Levels 0 to 2 converged at 6,730, 5,240 and 3,280 iterations. Level
  3's residual fell to about 1e-8.4 by 3,300 iterations and from 5,000 on
  stayed between 1e-9.2 and 1e-8.2, above the target and the stall
  rule's 1e-9, so it ran to its limit (60,000 iterations); from 5,000 on
  its drag's range is 7.0e-13. Over its last quarter the drag's range is
  7.0e-13 and its drift 2.1e-16, within R3's tests (the range at most
  0.1% of the drag, the drift at most a quarter of the range), so the
  range is charged as its iterative error. |Cp| against the outer
  boundary is 2.5e-9, 1.8e-13, 5.3e-13 and 4.2e-13 on levels 0 to 3. The
  drags on levels 1 to 3, 0.0898171, 0.0898165 and 0.0898434, are not
  monotone (changes -5.7e-7, then +2.69e-5), so U_total is 3 times the
  larger change, 8.06e-5 (the same registered). The change of the drag's
  distribution by regions from level 2 to 3 is 4.76e-5 (ratio 0.44, taken
  as 0.5), so U_dist is 1.43e-4 (4.76e-5 registered), and U is U_dist,
  1.43e-4 (0.159%); under the registered rules U would be U_total,
  8.06e-5. There is no cap; R4's limits pass. The difference from the
  method of characteristics' 0.0899166 is -7.32e-5 (-0.081%), 0.51 of U
  and 0.91 of the registered U; the same both ways. **Pass.**
- B-ogive3M3's level 3 was killed twice by the same restarts of the
  machine as V1 at Mach 3's (2026-11-25, about 00:36 and 01:39 UTC), each
  time without a save. Each time it went on from its last regular save
  (15,000, then 20,000 iterations), as after a window's end, and redid the
  iterations past it: about 1,400, then 2,450. Over the redone iterations
  the resumed run's drag matches the killed run's to 3.3e-12 and 5.0e-12
  of itself, and its residual to 0.23 and 0.52 decades (the residual
  there cycles between about 1e-9.2 and 1e-8.2). The level's monitor
  holds the resumed runs' rows (a later start's row replaces an earlier
  one at the same iteration), ending at 60,000, the record's iterations.
- B-ogive5M3 (2026-11-25). Every level's `checkMesh` reports "Mesh
  OK.": the largest skewness is 0.84, 0.87, 0.89 and 0.90 on levels 0 to
  3. Levels 0 to 2 converged at 8,670, 6,570 and 3,940 iterations. Level
  3's residual reached about 1e-9.9 by 3,750 iterations and stayed
  between 1e-9.91 and 1e-9.87; the stall rule stopped it at 30,000 (half
  its limit; the monitor's last row is 30,010; every residual of its last
  quarter at or below 1e-9, its drag's range 1.5e-13 and drift 2.8e-15,
  against a bound of 3.7e-11). |Cp| against the outer boundary is
  1.7e-9, 2.3e-13, 3.4e-13 and 4.8e-13 on levels 0 to 3. The drags on
  levels 1 to 3, 0.0366546, 0.0366523 and 0.0366504, are monotone
  (changes 2.35e-6, then 1.88e-6; order 0.32), so U_total is 2.27e-5
  (9.4e-6 registered). The change of the drag's distribution by regions
  from level 2 to 3 is 7.53e-6 (ratio 0.25, taken as 0.5), so U_dist is
  2.26e-5 (7.53e-6 registered), and U is U_total, 2.27e-5 (0.062%);
  level 3's iterative error, 1.5e-13 (its drag's range), is charged.
  Under the registered rules U would be 9.4e-6, U_total. There is no
  cap; R4's limits pass. The difference from the method of
  characteristics' 0.0366592 is -8.82e-6 (-0.024%), 0.39 of U and 0.93
  of the registered U; the same both ways. **Pass.**
- B-ogive5M2 (2026-11-25). Every level's `checkMesh` reports "Mesh
  OK.": the largest skewness is 0.94, 0.97, 1.00 and 1.02 on levels 0 to
  3. Levels 0 to 3 converged at 12,380, 9,370, 5,110 and 4,890
  iterations, with |Cp| against the outer boundary 4.0e-9, 6.3e-13,
  8.7e-13 and 9.1e-13. The drags on levels 1 to 3, 0.0396753, 0.0396602
  and 0.0396556, are monotone (changes 1.51e-5, then 4.67e-6; order
  1.69), so U_total is 6.3e-6 (2.6e-6 registered). The change of the
  drag's distribution by regions from level 2 to 3 is 8.06e-6 (ratio
  0.22, taken as 0.5), so U_dist is 2.42e-5 (8.06e-6 registered), and U
  is U_dist, 2.42e-5 (0.061%). There is no cap and no iterative error is
  charged; R4's limits pass. The difference from the method of
  characteristics' 0.039655554 is +1.2e-10, 5e-6 of U and 1.5e-5 of the
  registered U; the same both ways. **Pass.** The agreement past about
  5e-8 is chance: the reference itself is good to about 5e-8 (Amendment
  3), and level 3's drag was still moving by 4.7e-6 from level 2's.

## State (2026-11-25)

- SU2: the tool, the geometry check, the set-up trials 1 to 13, the
  registration, its review and the revision. V5 at Mach 2 failed R3 on
  level 2; the owner chose Amendment 1, which passed its review with
  changes, all made and confirmed. Its level 3 then did not converge (its
  residual cycling between 1e-6.5 and 1e-7.7) and its vertex-level change
  grew (ratio 1.81): **V5 at Mach 2 failed R5, and no W6 case ran on
  SU2.** The owner chose to look for a fix: revision 2's trials ran, and
  no candidate passed their screen. The checks' queue under the first
  settings is stopped (V5 at Mach 3 had levels 0 and 1).
- The fitted solver's side (R6) is complete (2026-11-22): the eleven
  families W6 left without nj = 80 and the hold-out's five, each on nj =
  20, 40 and 80, every grid converged (`fitted/results.jsonl`, 48
  records). Their nj = 20 and 40 refits reproduce the lanes' drags within
  R6's 1e-9 (eleven of the 22 to every digit, the rest within 6e-12 of
  the drag).
- The owner then chose a second independent solver in SU2's place,
  OpenFOAM 13. Its set-up trials (items 1 to 17 above) are done, and its
  registration (above) is in force: its independent review passed it
  with changes, made and confirmed. A level 4 trial on the off-list ogive
  at Mach 1.3 (level 4's iteration limit, O3) waited at 1,163
  iterations for four free cores and resumed on them once the blind
  checks finished (2026-11-25); it must converge or stall by 100,000
  before V4's level 4 runs. At 8,766 iterations (13:40 UTC) its
  residual has stayed at about 1e-1.4 since 4,500, where level 3's fell
  steadily (1e-3.3 at 5,000) to the target at 38,540. The bow shock ahead
  of the cap sits where level 3's does (x = -0.0463 on the axis, against
  -0.0461); what still changes is in the shock's own cells near the axis,
  alternating in sign from cell to cell between the 5,000 and 5,090
  saves. Its drag, 0.0622224, still moves by about 2e-7 per 1,000
  iterations. At 15,860 iterations (17:27 UTC) the residual is still
  between 1e-1.42 and 1e-1.34. The drag has almost stopped drifting
  (about 2e-8 per 1,000 iterations since 12,230) but cycles with a
  period of about 100 iterations, by up to 5e-7 either way (8e-6 of
  itself); its mean, 0.0622218, is 4.7e-6 below level 3's. It ran on,
  as registered, and **reached 100,000 iterations (2026-11-27 08:52
  UTC) neither converged nor stalled**: its residual stayed between
  1e-1.46 and 1e-1.34 from 4,500 iterations to the end. Its drag at
  100,000 is 0.0622219. The means of each 1,000 iterations from 20,000
  on lie within 3e-8 of each other. Over its last quarter (75,010 to
  100,000) the drag's range is 1.0e-6 (1.6e-5 of itself), and the means
  of its last two eighths differ by 1.9e-9. **By the registration no
  level 4 runs, and level 4's iteration limit goes back to review. V4
  cannot be judged, so no W6 case runs.**
- V4's two tests applied to the trial (levels 1 to 3 against 2 to 4),
  recorded as registered whatever they give: **both pass**, with and
  without Amendment 1's charge (the same here). Level 4, stopped at its
  limit, is charged its last quarter's range, 1.0e-6, as O3 charges any
  level at its limit. The step from level 3 (0.0622265) to level 4
  (0.0622219) is 4.6e-6, within the 2.66e-5 allowed. Level 4 plus or
  minus U from levels 2 to 4 (1.86e-4 amended, 1.07e-4 registered) lies
  inside level 3 plus or minus U from levels 1 to 3 (2.78e-4 amended,
  1.72e-4 registered), under both U. The trial's levels 0 to 3 were made
  before the review's change 6, so their records lack what it added:
  `openfoam/trials/trialv4.py` filled each item from the level's own
  files and printed it (`trialv4.out`). It took the monitor's and wall
  file's hashes from the files, the axis's first cell's total pressure
  from the level's final save, and the convergence iteration from the
  monitor by O3's five-row rule (20,370, 15,640 and 34,170 for levels 1
  to 3; level 3's run went on to 38,540 under the older runner). It took
  the processes and the build as registered, since the build was not
  recorded and this machine has only one. It waived level 3's limit,
  40,000 against the registered 60,000, which did not bind. Nothing else
  in `ofjudge.py`'s V4 was changed. The trial's records are in
  `openfoam/trials/O13K10/`. These passes do not make level 4
  admissible: the registration's condition is the trial's convergence or
  stall, and it met neither.
- OpenFOAM's checks (the section above): V5 passed at Mach 2 and Mach
  3, and V2 at Mach 1.3. V1 at Mach 1.3 failed: its grid does not pass
  `checkMesh` (skewness on free-stream boundary faces), so by the
  registration no W6 case ran and the route went back to the owner. The
  owner chose to keep the rule and change the grid: Amendment 2 (the H
  grids' outer boundary flat to x = L/8) passed its independent review
  with changes, all made and confirmed, and is in force. V3's first-grid
  run was stopped and set aside under it (`runs-of/*.grid1`). V2 at Mach
  2 then passed, and V1 at Mach 1.3 passed on the new grid. **V3
  failed on the new grid** (-0.031% against U = 0.016%): by O5 no W6
  case runs and the route goes back to the owner. V2 at Mach 3 has since
  passed, and V1 at Mach 3 passed under Amendment 3 (0.78 of U; under
  the registered U, 2.35, it would fail).
- The owner chose Amendment 3 after V3's failure: a factor of safety
  of 3 on U's grid part in every OpenFOAM estimate, tested on five blind
  checks (sharp tangent ogives against the method of characteristics)
  whose results nobody has seen, reviewed independently before use. Its
  review passed it with changes, all made and confirmed, and it is **in
  force**: V3 is judged under it, but its pass is not evidence for the
  amendment; the five blind checks are. **All five have passed**
  (2026-11-25): the 5-caliber ogive at Mach 1.3 (0.13 of U), the
  3-caliber at Mach 1.35 (0.025), the 3-caliber at Mach 3 (0.51), the
  5-caliber at Mach 3 (0.39) and the 5-caliber at Mach 2 (5e-6, a
  chance agreement below the reference's own accuracy). Under the
  registered U they would also pass (0.39, 0.074, 0.91, 0.93 and
  1.5e-5).
- The owner reviewed level 4's limit (2026-11-27) and chose to find why
  level 4 cycles, by trials from the level 4 trial's 100,000 save. They
  were offered three other choices: keep the limit for V4 only, keep it
  for V4 and R4's fallback, or stop. Any fix to the scheme changes every
  level, so every check would run again, and the five blind checks would
  need new cases, since their answers have been seen. A fix to level 4
  alone would solve it differently from levels 1 to 3. At 100,000, 99.7%
  of the trial's mean square d(rho)/dt lies on the first 64 of the 1,024
  rays out from the wall, those ahead of the cap. It is not confined to
  the bow shock (an earlier version of this line said it was: the
  shock's cells hold the largest values, not most of the sum). Taking
  the shock on each ray as the cell with the largest jump in pressure
  (j = 255 to 295 of 512 on those rays), 3% lies in that cell, 34%
  within 12 cells behind it, 16% from 12 to 40 cells behind it and 47%
  further back toward the wall; 0.1% lies ahead of it. The cycle fills
  the subsonic layer between the shock and the cap.
- The trials on level 4's cycle so far, each restarted from the level 4
  trial's saves with one setting changed (`openfoam/trials/l4x.py`; each
  run's monitor in `openfoam/trials/L4x/`):
  - A smaller step does not damp it. At Courant 0.25 (registered 0.5),
    over 1,100 iterations, the residual stayed between 1e-1.35 and
    1e-1.41 and the drag's range was 8.9e-7, against 9.1e-7 at 0.5.
    The cycle's period doubled in iterations (from about 100 to 200),
    so it is the same in pseudo-time. A cycle that keeps its period and
    size in pseudo-time as the step shrinks is a property of the spatial
    scheme, the equations being stepped, not of Heun's step, so no
    smaller step or other time scheme would settle it.
  - The limiter's coefficient K = 30 (registered 10) settles it so far.
    After a transient (the drag's range 1.9e-4 from 100,000 to 100,500),
    the residual has fallen steadily, from 1e-2.66 at 102,000 to 1e-3.5
    at 106,400 (about 0.25 decades per 1,000 iterations lately, level
    3's rate at K = 10). The drag's range per 500 iterations has fallen
    from 4.7e-7 to 2.6e-8, and its mean has drifted to 0.0622236, 1.7e-6
    above K = 10's cycle mean. It runs on, toward the target.
  - Where the limiter acts (`openfoam/trials/limmap4.py`: limited over
    unlimited gradients, psi < 0.999) between the wall and the shock on
    the cap's rays: at K = 10, in 94 to 100% of the cells on both level
    3 (converged) and level 4 (cycling), cutting the gradients by 0.8 to
    3.5% on average; at K = 30 on level 4, in 85 to 98% of them, by 0.4
    to 1.3%. A single save does not separate the cycling level from the
    converged one.
  - A hypothesis, tested and not borne out: Venkatakrishnan's eps^2 =
    (K h)^3 against a smooth flow's cell-to-cell differences (about h
    times the gradient) goes as K^3 h, so each level halves eps's reach
    in smooth flow, and by that measure level 4 at K = 10 is level 3 at
    K = 7.94. Level 3 restarted from its converged save (38,547) at
    K = 7.94, to 47,600 on two processes: after the change (the drag's
    range 9.9e-5 over the first 450 iterations) its residual fell to
    1e-4.9 by 44,500, held between 1e-4.72 and 1e-4.9 to 46,000 and then
    fell again, to 1e-5.16 at 47,600, its drag settled at 0.0622259
    (range 2.9e-10 over the last 100 iterations). It does not cycle, so
    level 3 given level 4's reach of eps still converges: the scaling
    is not the whole cause.
  - Where the limiter switches over the cycle (`limmap4.py` on two saves
    25 iterations apart, a quarter of the cycle's period, of a K = 10
    restart from 100,000): psi changes by more than 0.05 in 33 to 73 of
    the 704 cells within 5 of the shock on the cap's rays (by field:
    rho, T, U), in 0 to 35 of the 16,770 cells between the wall and the
    shock, and in none ahead of it. Over 200 iterations of K = 30's run
    (110,000 to 110,200) it changes by more than 0.05 nowhere. The
    switching sits in the shock's cells, and the subsonic layer behind
    carries the flow's response back to the wall. Why a larger eps stops
    it is not established: eps at level 4's shock is about 0.003 at
    K = 30, against jumps across it of 0.19 (temperature) to 0.72
    (density) at Mach 1.3.
  - K = 30 from the free stream on the coarse levels. It had to be
    tried because eps grows with the cell: on the hemisphere's level 0
    at Mach 3 (K = 10's converged flow; the solver's units, free-stream
    temperature, pressure and speed of sound 1), K = 30's eps in the bow
    shock's cells is 0.55 to 0.69 on the axis and 1.7 to 2.5 a quarter
    to half way round the 64 rays, five times K = 10's, against jumps of
    1.7 to 4 across the normal shock, and the set-up trials found that
    unlimited gradients do not survive Mach 3 (item 16). Five cases,
    levels 0 to 2, one core each (`oftrial.py`; records in
    `openfoam/trials/K30/`). The K = 10 columns are the registered runs
    of V5 (the hemisphere, widened once as there, and so here) and V1
    (the cone), and the set-up trials' off-list ogive (`O3K10`, Mach 3;
    `O13K10`, Mach 1.3). Iterations are to convergence unless marked;
    the last column is the axis's first cell's total pressure over
    pitot, K = 10 / K = 30.

    | case | level | K = 10 | K = 30 | drag, K = 10 | drag, K = 30 | K = 30 against K = 10 | outer \|Cp\|, K = 30 | p0 at the wall |
    | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    | hemisphere, Mach 3 | 0 | 10,500 | 8,330 | 0.8477514 | 0.8480725 | +3.8e-4 | 1e-5 | +0.00% / +0.70% |
    |  | 1 | limit 40,000 (1e-6.82) | 9,690 | 0.8467342 | 0.8474013 | +7.9e-4 | 2e-8 | -0.04% / +0.20% |
    |  | 2 | 16,120 | 15,900 | 0.8478016 | 0.8480346 | +2.7e-4 | 7e-14 | +0.07% / +0.15% |
    | hemisphere, Mach 2 | 0 | 9,540 | 10,250 | 0.7910462 | 0.7913321 | +3.6e-4 | 2e-6 | +1.08% / +0.77% |
    |  | 1 | 11,070 | 12,010 | 0.7885211 | 0.7893066 | +1.0e-3 | 6e-10 | +0.79% / +0.65% |
    |  | 2 | 18,590 | 17,060 | 0.7881666 | 0.7887362 | +7.2e-4 | 2e-13 | +0.61% / +0.72% |
    | cone (3 calibers), Mach 3 | 0 | 7,310 | 7,790 | 0.0798117 | 0.0800802 | +3.4e-3 | 8e-10 | |
    |  | 1 | 5,550 | 5,500 | 0.0797020 | 0.0797374 | +4.4e-4 | 1e-13 | |
    |  | 2 | 3,240 | 3,240 | 0.0795833 | 0.0795985 | +1.9e-4 | 3e-13 | |
    | ogive (off-list), Mach 3 | 0 | 14,200 | 13,820 | 0.0554738 | 0.0554796 | +1.1e-4 | 4e-6 | |
    |  | 1 | limit 40,000 (1e-9.88) | stalled, 20,000 | 0.0554158 | 0.0553900 | -4.7e-4 | 2e-10 | |
    |  | 2 | stalled, 45,000 | stalled, 35,000 | 0.0554166 | 0.0553945 | -4.0e-4 | 6e-14 | |
    | ogive (off-list), Mach 1.3 | 0 | limit 30,000 (1e-9.03) | limit 30,000 (1e-8.99) | 0.0626688 | 0.0626633 | -8.7e-5 | 2e-6 | |
    |  | 1 | 20,380 | 20,180 | 0.0623104 | 0.0623174 | +1.1e-4 | 3e-7 | |
    |  | 2 | 15,650 | 18,400 | 0.0622429 | 0.0622370 | -9.5e-5 | 6e-12 | |

    K = 30 starts from the free stream in every case, Mach 3 included.
    Every level 1 and 2 converged or met the stall rule, none cycled,
    and the hemisphere's level 1 at Mach 3 and the ogive's at Mach 3
    finished where K = 10's ran to their limits. R3's outer-boundary
    check passes on every level 1 and 2 (|Cp| at most 3e-7; level 0 is
    not a level used). Its cost is on the coarse levels: their drags
    move by -4.7e-4 to +1.0e-3 of the drag on levels 1 and 2 (3.4e-3 on
    the cone's level 0). On the cone the change shrinks with the level
    (3.4e-3, 4.4e-4, 1.9e-4); on the others it does not yet. On the
    hemisphere at Mach 3 the axis's total pressure at the wall
    overshoots pitot more (+0.15% against +0.07% on level 2). These runs
    compare K = 30 with K = 10 only: whether it is more or less accurate
    on the levels used is for the checks to measure.
  - Level 4 at K = 30, run on: its residual reached 1e-4.75 at 110,200
    (from 1e-3.53 at 106,400; about 0.6 decades per 1,000 iterations
    from 108,000 to 109,500, 0.3 after), its drag's mean 0.0622235 to
    0.0622236 per 500 iterations, ranging over at most 3.7e-8 in each.
    Run on to 114,000, it reached 1e-5.61, the descent speeding up: 0.11
    decades from 111,000 to 112,000, 0.20 to 113,000 and 0.38 to
    114,000. Its drag fell steadily from 0.06222356 to 0.06222351 over
    those 3,800 iterations, 4.6e-8 in all. Run on to 117,800, it reached
    1e-6.76, the descent slowing again: 0.39 decades from 114,000 to
    115,000, 0.31 to 116,000, 0.27 to 117,000 and 0.18 in the last 800.
    Its drag settled at 0.0622235, ranging over 4.9e-10 from 117,000 to
    117,800. The run with K = 10 had cycled about a mean of 0.06222188
    from 75,000 to 100,000, so at level 4 the larger K moves the drag
    by +2.6e-5 of it, against -4.7e-4 to +1.0e-3 on levels 0 to 2 of
    the five screening cases. Run on, it reached 1e-7.44 at 121,000,
    falling a steady 0.20 to 0.22 decades per 1,000 iterations, its drag
    rising by 2.3e-9 (from 0.0622234988 at 118,000 to 0.0622235011).
    A restart of the machine stopped that run at 121,120; it went on
    from its save at 121,000. Over the 120 iterations run twice, the
    residuals differ by up to 0.005 decades and the drags by 2e-12, the
    gap closing in about 100 iterations: a restart from a save is not
    exact, but it is far below what is measured here. It reached 1e-8.03
    at 123,800, still falling 0.21 decades per 1,000 iterations, its drag
    rising by 1.6e-9 to 0.0622235028. Another restart stopped it at
    123,950; it went on from 123,800 and reached 1e-8.82 at 127,600,
    falling 0.20 to 0.21 decades per 1,000 iterations throughout, its
    drag rising by 8.3e-10 to 0.0622235036. Run on, it passed 1e-9 at
    128,480 and reached 1e-9.49 at 131,400, the descent slowing: 0.19
    decades from 129,000 to 130,000, 0.15 to 131,000. Its drag has held
    at 0.06222350366 within 5.2e-12 (8e-11 of it) since 129,000.
    (An earlier version gave 128,000 for the crossing; the monitor's last
    record above 1e-9 is at 128,470.)
  - Level 4 at K = 30, the end: **its residual stopped at a floor, 1e-9.59
    to 1e-9.67, from 132,500 to 135,200, and did not reach the target.**
    That is where the floor noted in OpenFOAM's registration puts it
    (rising about 0.3 decades a level from level 3's 1e-10.0 at Mach
    1.3). Its drag over the last 3,800 iterations is 0.06222350366
    within 3.4e-12 (5e-11 of it). Counted from the start of K = 30 at
    100,000, the stall rule does not yet hold at 135,200: its last
    quarter, from 126,410, has residuals up to 1e-8.58. Every residual
    from 128,480 on is within 1e-9, so on this history it would hold from
    about 138,000; on the stretches from 129,000 and from 130,000 the
    drag's range is 1.4e-10 and 1.3e-10 of it and the means of the last
    two eighths differ by 2.3e-12 and 2.5e-12 of it, against the rule's
    1e-9. This run went on from K = 10's cycling state, not from level 3
    at K = 30 as the scheme with K = 30 would run it.
    (`openfoam/trials/L4x/B-K30` to `L-K30`: each run's monitor and its
    output; C-K30's records past 102,600 were not used, D-K30 going on
    from its save there.)
  - A trial at K = 20 from the K = 10 run's 100,000 save, to see whether
    a smaller change also ends the cycle (at K = 30 the residual left the
    cycle within 1,000 iterations: 1e-1.4 to 1e-2.0 by 101,000, 1e-2.8
    by 102,000). **At K = 20 it had not by 102,000**: the residual went
    from 1e-1.4 to 1e-1.6 by 101,200 and then stayed between 1e-1.55 and
    1e-1.64, falling 0.05 decades per 1,000 iterations over the last
    1,000; the drag, still moving towards K = 20's state, cycles about
    that drift by 2.2e-7 either way (K = 10's: 4.6e-7), its strongest
    period about 60 iterations in the monitor's records every 10 (K =
    10's: 100). So the K that ends level 4's cycle lies above 20 on this
    case, and K = 30's margin is not known: on another case (V4's own,
    or W6's smaller caps) level 4 might still cycle at K = 30. Run on
    to 105,800, **it still cycles**: from 104,800 to 105,800 its residual
    lies between 1e-1.91 and 1e-1.82, falling 0.04 decades per 1,000
    iterations, and its drag (mean 0.06222330, drifting -7e-9 per 1,000)
    cycles by 1.2e-7 either way with a period of 100 iterations, as K =
    10's did. (`openfoam/trials/L4x/M-K20` and `N-K20`.)
  - Where this leaves the cause: level 4's cycle on this case is a
    steady oscillation of the discrete equations, not of the time step
    (its period doubles in iterations when the Courant number halves).
    It fills the subsonic layer ahead of the cap and is driven by the
    limiter switching on and off in the bow shock's cells on the cap's
    rays. A larger K stops the switching: at K = 30 the limiter acts
    in those cells almost as much as at K = 10 (gradients cut by 0.30
    against 0.34 on average) but no cell switches, and level 4 converges
    to its residual floor. At K = 20 it still cycles, more weakly. Why
    the switching is self-sustaining at level 4 and not at level 3, and
    why K = 30 stops it, are not established: the reach of the
    limiter's eps alone (level 3 at K = 7.94) does not explain it.
- The owner was given the cause as far as found and K = 30 as the
  candidate fix, its margin unknown (2026-11-28), with four choices:
  test K = 30's margin first, adopt K = 30 now, keep K = 10 with a
  cycling level 4 charged as a level at its limit, or stop. **They chose
  to test K = 30's margin first.** The test, set before it runs:
  - The case: the tangent ogive of 4 calibers (off every list: W6's
    cases are 3 and 5 calibers, V2's and V4's 4 calibers at r_n/R 0.08,
    the level 4 trial's at 0.10) at r_n/R 0.03, W6's smallest cap, at
    Mach 1.3, the Mach number of the cycle found. Its cap's cells are
    about a third the size of the trial's, so if level 4 cycles more
    readily on smaller caps it shows here.
  - The run: the registered settings with the one change K = 30, levels
    0 to 4 as the registered runner runs a check
    (`openfoam/trials/margin.py`: levels 0 to 3 coarsest first, widened
    as R3 says if a level 1 to 3 fails its shock or boundary checks, then
    level 4 from level 3, on 1, 1, 1, 2 and 4 processes, with the
    registered limits 30,000, 40,000, 60,000, 60,000 and 100,000).
  - It passes if level 4 converges or stalls by 100,000, the condition
    the level 4 trial was held to. It fails if level 4 reaches 100,000
    having done neither, or if no level 4 can run (a level fails, or R3's
    checks still fail after two widenings). Either way it is reported in
    full: each level's iterations, drag and range, and where level 4's
    residual stops.
  - If it passes, Amendment 4 (K = 30 on every level and run) is drafted
    and reviewed independently before use; then every check runs again
    (V1 to V5, with V4's level 4) and five new blind checks are made,
    their answers unseen. If it fails, the choice goes back to the owner.
  - Levels 0 and 1 (2026-11-28; records in `openfoam/trials/M03K30/`).
    Neither cycles: both ran to their limits with their residuals still
    falling steadily. Level 0 (not a level used): 30,000 iterations,
    residual 1e-3.62, drag 0.0631614 still rising (its mean up 4.2e-4
    over its last 2,500 iterations), |Cp| 3.4e-6 against the outer
    boundary, the axis's first cell's total pressure 6.9% above pitot's.
    Level 1: 40,000 iterations (4,061 s), residual 1e-9.08, falling about
    0.3 decades every 2,500 iterations; drag 0.06360526, its range over
    its last quarter 2.3e-8 (3.6e-7 of it), the means of its last two
    eighths 9.2e-9 apart, 0.41 of the range; |Cp| against the outer
    boundary 4.5e-9, the shock's reach 0.69, the outlet's least Mach
    1.27, the axis's first cell 1.9% above pitot's. That drift fails R3's
    test (a quarter of the range), the range fails Amendment 1's (1e-8
    of the drag), and the stall rule never applied (its residuals reached
    1e-9 only near 39,000): under the registered rules this level 1 does
    not count, and a W6 case like it would be refused there
    (`ofjudge.level_checks` on its record says so). The test is judged on
    level 4 and goes on; this is reported as part of it.
  - It is the small cap's, not K = 30's. The same case's levels 0 and 1
    at the registered K = 10, run beside the test on a core level 2 left
    idle (records in `openfoam/trials/M03K10/`), did the same: level 1
    reached its limit at residual 1e-9.09, its range 2.2e-8 and drift 0.40
    of it, refused by the same rules; the two residual histories agree to
    0.01 decades at every 5,000-iteration save. Level 1's drag is
    0.06360875 at K = 10 against 0.06360526 at K = 30, 5.5e-5 of it apart
    (level 0's 1.4e-4). So W6's cases at r_n/R 0.03 may be refused at
    level 1 under the registered limit whichever K is used: a refusal,
    never a wrong value, and no rule is changed for it here.
  - Level 2 (K = 30) counts. Its residual fell to 1e-9.6 by 20,000
    iterations and then stayed between 1e-9.70 and 1e-9.85; the stall
    rule stopped it at the 30,000 save (30,010 iterations, 6,151 s), drag
    0.0635535749, its range over its last quarter 1.0e-11 (1.6e-10 of
    it) and drift 3.5e-12. That drift is above a quarter of the range,
    so `ofjudge.level_checks` takes it with Amendment 1's charge: an
    iterative error of 2.8e-8 (4.4e-7 of the drag), no check failing.
    |Cp| against the outer boundary 8.4e-12, the shock's reach 0.69, the
    outlet's least Mach 1.27, the axis's first cell 0.62% above pitot's.
    The drag from level 1 to level 2 fell by 5.2e-5 (8.1e-4 of it), after
    rising 4.4e-4 from level 0 to level 1.
  - Level 3 (K = 30, 2 processes) counts. Its residual fell about 0.6
    decades every 2,500 iterations to 1e-9.4 by 33,000 and then stayed
    between 1e-9.39 and 1e-9.52, half a decade above the trial's level 3
    (1e-10.0 at r_n/R 0.10): the smaller cap's floor sits higher, as the
    registration allowed it might. The stall rule stopped it at the
    45,000 save (45,010 iterations; at 40,000 its last quarter still held
    residuals near 1e-8.9), drag 0.0635390684, its range over its last
    quarter 4.7e-13 (7.3e-12 of it) and drift 1.5e-14: R3's iterative
    rule takes it, its iterative error the range. |Cp| against the outer
    boundary 4.6e-13, the shock's reach 0.67, the outlet's least Mach
    1.26, the axis's first cell 0.57% above pitot's. A container restart
    stopped it once; it went on from its 5,000 save, as the runner
    resumes any level. The drag from level 2 to level 3 fell by 1.45e-5
    (2.3e-4 of it), 3.6 times less than from level 1 to level 2.
  - Level 4 started from level 3 on 4 processes (2026-11-29). If its
    floor rises from level 3's as the trial's did (about 0.3 decades a
    level), it sits near 1e-9.15, just inside the stall rule's 1e-9; if
    it sits above 1e-9 it can neither converge nor stall and fails the
    test at 100,000 even with its drag fixed. Either outcome is reported
    as it is, a floor apart from a cycle.
  - Level 4 so far (to 9,900 iterations): its residual fell from 1e0.65
    to 1e-0.9 by 4,000 and since then has stayed between 1e-0.84 and
    1e-0.94; the drag's mean falls slowly (0.06353467 at 4,000 to
    0.06353446 at 9,900) under a wobble of about 1e-7 in every 500
    iterations. That is how the level 4 trial at K = 10 began its cycle
    (flat at 1e-1.4 from 6,000), not how K = 30's levels 2 and 3 here
    converged (falling steadily to their floors). Not yet a result: the
    test runs on to 100,000 or until level 4 converges or stalls.
    To 14,550 the same: the residual between 1e-0.80 and 1e-0.85 from
    11,500, the drag's mean 0.0635343 and falling about 1e-8 every 500
    iterations. With its trend taken out, the drag's wobble has the
    trial's cycle's periods, its strongest components at about 99 and 60
    iterations (the trial's from 90,000: 97 and 62), at a tenth of its
    size (rms 2.4e-8 against 2.2e-7).
    To 23,150 the same, the drag's mean now 0.06353432 to 8 digits
    since 19,000. The limiter mapped as for the trial (the cap's first
    sixteenth of the wall's cells, saves 20,000 and 23,147): in the
    shock's cells it limits as K = 10 did in the trial's cycle, not as
    K = 30 did there (mean 1 - psi 0.36, 0.33 and 0.38 for rho, T and U,
    against K = 10's 0.34, 0.31 and 0.36 and K = 30's 0.30, 0.24 and
    0.30), and it switches: 29, 65 and 28 of the 704 shock cells change
    psi by more than 0.05 (K = 10's cycle: 35, 73 and 33 in 25
    iterations; K = 30 converging there: none in 200), 28 layer cells for
    T and none ahead of the shock. These saves are 3,147 iterations
    apart, so some of that may be slow change, but the drag's mean did
    not move between them. So far it looks like the same cycle, from the
    same switching, on a cap with a third of the trial's cells' size.
  - Level 4, the end: **it reached its limit of 100,000 iterations
    (2026-11-30 21:16 UTC) neither converged nor stalled, so K = 30
    fails the margin test.** From 20,000 iterations to the end its
    residual stayed between 1e-0.85 and 1e-0.80 (from 11,500, 1e-0.86 to
    1e-0.79 in the monitor's records every 10 iterations), about eight
    decades above the stall rule's 1e-9 and above the K = 10 trial's
    cycle (1e-1.46 to 1e-1.34). Its drag at 100,000 is 0.0635343200;
    the means of each 1,000 iterations from 20,000 on lie within 1.5e-9
    of each other (2.3e-8 of the drag). Over its last quarter (75,010 to
    100,000) the drag's range is 1.03e-7 (1.6e-6 of itself, a tenth of
    the trial's 1.6e-5) and the means of its last two eighths differ by
    9.8e-11. |Cp| against the outer boundary 1.0e-12, the shock's reach
    0.66, the outlet's least Mach 1.27, the axis's first cell 0.63%
    above pitot's. Its drag is 4.75e-6 (7.5e-5 of it) below level 3's,
    3.1 times less than the step from level 2 to level 3 (which was 3.6
    times less than the step from level 1 to level 2).
    `ofjudge.level_checks` takes it as O3 takes any level at its limit
    (range within 1e-3 of the drag, the eighths' drift within a quarter
    of the range: here a thousandth), charging the range, 1.03e-7, as its
    iterative error, the charge the K = 10 trial's level 4 was given. As
    there, that does not make level 4 admissible: the test's condition,
    set before it ran, is convergence or a stall, and it met neither.
    So on W6's smallest cap at Mach 1.3, K = 30 does not end level 4's
    cycle, where on the trial's cap (r_n/R 0.10) it did. (Records in
    `openfoam/trials/M03K30/L4/`.)
- The owner was given the result (2026-11-30) with four choices: trial
  a larger K, trial freezing the limiter once the cycle sets in, count a
  cycling level 4 charged its range, or stop. **They chose to trial a
  larger K.** The trial, set before it runs:
  - As the K = 20 and K = 30 trials on the level 4 trial did, it goes on
    from a cycling save: the margin test's level 4 at 100,000 (K = 30),
    on 4 processes, saving every 200 iterations, everything else as
    registered (`openfoam/trials/l4x.py`). K = 60 first, then K = 100 if
    60 does not end the cycle. The limiter's eps^2 is (K h)^3, h the
    cell's own size, so on a cap whose cells are a third the size K = 60
    and 90 give the eps that K = 20 and 30 gave on the trial's cap. That
    is a guide only: eps's reach alone did not explain why level 4
    cycles and level 3 does not.
  - Each K is first run for 3,600 iterations (one window). If at the end
    its residual is at or below 1e-3 and still falling (the mean of its
    log over the last 1,000 iterations at least 0.1 decades below the
    1,000 before), it runs on until it converges, or the stall rule
    holds on its history since its start (as the trial's K = 30 run was
    measured), or its residual stops falling above 1e-9 for 10,000
    iterations (a floor above the rule), and is reported as it ends. If
    its residual is above 1e-2, or at or below 1e-3 but not falling, it
    still cycles and the next K starts. In between, it runs one more
    window and is judged the same way at its end. If K = 100 also still
    cycles, the choice goes back to the owner.
  - A K that ends the cycle here is not adopted on this alone: these
    runs start from K = 30's cycling state, not from level 3 at the new
    K as the scheme would run them. The owner is brought what was found,
    the K and its margin (the largest K tried that still cycles), to
    choose from; Amendment 4, its independent review, V1 to V5 again
    with V4's level 4, and five new blind checks follow only on their
    choice. A larger K limits less and moves the coarse levels' drags
    (K = 30 moved levels 0 to 2 of the screening cases by up to 1e-3 of
    the drag), so whether it is as accurate is for those checks to
    measure.
  - K = 60 (100,000 to 103,600, 2026-11-30): **it still cycles.** Its
    residual left K = 30's band (1e-0.85 to 1e-0.80) only to sit
    slightly lower: between 1e-0.90 and 1e-0.88 over each of its last
    two 1,000 iterations, the mean of its log -0.890 and then -0.891,
    not falling. Its drag jumped as K changed (between 0.0634679 and
    0.0635521 in the first 1,000 iterations), then settled into a wobble
    of 1.3e-7 to 2.8e-7 per 1,000 iterations about a mean still drifting
    (0.06353467, then 0.06353455), 2.4e-7 above K = 30's cycle's mean.
    By the terms, K = 100 starts next from the same save.
    (`openfoam/trials/L4x/M03-A-K60.csv` and `.out`.)
  - K = 100 (100,000 to 103,600, 2026-12-01): **its residual left the
    cycle** and fell steadily, about 0.55 decades per 1,000 iterations,
    from 1e-0.87 to 1e-2.40 by 102,800 (means per 200 iterations), then
    slowed: 1e-2.45, 2.48, 2.49 and 2.49 over the last 800. It ended at
    1e-2.51, between the terms' 1e-2 and 1e-3, so it runs one more
    window (to 107,200) and is judged then. The mean of its log over its
    last 1,000 iterations, -2.46, is 0.36 decades below the 1,000 before.
    Its drag jumped as K changed (by up to 1.3e-4 of it near 100,700),
    then moved less and less: 0.06353449 at 103,600, its range in its
    last 200 iterations 5.6e-9. (`openfoam/trials/L4x/M03-B-K100.csv`
    and `.out`.)
    Its one more window (103,600 to 107,200): **by the terms, K = 100
    ends the cycle.** After about 1,000 iterations near 1e-2.5 its
    residual fell again, about 0.2 decades per 1,000 iterations, to
    1e-3.09 at the end; the mean of its log over the last 1,000
    iterations, -2.93, is 0.20 decades below the 1,000 before. So it
    runs on, by the terms, until it converges, the stall rule holds on
    its history from 100,000, or its residual stops falling above 1e-9
    for 10,000 iterations. Its drag fell steadily to 0.0635343155 at
    107,200, its range over the last 1,000 iterations 1.1e-8; the mean
    over those, 0.0635343179, is 1.3e-9 from K = 30's cycle's mean
    over its last quarter. (`openfoam/trials/L4x/M03-C-K100.csv` and
    `.out`.)
    Running on (107,200 to 111,400): a container restart stopped the
    first segment at 107,890; the run went on from its 107,800 save,
    and the records past that save are not used. Its residual (means of
    its log per 200 iterations) fell to 1e-3.60 by 108,000, rose to
    1e-3.31 by 108,600, then fell again to 1e-4.08 by 110,400 and more
    slowly since, to 1e-4.20 at the end. The mean of its log over its
    last 1,000 iterations, -4.17, is 0.27 decades below the 1,000
    before, so it is still falling and runs on. Its drag rose slowly to
    0.0635343301 at 111,400, its range over the last 1,000 iterations
    1.1e-9 (1.7e-8 of it); the mean over those, 0.0635343297, is
    1.3e-8 above K = 30's cycle's mean over its last quarter, and the
    drift per 200 iterations, 7e-11 at 110,400, has grown to 3.3e-10 at
    the end. (`openfoam/trials/L4x/M03-D-K100.csv`, cut at its 107,800
    save, `M03-E-K100.csv` and their `.out`.)
    111,400 to 115,000: its residual fell steadily but more slowly
    (means of its log per 400 iterations -4.24, -4.31, -4.40, -4.50,
    -4.59, -4.66, -4.71, -4.75, -4.79), to 1e-4.82 at the end. The mean
    of its log over its last 1,000 iterations, -4.76, is 0.12 decades
    below the 1,000 before, so it runs on. Its drag kept rising, by
    8e-10 per 400 iterations at first and 3e-10 at the end, to
    0.0635343355 at 115,000; its range over the last 1,000 iterations
    is 8.5e-10 (1.3e-8 of it), and the mean over those, 0.0635343351,
    is 1.9e-8 above K = 30's cycle's mean over its last quarter. The
    stall rule does not hold: its residual is far above 1e-9.
    (`openfoam/trials/L4x/M03-F-K100.csv` and `.out`.)
    115,000 to 119,800 (a container restart stopped the first segment
    at 116,315; the run went on from its 116,200 save, and the records
    past that save are not used): its residual fell faster again, about
    0.2 decades per 1,000 iterations (means of its log per 400
    iterations -4.84, -4.90, -4.97, -5.05, -5.13, -5.22, -5.31, -5.39,
    -5.48, -5.56, -5.65, -5.73), to 1e-5.77 at the end. The mean of its
    log over its last 1,000 iterations, -5.67, is 0.21 decades below
    the 1,000 before, so it runs on. Its drag's rise slowed, from
    2.3e-10 per 400 iterations to 3e-11, to 0.0635343366 at 119,800;
    its range over the last 1,000 iterations is 7.1e-11 (1.1e-9 of
    it), and the mean over those, 0.0635343365, is 2.0e-8 above K =
    30's cycle's mean over its last quarter. The stall rule does not
    hold: its residual is still above 1e-9.
    (`openfoam/trials/L4x/M03-G-K100.csv`, cut at its 116,200 save,
    `M03-H-K100.csv` and their `.out`.)
    119,800 to 123,400: its residual fell steadily, 0.2 decades per
    1,000 iterations (means of its log per 400 iterations -5.81, -5.89,
    -5.98, -6.06, -6.14, -6.22, -6.30, -6.38, -6.46), to 1e-6.50 at the
    end. The mean of its log over its last 1,000 iterations, -6.40, is
    0.20 decades below the 1,000 before, so it runs on. Its drag rose
    by a steady 3e-11 per 400 iterations (this rise has not slowed with
    the residual, and is watched) to 0.0635343368 at 123,400; its range
    over the last 1,000 iterations is 7.2e-11 (1.1e-9 of it), and the
    mean over those, 0.0635343368, is 2.0e-8 above K = 30's cycle's
    mean over its last quarter. The stall rule does not hold: its
    residual is still above 1e-9.
    (`openfoam/trials/L4x/M03-I-K100.csv` and `.out`.)
    123,400 to 127,000: its residual fell steadily, 0.2 decades per
    1,000 iterations (means of its log per 400 iterations -6.55, -6.63,
    -6.71, -6.79, -6.87, -6.96, -7.04, -7.12, -7.20), to 1e-7.24 at the
    end. The mean of its log over its last 1,000 iterations, -7.14, is
    0.21 decades below the 1,000 before, so it runs on. Its drag's rise
    now slows: 2.7e-11 per 400 iterations at first, 1.3e-11 at the
    end, to 0.0635343370 at 127,000; its range over the last 1,000
    iterations is 3.4e-11 (5.4e-10 of it), and the mean over those,
    0.0635343370, is 2.0e-8 above K = 30's cycle's mean over its last
    quarter. The stall rule does not hold: its residual is still above
    1e-9. (`openfoam/trials/L4x/M03-J-K100.csv` and `.out`.)
    127,000 to 130,600: its residual fell steadily, 0.2 decades per
    1,000 iterations (means of its log per 400 iterations -7.28, -7.36,
    -7.45, -7.53, -7.61, -7.69, -7.77, -7.85, -7.93), to 1e-7.97 at the
    end. The mean of its log over its last 1,000 iterations, -7.87, is
    0.20 decades below the 1,000 before, so it runs on. Its drag's rise
    slowed further, from 1.1e-11 per 400 iterations to 3e-12, to
    0.0635343371 at 130,600; its range over the last 1,000 iterations
    is 7.6e-12 (1.2e-10 of it), and the mean over those, 0.0635343371,
    is 2.0e-8 above K = 30's cycle's mean over its last quarter. The
    stall rule does not hold: its residual is still above 1e-9.
    (`openfoam/trials/L4x/M03-K-K100.csv` and `.out`.)
    130,600 to 134,200: its residual fell steadily, 0.2 decades per
    1,000 iterations (means of its log per 400 iterations -8.01, -8.09,
    -8.17, -8.25, -8.34, -8.42, -8.50, -8.58, -8.66), to 1e-8.70 at the
    end. The mean of its log over its last 1,000 iterations, -8.60, is
    0.20 decades below the 1,000 before, so it runs on. Its drag's rise
    slowed further, from 2e-12 per 400 iterations to 2e-13, to
    0.06353433708 at 134,200; its range over the last 1,000 iterations
    is 6.9e-13 (1.1e-11 of it), and the mean over those is 2.1e-8
    above K = 30's cycle's mean over its last quarter. The stall rule
    does not hold: its residual is still above 1e-9.
    (`openfoam/trials/L4x/M03-L-K100.csv` and `.out`.)
    134,200 to 137,800: its residual first reached 1e-9 at 136,440,
    and its fall slowed (means of its log per 400 iterations -8.72,
    -8.78, -8.85, -8.90, -8.95, -8.99, -9.03, -9.06, -9.09), to 1e-9.10
    at the end. The mean of its log over its last 1,000 iterations,
    -9.07, is 0.09 decades below the 1,000 before, so it runs on. Its
    drag stopped rising and is level at 0.06353433708 (its means per
    400 iterations within 4e-13 of each other); its range over the last
    1,000 iterations is 3.8e-13 (6.0e-12 of it), and the mean over
    those is 2.1e-8 above K = 30's cycle's mean over its last quarter.
    The stall rule does not hold yet: its history's last quarter still
    holds residuals above 1e-9. If the residual stays at or below 1e-9,
    the rule can first hold at the 148,800 save, when that quarter
    starts after the last of them (136,460); it ends sooner if the
    residual reaches 1e-10. (`openfoam/trials/L4x/M03-M-K100.csv` and
    `.out`.)
    137,800 to 141,400: its residual levelled off just below 1e-9
    (means of its log per 400 iterations -9.11, -9.12, -9.14, -9.15,
    -9.15, -9.15, -9.15, -9.16, -9.16; the highest record -9.08), at
    1e-9.17 at the end; the mean of its log over its last 1,000
    iterations is 0.01 decades below the 1,000 before. So 1e-10 is not
    in sight, and the run goes on to the 148,800 save, where the stall
    rule can first hold. The next segment ends there (145,000 to
    148,800) so that save is kept. Its drag is level at
    0.06353433708: its range since 136,460 is 9.0e-13 (1.4e-11 of it),
    and the mean over the last 1,000 iterations is 2.1e-8 above K =
    30's cycle's mean over its last quarter.
    (`openfoam/trials/L4x/M03-N-K100.csv` and `.out`.)
    141,400 to 145,000: its residual stayed level just below 1e-9
    (means of its log per 400 iterations -9.14 to -9.17; the highest
    record -9.11), at 1e-9.18 at the end. Its drag stayed level at
    0.06353433708: its range since 136,460 is 1.1e-12 (1.7e-11 of it),
    and its range over the last 1,000 iterations 2.6e-13. The stall
    rule does not hold yet (its history's last quarter still holds the
    residuals above 1e-9 before 136,460).
    (`openfoam/trials/L4x/M03-O-K100.csv` and `.out`.)
  - K = 100, the end (145,000 to 148,800, 2026-12-01): **the stall rule
    holds at the 148,800 save**, the first save where it could, on the
    history from 100,000 (4,880 records): every residual of its last
    quarter (from 136,610) is at most 1e-9.01, the drag's range over
    that quarter is 1.1e-12 (1.7e-11 of the drag) and the means of its
    last two eighths differ by 3.5e-13 (5.6e-12 of it), against the
    rule's 1e-9. Its residual stayed level near 1e-9.15 to the end
    (1e-9.14 at 148,800); it did not reach the target 1e-10. The run
    ends there, by the terms. (`openfoam/trials/L4x/M03-P-K100.csv` and
    `.out`; the stall rule applied at every save from 145,000, it first
    holds at 148,800.)
  - The record's checks on the 148,800 save
    (`openfoam/trials/l4xcheck.py`, which reproduces the K = 30 level
    4 record at 100,000 field for field and its wall file byte for
    byte; `openfoam/trials/L4x/M03-P-K100-148800.json` and
    `-wall.csv`): drag 0.0635343371 (from the wall's faces), 1.7e-8
    (2.7e-7 of it) above K = 30's level 4 at 100,000 and 2.0e-8 above
    K = 30's cycle's mean over its last quarter. |Cp| against the outer
    boundary 9.0e-13, the shock's reach 0.66, the outlet's least Mach
    1.27, the axis's first cell's total pressure 0.62% above pitot's
    (K = 30's: 0.63%); R3's boundary checks find nothing. From the
    margin test's level 3 (K = 30) the drag falls by 4.73e-6 (7.4e-5
    of it; K = 30's level 4: 4.75e-6), the regions' change is 8.0e-6
    (K = 30's: 8.0e-6), 0.41 of level 2 to 3's.
  - So, by the terms: **K = 60 still cycles; K = 100 ends the cycle**
    on W6's smallest cap at the Mach number of the cycle found. Its
    margin is the largest K tried that still cycles, 60: K = 100 is
    1.67 times it (K = 30 was 1.5 times K = 20, which cycled on the
    trial's cap, and failed on this one). What this does not show: it
    ran from K = 30's cycling level 4, not from level 3 at K = 100 as
    the scheme would run it, and levels 0 to 3 were not run at K = 100
    (K moves the coarse levels: from K = 10 to 30 this case's level 1
    drag moved 5.5e-5 of it and level 0's 1.4e-4), so the level 3 to 4
    step above mixes two K. K = 100 is not adopted on this alone; the
    choice goes to the owner.
- The owner was given the larger-K trial's result (2026-12-01) with four
  choices: test K = 100's margin as K = 30's was tested, amend with
  K = 100 now, trial a larger K first, or stop. **They chose the K = 100
  margin test.** The test, set before it runs:
  - The case: K = 30's margin test's, the tangent ogive of 4 calibers at
    r_n/R 0.03 (W6's smallest cap) at Mach 1.3 (the Mach number of the
    cycle found).
  - The run: the registered settings with the one change K = 100, levels
    0 to 4 from the start, as K = 30's were run and as the registered
    runner runs a check (`openfoam/trials/margin.py <root> ogive 4 0.03
    1.3 K=100`: levels 0 to 3 coarsest first, widened as R3 says if a
    level 1 to 3 fails its shock or boundary checks, then level 4 from
    level 3, on 1, 1, 1, 2 and 4 processes, with the registered limits
    30,000, 40,000, 60,000, 60,000 and 100,000). Nothing starts from a
    K = 30 state. Its settings' hash (7a8b73a8...) differs from K = 30's
    only by K; `margin.py` without K still gives K = 30's (2b3bb2e9...,
    as recorded). Records in `openfoam/trials/M03K100/`.
  - It passes if level 4 converges or stalls by 100,000; it fails if
    level 4 reaches 100,000 having done neither, or if no level 4 can
    run (a level fails, or R3's checks still fail after two widenings).
    It is judged on level 4, as K = 30's was: a level 1 to 3 that ends
    at its limit is reported (and whether the registered rules count
    it), not a failure of the test. Either way it is reported in full:
    each level's iterations, drag, range and R3's checks, and each
    level's drag against K = 30's.
  - If it passes, Amendment 4 (K = 100 on every level and run) is
    drafted and reviewed independently before use; then every check
    runs again (V1 to V5, with V4's level 4) and five new blind checks
    are made, their answers unseen. If it fails, the choice goes back to
    the owner.
  - Levels 0 and 1 at K = 100 (2026-12-01; records in
    `openfoam/trials/M03K100/`, their settings' hash 7a8b73a8... as
    set) did what K = 30's and K = 10's did. Level 0 (not a level used):
    30,000 iterations (551 s), residual 1e-3.62, drag 0.0631538 still
    rising (its mean up 4.2e-4 over its last 2,500 iterations), |Cp|
    4.2e-6 against the outer boundary, the axis's first cell 6.7% above
    pitot's. Level 1: 40,000 iterations (3,441 s), residual 1e-9.09
    (first at or below 1e-9 at 39,300), falling about 0.3 decades every
    2,500 iterations; drag 0.06360527, its range over its last quarter
    2.2e-8 (3.5e-7 of it), the means of its last two eighths 8.9e-9
    apart, 0.40 of the range; |Cp| against the outer boundary 8.4e-9,
    the shock's reach 0.69, the outlet's least Mach 1.27 (none of R3's
    shock and boundary checks failing, so no widening), the axis's first
    cell 1.9% above pitot's. As at K = 30, the drift fails R3's test,
    the range Amendment 1's, and the stall rule never applied: under the
    registered rules this level 1 does not count (`ofjudge.level_checks`
    on its record says so), reported here and not a failure of the test.
    Its residual history agrees with K = 30's to 0.01 decades at every
    5,000-iteration save from 10,000 on (0.07 at 5,000).
  - Against K = 30's: level 1's drag is 8.6e-9 (1.3e-7 of it) above
    K = 30's, where K = 10 to 30 moved it 3.5e-6 (5.5e-5); level 0's is
    7.6e-6 (1.2e-4) below, as K = 10 to 30 moved it 8.7e-6 (1.4e-4),
    but level 0 is not converged (its drag still moving 4.2e-4 every
    2,500 iterations), so its difference is between unfinished states.
  - Level 2 at K = 100 counts. Its residual fell to 1e-9.6 by 20,000
    iterations and then stayed between 1e-9.61 and 1e-9.85 (K = 30's:
    1e-9.59 to 1e-9.85); the stall rule stopped it at the 30,000 save
    (30,030 iterations; about 6,900 s over two windows, the first
    stopping at its 11,645 save and the second going on from it), drag
    0.0635526821, its range over its last quarter 1.0e-11 (1.6e-10 of
    it) and drift 3.7e-12, 0.37 of the range. As K = 30's did,
    `ofjudge.level_checks` takes it with Amendment 1's charge: an
    iterative error of 3.0e-8 (4.6e-7 of the drag), no check failing.
    |Cp| against the outer boundary 1.2e-11, the shock's reach 0.69,
    the outlet's least Mach 1.27, the axis's first cell 0.65% above
    pitot's (K = 30's 0.62%). The drag from level 1 to level 2 fell by
    5.26e-5 (8.3e-4 of it; K = 30's 5.2e-5).
  - Against K = 30's: level 2's drag is 8.9e-7 (1.4e-5 of it) below
    K = 30's, a hundred times level 1's difference (1.3e-7) and 30
    times either level's iterative error. So from K = 30 to 100 the
    limiter moves this case's drag little on level 1's cells and more on
    level 2's, half their size. Whether that grows or shrinks at
    levels 3 and 4 is part of what the test reports; K's effect on the
    value is not what it judges (that is the check runs' part, if it
    passes).
  - Level 3 at K = 100 (2 processes) counts. Its residual fell about
    0.6 decades every 2,500 iterations, reaching 1e-9 at 27,960 (K = 30:
    30,370), and from 30,000 stayed between 1e-9.31 and 1e-9.51 (K = 30:
    1e-9.33 to 1e-9.52). The stall rule stopped it at the 40,000 save
    (K = 30 at 45,000; about 22,500 s over four windows and a fifth that
    a container restart cut short after 40 s, each going on from the
    last save, which was checked complete on both processors first).
    Drag 0.0635384475, its range over its last quarter 4.2e-13 (6.6e-12
    of it) and drift 3.4e-14, 0.08 of the range: R3's iterative rule
    takes it, its iterative error the range (`ofjudge.level_checks`, no
    check failing). |Cp| against the outer boundary 5.3e-13, the
    shock's reach 0.67, the outlet's least Mach 1.26, the axis's first
    cell 0.62% above pitot's (K = 30's 0.57%). The drag from level 2 to
    level 3 fell by 1.42e-5 (2.2e-4 of it; K = 30's 1.45e-5), 3.7 times
    less than from level 1 to level 2 (K = 30's 3.6).
  - Against K = 30's: level 3's drag is 6.2e-7 (9.8e-6 of it) below
    K = 30's, less than level 2's 8.9e-7 (1.4e-5): from level 2 to 3
    the difference K makes shrank by about 0.7. (K = 30's level 3 line
    above gave the outlet's least Mach as 1.27; its record's 1.2649 is
    1.26, corrected there.)
  - Level 4 started from level 3 on 4 processes (2026-12-02 03:45 UTC).
    So far (to 7,160 iterations, about 1.8 s each) it does not do what
    K = 30's did. To 2,000 the two residual histories agree to 0.03
    decades at every 250th iteration; by 3,000 they part (1e-0.80
    against K = 30's 1e-0.66). K = 30's then flattened (from 11,500 to
    its limit between 1e-0.80 and 1e-0.86), while K = 100's has kept
    falling, the mean of its log 1e-1.16 over 3,500 to 4,000, 1e-1.68
    over 4,500 to 5,000, 1e-1.86 over 5,500 to 6,000 and 1e-2.15 over
    6,500 to 7,000. Not yet a result: the test runs on to 100,000 or
    until level 4 converges or stalls.
    To 10,270: the residual fell to 1e-3.1 by 8,000 and since 8,500 has
    stayed between 1e-3.16 and 1e-3.25, six decades above the stall
    rule's 1e-9. That is not the cycle K = 30 showed: over 8,500 to
    10,270 the drag falls smoothly (0.06353448 to 0.06353441, about
    3.0e-8 every 1,000 iterations, slowing), and with its trend taken
    out what is left has an rms of 1.4e-10 and none of the cycle's
    periods, against K = 30's 2.5e-8 at 57 to 104 iterations over the
    same iterations. A flat residual over a drag still moving one way is
    a slow change still under way, not yet a floor. Not a result.
    To 14,290: from 10,500 the residual fell again, steadily, about
    0.35 decades every 1,000 iterations, to 1e-4.61 (its mean 1e-4.55
    over 14,010 to 14,290); the drag's mean over each 500 iterations
    keeps falling more slowly (by 1.5e-8 to 9,000, 4.2e-9 to 14,000),
    0.0635343500 over 14,010 to 14,290. Not a result.
    To 21,850: the residual reached 1e-4.76 by 15,000, rose to 1e-4.48
    by 16,500, and since then has fallen steadily, fastest near 19,000
    and more slowly since (its mean over each 500 iterations 0.15
    decades below the 500 before at 19,000, 0.11 at 21,500), to
    1e-5.80. The drag has all but stopped: its mean over 21,010 to
    21,500 is 2.6e-11 below the 500 before's, and over 21,510 to 21,850
    5e-12 above it, at 0.0635343363 (the larger-K trial's level 4
    ended at 0.0635343371, 1.3e-8 of it above). Still no cycle: with
    its trend taken out, the drag over 18,170 to 21,850 has an rms of
    2.4e-11. Not a result: whether the residual's fall goes on to 1e-9
    is what the test waits on.
    To 25,920: the residual's fall stopped slowing at 21,500 and has
    held at about 0.10 decades per 500 since (0.11 over 24,510 to
    25,500), to 1e-6.63. The drag's 500-iteration mean was lowest over
    21,010 to 21,500 (0.0635343363) and has risen since, by 3.1e-11
    over 22,010 to 22,500 and 5.4e-11 to 6.0e-11 per 500 from 23,000,
    to 0.0635343368 (4.2e-10 above the lowest mean, 6.6e-9 of it),
    moving back toward the larger-K trial's 0.0635343371. Still no
    cycle: with a quadratic trend taken out, the drag over 21,860 to
    25,920 has an rms of 4.5e-12. Not a result. The stall rule needs
    every residual in the last quarter at or below 1e-9 and the drag's
    range over it at or below 1e-9 of itself (6.4e-11), so the drag's
    rise, now about that much every 500, has to stop as well.
    To 30,060: the residual has kept falling 0.10 to 0.11 decades per
    500, to 1e-7.48. The drag's rise is slowing: its 500-iteration mean
    rose 5.9e-11 over 24,510 to 25,000 and less each 500 since, each
    rise 0.95 to 0.84 of the one before (the ratio itself falling), to
    1.8e-11 over 29,510 to 30,000. The drag is at 0.0635343370, 1e-10
    below the larger-K trial's 0.0635343371. With a quadratic trend
    taken out, its rms over 25,930 to 30,060 is 5.3e-13. Not a result.
    To 34,430: the residual still falls 0.10 decades per 500, to
    1e-8.36; no record yet at or below 1e-9. The drag's rises keep
    shrinking faster, each 0.83 to 0.78 of the one before from 30,500,
    to 3.3e-12 over 33,510 to 34,000 and 2.4e-12 over 34,010 to 34,430.
    Its range over 30,070 to 34,430 is 5.8e-11, already under the stall
    rule's 1e-9 of itself (6.4e-11). The drag is 0.0635343371, the
    larger-K trial's value to the ten digits that trial gave. Not a
    result.
    To 38,890: the residual first reached 1e-9 at 38,340, and every
    record since is at or below it; it is at 1e-9.05. Its fall is
    slowing (the mean of its log per 500 iterations 0.11 decades below
    the 500 before over 35,010 to 35,500, then 0.09, 0.09, 0.08, 0.07,
    0.07, and 0.05 over 38,010 to 38,500), as the larger-K trial's did
    just below 1e-9 before it levelled near 1e-9.15. The drag has
    stopped rising: its 500-iteration means rose 2.6e-12 over 34,010 to
    34,500 and 2.1e-13 over 38,010 to 38,500, and its range over 34,440
    to 38,890 is 6.5e-12; it is 0.06353433708, the trial's value to the
    eleven digits that trial gave. The stall rule is first checked at
    the 50,000 save, but it cannot hold there: that save's last quarter
    (1,250 records, from 37,510) holds 83 records above 1e-9 (the last
    at 38,330). The first save at which it can hold is 55,000 (its last
    quarter from 41,260), if no record from there on is above 1e-9; it
    ends sooner if the residual reaches 1e-10. Not a result.
    A container restart stopped the window after 38,894 at 43,442; the
    run went on from the 40,000 save. The rerun did not repeat the lost
    run's records exactly: over 40,010 to 43,440 its residual records
    differ from the lost run's by up to 0.07 decades (0.016 on average)
    and its drag by up to 1.2e-12 of itself. The save holds its fields
    to 17 digits, so its rounding is not the cause; the cause is not
    pinned down. Every window resumes from a save in the same way, so
    the records carry differences of this size wherever a window
    broke.
    To 44,810: the residual has levelled just below 1e-9, as the
    larger-K trial's did: the mean of its log per 500 iterations lies
    between -9.13 and -9.17 from 40,510, and the mean over the last
    1,000 iterations is 0.003 decades below the 1,000 before. It is at
    1e-9.16; the highest record from 41,260 is 1e-9.11 (at 41,960), so
    the margin to the stall rule's 1e-9 is 0.11 decades, against the
    rerun's differences of up to 0.07. The drag is level at
    0.06353433708: its range since 40,000 is 3.8e-13 (6.0e-12 of it).
    The residual is not falling toward 1e-10, so the level runs on to
    the 55,000 save, the first at which the stall rule can hold. Not a
    result.
    To 49,510: the residual stays level (the mean of its log per 500
    iterations between -9.14 and -9.17), at 1e-9.16; the highest
    record from 41,260 is 1e-9.11 (at 48,780), so the margin is still
    0.11 decades. The drag is level at 0.06353433708: its range since
    40,000 is 4.8e-13 (7.6e-12 of it). Not a result.
    At the 50,000 save the stall rule was checked and did not hold, as
    foreseen: that save's last quarter (from 37,510) held 83 records
    above 1e-9.
  - **Level 4 at K = 100 counts: the stall rule stopped it at the 55,000
    save, the first at which it could hold (2026-12-03 06:17 UTC).**
    55,000 iterations from level 3 on 4 processes, about 95,000 s of
    solver time over 16 runs, each going on from the last save, checked
    complete on all four processors first (one run cut by a container
    restart at 43,442 and gone on from the 40,000 save). Its residual
    first reached 1e-9 at 38,340 and levelled near 1e-9.16; it never
    reached 1e-10. Over the stall rule's last quarter (from 41,260,
    1,375 records) every record is between 1e-9.20 and 1e-9.11 (the
    highest 1e-9.105, at 48,780), 0.105 decades inside the rule's 1e-9,
    more than the 0.07 by which the restart moved the records it
    reran. Drag 0.0635343371 (0.06353433708), its range over its last
    quarter 5.4e-13 (8.5e-12 of it) and drift 9.0e-14, 0.17 of the
    range: R3's iterative rule takes it, its iterative error the range
    (`ofjudge.level_checks` on its record, no check failing; the faces'
    drag and OpenFOAM's force 1.6e-12 of it apart). |Cp| against the
    outer boundary 6.8e-13, the shock's reach 0.66, the outlet's least
    Mach 1.27, the axis's first cell 0.62% above pitot's (K = 30's
    0.63%). The drag from level 3 to level 4 fell by 4.11e-6 (6.5e-5
    of it), 3.5 times less than from level 2 to level 3. (Records in
    `openfoam/trials/M03K100/L4/`; its seed is level 3's solution, by
    their hashes.)
  - It is the state the larger-K trial reached from the other side: its
    drag by OpenFOAM's force at 55,000 is 1.7e-14 (2.7e-13 of it) from
    the trial's at its 148,800 stall, the last digit that trial's file
    gives. That trial started from K = 30's cycling level 4 at 100,000;
    this run from its own level 3 at K = 100.
  - Against K = 30's: level 4's drag is 2.0e-8 (3.2e-7 of it) above the
    mean of K = 30's level 4 over its last quarter (1.7e-8 above that
    record's drag), inside the range K = 30's cycle swept there
    (1.0e-7): K = 30's level 4 did not settle, so the difference is not
    resolved below that cycle. By level, K = 100's drag against K =
    30's: level 0 7.6e-6 below (neither converged), level 1 8.6e-9
    above, level 2 8.9e-7 below, level 3 6.2e-7 below, level 4 2.0e-8
    above (against K = 30's cycle's mean).
  - Each level, in short (iterations; how it stopped; drag; its range
    over its last quarter; R3's checks): level 0, 30,000, at its limit,
    0.0631538, 1.5e-3, not a level used; level 1, 40,000, at its limit,
    0.06360527, 2.2e-8, does not count under the registered rules (as
    at K = 30); level 2, 30,030, the stall rule at 30,000, 0.0635526821,
    1.0e-11, counts with Amendment 1's charge (3.0e-8); level 3,
    40,000, the stall rule, 0.0635384475, 4.2e-13, counts; level 4,
    55,000, the stall rule, 0.0635343371, 5.4e-13, counts. No level 1
    to 3 failed R3's shock or boundary checks, so the domain was never
    widened.
  - **The K = 100 margin test passes**: level 4 stalled by 100,000, at
    55,000, by the terms set before it ran. It shows this for this one
    case, the one where K = 30's level 4 cycled; whether every check's
    level 4 settles at K = 100 is for the check runs to show. By the
    terms, Amendment 4 (K = 100 on every level and run) is now drafted
    and reviewed independently before use; then every check runs again
    (V1 to V5, with V4's level 4) and five new blind checks are made,
    their answers unseen.
- Next: Amendment 4 is drafted (above, in OpenFOAM's registration) and
  goes to an independent review before use; then V1 to V5 again at K =
  100 (V4 with its level 4), Amendment 3's five blind checks again and
  five new ones; then the W6 cases and the hold-out. No W6 case runs and
  nothing is served before then: every capped nose stays refused.
