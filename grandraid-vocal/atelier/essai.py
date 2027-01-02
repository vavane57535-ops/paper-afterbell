import sys, importlib, numpy as np
sys.path.insert(0, 'persos'); from decoupe import *
V = '/tmp/claude-0/s/449728351321/scratchpad/vue/'
for c in sys.argv[1:]:
    B = np.load(f'{V}B_{c}.npy'); M = importlib.import_module(c).decoupe(B); planche(M, f'{V}d_{c}.png')
    o = np.zeros((*B.shape[:2], 4), np.float32)
    for i in M.values(): a = i[..., 3:].astype(np.float32) / 255; o[..., :3] = i[..., :3] * a + o[..., :3] * (1 - a); o[..., 3:] = a + o[..., 3:] * (1 - a)
    b = B[..., :3] * (B[..., 3:] / 255.); e = np.abs(o[..., :3] - b).max(2); print(c, 'pixels différents au repos :', int((e > 40).sum()), 'sur', int((B[..., 3] > 9).sum()))
    cv2.imwrite(f'{V}e_{c}.png', cv2.resize(np.where(e[..., None] > 40, (0, 0, 255), sur(B)).astype(np.uint8), None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA))
    for n, i in M.items():
        ys, xs = np.nonzero(i[..., 3] > 8); cv2.imwrite(f'{V}m_{c}_{n}.png', sur(i, (90, 200, 120))[max(ys.min() - 9, 0):ys.max() + 9, max(xs.min() - 9, 0):xs.max() + 9])
