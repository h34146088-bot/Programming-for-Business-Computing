from ultralytics import YOLO
from pathlib import Path
from multiprocessing import freeze_support
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_YAML = BASE_DIR / "YOLODataset" / "dataset.yaml"
MODEL_NAME = "yolov8n.pt"

EPOCHS = 30
IMG_SIZE = 640
BATCH_SIZE = 4
PROJECT_NAME = BASE_DIR / "YOLO_Class_Demo"
RUN_NAME = "train1"


def main():
    if not DATA_YAML.exists():
        raise FileNotFoundError(f"dataset.yaml not found: {DATA_YAML}")

    model = YOLO(MODEL_NAME)

    model.train(
        data=str(DATA_YAML),
        epochs=EPOCHS,
        imgsz=IMG_SIZE,
        batch=BATCH_SIZE,
        project=str(PROJECT_NAME),
        name=RUN_NAME,
        workers=0
    )

    save_dir = Path(model.trainer.save_dir)
    best_model_path = save_dir / "weights" / "best.pt"

    if not best_model_path.exists():
        raise FileNotFoundError(f"best.pt not found: {best_model_path}")

    best_model = YOLO(str(best_model_path))

    metrics = best_model.val(
        data=str(DATA_YAML),
        project=str(PROJECT_NAME),
        name=RUN_NAME + "_val",
        workers=0
    )

    print(f"best.pt path: {best_model_path}")
    print(f"mAP50-95 = {metrics.box.map}")
    print(f"mAP50    = {metrics.box.map50}")


if __name__ == "__main__":
    freeze_support()
    main()
