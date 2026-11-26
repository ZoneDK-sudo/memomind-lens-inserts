"""Copy of the CAD OBJ with the glued lens parts removed (reference model, not printable)."""
import zipfile, os
def build(S, out_zip):
    skip = set(S['ids']['lens_all']); gi = -1
    tmp = out_zip[:-4] + '.obj'
    with open(S['obj'], 'rb') as f, open(tmp, 'wb') as o:
        for line in f:
            if line.startswith(b'usemtl'): gi += 1
            if line.startswith(b'mtllib'): continue
            if gi in skip and (line.startswith(b'f ') or line.startswith(b'usemtl')): continue
            o.write(line)
    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(tmp, os.path.basename(tmp))
    os.remove(tmp)
