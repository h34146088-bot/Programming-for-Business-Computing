from ultralytics import YOLO
from pathlib import Path
from multiprocessing import freeze_support

BASE_DIR = Path(__file__).resolve().parent

BEST_MODEL_PATH = BASE_DIR / "YOLO_Class_Demo" / "train1" / "weights" / "best.pt"
TEST_IMAGE = BASE_DIR / "TestImage"

PROJECT_NAME = BASE_DIR / "YOLO_Class_Demo"
RUN_NAME = "train1"


def main():
    if not BEST_MODEL_PATH.exists():
        raise FileNotFoundError(f"best.pt not found: {BEST_MODEL_PATH}")
    if not TEST_IMAGE.exists():
        raise FileNotFoundError(f"TestImage not found: {TEST_IMAGE}")

    best_model = YOLO(str(BEST_MODEL_PATH))

    best_model.predict(
        source=str(TEST_IMAGE),
        save=True,
        conf=0.25,
        project=str(PROJECT_NAME),
        name=RUN_NAME + "_predict"
    )


if __name__ == "__main__":
    freeze_support()
    main()
