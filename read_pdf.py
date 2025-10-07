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

    # Additional variants for better accuracy
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)
    
    sharpen_kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    sharpened = cv2.filter2D(denoised, -1, sharpen_kernel)
    
    bilateral = cv2.bilateralFilter(gray, 9, 75, 75)
    
    inverted = cv2.bitwise_not(adaptive)

    return [gray, otsu, adaptive, morph, denoised, sharpened, bilateral, inverted]

def extract_text_from_variants(images):
    configs = [
        r'--oem 3 --psm 1',
        r'--oem 3 --psm 3',
        r'--oem 3 --psm 4',
        r'--oem 3 --psm 6',
        r'--oem 3 --psm 7',
        r'--oem 3 --psm 11',
        r'--oem 3 --psm 12',
    ]

    text_results = []
    for img in images:
        for config in configs:
            text = pytesseract.image_to_string(img, lang='eng', config=config)
            text_results.append(text)

    # Combine all text
    all_text = "\n".join(text_results)
    
    # Split into lines, strip, filter empty, remove duplicates while preserving order
    lines = list(dict.fromkeys([line.strip() for line in all_text.split("\n") if line.strip()]))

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
    txt_file = f"{base_name}_output.txt"

    # Save full lines to text file
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Split each line into columns (basic split by whitespace) for table attempt
    table_data = [line.split() for line in lines]

    # Save to Excel - one sheet for lines, another for attempted table
    with pd.ExcelWriter(excel_file) as writer:
        df_lines = pd.DataFrame({'Extracted_Lines': lines})
        df_lines.to_excel(writer, sheet_name='Lines', index=False)
        
        df_table = pd.DataFrame(table_data)
        df_table.to_excel(writer, sheet_name='Table_Attempt', index=False, header=False)

    # For JSON, use list of lines to avoid missing data, fallback to table if no key-value
    data_dict = lines_to_key_value(lines)
    if data_dict:
        json_data = data_dict
    else:
        json_data = {"extracted_lines": lines, "table_attempt": table_to_json(table_data)}

    # Save JSON
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=4, ensure_ascii=False)

    # Save HTML - display as list and attempted table
    with open(html_file, "w", encoding="utf-8") as f:
        f.write("<html><head><title>OCR Output</title>")
        f.write("""<style>
                    table {border-collapse: collapse; width: 100%;}
                    th, td {border: 1px solid black; padding: 6px; text-align: left;}
                  </style></head><body>""")
        f.write("<h2>Extracted Lines (to avoid missing data)</h2><ul>")
        for line in lines:
            f.write(f"<li>{line}</li>")
        f.write("</ul>")
        f.write("<h2>Attempted Table View</h2>")
        f.write("<table>")
        for row in table_data:
            f.write("<tr>")
            for cell in row:
                f.write(f"<td>{cell}</td>")
            f.write("</tr>")
        f.write("</table></body></html>")

    return excel_file, json_file, html_file, txt_file

if __name__ == "__main__":
    image_path = input("Enter the image path: ").strip()

    try:
        print("🔍 Preprocessing image in multiple ways...")
        variants = preprocess_image(image_path)

        print("🔎 Running deep OCR (multiple passes)...")
        extracted_lines = extract_text_from_variants(variants)

        excel_file, json_file, html_file, txt_file = save_outputs(extracted_lines, image_path)

        print(f"✅ OCR Completed!\nText saved as: {txt_file}\nExcel saved as: {excel_file}\nJSON saved as: {json_file}\nHTML saved as: {html_file}")
    except Exception as e:
        print(f"❌ Error: {e}")