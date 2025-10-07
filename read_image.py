import pytesseract
import cv2
import numpy as np
import pandas as pd
import json
import os

# Path to Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def preprocess_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"❌ Image not found at {image_path}")

    # Enlarge image (better OCR accuracy)
    scale_percent = 400  
    width = int(img.shape[1] * scale_percent / 100)
    height = int(img.shape[0] * scale_percent / 100)
    img = cv2.resize(img, (width, height), interpolation=cv2.INTER_LINEAR)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Otsu threshold
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Adaptive threshold
    adaptive = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
        cv2.THRESH_BINARY, 31, 15
    )

    # Morphological closing
    kernel = np.ones((2, 2), np.uint8)
    morph = cv2.morphologyEx(adaptive, cv2.MORPH_CLOSE, kernel)

    return [gray, otsu, adaptive, morph]

def extract_text_from_variants(images):
    configs = [
        r'--oem 3 --psm 6',   # Assume block of text
        r'--oem 3 --psm 4',   # Column detection
        r'--oem 3 --psm 11',  # Sparse text
        r'--oem 3 --psm 12',  # Sparse text with orientation
    ]

    text_results = []
    for img in images:
        for config in configs:
            text = pytesseract.image_to_string(img, config=config)
            text_results.append(text)

    # Combine & clean duplicates
    all_text = "\n".join(text_results)
    lines = list(set([line.strip() for line in all_text.split("\n") if line.strip()]))
    return lines

# --- JSON Helpers ---
def lines_to_key_value(lines):
    """Convert 'key: value' lines into dictionary"""
    data = {}
    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data

def table_to_json(table_data):
    """Convert table rows into list of dicts"""
    if not table_data:
        return []
    headers = table_data[0]
    records = []
    for row in table_data[1:]:
        record = {headers[i]: row[i] if i < len(row) else "" for i in range(len(headers))}
        records.append(record)
    return records

def save_outputs(lines, image_path):
    base_name = os.path.splitext(os.path.basename(image_path))[0]
    excel_file = f"{base_name}_output.xlsx"
    json_file = f"{base_name}_output.json"
    html_file = f"{base_name}_output.html"

    # Split each line into columns (basic split by whitespace)
    table_data = [line.split() for line in lines]

    # Save to Excel
    df = pd.DataFrame(table_data)
    df.to_excel(excel_file, index=False, header=False)

    # Try to detect if data looks like key-value or table
    data_dict = lines_to_key_value(lines)
    if data_dict:  
        json_data = data_dict   # form-like data
    else:
        json_data = table_to_json(table_data)  # table-like data

    # Save JSON
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=4, ensure_ascii=False)

    # Save HTML
    with open(html_file, "w", encoding="utf-8") as f:
        f.write("<html><head><title>OCR Output</title>")
        f.write("""<style>
                    table {border-collapse: collapse; width: 100%;}
                    th, td {border: 1px solid black; padding: 6px; text-align: left;}
                  </style></head><body>""")
        f.write("<h2>Extracted Text from Image</h2>")
        f.write("<table>")
        for row in table_data:
            f.write("<tr>")
            for cell in row:
                f.write(f"<td>{cell}</td>")
            f.write("</tr>")
        f.write("</table></body></html>")

    return excel_file, json_file, html_file

if __name__ == "__main__":
    image_path = input("Enter the image path: ").strip()

    try:
        print("🔍 Preprocessing image in multiple ways...")
        variants = preprocess_image(image_path)

        print("🔎 Running deep OCR (multiple passes)...")
        extracted_lines = extract_text_from_variants(variants)

        excel_file, json_file, html_file = save_outputs(extracted_lines, image_path)

        print(f"✅ OCR Completed!\nExcel saved as: {excel_file}\nJSON saved as: {json_file}\nHTML saved as: {html_file}")
    except Exception as e:
        print(f"❌ Error: {e}")
