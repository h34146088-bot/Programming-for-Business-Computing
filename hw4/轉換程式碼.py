import json
import random
import shutil
from pathlib import Path

import yaml
from PIL import Image

# =========================
# 相對路徑設定
# =========================
# BASE_DIR 代表這支 Python 程式所在的資料夾
BASE_DIR = Path(__file__).resolve().parent

# 只要更改這兩個路徑就好
# 輸入資料夾：放原始圖片與 json 標註檔
INPUT_DIR = BASE_DIR / "dataset"
# 輸出資料夾：轉換後的 YOLO 資料集
OUTPUT_DIR = BASE_DIR / "YOLODataset"

# 類別名稱，順序就是 class id
# 這邊順序不要更改
CLASS_NAMES = ["face", "hao"]

# 本程式適用於尚未進行影像擴增的原始資料集
# 程式會將原始圖片與 JSON 標註檔切分為 Train 80% 和 Val 20%
# 並同時轉換成 YOLO 可讀取的資料格式
# 若要進行影像擴增，請先修改此程式碼的資料處理流程(先切資料、針對train資料進行擴增、再進行轉換格式)
# 確保先切分 Train / Val，再只針對 Train 資料進行擴增
# 避免原圖與其擴增版本同時出現在 Train 和 Val，造成資料洩漏
# 注意：CLASS_NAMES 的類別順序請勿變動，因為會影響 YOLO 的 class id
TRAIN_RATIO = 0.8
SEED = 42

# 支援圖片格式
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


