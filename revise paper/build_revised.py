from pathlib import Path
import json, textwrap
def read(p): return Path(p).read_text(encoding="utf-8-sig")
def code(s): return {"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":s.splitlines(True)}
def md(s): return {"cell_type":"markdown","metadata":{},"source":s.splitlines(True)}
def save(p,c):
    for i,x in enumerate(c): x["id"]=f"cell-{i:03d}"
    n=dict(cells=c,metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"}},nbformat=4,nbformat_minor=5)
    Path(p).write_text(json.dumps(n,ensure_ascii=False,indent=1),encoding="utf8")
old=json.loads(read("code_pumix_kaggle.ipynb"))
src=lambda i: "".join(old["cells"][i]["source"]).replace("\r","")
a=src(4).split('    def load_test_data(self):')[0]
a=a.replace('        self.test_list  = self.load_list("test.list")','').replace('        self.val_list   = self.load_list("val.list")','')
a=a.replace('def load_h5(self, case):','def load_h5(self, case, with_label=True):')
a=a.replace('lab = f["label"][:]', 'lab = f["label"][:] if with_label else None')
a=a.replace('img, lab = self.load_h5(case)', 'img, lab = self.load_h5(case, patient_id not in unlabeled_patients)')
a=a.replace('lab = np.squeeze(lab)', 'lab = np.squeeze(lab).astype(np.uint8) if lab is not None else None')
a=a.replace('        lab = cv2.resize(', '        if lab is not None: lab = cv2.resize(')
a=a.replace('patients = self.get_train_patients()', 'patients = sorted(self.get_train_patients())\n        np.random.RandomState(self.seed).shuffle(patients)')
a=a.replace('labeled_num = max(1, int(num_patients * self.uratio / 100))','labeled_num = num_patients if self.uratio == 0 else max(1, int(num_patients * self.uratio / 100))')
a=a.replace('print(f"Labeled patients','self.labeled_patients, self.unlabeled_patients = sorted(labeled_patients), sorted(unlabeled_patients)\n        print(f"Labeled patients')
b=src(5).split('        # ---------- VAL / TEST ----------')[0]
b=b.replace('def load_npz(self, case):','def load_npz(self, case, with_label=True):')
b=b.replace('label = data["label"]','label = data["label"] if with_label else None')
b=b.replace('img, lab = self.load_npz(case)', 'img, lab = self.load_npz(case, patient_id not in unlabeled_patients)')
b=b.replace('lab = np.squeeze(lab)', 'lab = np.squeeze(lab).astype(np.uint8) if lab is not None else None')
b=b.replace('lab = cv2.resize(lab, (IMG_SIZE, IMG_SIZE),', 'if lab is not None: lab = cv2.resize(lab, (IMG_SIZE, IMG_SIZE),')
b=b.replace('labeled_num = max(1, int(num_patient * self.uratio / 100))',
            'labeled_num = max(1, int(num_patient * self.uratio / 100 + 0.5))')
b=b.replace('        self.val_list = self.load_list("val.txt")','')
b=b.replace('def get_data(self):','def load_train_data(self):')
b=b.replace('labeled_patients = set(patient_list[:labeled_num])','patient_list = sorted(patient_list)\n        np.random.RandomState(self.seed).shuffle(patient_list)\n        labeled_patients = set(patient_list[:labeled_num])')
b=b.replace('print(f"Labeled patients','self.labeled_patients, self.unlabeled_patients = sorted(labeled_patients), sorted(unlabeled_patients)\n        print(f"Labeled patients')
b+='        return x_u, x_l, y_l\n'
spec='''# Fixed-budget configurations. Each run uses the same split_seed and training seed.
BASE = dict(mix="entropy", direction="both", contrastive=True, multiscale=True,
            proto_ema=True, selection="full", ratio=.25)
EXPERIMENTS = {
    "MT": dict(mix="none", contrastive=False),
    "MT_AUPM": dict(contrastive=False),
    "MT_MSPR_SPCL": dict(mix="none"),
    "Full": {},
    "AUPM_random": dict(mix="random", contrastive=False),
    "AUPM_L_to_U": dict(direction="l_to_u", contrastive=False),
    "AUPM_U_to_L": dict(direction="u_to_l", contrastive=False),
    "AUPM_center": dict(mix="center", contrastive=False),
    "MSPR_D3_noEMA": dict(multiscale=False, proto_ema=False),
    "MSPR_D3_EMA": dict(multiscale=False),
    "MSPR_multi_noEMA": dict(proto_ema=False),
    "SPCL_off": dict(contrastive=False),
    "SPCL_confidence": dict(selection="confidence"),
    "SPCL_anchor": dict(selection="anchor"),
    "SPCL_nearest": dict(selection="nearest"),
}
'''
cells=[md('''# PUMix · Kaggle revised
Bản sửa thực nghiệm từ notebook gốc. Chỉnh đường dẫn dữ liệu, ngân sách epoch và tên thí nghiệm bên dưới. Huấn luyện chỉ dùng tập train. Checkpoint cuối được định trước. Xem ghi chú đi kèm về khác biệt thuật toán và giới hạn.'''),
code('''import os, random, json
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
'''),
code('''CONFIG = dict(dataset="ACDC", root="/kaggle/working/data/ACDC",
              uratio=10, split_seed=42, seed=42, train_batch=4,
              epochs=100, warmup=20, cl_warmup=20, conf_thr=.9, snapshot_epochs=[20, 50, 100],
              lr=.001, teacher_ema=.99, cl_weight=.02,
              output_root="/kaggle/working/pumix_runs")
RUNS = ["Full"]  # Choose names from EXPERIMENTS.
RUN_TRAIN = False  # Set True to start training.
def seed_all(seed):
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
'''),
md('## Data loading · patient-level split'),code(a+'\n'+b),code(src(14)),
code(read("pumix_backbone.py")),code(read("pumix_core.py")),md('## Experiment configurations'),code(spec),
code('''def prepare_train(cfg):
    seed_all(cfg["seed"])
    if not 0 < cfg["uratio"] < 100:
        raise ValueError("Semi-supervised runs require 0 < uratio < 100")
    cls = {"ACDC": ACDCNew, "Synapse": SynapseNew}[cfg["dataset"]]
    data = cls(cfg["root"], uratio=cfg["uratio"], seed=cfg["split_seed"])
    xu, xl, yl = data.load_train_data()
    if xu is None: raise ValueError("No unlabeled data")
    gen = torch.Generator().manual_seed(cfg["seed"])
    kw = dict(batch_size=cfg["train_batch"], shuffle=True, num_workers=0, drop_last=False)
    ll = DataLoader(labeled_dataset(xl, yl), generator=gen, **kw)
    ul = DataLoader(unlabeled_dataset(xu), generator=torch.Generator().manual_seed(cfg["seed"]+1), **kw)
    split = dict(labeled=data.labeled_patients, unlabeled=data.unlabeled_patients)
    return ll, ul, split
'''),
code('''RUN_SMOKE = False
if RUN_SMOKE:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x = torch.randn(2, 1, 256, 256, device=device)
    y = torch.randint(4, (2,256,256), device=device)
    net = my_Net(class_num=4).to(device)
    logits, *features = net(x)
    conf, pseudo = logits.detach().softmax(1).max(1)
    mixed = exchange(x, x, pseudo, y, conf, logits.detach())
    assert torch.equal(mixed["yu"][mixed["u_source"]], pseudo[mixed["u_source"]])
    assert torch.equal(mixed["yl"][mixed["l_source"]], pseudo[mixed["l_source"]])
    cl = PrototypeContrast(classes=4, confidence=0.).to(device)
    cl.update(features, y)
    loss, _ = cl(features, y, torch.ones_like(conf))
    (segmentation_loss(logits,y) + loss).backward()
    print("Smoke test passed")
'''),
code('''if RUN_TRAIN:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    for name in RUNS:
        cfg = {**CONFIG, **BASE, **EXPERIMENTS[name]}
        cfg["num_class"] = {"ACDC":4, "Synapse":9}[cfg["dataset"]]
        cfg["output"] = str(Path(cfg["output_root"])/cfg["dataset"]/f'label{cfg["uratio"]}'/name/f'split{cfg["split_seed"]}_seed{cfg["seed"]}')
        ll, ul, split = prepare_train(cfg)
        out = Path(cfg["output"]); out.mkdir(parents=True, exist_ok=True)
        (out/"split.json").write_text(json.dumps(split, indent=2), encoding="utf8")
        student, teacher, contrast, history = train_pumix(my_Net(class_num=cfg["num_class"]),
            my_Net(class_num=cfg["num_class"]), ll, ul, cfg, device)
        del student, teacher, contrast, ll, ul
        if device.type == "cuda": torch.cuda.empty_cache()
'''),
md('''## Protocol
MT và các ablation dùng cùng nhánh giám sát U, số bước và lịch học. Các tên MSPR/SPCL là cấu hình Full với từng thành phần được thay đổi. Đánh giá bằng notebook đi kèm sau khi chốt thiết kế. Với Synapse, đổi root sang thư mục chứa train_slices.txt và val.txt. Danh sách val.txt được xem là tập đánh giá theo bố cục gốc, cần xác minh vai trò thực tế trước khi báo cáo.''')]
save("code_pumix_kaggle_revised.ipynb",cells)
# Standalone evaluation notebook
stats=read("pumix_stats.py")
ev=read("pumix_eval.py").replace('from pumix_stats import class_metrics, write_csv','')
ec=[md('''# PUMix · Evaluation and experiment analysis
Chạy sau khi chốt checkpoint. Nhập đường dẫn và xác nhận danh sách đánh giá. Mỗi hàng CSV ứng với một lớp trong một phase/volume. Spacing chỉ được dùng nếu đã xác minh theo thứ tự Z,H,W.'''),
code('import numpy as np\nfrom pathlib import Path\nimport json\n'),
code(stats),code(ev),code(read("pumix_backbone.py")),
code('''EVAL = dict(dataset="ACDC", root="/kaggle/working/data/ACDC",
            checkpoint="/kaggle/working/pumix_runs/ACDC/Full/split42_seed42/last.pt",
            method="Full", output="/kaggle/working/pumix_eval/Full.csv")
RUN_EVAL = False
if RUN_EVAL:
    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    classes = {"ACDC":4,"Synapse":9}[EVAL["dataset"]]
    state = torch.load(EVAL["checkpoint"], map_location=device, weights_only=True)
    model = my_Net(class_num=classes).to(device)
    model.load_state_dict(state["teacher"])
    manifest = make_manifest(EVAL["dataset"], EVAL["root"])
    # For mm metrics, attach verified spacing to each manifest entry before evaluation.
    rows = evaluate(model, manifest, classes, device, EVAL["method"], EVAL["output"])
'''),md('''## Paired statistics
Cung cấp CSV của các phương pháp cùng tập ca và cùng quy tắc đánh giá. Trung bình theo class và phase trong mỗi bệnh nhân, sau đó kiểm định hoán vị dấu ghép cặp và hiệu chỉnh Holm. Khoảng tin cậy bootstrap theo bệnh nhân. Không gộp các seed như bệnh nhân độc lập.'''),
code('''def read_rows(paths):
    import csv
    rows = []
    for path in paths:
        with open(path, encoding="utf8", newline="") as f:
            rows.extend(csv.DictReader(f))
    return rows
CSV_PATHS = []
if CSV_PATHS:
    rows = read_rows(CSV_PATHS)
    results = paired_test(rows, reference="Full", metric="dice")
    print(results)
    if results: write_csv("/kaggle/working/pumix_eval/paired_dice.csv", results)
    plot_patient_violin(rows)
    import matplotlib.pyplot as plt
    plt.show()
    required = {"Full","MT_AUPM","MT_MSPR_SPCL","MT"}
    if required <= {r["method"] for r in rows}:
        print("Additive interaction", interaction_test(rows))
'''),md('''## Diagnostics
Các hàm pseudo_diagnostics và persistence nhận dự đoán và GT ẩn của ca train trong cùng hệ tọa độ. Chỉ chạy ngoại tuyến sau huấn luyện. Lưu dự đoán Teacher tại các epoch đã định để đo sự tồn tại của lỗi. benchmark_inference đo thời gian inference riêng. history.json ghi thời gian train mỗi bước và bộ nhớ đỉnh CUDA. offline_pseudo_report nhận manifest JSON gồm phase và path của các ca train đã giấu GT, cùng checkpoint ở hai mốc cố định. Chạy từng phương pháp trên cùng danh sách ca.''')]
ec.append(code('''DIAGNOSTICS = dict(manifest_json="", current="", previous="", classes=4,
                   output="/kaggle/working/pumix_eval/pseudo.csv")
RUN_DIAGNOSTICS = False
if RUN_DIAGNOSTICS:
    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    def load_teacher(path):
        state = torch.load(path, map_location=device, weights_only=True)
        model = my_Net(class_num=DIAGNOSTICS["classes"]).to(device)
        model.load_state_dict(state["teacher"] if "teacher" in state else state)
        return model.eval()
    current = load_teacher(DIAGNOSTICS["current"])
    previous = load_teacher(DIAGNOSTICS["previous"]) if DIAGNOSTICS["previous"] else None
    manifest = json.loads(Path(DIAGNOSTICS["manifest_json"]).read_text(encoding="utf8"))
    diagnostic_rows = offline_pseudo_report(current, manifest, DIAGNOSTICS["classes"], device,
                                          DIAGNOSTICS["output"], previous_model=previous)
'''))
save("experiments/PUMix_evaluation_revised.ipynb",ec)
