import cv2
import pytesseract
import numpy as np
import json
from sklearn.cluster import DBSCAN

# Configure Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Load image
image_path = r"C:\Reyank_tech\read_file\Chola_MH.jpeg"
img = cv2.imread(image_path)
if img is None:
    raise FileNotFoundError(f"Image not found at {image_path}")

# Preprocess image
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.GaussianBlur(gray, (5, 5), 0)
binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)

# Detect table grid using morphological operations
kernel_len = max(img.shape[0], img.shape[1]) // 50
ver_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, kernel_len))
hor_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_len, 1))

vertical_lines = cv2.erode(binary, ver_kernel, iterations=3)
vertical_lines = cv2.dilate(vertical_lines, ver_kernel, iterations=3)
horizontal_lines = cv2.erode(binary, hor_kernel, iterations=3)
horizontal_lines = cv2.dilate(horizontal_lines, hor_kernel, iterations=3)

# Combine grid
grid = cv2.addWeighted(vertical_lines, 0.5, horizontal_lines, 0.5, 0.0)

# Enhance grid with Hough Line Transform
edges = cv2.Canny(binary, 50, 150, apertureSize=3)
lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=100, maxLineGap=10)
if lines is not None:
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if abs(x1 - x2) < abs(y1 - y2):  # Vertical line
            cv2.line(grid, (x1, y1), (x2, y2), (255, 255, 255), 2)
        else:  # Horizontal line
            cv2.line(grid, (x1, y1), (x2, y2), (255, 255, 255), 2)

# Find contours (cells)
contours, _ = cv2.findContours(grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
boxes = [cv2.boundingRect(c) for c in contours]

# Filter contours based on size
widths = [w for _, _, w, _ in boxes]
heights = [h for _, _, _, h in boxes]
median_w, median_h = np.median(widths), np.median(heights)
boxes = [b for b in boxes if median_w * 0.3 < b[2] < median_w * 2.5 and median_h * 0.3 < b[3] < median_h * 2.5]

# Cluster contours into rows using DBSCAN
y_coords = np.array([[b[1]] for b in boxes])
clustering = DBSCAN(eps=median_h * 0.5, min_samples=1).fit(y_coords)
labels = clustering.labels_
rows = [[] for _ in range(max(labels) + 1)]
for i, (x, y, w, h) in enumerate(boxes):
    rows[labels[i]].append((x, y, w, h))
for row in rows:
    row.sort(key=lambda b: b[0])  # Sort left-to-right within each row

# OCR each cell
table_data = []
for row in rows:
    current_row = []
    for (x, y, w, h) in row:
        roi = img[y:y+h, x:x+w]
        roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        roi_binary = cv2.threshold(roi_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        text = pytesseract.image_to_string(roi_binary, config="--oem 3 --psm 6").strip()
        if text:  # Only include non-empty text
            current_row.append(text)
        else:
            current_row.append("")
    if any(current_row):  # Only include rows with at least one non-empty cell
        table_data.append(current_row)

# Infer headers from first row or EXTRA_INFO
headers = []
if table_data:
    headers = table_data[0]
    # Validate headers using EXTRA_INFO patterns
    expected_headers = ["PRODUCT", "SUBCLASS", "BCT ONLY", "WITH NC > 25%", "WITHOUT NC", "WITH NC < 25%"]
    if not any(h in expected_headers for h in headers if h):
        headers = expected_headers[:len(table_data[0])]  # Fallback to expected headers
    table_data = table_data[1:] if len(table_data) > 1 else []  # Skip header row

# Convert to JSON table
table_json = []
if table_data:
    for row in table_data:
        entry = {}
        for i, h in enumerate(headers):
            key = h if h else f"COL_{i+1}"
            entry[key] = row[i] if i < len(row) else ""
        table_json.append(entry)

# Full page OCR for extra info
all_text = pytesseract.image_to_string(img, config="--oem 3 --psm 6")
extra_info = [line.strip() for line in all_text.split("\n") if line.strip()]

# Final Output
output = {
    "TABLE": table_json,
    "EXTRA_INFO": extra_info
}

# Save to JSON file
with open("final_output.json", "w", encoding="utf-8") as f:
    json.dump(output, f, indent=4, ensure_ascii=False)

# Print output
print(json.dumps(output, indent=4, ensure_ascii=False))

# Save debug images
debug_img = img.copy()
for (x, y, w, h) in boxes:
    cv2.rectangle(debug_img, (x, y), (x+w, y+h), (0, 255, 0), 2)
cv2.imwrite("debug_contours.jpg", debug_img)
cv2.imwrite("debug_grid.jpg", grid)