import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
import csv, json, itertools

def class_metrics(pred, truth, classes, spacing=None):
    pred, truth = np.asarray(pred), np.asarray(truth)
    if pred.shape != truth.shape or pred.ndim != 3:
        raise ValueError("Expected matching Z,H,W volumes")
    physical = spacing is not None
    spacing = tuple(spacing) if spacing is not None else (1.,1.,1.)
    if len(spacing) != 3 or min(spacing) <= 0:
        raise ValueError("Spacing must be positive in Z,H,W order")
    rows = []
    for c in range(1, classes):
        p, t = pred == c, truth == c
        tp, fp, fn = int((p&t).sum()), int((p&~t).sum()), int((~p&t).sum())
        den = 2*tp+fp+fn
        dice = 2*tp/den if den else float("nan")
        asd = hd = float("nan")
        if p.any() and t.any():
            ps = p ^ ndi.binary_erosion(p, border_value=0)
            ts = t ^ ndi.binary_erosion(t, border_value=0)
            d1 = ndi.distance_transform_edt(~ts, sampling=spacing)[ps]
            d2 = ndi.distance_transform_edt(~ps, sampling=spacing)[ts]
            asd = float(np.concatenate((d1,d2)).mean())
            hd = float(np.percentile(np.concatenate((d1,d2)),95))
        rows.append(dict(cls=c, dice=dice, asd=asd, hd95=hd, tp=tp, fp=fp, fn=fn,
                         pred_vox=int(p.sum()), true_vox=int(t.sum()),
                         one_empty=bool(p.any() != t.any()),
                         units="mm" if physical else "voxel"))
    return rows

def write_csv(path, rows):
    if not rows: raise ValueError("No rows")
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def patient_scores(rows, metric="dice"):
    # Input one row per method, patient, phase/volume and class.
    groups = {}
    for r in rows:
        key = (r["method"], r["patient"])
        groups.setdefault(key, []).append(float(r[metric]))
    return {k: float(np.nanmean(v)) if np.isfinite(v).any() else float("nan")
            for k,v in groups.items()}

def paired_test(rows, reference="PUMix", metric="dice", seed=42, n_boot=10000):
    scores = patient_scores(rows, metric)
    methods = sorted({m for m,p in scores if m != reference})
    results = []
    for method in methods:
        ids = sorted(p for m,p in scores if m == reference and (method,p) in scores
                     and np.isfinite(scores[(reference,p)]) and np.isfinite(scores[(method,p)]))
        if not ids: continue
        d = np.array([scores[(reference,p)]-scores[(method,p)] for p in ids])
        obs = abs(d.mean())
        if len(d) <= 16:
            vals = np.array([abs(np.dot(s,d)/len(d)) for s in itertools.product((-1,1),repeat=len(d))])
            p = float((vals >= obs-1e-12).mean())
        else:
            rng = np.random.default_rng(seed)
            vals = np.abs((rng.choice([-1,1],size=(n_boot,len(d)))*d).mean(1))
            p = float((1+(vals >= obs-1e-12).sum())/(n_boot+1))
        rng = np.random.default_rng(seed)
        boot = d[rng.integers(len(d),size=(n_boot,len(d)))].mean(1)
        lo, hi = np.quantile(boot,[.025,.975])
        results.append(dict(method=method, reference=reference, n=len(d), mean_diff=float(d.mean()),
                            ci_low=float(lo),ci_high=float(hi),p=p,p_holm=0.))
    order = np.argsort([r["p"] for r in results]); running = 0.
    for rank, idx in enumerate(order):
        running = max(running, min(1., (len(results)-rank)*results[idx]["p"]))
        results[idx]["p_holm"] = running
    return results
