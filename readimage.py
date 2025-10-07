import cv2
import json
import os
from paddleocr import PPStructureV3

def extract_data(image_path, output_dir="./ocr_results"):
    # Initialize PaddleOCR PPStructure for table recognition (no show_log now)
    table_engine = PPStructureV3(lang="en")

    # Load the image
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"❌ Image not found at {image_path}")

    # Run OCR structure extraction
    result = table_engine(img)

    # Convert result to JSON
    json_data = []
    for item in result:
        json_data.append({
            "type": item.get("type"),
            "bbox": item.get("bbox"),
            "text": item.get("res", {}).get("text", ""),
        })

    # Ensure output folder exists
    os.makedirs(output_dir, exist_ok=True)

    # Save JSON result
    json_file = os.path.join(output_dir, "ocr_result.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(json_data, f, ensure_ascii=False, indent=4)

    print(f"✅ OCR results saved to {json_file}")


if __name__ == "__main__":
    image_path = input("👉 Enter full image file path: ").strip('"')
    extract_data(image_path)
