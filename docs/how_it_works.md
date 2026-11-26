# How the files are generated

`src/run_all.py` runs this for each frame style:

1. **Parse the factory OBJ** (`mm_geometry.py`): find the frame shells (the two largest parts), the nose-pad wire,
   and the glued lens plates (thin ~50–62 mm plates). The rearmost plate per side is the glued rear lens, the frontmost
   the front cover lens. Each lens gets a local frame: u = across, v = up, h = distance behind the glued rear lens.
2. **Outlines.** The *front opening* is the hole in the frame material that sits in front of the front lens; the *rear pocket* is the hole in the frame material that reaches behind the rear lens (the "inner lip"). The *lip depth* is measured from the frame's rear face around the pocket. The mirror plane comes from the two pocket centroids.
3. **Trace frames** (`build_trace.py`): outline +0.20 mm/side, a ring with a 2.0 mm flat-bottom groove (the groove profile proven on the lab's tracer), true DBL, R/L tabs. Coupons and mock lenses use the same outline.
4. **Clip-in** (`build_clipin.py`):
   - Shape:
     - rim = pocket +0.10 mm/side (friction);
     - 110° lens groove;
     - the lens keeps its full shape, with only a small relief where the nose-pad wire passes.
   - Bridge, which follows the frame's own nose arch:
     - *bottom* mode (Gotham, Nomad): block and saddle below where the wires cross, slits open at the top;
     - *top* mode (Archive, whose bridge sits too close above the nose arch): a brow bar over the wire crossbar, slits open at the bottom.
   - Top temple corners fill the flat pocket in front of the hinge housing (wall found from a height map of the CAD).
   - Real wrap and tilt are built in, and the clearance around the real wire is cut in 3D.
5. **Checks** (`check_fit.py`): every part of the CAD (except the lenses) is tested against the insert. Only the
   intended 0.1 mm grip into the lip is allowed. Every exported STL/3MF is reloaded and checked as a closed solid.
