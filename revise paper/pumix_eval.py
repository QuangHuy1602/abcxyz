from pathlib import Path
import json
import numpy as np
from pumix_stats import class_metrics, write_csv

def load_volume(path):
    path = Path(path)
    if path.suffix == ".npz":
        with np.load(path) as f:
            x, y = f["image"], f["label"]
    else:
        import h5py
        with h5py.File(path, "r") as f:
            x, y = f["image"][:], f["label"][:]
    x, y = np.asarray(x), np.asarray(y)
    if x.ndim == 2: x = x[None]; y = y[None]
    if x.ndim != 3 or x.shape != y.shape:
        raise ValueError("Expected grayscale Z,H,W or H,W: " + str(path))
    return x, y

def make_manifest(dataset, root):
    root = Path(root)
    if dataset == "ACDC":
        ids = (root/"test.list").read_text().splitlines()
        return [dict(patient=i.split("_")[0], phase=i, path=str(root/"data"/(i+".h5"))) for i in ids if i]
    if dataset == "Synapse":
        ids = (root/"val.txt").read_text().splitlines()
        return [dict(patient=i, phase=i, path=str(root/"test_vol_h5"/(i+".npy.h5"))) for i in ids if i]
    raise ValueError(dataset)

@__import__("torch").no_grad()
def predict_volume(model, image, device):
    import torch
    import torch.nn.functional as F
    model.eval()
    preds = []
    for sl in image:
        x = torch.as_tensor(np.asarray(sl).copy(),dtype=torch.float32,device=device)[None,None]
        x = F.interpolate(x, size=(256,256), mode="bilinear", align_corners=False)
        logits = model(x)[0]
        logits = F.interpolate(logits,size=sl.shape,mode="bilinear",align_corners=False)
        preds.append(logits.argmax(1)[0].cpu().numpy())
    return np.stack(preds)

def evaluate(model, manifest, classes, device, method, output):
    rows = []
    for item in manifest:
        x, y = load_volume(item["path"])
        p = predict_volume(model,x,device)
        for row in class_metrics(p,y,classes,item.get("spacing")):
            rows.append(dict(method=method, patient=item["patient"], phase=item["phase"], **row))
    write_csv(output,rows)
    return rows

def pseudo_diagnostics(pseudo, truth, mask):
    # All arrays are in the original U coordinate system. Each U pixel appears once.
    p,t,m = np.asarray(pseudo),np.asarray(truth),np.asarray(mask,dtype=bool)
    if p.shape != t.shape or p.shape != m.shape: raise ValueError("Shape mismatch")
    return {name: dict(n=int(sel.sum()), errors=int(((p!=t)&sel).sum()),
                       error_rate=float((p[sel]!=t[sel]).mean()) if sel.any() else None)
            for name,sel in (("all_U",np.ones_like(m)),("U_to_L",m),("U_in_U",~m))}

def persistence(previous, current, truth, cls):
    a,b,t = np.asarray(previous),np.asarray(current),np.asarray(truth)
    if a.shape != b.shape or a.shape != t.shape: raise ValueError("Shape mismatch")
    region = t == cls
    wrong = (a != t) & region
    return dict(cls=cls, previous_errors=int(wrong.sum()),
                persistent=int((wrong & (b != t)).sum()),
                rate=float((b[wrong] != t[wrong]).mean()) if wrong.any() else None)

def benchmark_inference(model, x, warmup=10, repeats=30):
    import torch, time
    if repeats < 1: raise ValueError("repeats must be positive")
    cuda = x.is_cuda
    def sync():
        if cuda: torch.cuda.synchronize(x.device)
    model.eval()
    with torch.no_grad():
        for _ in range(warmup): model(x)
        sync()
        if cuda: torch.cuda.reset_peak_memory_stats(x.device)
        start = time.perf_counter()
        for _ in range(repeats): model(x)
        sync()
    return dict(ms_per_batch=(time.perf_counter()-start)*1000/repeats,
                batch_size=len(x), device=str(x.device),
                peak_allocated_bytes=torch.cuda.max_memory_allocated(x.device) if cuda else None)
