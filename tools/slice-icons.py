"""Cuts icons out of generated images: white background removed, trimmed, squared, saved as small transparent webp.
  python3 slice.py sheet <sheet.png> <outdir> name1,name2,...,name9     a 3x3 sheet, names row by row ("-" skips a cell)
  python3 slice.py one <image.png> <outdir> name                        a single icon"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

def cut(im, out, size=176):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    white = a.min(axis=2) > 236
    lab, n = nd.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    near = nd.binary_dilation(bg, iterations=2) & ~bg           # soften the rim so no white fringe shows on a tinted row
    alpha = np.where(bg, 0, 255).astype(np.float32)
    alpha[near] = np.clip((255 - a.min(axis=2)[near]) / 60 * 255, 0, 255)
    ys, xs = np.where(alpha > 40)
    rgba = np.dstack([a.astype(np.uint8), alpha.astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = rgba.shape[:2]; s = int(max(h, w) * 1.06)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(Image.fromarray(rgba, 'RGBA'), ((s - w) // 2, (s - h) // 2))
    sq.resize((size, size), Image.LANCZOS).save(out, 'WEBP', quality=88, method=6)

mode, src, outdir, names = sys.argv[1:5]
im = Image.open(src)
if mode == 'one': cut(im, f'{outdir}/{names}.webp')
else:
    W, H = im.size; names = names.split(',')
    for k, nm in enumerate(names):
        if nm == '-': continue
        r, c = divmod(k, 3)
        cut(im.crop((c * W // 3, r * H // 3, (c + 1) * W // 3, (r + 1) * H // 3)), f'{outdir}/{nm}.webp')
