"""Train PUMix on Kaggle GPU and save a compact metrics report."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parent
DATASET_DRIVE_ID = "1NGTbugbrhia74PE63l-fjyvmVIgZc7Sm"
DATA_DIR = Path("/kaggle/working/data")
OUTPUT_DIR = Path("/kaggle/working/outputs")


def install_requirements() -> None:
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-r", str(PROJECT / "requirements.txt")]
    )


def locate_synapse_root() -> Path:
    candidates = [Path("/kaggle/input"), DATA_DIR]
    for base in candidates:
        if base.exists():
            for list_file in base.rglob("train_slices.txt"):
                root = list_file.parent
                if (root / "val.txt").is_file() and (root / "train_npz").is_dir():
                    return root

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    archive = DATA_DIR / "synapse.zip"
    if not archive.exists():
        import gdown

        print("Downloading the Synapse archive from the project README Google Drive link...")
        result = gdown.download(id=DATASET_DRIVE_ID, output=str(archive), quiet=False)
        if not result or not archive.exists() or archive.stat().st_size == 0:
            raise RuntimeError("Google Drive download failed; check that the README link is public.")

    with zipfile.ZipFile(archive) as zf:
        zf.extractall(DATA_DIR / "extracted")

    for list_file in (DATA_DIR / "extracted").rglob("train_slices.txt"):
        root = list_file.parent
        if (root / "val.txt").is_file() and (root / "train_npz").is_dir():
            return root
    raise FileNotFoundError(
        "Downloaded archive does not contain train_slices.txt, val.txt, and train_npz/."
    )


def main() -> None:
    install_requirements()

    import numpy as np
    import torch
    import yaml

    if not torch.cuda.is_available():
        raise RuntimeError("Kaggle did not provide a CUDA GPU. Check kernel GPU settings/quota.")
    print(f"GPU: {torch.cuda.get_device_name(0)}")

    sys.path.insert(0, str(PROJECT / "code"))
    from networks import UNet
    from train import main as train_main
    from test import build_data
    from utils.checkpoint import load_teacher_checkpoint
    from utils.metrics import evaluate
    from utils.misc import load_config

    dataset_root = locate_synapse_root()
    print(f"Synapse data: {dataset_root}")

    cfg_path = PROJECT / "configs" / "synapse_10.yaml"
    cfg = load_config(cfg_path)
    cfg["dataset"]["root"] = str(dataset_root)
    cfg["output"]["dir"] = str(OUTPUT_DIR)
    active_cfg = Path("/kaggle/working/synapse_10_kaggle.yaml")
    with active_cfg.open("w", encoding="utf-8") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)

    train_main(str(active_cfg))

    checkpoint = OUTPUT_DIR / cfg["experiment_name"] / "best.pth"
    if not checkpoint.is_file():
        raise FileNotFoundError(f"Training finished without expected checkpoint: {checkpoint}")

    device = torch.device("cuda")
    data = build_data(cfg)
    model = UNet(num_classes=cfg["dataset"]["num_classes"]).to(device)
    load_teacher_checkpoint(str(checkpoint), model, device=device)
    result = evaluate(
        model,
        data,
        data.test_cases(),
        cfg["dataset"]["num_classes"],
        cfg["dataset"].get("image_size", 256),
        device,
        aggregation=cfg["evaluation"].get("aggregation", "global_concat"),
    )

    report = {
        key: value.tolist() if isinstance(value, np.ndarray) else value
        for key, value in result.items()
    }
    report["checkpoint"] = str(checkpoint)
    report["dataset_root"] = str(dataset_root)
    report["gpu"] = torch.cuda.get_device_name(0)
    report_path = OUTPUT_DIR / cfg["experiment_name"] / "metrics.json"
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, allow_nan=True)

    print("\nFinal test metrics:")
    print(json.dumps(report, indent=2, allow_nan=True))
    print(f"\nSaved history, checkpoint, and metrics under {report_path.parent}")


if __name__ == "__main__":
    main()