def offline_pseudo_report(model, manifest, classes, device, output, previous_model=None, patch=16, ratio=.25):
    import torch
    import torch.nn.functional as F
    model.eval()
    if previous_model is not None: previous_model.eval()
    rows = []
    with torch.no_grad():
        for item in manifest:
            x, truth = load_volume(item["path"])
            for z in range(len(x)):
                image = torch.as_tensor(x[z].copy(),dtype=torch.float32,device=device)[None,None]
                image = F.interpolate(image,size=(256,256),mode="bilinear",align_corners=False)
                target = F.interpolate(torch.as_tensor(truth[z].copy(),dtype=torch.float32,device=device)[None,None],
                                       size=(256,256),mode="nearest")[0,0].long().cpu().numpy()
                logits = model(image)[0]
                prob = logits.softmax(1)
                entropy = -(prob*logits.log_softmax(1)).sum(1,keepdim=True)
                scores = F.avg_pool2d(entropy,patch,patch).flatten(1)
                mask = torch.zeros_like(scores)
                k = int(scores.shape[1]*ratio)
                mask.scatter_(1,scores.topk(k,dim=1).indices,1)
                mask = F.interpolate(mask.reshape(1,1,256//patch,256//patch),size=(256,256),mode="nearest")[0,0].bool().cpu().numpy()
                pseudo = prob.argmax(1)[0].cpu().numpy()
                diag = pseudo_diagnostics(pseudo,target,mask)
                prev = previous_model(image)[0].argmax(1)[0].cpu().numpy() if previous_model is not None else None
                for c in range(1,classes):
                    region = target == c
                    wrong = region & (pseudo != target)
                    old = persistence(prev,pseudo,target,c) if prev is not None else dict(previous_errors=0,persistent=0,rate=None)
                    rows.append(dict(case=item["phase"],slice=z,cls=c,foreground=int(region.sum()),
                                     errors=int(wrong.sum()),selected_errors=int((wrong & mask).sum()),
                                     selected_pixels=int((region & mask).sum()),
                                     previous_errors=old["previous_errors"],persistent=old["persistent"],
                                     persistence_rate=old["rate"],all_u_errors=diag["all_U"]["errors"],
                                     all_u_pixels=diag["all_U"]["n"]))
    write_csv(output,rows)
    return rows

def interaction_test(rows, names=("Full","MT_AUPM","MT_MSPR_SPCL","MT"), metric="dice"):
    scores = patient_scores(rows, metric)
    ids = sorted({p for m,p in scores if m == names[0] and all(
        (n,p) in scores and np.isfinite(scores[(n,p)]) for n in names)})
    if not ids: raise ValueError("No complete paired patients")
    synthetic = []
    for p in ids:
        a,b,c,d = [scores[(n,p)] for n in names]
        synthetic.extend([dict(method="interaction",patient=p,**{metric:a-b-c+d}),
                          dict(method="zero",patient=p,**{metric:0.})])
    return paired_test(synthetic,reference="interaction",metric=metric)[0]

def plot_patient_violin(rows, metric="dice"):
    import matplotlib.pyplot as plt
    scores = patient_scores(rows,metric)
    names = sorted({m for m,p in scores})
    values = [[v for (m,p),v in scores.items() if m == name and np.isfinite(v)] for name in names]
    if any(not v for v in values): raise ValueError("A method has no finite scores")
    fig, ax = plt.subplots(figsize=(max(6,len(names)*1.2),4))
    ax.violinplot(values,showmeans=True,showextrema=True)
    ax.set_xticks(range(1,len(names)+1),names,rotation=30,ha="right")
    ax.set_ylabel(metric); fig.tight_layout()
    return fig

def plot_case(model, item, classes, device, slice_index=0):
    import matplotlib.pyplot as plt
    x,y = load_volume(item["path"])
    p = predict_volume(model,x,device)
    z = slice_index
    fig, axes = plt.subplots(1,4,figsize=(12,3))
    for ax, arr, title, cmap in zip(axes, (x[z],y[z],p[z],p[z]!=y[z]),
                                    ("Image","Ground truth","Prediction","Error"),
                                    ("gray","tab20","tab20","Reds")):
        ax.imshow(arr,cmap=cmap); ax.set_title(title); ax.axis("off")
    fig.suptitle(item["phase"]); fig.tight_layout()
    return fig
