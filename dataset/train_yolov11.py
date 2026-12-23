"""
Civic Sentinel - YOLOv11 Training Script
-------------------------------------------
Trains a YOLOv11 object detector on the pothole + garbage dataset
described in /datasets/README.md.

Usage:
    pip install ultralytics
    python ml/train_yolov11.py --epochs 100 --imgsz 640 --batch 16

After training, copy the best checkpoint into ml/weights/best.pt:
    cp runs/detect/civic_sentinel/weights/best.pt ml/weights/best.pt

The Flask backend (backend/models/detection.py) auto-detects this file
and switches from DEMO mode to REAL YOLOv11 inference automatically —
no other code changes needed.
"""

import argparse
import shutil
import tempfile
from pathlib import Path

import yaml

def main():
    project_root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Train YOLOv11 for Civic Sentinel")
    parser.add_argument(
        "--data",
        type=str,
        default=str(project_root / "data.yaml"),
        help="path to data.yaml",
    )
    parser.add_argument("--model", type=str, default="yolo11s.pt", help="base model (n/s/m/l/x)")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--name", type=str, default="civic_sentinel")
    parser.add_argument("--device", type=str, default="auto", help="auto, a GPU index such as 0, or cpu")
    parser.add_argument("--workers", type=int, default=0, help="data-loader workers (0 is safest on Windows)")
    args = parser.parse_args()

    from ultralytics import YOLO
    import torch

    device = args.device
    if device == "auto":
        device = "0" if torch.cuda.is_available() else "cpu"

    data_path = Path(args.data).resolve()
    data_config = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    data_config["path"] = str(data_path.parent.resolve())
    for split in ("train", "val", "test"):
        split_path = data_path.parent / data_config[split]
        if not split_path.exists():
            raise FileNotFoundError(f"Dataset split does not exist: {split_path}")
        data_config[split] = str(split_path.resolve())

    temporary_data_path = None
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False, encoding="utf-8") as temporary_data:
        yaml.safe_dump(data_config, temporary_data, sort_keys=False)
        temporary_data_path = temporary_data.name

    try:
        print(f"[train] Loading base model: {args.model}")
        model = YOLO(args.model)

        print(f"[train] Starting training for {args.epochs} epochs @ {args.imgsz}px")
        results = model.train(
            data=temporary_data_path,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            name=args.name,
            device=device,
            workers=args.workers,
            patience=30,          # early stopping
            cos_lr=True,
            close_mosaic=10,
            degrees=10.0, scale=0.5, fliplr=0.5, hsv_h=0.015, hsv_s=0.6, hsv_v=0.4,
            augment=True,         # built-in augmentations (flip, mosaic, hsv jitter)
            project=str(project_root / "runs" / "detect"),
        )

        # Evaluate on validation set
        print("[train] Running validation...")
        metrics = model.val()
        print(f"[train] mAP50: {metrics.box.map50:.4f} | mAP50-95: {metrics.box.map:.4f}")
    finally:
        if temporary_data_path:
            Path(temporary_data_path).unlink(missing_ok=True)

    best_path = project_root / "runs" / "detect" / args.name / "weights" / "best.pt"
    target_path = project_root / "weights" / "best.pt"
    if best_path.exists():
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(best_path, target_path)
        print(f"\n[train] Done! Best weights saved at: {best_path}")
        print(f"[train] Backend REAL mode activated with: {target_path}")
    else:
        print(f"\n[train] Training finished, but best.pt was not found at: {best_path}")


if __name__ == "__main__":
    main()
