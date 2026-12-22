import math
import time
import torch
from torch import nn
import torch.nn.functional as F

def image_batch(x, device):
    x = torch.as_tensor(x, dtype=torch.float32, device=device)
    if x.ndim == 3:
        x = x.unsqueeze(1)
    elif x.ndim == 4 and x.shape[-1] in (1, 3) and x.shape[1] not in (1, 3):
        x = x.permute(0, 3, 1, 2)
    if x.ndim != 4 or x.shape[1] not in (1, 3):
        raise ValueError("Expected BHW, BCHW or BHWC images")
    return x.contiguous()

def shared_views(x, labels=None, augment=True):
    # Geometry is shared by teacher, student and labels. Photometric noise is student-only.
    if augment:
        k = int(torch.randint(4, ()).item())
        x = torch.rot90(x, k, (-2, -1))
        if labels is not None:
            labels = torch.rot90(labels, k, (-2, -1))
        if bool(torch.rand(()) < .5):
            x = x.flip(-1)
            if labels is not None:
                labels = labels.flip(-1)
    strong = x
    if augment:
        scale = .9 + .2 * torch.rand((len(x), 1, 1, 1), device=x.device)
        strong = x * scale + .03 * torch.randn_like(x)
    return x, strong, labels

def exchange(u, l, pseudo, gt, confidence, logits, mode="entropy", direction="both",
             patch=16, ratio=.25):
    b, _, h, w = u.shape
    if l.shape != u.shape or h % patch or w % patch:
        raise ValueError("Equal image shapes and divisible patch size required")
    if not 0 <= ratio <= 1:
        raise ValueError("ratio must be in [0,1]")
    entropy = -(logits.softmax(1) * logits.log_softmax(1)).sum(1, keepdim=True)
    scores = F.avg_pool2d(entropy, patch, patch).flatten(1)
    count = int(scores.shape[1] * ratio)
    grid = torch.zeros_like(scores)
    if mode == "none":
        count = 0
    if count:
        if mode == "entropy":
            idx = scores.topk(count, dim=1).indices
        elif mode == "random":
            idx = torch.rand_like(scores).topk(count, dim=1).indices
        elif mode == "center":
            gh, gw = h // patch, w // patch
            yy, xx = torch.meshgrid(torch.arange(gh, device=u.device), torch.arange(gw, device=u.device), indexing="ij")
            dist = (yy-(gh-1)/2).square() + (xx-(gw-1)/2).square()
            idx = (-dist.float()).flatten().expand(b, -1).topk(count, dim=1).indices
        else:
            raise ValueError(mode)
        grid.scatter_(1, idx, 1)
    m = F.interpolate(grid.reshape(b, 1, h//patch, w//patch), size=(h,w), mode="nearest").bool()
    if direction not in ("both", "l_to_u", "u_to_l"):
        raise ValueError(direction)
    m_u = m if direction in ("both", "l_to_u") else torch.zeros_like(m)
    m_l = m if direction in ("both", "u_to_l") else torch.zeros_like(m)
    a, d = m_u[:, 0], m_l[:, 0]
    return dict(
        u=torch.where(m_u, l, u), l=torch.where(m_l, u, l),
        yu=torch.where(a, gt, pseudo), yl=torch.where(d, pseudo, gt),
        gu=a, gl=~d, cu=torch.where(a, 1., confidence),
        cl=torch.where(d, confidence, 1.), mask=m[:,0],
        u_source=~a, l_source=d
    )

def segmentation_loss(logits, target, weight=None):
    target = target.long()
    if weight is None:
        weight = torch.ones_like(target, dtype=logits.dtype)
    weight = weight.to(logits.dtype)
    if not bool((weight > 0).any()):
        return logits.sum() * 0
    ce = (F.cross_entropy(logits, target, reduction="none") * weight).sum() / weight.sum().clamp_min(1)
    p = logits.softmax(1)
    y = F.one_hot(target, logits.shape[1]).permute(0,3,1,2).to(p.dtype)
    w = weight[:,None]
    axes = (0,2,3)
    dice = (2*(p*y*w).sum(axes)+1e-6) / (((p+y)*w).sum(axes)+1e-6)
    return .5*ce + .5*(1-dice.mean())

class PrototypeContrast(nn.Module):
    def __init__(self, channels=(64,128,256), dim=256, classes=4, momentum=.99,
                 temperature=.07, confidence=.9, max_anchors=512, max_neg=512,
                 multiscale=True, ema=True, selection="full"):
        super().__init__()
        self.multiscale, self.ema, self.selection = multiscale, ema, selection
        self.momentum, self.temperature, self.confidence = momentum, temperature, confidence
        self.max_anchors, self.max_neg = max_anchors, max_neg
        self.projector = nn.Conv2d(sum(channels) if multiscale else channels[-1], dim, 1, bias=False)
        self.register_buffer("raw_proto", torch.zeros(classes, self.projector.in_channels))
        self.register_buffer("valid", torch.zeros(classes, dtype=torch.bool))

    def features(self, fs):
        size = fs[-1].shape[-2:]
        raw = torch.cat([F.interpolate(f, size=size, mode="bilinear", align_corners=False)
                         for f in fs], 1) if self.multiscale else fs[-1]
        z = F.normalize(self.projector(raw), dim=1)
        return raw.permute(0,2,3,1).reshape(-1, raw.shape[1]), z.permute(0,2,3,1).reshape(-1,z.shape[1]), size

    @torch.no_grad()
    def update(self, fs, labels):
        raw, _, size = self.features(fs)
        y = F.interpolate(labels[:,None].float(), size=size, mode="nearest")[:,0].long().flatten()
        for c in range(len(self.valid)):
            if bool((y == c).any()):
                p = F.normalize(raw[y == c].mean(0), dim=0)
                if self.ema and bool(self.valid[c]):
                    p = F.normalize(self.momentum*self.raw_proto[c]+(1-self.momentum)*p, dim=0)
                self.raw_proto[c].copy_(p)
                self.valid[c] = True

    def forward(self, fs, labels, confidence):
        _, z, size = self.features(fs)
        y = F.interpolate(labels[:,None].float(), size=size, mode="nearest")[:,0].long().flatten()
        conf = F.interpolate(confidence[:,None], size=size, mode="nearest")[:,0].flatten()
        proto = F.normalize(self.projector(self.raw_proto[:,:,None,None])[:,:,0,0], dim=1)
        if not bool(self.valid.any()):
            return z.sum()*0, {}
        sim = (z @ proto.T).masked_fill(~self.valid[None], -float("inf"))
        nearest = sim.argmax(1)
        farthest = sim.masked_fill(~self.valid[None], float("inf")).argmin(1)
        eligible = (conf > self.confidence) & self.valid[y]
        if self.selection in ("full", "anchor"):
            eligible &= farthest != y
        elif self.selection == "nearest":
            eligible &= nearest == y
        elif self.selection != "confidence":
            raise ValueError(self.selection)
        counts = torch.bincount(y, minlength=len(self.valid)).tolist()
        kept = torch.bincount(y[eligible], minlength=len(self.valid)).tolist()
        agreement = torch.bincount(y[eligible & (nearest == y)], minlength=len(self.valid)).tolist()
        margin_sum = torch.zeros(len(self.valid), device=z.device)
        margin_n = torch.zeros(len(self.valid), device=z.device)
        if int(self.valid.sum()) >= 2:
            valid_y = self.valid[y]
            yy = y[valid_y]
            ss = sim[valid_y]
            own = ss.gather(1, yy[:,None])[:,0]
            rivals = ss.clone()
            rivals.scatter_(1, yy[:,None], -float("inf"))
            margin_sum.scatter_add_(0, yy, own-rivals.max(1).values)
            margin_n.scatter_add_(0, yy, torch.ones_like(own))
        detail = dict(class_pixels=counts, class_eligible=kept, class_agree=agreement,
                      margin_sum=margin_sum.detach().tolist(), margin_n=margin_n.tolist())
        ids = torch.where(eligible)[0]
        if len(ids) > self.max_anchors:
            ids = ids[torch.randperm(len(ids), device=z.device)[:self.max_anchors]]
        if not len(ids):
            return z.sum()*0, {"anchors": 0, **detail}
        # Sample a shared candidate pool to bound the pairwise matrix.
        pool = torch.randperm(len(y), device=z.device)[:self.max_neg]
        a, ay = z[ids], y[ids]
        neg = y[pool][None] != ay[:,None]
        if self.selection in ("full", "nearest", "anchor"):
            # B: failed anchors whose nearest prototype agrees with their pseudo-label.
            fail = ~eligible[pool]
            b = fail[None] & (nearest[pool] == y[pool])[None] & neg
            pass_neg = eligible[pool][None] & neg
            neg = (pass_neg | b) if self.selection != "anchor" else pass_neg
        neg &= ids[:,None] != pool[None]
        has_neg = neg.any(1)
        if not bool(has_neg.any()):
            return z.sum()*0, {"anchors": 0, **detail}
        pos = (a * proto[ay]).sum(1, keepdim=True)
        ns = (a @ z[pool].T).masked_fill(~neg, -float("inf"))
        logits = torch.cat((pos, ns), 1)[has_neg] / self.temperature
        loss = F.cross_entropy(logits, torch.zeros(len(logits), dtype=torch.long, device=z.device))
        return loss, {"anchors": int(has_neg.sum()), "eligible": int(eligible.sum()), "pixels": len(y), **detail}

@torch.no_grad()
def teacher_update(student, teacher, alpha):
    for t,s in zip(teacher.parameters(), student.parameters()):
        t.mul_(alpha).add_(s, alpha=1-alpha)
    for t,s in zip(teacher.buffers(), student.buffers()):
        t.copy_(s)

def train_pumix(student, teacher, labeled_loader, unlabeled_loader, cfg, device):
    import copy
    from pathlib import Path
    import json
    student.to(device)
    teacher.to(device).load_state_dict(student.state_dict())
    teacher.requires_grad_(False).eval()
    cl = PrototypeContrast(classes=cfg["num_class"], multiscale=cfg.get("multiscale",True),
                           ema=cfg.get("proto_ema",True), selection=cfg.get("selection","full"),
                           confidence=cfg.get("conf_thr",.9)).to(device)
    optimizer = torch.optim.Adam(list(student.parameters()) + list(cl.parameters()), lr=cfg.get("lr",.001), weight_decay=1e-5)
    epochs = cfg["epochs"]
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1,epochs))
    out = Path(cfg["output"]); out.mkdir(parents=True, exist_ok=True)
    history, step = [], 0
    for epoch in range(epochs):
        if torch.device(device).type == "cuda":
            torch.cuda.synchronize(device)
            torch.cuda.reset_peak_memory_stats(device)
        epoch_start = time.perf_counter()
        old_proto, old_valid = cl.raw_proto.detach().clone(), cl.valid.clone()
        student.train(); cl.train(); teacher.eval()
        li, ui = iter(labeled_loader), iter(unlabeled_loader)
        sums = dict(sup=0., mixed=0., contrast=0., anchors=0.)
        class_counts = {k:[0]*cfg["num_class"] for k in ("class_pixels","class_eligible","class_agree","margin_sum","margin_n")}
        source_counts = {k:0 for k in ("l_gt","l_pseudo","u_gt","u_pseudo")}
        n = max(len(labeled_loader), len(unlabeled_loader))
        for _ in range(n):
            try: lx, ly = next(li)
            except StopIteration:
                li = iter(labeled_loader); lx, ly = next(li)
            try: ux, _ = next(ui)
            except StopIteration:
                ui = iter(unlabeled_loader); ux, _ = next(ui)
            lx, ux = image_batch(lx,device), image_batch(ux,device)
            ly = torch.as_tensor(ly, device=device).long()
            lw, ls, ly = shared_views(lx, ly)
            uw, us, _ = shared_views(ux)
            if len(lw) != len(uw):
                idx = torch.randint(len(lw), (len(uw),), device=device)
                lw, ls, ly = lw[idx], ls[idx], ly[idx]
            with torch.no_grad():
                tl, *tf = teacher(uw)
                conf, pseudo = tl.softmax(1).max(1)
                mix = exchange(us, lw, pseudo, ly, conf, tl, mode=cfg.get("mix","entropy"),
                               direction=cfg.get("direction","both"), ratio=cfg.get("ratio",.25))
            logits, *fs = student(torch.cat((ls, mix["l"], mix["u"])))
            sl, ml, mu = logits.split([len(ls),len(lw),len(uw)])
            sf = [f[:len(ls)] for f in fs]
            mf = [f[len(ls):] for f in fs]
            sup = segmentation_loss(sl, ly)
            ys = torch.cat((mix["yl"], mix["yu"]))
            gtmask = torch.cat((mix["gl"], mix["gu"]))
            cs = torch.cat((mix["cl"], mix["cu"]))
            source_counts["l_gt"] += int(mix["gl"].sum())
            source_counts["l_pseudo"] += int((~mix["gl"]).sum())
            source_counts["u_gt"] += int(mix["gu"].sum())
            source_counts["u_pseudo"] += int((~mix["gu"]).sum())
            mixed_logits = torch.cat((ml,mu))
            # Separate GT and pseudo supervision; each U pixel occurs once in bidirectional exchange.
            gl = segmentation_loss(mixed_logits, ys, gtmask.float())
            ul = segmentation_loss(mixed_logits, ys, (~gtmask).float())
            contrast = logits.sum()*0; info = {}
            if cfg.get("contrastive",True) and epoch >= cfg.get("cl_warmup",20):
                proto_labels = torch.where(conf > cfg.get("conf_thr", .9), pseudo, -1)
                cl.update([torch.cat((a,b)) for a,b in zip(sf,tf)], torch.cat((ly,proto_labels)))
                contrast, info = cl(mf, ys, cs)
            for key in class_counts:
                if key in info:
                    class_counts[key] = [a+b for a,b in zip(class_counts[key],info[key])]
            ramp = math.exp(-5*(1-min((epoch+1)/max(1,cfg.get("warmup",20)),1))**2)
            loss = sup + .2*ramp*(gl+ul) + cfg.get("cl_weight",.02)*contrast
            optimizer.zero_grad(); loss.backward(); optimizer.step()
            teacher_update(student, teacher, cfg.get("teacher_ema",.99))
            step += 1
            for key, value in (("sup",sup),("mixed",gl+ul),("contrast",contrast)):
                sums[key] += float(value.detach())
            sums["anchors"] += info.get("anchors",0)
        scheduler.step()
        if torch.device(device).type == "cuda":
            torch.cuda.synchronize(device)
        elapsed = time.perf_counter() - epoch_start
        peak = torch.cuda.max_memory_allocated(device) if torch.device(device).type == "cuda" else None
        common = old_valid & cl.valid
        drift = [float(1-F.cosine_similarity(old_proto[c][None],cl.raw_proto[c][None]).item())
                 if bool(common[c]) else None for c in range(len(common))]
        row = {"epoch":epoch+1, "step":step, "lr":optimizer.param_groups[0]["lr"],
               "train_ms_per_step":1000*elapsed/n, "peak_allocated_bytes":peak,
               "source_pixels":source_counts, "prototype_epoch_drift":drift,
               "projector_parameters":sum(p.numel() for p in cl.parameters()), **class_counts,
               **{k:v/n for k,v in sums.items()}}
        history.append(row)
        print(row)
        # Fixed final epoch protocol. Save optimizer and projector for reproducibility.
        torch.save({"student":student.state_dict(),"teacher":teacher.state_dict(),"contrast":cl.state_dict(),
                    "optimizer":optimizer.state_dict(),"scheduler":scheduler.state_dict(),
                    "epoch":epoch+1,"step":step,"config":cfg}, out/"last.pt")
        if epoch+1 in cfg.get("snapshot_epochs", []):
            torch.save(teacher.state_dict(), out/f"teacher_epoch_{epoch+1}.pt")
        (out/"history.json").write_text(json.dumps(history,indent=2), encoding="utf8")
    return student, teacher, cl, history

