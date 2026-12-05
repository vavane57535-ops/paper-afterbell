"""Éléments d'interface du film 2 (enregistrés dans ui.UI à l'import de engine.ui).
  carte : carton « système » façon messagerie sombre (texte d'interface du script : STATUT, COMPTEUR, Rôle actuel…).
          p: label (petit intitulé coloré), text, style ('info' | 'alerte' | 'ok' | 'role' | 'sombre'), pos ('haut' | 'centre' |
          'bas' | 'hd' | 'hg'), scale, t, dur, slot (empilement), maxw (fraction de l'écran)."""
from . import ui
from .ui import W, H, hexc, ease, fill_poly, put_text, text_w, wrap, rrect, KIT

STYLES = {'info': '#5b8cff', 'alerte': '#f23f43', 'ok': '#23a55a', 'role': '#f0b232', 'sombre': '#9b6cff', 'neutre': '#949ba4'}


def carte(dst, f, p):
    t = p['t']; dur = p.get('dur', 90)
    k_in = ease(min(1.0, (t + 1) / 6.0), 'out3')
    k_out = ease(min(1.0, max(0.0, (dur - t) / 6.0)), 'out')
    k = min(k_in, k_out)
    if k <= 0.01: return
    s = p.get('scale', 1.0)
    col = STYLES.get(p.get('style', 'info'), p.get('style', '#5b8cff'))
    label = (p.get('label') or '').upper()
    text = p.get('text', '')
    lsz = int(34 * s); tsz = int(50 * s); pad = 26 * s
    maxw = W * p.get('maxw', 0.62)
    lines = wrap(text, 'monts', tsz, maxw - 2 * pad - 14 * s) if text else []
    while len(lines) > 4 and tsz > 30:                       # texte long : on réduit plutôt que de rogner
        tsz = int(tsz * 0.92); lines = wrap(text, 'monts', tsz, maxw - 2 * pad - 14 * s)
    wt = max([text_w(label, 'montbold', lsz) if label else 0] + [text_w(l, 'monts', tsz) for l in lines] + [120])
    w = min(maxw, wt + 2 * pad + 14 * s)
    h = pad * 2 + (lsz * 1.35 if label else 0) + len(lines) * tsz * 1.28 - (tsz * 0.2 if lines else 0)
    pos = p.get('pos', 'haut')
    slot = p.get('slot', 0)
    if pos == 'hd': x0 = W * 0.965 - w; y0 = H * 0.07 + slot * (h + 16)
    elif pos == 'hg': x0 = W * 0.035; y0 = H * 0.07 + slot * (h + 16)
    elif pos == 'centre': x0 = (W - w) / 2; y0 = (H - h) / 2 + slot * (h + 16)
    elif pos == 'bas': x0 = (W - w) / 2; y0 = H * 0.90 - h - slot * (h + 16)
    else: x0 = (W - w) / 2; y0 = H * 0.075 + slot * (h + 16)
    y0 += (1 - k_in) * -30 * s
    x1 = x0 + w
    fill_poly(dst, rrect(x0 + 6, y0 + 9, x1 + 6, y0 + h + 9, 18 * s), (0, 0, 0), 0.38 * k)
    fill_poly(dst, rrect(x0, y0, x1, y0 + h, 18 * s), hexc(KIT['card']), 0.95 * k)
    fill_poly(dst, rrect(x0, y0, x0 + 10 * s, y0 + h, 5 * s), hexc(col), k)
    yy = y0 + pad - 4 * s
    if label:
        put_text(dst, label, x0 + pad + 10 * s, yy, 'montbold', lsz, col, alpha=k, spacing=2)
        yy += lsz * 1.35
    for ln in lines:
        put_text(dst, ln, x0 + pad + 10 * s, yy, 'monts', tsz, KIT['text'], alpha=k)
        yy += tsz * 1.28


ui.UI['carte'] = carte
