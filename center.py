"""Paired twelve-probe center experiment. Run from the repository root."""
from pathlib import Path
import json
import study as s
import numpy as np
from policies import geometry, broad, redirect

NAMES = ['Rings', 'Balanced', 'Adaptive', 'CenterBalanced', 'CenterAdaptive']
PAIRS = [(4, 0), (3, 0), (4, 3), (4, 2), (3, 1), (2, 0), (2, 1)]


def center_first(plan, center):
    """Swap in an existing center, otherwise replace exactly slot one."""
    p = plan.copy()
    rows, cols = np.where(plan == center)
    p[rows, cols] = plan[rows, 0]
    p[:, 0] = center
    return p


def replay(x, mask, seed):
    fixed, order, near = geometry(mask, 12)
    rng = np.random.default_rng(seed)
    scores = []
    for start in range(0, len(x), 512):
        w = x[start:start+512]
        i = np.arange(len(w)).repeat(s.R)
        original = broad(order, 12, len(i), rng)
        matched = center_first(original, fixed[0])
        plans = [np.broadcast_to(fixed, original.shape)]
        for p in (original, matched):
            first = w[i[:, None], p[:, :6]]
            adaptive, k = redirect(p, first, near)
            assert np.array_equal(adaptive[:, :6], p[:, :6])
            assert np.array_equal(adaptive[k == 0], p[k == 0])
            plans.extend([p, adaptive])
        batch = []
        for j, p in enumerate(plans):
            if j in (0, 3, 4):
                assert (p[:, 0] == fixed[0]).all()
            assert (np.diff(np.sort(p, axis=1), axis=1) > 0).all()
            batch.append(w[i[:, None], p].sum(1).reshape(-1, s.R))
        scores.append(np.array(batch, dtype=np.uint8))
    return np.concatenate(scores, axis=1)


def analyze(source):
    out = Path('results') / ('center_' + source)
    out.mkdir(exist_ok=True, parents=True)
    with np.load(source + '.npz', allow_pickle=False) as g:
        mask, x, lot, sp = (g[k] for k in ('mask', 'x', 'lot', 'sp'))
    assert len(set(zip(lot, sp))) == len(set(lot))
    assert len(np.unique(np.packbits(x, axis=1), axis=0)) == len(x)
    center = int(geometry(mask, 12)[0][0])
    freeze = dict(policies=NAMES, sites=int(mask.sum()), shape=list(mask.shape),
                  center_rc=np.argwhere(mask)[center].tolist(), thresholds={})
    val = x[sp == 1]
    scores = replay(val, mask, 9112)
    for t in s.THRESH:
        y = 100 * val.sum(1) >= t * val.shape[1]
        counts = s.counts(y, lot[sp == 1])
        config = dict(validation=counts)
        if min(counts) >= 30:
            h = s.hist(scores, lot[sp == 1], y, 12).sum(0)
            rule = s.rule(h[:, 0])
            assert np.allclose(s.metrics(h, rule)[:, 0], s.TARGET)
            config['probs'] = rule.tolist()
        freeze['thresholds'][t] = config
    (out/'freeze.json').write_text(json.dumps(freeze, indent=2))

    test, lots = x[sp == 2], lot[sp == 2]
    scores = replay(test, mask, 9212)
    support, rates, contrasts, curves = [], [], [], []
    for t, config in freeze['thresholds'].items():
        y = 100 * test.sum(1) >= t * test.shape[1]
        n, nl, g, gl = s.counts(y, lots)
        support.append(dict(threshold=t, bad=n, bad_lots=nl, good=g, good_lots=gl,
                            lots=len(set(lots)), center_bad=int(test[y, center].sum()),
                            center_good=int(test[~y, center].sum())))
        if min(n, nl, g, gl) < 30 or 'probs' not in config:
            continue
        h = s.hist(scores, lots, y, 12)
        total = h.sum(0)
        r = np.array(config['probs'])
        locked = s.metrics(total, r)
        matched = s.metrics(total, s.rule(total[:, 0]))
        for j, policy in enumerate(NAMES):
            rates.append(dict(threshold=t, policy=policy, scan=locked[j, 0],
                              miss=locked[j, 1], matched_miss=matched[j, 1]))
        for mode, m, boot in zip(['locked', 'matched'], [locked, matched], s.boot(h, r)):
            if not np.isfinite(boot).all():
                raise ValueError('A bootstrap draw lacks a class')
            for a, b in PAIRS:
                for col, metric in enumerate(['scan', 'miss']):
                    lo, hi = np.quantile(boot[:, a, col]-boot[:, b, col], [.025, .975])
                    contrasts.append(dict(threshold=t, mode=mode, policy=NAMES[a],
                        baseline=NAMES[b], metric=metric, delta=m[a,col]-m[b,col],
                        lo=lo, hi=hi))
        for cutoff in range(13, -1, -1):
            p = s.metrics(total, (np.arange(13) >= cutoff).astype(float))
            for j, policy in enumerate(NAMES):
                curves.append(dict(threshold=t, policy=policy, minimum_hits=cutoff,
                                   scan=p[j, 0], miss=p[j, 1]))
    for key, rows in [('support', support), ('rates', rates), ('paired', contrasts),
                      ('curve', curves)]:
        (out/(key+'.csv')).unlink(missing_ok=True)
        s.table(out, key+'.csv', rows)
    print(source, freeze['center_rc'], support, rates[:5])


if __name__ == '__main__':
    import sys
    for grid in sys.argv[1:] or ('grid', 'second'):
        if grid not in ('grid','second'):
            raise SystemExit('Expected grid or second')
        analyze(grid)