# =========================
# 工具函式
# =========================
def load_json_utf8(json_path: Path):
    """
    讀取 json
    """
    with open(json_path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def find_image_for_json(json_path: Path):
    """
    找同名圖片，例如 xxx.json 對應 xxx.jpg / xxx.png
    支援中文檔名、中文路徑、大寫副檔名，例如 .JPG / .PNG
    """
    # 方法 1：先用同名檔案尋找，例如 中文檔名.json 對應 中文檔名.jpg
    for ext in IMAGE_EXTS:
        img_path = json_path.with_suffix(ext)
        if img_path.exists():
            return img_path

    # 方法 2：處理副檔名大小寫，例如 .JPG、.PNG
    for img_path in json_path.parent.iterdir():
        if (
                img_path.is_file()
                and img_path.stem == json_path.stem
                and img_path.suffix.lower() in IMAGE_EXTS
        ):
            return img_path

    # 方法 3：如果同名找不到，再從 json 內讀 imagePath
    try:
        data = load_json_utf8(json_path)

        image_name = data.get("imagePath", "")

        if image_name:
            # 將 Windows 的 \ 路徑符號轉成 /，避免不同系統讀取錯誤
            image_name = str(image_name).replace("\\", "/")

            # 3-1：直接用 json 裡面的 imagePath 找
            candidate = json_path.parent / image_name
            if candidate.exists():
                return candidate

            # 3-2：如果 imagePath 裡面包含資料夾，只取最後的檔名來找
            candidate = json_path.parent / Path(image_name).name
            if candidate.exists():
                return candidate

            # 3-3：忽略副檔名大小寫再找一次
            target_name = Path(image_name).name.lower()

            for img_path in json_path.parent.iterdir():
                if img_path.is_file() and img_path.name.lower() == target_name:
                    return img_path

    except Exception:
        pass

    return None


def clamp(v, low, high):
    return max(low, min(v, high))


def shape_to_bbox(points):
    """
    points: [[x1, y1], [x2, y2], ...]
    不管是 rectangle 或 polygon，都轉成外接框
    """
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    x_min = min(xs)
    y_min = min(ys)
    x_max = max(xs)
    y_max = max(ys)

    return x_min, y_min, x_max, y_max


def bbox_to_yolo_line(class_id, x_min, y_min, x_max, y_max, img_w, img_h):
    """
    轉成 YOLO detect 格式:
    class x_center y_center width height
    全部都是 normalized
    """
    x_min = clamp(x_min, 0, img_w - 1)
    y_min = clamp(y_min, 0, img_h - 1)
    x_max = clamp(x_max, 0, img_w - 1)
    y_max = clamp(y_max, 0, img_h - 1)

    bw = x_max - x_min
    bh = y_max - y_min

    if bw <= 1 or bh <= 1:
        return None

    x_center = (x_min + x_max) / 2.0 / img_w
    y_center = (y_min + y_max) / 2.0 / img_h
    bw = bw / img_w
    bh = bh / img_h

    return f"{class_id} {x_center:.6f} {y_center:.6f} {bw:.6f} {bh:.6f}"


def convert_one_json_to_yolo_txt(json_path: Path, txt_output_path: Path):
    """
    將單一 json 轉成 YOLO txt
    """
    data = load_json_utf8(json_path)

    image_path = find_image_for_json(json_path)

    if image_path is None:
        raise FileNotFoundError(f"找不到與 {json_path.name} 對應的圖片")

    with Image.open(image_path) as img:
        img_w, img_h = img.size

    shapes = data.get("shapes", [])
    lines = []

    for shape in shapes:
        label = shape.get("label")

        if label not in CLASS_NAMES:
            print(f"[警告] 類別 {label} 不在 CLASS_NAMES，已跳過：{json_path.name}")
            continue

        points = shape.get("points", [])

        if len(points) < 2:
            continue

        class_id = CLASS_NAMES.index(label)

        x_min, y_min, x_max, y_max = shape_to_bbox(points)

        line = bbox_to_yolo_line(
            class_id,
            x_min,
            y_min,
            x_max,
            y_max,
            img_w,
            img_h
        )

        if line is not None:
            lines.append(line)

    txt_output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(txt_output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return image_path


def copy_image(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def create_dataset_yaml(output_dir: Path):
    """
    產生 YOLO dataset.yaml
    """
    yaml_path = output_dir / "dataset.yaml"

    data = {
        "path": "YOLODataset",
        "train": "images/train",
        "val": "images/val",
        "nc": len(CLASS_NAMES),
        "names": CLASS_NAMES
    }

    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False)

    return yaml_path


# =========================
# 主程式
# =========================
def main():
    print("程式所在資料夾：", BASE_DIR)
    print("輸入資料夾：", INPUT_DIR)
    print("輸出資料夾：", OUTPUT_DIR)

    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"找不到輸入資料夾：{INPUT_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_files = sorted(INPUT_DIR.rglob("*.json"))

    if not json_files:
        raise ValueError(f"在 {INPUT_DIR} 找不到任何 json 檔")

    # 先篩掉沒有對應圖片的 json
    valid_items = []

    for json_path in json_files:
        img_path = find_image_for_json(json_path)

        if img_path is not None:
            valid_items.append((json_path, img_path))
        else:
            print(f"[跳過] 找不到對應圖片：{json_path}")

    if not valid_items:
        raise ValueError("找不到任何可用的 json + 圖片配對")

    random.seed(SEED)

    train_items = []
    val_items = []

    for json_path, img_path in valid_items:
        if "val" in json_path.parts:
            val_items.append((json_path, img_path))
        else:
            train_items.append((json_path, img_path))

    print(f"總資料數：{len(valid_items)}")
    print(f"Train：{len(train_items)}")
    print(f"Val：{len(val_items)}")

    for split_name, items in [("train", train_items), ("val", val_items)]:
        for json_path, img_path in items:
            # 圖片輸出位置
            out_img_path = OUTPUT_DIR / "images" / split_name / img_path.name

            # 標籤輸出位置
            out_txt_path = OUTPUT_DIR / "labels" / split_name / f"{img_path.stem}.txt"

            # 複製圖片
            copy_image(img_path, out_img_path)

            # 轉換標籤
            convert_one_json_to_yolo_txt(json_path, out_txt_path)

    yaml_path = create_dataset_yaml(OUTPUT_DIR)

    print("=== 完成 ===")
    print(f"輸出資料夾：{OUTPUT_DIR}")
    print(f"dataset.yaml：{yaml_path}")


if __name__ == "__main__":
    main()
