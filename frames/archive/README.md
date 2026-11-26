# MemoMind One – Archive

Status: **Not tested yet** – built the same way and collision-checked against the CAD. Print the clip-in / coupons first.
**None of the Archive files have been tried on real glasses yet** – use at your own risk.

Original factory model of the glasses: `ORIGINAL_glasses_Archive.zip` (unzips to `ONE-OY4-Archive-20261119.obj`, ~85 MB).

Start with **`00_START_HERE_Archive.pdf`**. Each lens type has its own folder with everything for it: the part to print **and** the order sheet to send to a lens maker. Every file name ends in `_Archive`.
All sizes in mm, per eye.

## Which option is right for you?
- **clipin_flat/ – recommended for most people.** A drop-in frame that sits on the inside of your glasses frame. It pops in and out by hand – no glue, nothing permanent – and your lenses just pop into it. Easy to remove and put back, and since the glasses stay untouched they're easy to resell.
- **outer/ – no prescription, or transition (photochromic) lenses.** Best if you can see the screen fine without a prescription, or only need a weak one. Also the best pick if you just want transition lenses: they can be added with no prescription, which makes the glasses the ultimate sunglasses.
- **inner/ – prescription, advanced.** Best for people who need a prescription, but the inner ledge is very small, so a normal lens has little to hold on to. You need special very flat lenses, or you have to remove one of the factory lenses glued on the inside (advanced – not tried or tested yet, no guidance available).

## clipin_flat/ – removable clip-in insert (recommended)
| file | what it is |
|---|---|
| `CLIPIN_SLIM_FLAT_inner_frame_Archive.3mf` / `.stl` | the insert – print this |
| `CLIPIN_SLIM_lens_order_Archive.pdf` | order sheet for the lenses (EN/ZH, 1:1 drawing) |
| `CLIPIN_SLIM_lens_order_GENERIC_Archive.pdf` | same sheet without the brand name |
| `CLIPIN_SLIM_lens_shape_mm_Archive.dxf` | exact lens outline for the lens maker |
| `CLIPIN_SLIM_FLAT_preview_Archive.png`, `..._measurements_Archive.json` | preview / numbers |

- Print flat, eye side on the bed, no supports (3.55 mm tall). PETG, 0.1–0.12 mm layers, 4+ walls, 100 % infill.
- Warm only the **bridge** (hot water ~80–85 °C or hair dryer / heat gun on low) and bend ~**2.6° per side** so the front (glued-lens side) is slightly convex. Check: eye side down on a table, temple ends touch, bridge ~2.7 mm up. Don't heat it in the glasses.
- Nose-pad arms pass through the two slits (open at the bottom – Archive has a bar over the nose-pad crossbar).
- The groove for the nose-pad wire is on the **eye side** (the face that prints on the bed), changed after user feedback 2026-11-21.
- Lenses: normal **V-bevel**, flat front (plano / 0.5 base, max 1.0), high index 1.67/1.74. Lens size **47.39 x 41.16**.

## outer/ – lens in FRONT of the glued lenses (flat edge, no bevel)
| file | what it is |
|---|---|
| `OUTER_trace_frame_Archive` | trace frame for the optician |
| `OUTER_fit_test_coupons_0_to_+0.3_Archive` | press-in coupons to check the size first |
| `OUTER_mock_lens_R_Archive` / `_L_Archive` / `OUTER_mock_lenses_R_and_L_Archive` | labelled sample lenses |
| `OUTER_lens_order_Archive.pdf` / `_GENERIC_Archive.pdf` + `OUTER_lens_shape_mm_Archive.dxf` | order sheet + shape file |

Lens size 48.22 x 41.84 (circumference 143.83, DBL 23.86).

## inner/ – lens pressed into the lip BEHIND the glued lens (flat edge, T7000)
Same set of files as outer/, named `INNER_..._Archive`. Lens size 50.5 x 44.26 (circumference 151.21, DBL 21.72). Not yet fit-tested – print the coupons first.

**Branded or GENERIC order sheet?** Identical except one line: the branded one names the MemoMind One frame (use for the Taobao seller who makes MemoMind lenses), GENERIC says "custom frame" (use for general labs). Send one, plus the DXF.
