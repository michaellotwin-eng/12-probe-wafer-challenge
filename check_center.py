"""Checks for the shared-site extension. Run after center.py."""
import csv
from pathlib import Path
import json
import numpy as np
import center
import study


def rows(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))


def check(grid):
    out = Path('results') / ('center_' + grid)
    cfg = json.loads((out/'freeze.json').read_text())
    with np.load(grid+'.npz', allow_pickle=False) as g:
        x, mask, sp, lots = (g[k] for k in ('x','mask','sp','lot'))
    assert x.shape[1] == mask.sum() == cfg['sites']
    fixed, order, near = center.geometry(mask, 12)
    assert np.argwhere(mask)[fixed[0]].tolist() == cfg['center_rc']
    # Exercise all possible positions of the center and the absent case.
    a = np.array([np.roll(fixed, i) for i in range(12)])
    b = center.center_first(a, fixed[0])
    assert (b[:, 0] == fixed[0]).all()
    assert (np.sort(a) == np.sort(b)).all()
    a[:, 0] = np.setdiff1d(order, fixed)[0]
    assert np.array_equal(center.center_first(a[:1], fixed[0])[0], fixed)
    bits = (np.arange(64)[:, None] & (1 << np.arange(6))) > 0
    plan = np.tile(fixed, (64, 1))
    p, k = center.redirect(plan, bits, near)
    assert (p[:, :6] == plan[:, :6]).all()
    assert (np.diff(np.sort(p), axis=1) > 0).all()
    assert (k == np.minimum(2*bits.sum(1), 3)).all()
    for split, seed in [(1, 9112), (2, 9212)]:
        sample = x[sp == split]
        original, _ = study.replay(sample, mask, 12, seed)
        combined = center.replay(sample, mask, seed)
        assert np.array_equal(original, combined[:3])
        if split == 1:
            for t, info in cfg['thresholds'].items():
                if 'probs' not in info:
                    continue
                y = 100*sample.sum(1) >= int(t)*sample.shape[1]
                h = study.hist(combined, lots[sp == split], y, 12).sum(0)
                assert np.allclose(study.rule(h[:, 0]), info['probs'])
    # Compare archived rates, signed contrasts, intervals and operating curves.
    ref = Path('reference') / out.name
    for path in sorted(out.glob('*.csv')):
        expected, actual = rows(ref/path.name), rows(path)
        assert len(expected) == len(actual)
        for a, b in zip(expected, actual):
            assert a.keys() == b.keys()
            for key in a:
                if a[key] != b[key]:
                    assert abs(float(a[key])-float(b[key])) < 1e-9
    print(grid, 'verified')


if __name__ == '__main__':
    check('grid')
    check('second')
    with np.load('grid.npz') as a, np.load('second.npz') as b:
        assert not np.array_equal(a['mask'], b['mask'])
        assert not np.intersect1d(a['row'], b['row']).size
        assert not np.intersect1d(a['lot'][a['sp']==1], b['lot'][b['sp']==2]).size
        assert not np.intersect1d(b['lot'][b['sp']==1], a['lot'][a['sp']==2]).size
