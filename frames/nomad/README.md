# MemoMind One – Nomad

Status: **Partly tested** – slim flat clip-in printed and fits well.
**The outer and inner lens files have not been tested** – print the coupons first and use at your own risk.

Original factory model of the glasses: `ORIGINAL_glasses_Nomad.zip` (unzips to `ONE-OM6-Nomad-20261119.obj`, ~103 MB).

Start with **`00_START_HERE_Nomad.pdf`**. Each lens type has its own folder with everything for it: the part to print **and** the order sheet to send to a lens maker. Every file name ends in `_Nomad`.
All sizes in mm, per eye.

## Which option is right for you?
- **clipin_flat/ – recommended for most people.** A drop-in frame that sits on the inside of your glasses frame. It pops in and out by hand – no glue, nothing permanent – and your lenses just pop into it. Easy to remove and put back, and since the glasses stay untouched they're easy to resell.
- **outer/ – no prescription, or transition (photochromic) lenses.** Best if you can see the screen fine without a prescription, or only need a weak one. Also the best pick if you just want transition lenses: they can be added with no prescription, which makes the glasses the ultimate sunglasses.
- **inner/ – prescription, advanced.** Best for people who need a prescription, but the inner ledge is very small, so a normal lens has little to hold on to. You need special very flat lenses, or you have to remove one of the factory lenses glued on the inside (advanced – not tried or tested yet, no guidance available).

## clipin_flat/ – removable clip-in insert (recommended)
| file | what it is |
|---|---|
| `CLIPIN_SLIM_FLAT_inner_frame_Nomad.3mf` / `.stl` | the insert – print this |
| `CLIPIN_SLIM_lens_order_Nomad.pdf` | order sheet for the lenses (EN/ZH, 1:1 drawing) |
| `CLIPIN_SLIM_lens_order_GENERIC_Nomad.pdf` | same sheet without the brand name |
| `CLIPIN_SLIM_lens_shape_mm_Nomad.dxf` | exact lens outline for the lens maker |
| `CLIPIN_SLIM_FLAT_preview_Nomad.png`, `..._measurements_Nomad.json` | preview / numbers |

- Print flat, eye side on the bed, no supports (3.55 mm tall). PETG, 0.1–0.12 mm layers, 4+ walls, 100 % infill.
- Warm only the **bridge** (hot water ~80–85 °C or hair dryer / heat gun on low) and bend ~**2.5° per side** so the front (glued-lens side) is slightly convex. Check: eye side down on a table, temple ends touch, bridge ~2.7 mm up. Don't heat it in the glasses.
- Nose-pad arms pass through the two slits (open at the top).
- Lenses: normal **V-bevel**, flat front (plano / 0.5 base, max 1.0), high index 1.67/1.74. Lens size **51.52 x 38.77**.

## outer/ – lens in FRONT of the glued lenses (flat edge, no bevel)
| file | what it is |
|---|---|
| `OUTER_trace_frame_Nomad` | trace frame for the optician |
| `OUTER_fit_test_coupons_0_to_+0.3_Nomad` | press-in coupons to check the size first |
| `OUTER_mock_lens_R_Nomad` / `_L_Nomad` / `OUTER_mock_lenses_R_and_L_Nomad` | labelled sample lenses |
| `OUTER_lens_order_Nomad.pdf` / `_GENERIC_Nomad.pdf` + `OUTER_lens_shape_mm_Nomad.dxf` | order sheet + shape file |

Lens size 52.53 x 39.75 (circumference 153.72, DBL 18.83).

## inner/ – lens pressed into the lip BEHIND the glued lens (flat edge, T7000)
Same set of files as outer/, named `INNER_..._Nomad`. Lens size 54.63 x 41.87 (circumference 160.32, DBL 16.73). Not yet fit-tested – print the coupons first.

**Branded or GENERIC order sheet?** Identical except one line: the branded one names the MemoMind One frame (use for the Taobao seller who makes MemoMind lenses), GENERIC says "custom frame" (use for general labs). Send one, plus the DXF.
