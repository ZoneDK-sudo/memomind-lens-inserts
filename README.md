# MemoMind One prescription lens inserts

3D-printable templates and inserts for adding prescription / photochromic lenses to **MemoMind One** smart glasses
(the factory lenses are glued in). Everything is generated from the factory CAD exports, so the shapes follow the
real frames exactly.

> [!WARNING]
> **Not everything here has been tested.** Only the Gotham and Nomad flat clip-ins and the Gotham outer-lens size have
> been printed and checked on real glasses. Every other file (all of Archive, all inner lenses, and the outer lenses
> for Nomad) is generated from the CAD but has **not** been tried on a real frame. Print the fit-test coupons or the
> clip-in before you order lenses, and use these files at your own risk. See [Status](#status).

Ways to add lenses, for all three frame styles (**Gotham**, **Archive**, **Nomad**):

| folder | what it is | lens edge |
|---|---|---|
| `clipin_flat/` | **recommended** – removable ONAI-style slim insert, prints flat, then heat-bend ~2.5° per side at the bridge; nose-pad arms pass through two slits | normal bevel, snaps into the insert's groove |
| `outer/` | trace frame + mock lenses for a lens that sits **in front of** the glued lenses | flat (rimless), no bevel |
| `inner/` | trace frame + mock lenses for a lens pressed into the 0.8–1.1 mm lip **behind** the glued rear lens | flat (rimless), no bevel |

## Which option is right for you?
- **clipin_flat/ – recommended for most people.** Drop-in frame inside your glasses frame; pops in and out, no glue, lenses pop into it. Glasses stay untouched, so they're easy to resell.
- **outer/ – no prescription / weak prescription, or transition lenses.** Transition lenses can be added with no prescription for the ultimate sunglasses.
- **inner/ – prescription, advanced.** The inner ledge is tiny: needs very flat lenses, or removing a factory lens glued on the inside (untested).

## Lens sizes (per eye, mm)

| style | clip-in (slim) lens | outer lens A x B | inner lens A x B |
|---|---|---|---|
| Gotham | 51.69 x 32.53 | 52.75 x 33.68 | 54.8 x 35.63 |
| Archive | 47.39 x 41.16 | 48.22 x 41.84 | 50.5 x 44.26 |
| Nomad | 51.52 x 38.77 | 52.53 x 39.75 | 54.63 x 41.87 |

Per-style details: [`frames/gotham`](frames/gotham/README.md) · [`frames/archive`](frames/archive/README.md) · [`frames/nomad`](frames/nomad/README.md)
How to talk to the optician: [`docs/lab_instructions.md`](docs/lab_instructions.md) · How the files are made: [`docs/how_it_works.md`](docs/how_it_works.md)
Start with `frames/<style>/00_START_HERE_<Style>.pdf`. Each lens folder holds the part to print **and** its order sheet (PDF + DXF) for a lens maker.
Every file name ends with its frame style (`_Gotham`, `_Archive`, `_Nomad`), e.g. `CLIPIN_SLIM_FLAT_inner_frame_Archive.3mf`.
Each frame folder also has `ORIGINAL_glasses_<Style>.zip`: the original factory OBJ model of the whole glasses (lenses
included) that everything here was generated from. It's zipped because the OBJs are ~85–105 MB, too big for GitHub.

## Status
What has actually been tried on real glasses, and what hasn't:

| style | clip-in (`clipin_flat/`) | outer lens (`outer/`) | inner lens (`inner/`) |
|---|---|---|---|
| Gotham | ✅ tested, works very well | ✅ size confirmed (+0.20 mm/side) with coupons | ❌ not tested |
| Nomad | ✅ printed, fits well | ❌ not tested | ❌ not tested |
| Archive | ❌ not tested | ❌ not tested | ❌ not tested |

- **Gotham**: slim flat clip-in tested and works very well; outer lens +0.20 mm/side confirmed with fit-test coupons.
- **Nomad**: slim flat clip-in printed and fits well.
- **Archive**: **not tested yet** – built and collision-checked the same way. Its clip-in uses a different bridge (brow bar over the nose-pad crossbar, slits open at the bottom).
- Inner lenses: not yet fit-tested on any style – print the coupons first.
- The thick "standard" clip-in was retired after testing (it is still in the git history).

## Printing
PETG, 0.1–0.12 mm layers, 4+ walls, 100 % infill. Flat clip-ins, trace frames and coupons print flat with no supports.

## Rebuild
```
pip install -r requirements.txt
python src/run_all.py gotham=ONE-OF2-Gotham-20261119.obj archive=ONE-OY4-Archive-20261119.obj nomad=ONE-OM6-Nomad-20261119.obj
```
Unzip `frames/<style>/ORIGINAL_glasses_<Style>.zip` first to get the factory OBJ files. `dist/` gets a copy of each with the glued lenses removed.
