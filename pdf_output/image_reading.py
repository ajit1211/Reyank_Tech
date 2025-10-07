import pytesseract
from PIL import Image, ImageEnhance, ImageOps
import json
import os
import time

# Explicitly set the path to Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Check if Tesseract executable exists
if not os.path.exists(pytesseract.pytesseract.tesseract_cmd):
    print(f"Tesseract executable not found at: {pytesseract.pytesseract.tesseract_cmd}")
    print("Please install Tesseract OCR and ensure it’s added to your system PATH, or update the path in the code.")
    print("Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
    exit()

# Prompt user for the image path (dynamic for any image)
print("Enter the full path to the image file you want to extract data from (e.g., C:\\path\\to\\image.jpg).")
image_path = input("Please enter the path to the image file: ").strip().replace('\\', '/').replace('//', '/')

# Open and preprocess the image
try:
    image = Image.open(image_path)
    # Resize to improve text recognition
    image = image.resize((image.width * 2, image.height * 2), Image.Resampling.LANCZOS)
    # Convert to grayscale and enhance
    image = image.convert('L')
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(2.0)
    enhancer = ImageEnhance.Sharpness(image)
    image = enhancer.enhance(2.0)
    # Adaptive thresholding for better text extraction
    image = ImageOps.autocontrast(image)
    print(f"Image loaded and preprocessed successfully: {image_path}")
except FileNotFoundError:
    print("Image file not found. Please check the path and try again.")
    exit()
except Exception as e:
    print(f"An error occurred while opening the image: {e}")
    exit()

# Use pytesseract to do OCR on the image
try:
    print("Running OCR... This may take a moment.")
    config = '--psm 6 --oem 3 -c preserve_interword_spaces=1 tessedit_char_whitelist=0123456789.%ABCDEFGHIJKLMNOPQRSTUVWXYZ/()-+*>= '
    text = pytesseract.image_to_string(image, config=config)
    print("OCR completed. Extracted text preview:")
    print(text[:500] + "..." if len(text) > 500 else text)
except pytesseract.pytesseract.TesseractNotFoundError:
    print("Tesseract is not installed or not in your PATH. Please install it and add it to your system PATH.")
    print("Instructions: https://github.com/UB-Mannheim/tesseract/wiki")
    exit()
except Exception as e:
    print(f"An error occurred during OCR: {e}")
    exit()

# Function to fix common OCR errors in strings
def fix_ocr_text(s):
    s = s.upper()
    replacements = {

    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    return s.strip()

# Function to fix percentages (insert missing dot)
def fix_percentage(p):
    p = p.strip()
    if '.' not in p and p.isdigit() and len(p) > 1:
        p = p[:-1] + '.' + p[-1]
    return p if p else ''

# Process the text to extract data into a structured format
def parse_scheme_data(text):
    data = {
        "metadata": {
            "source": "Agency Scheme Structure",
            "period": "",  # Dynamically set if found
            "extraction_date": time.strftime("%I:%M %p IST on %A, %B %d, %Y")  # Current date and time
        },
        "products": {},
        "two_wheeler": {},
        "act_only_guidelines": [],
        "notes": []
    }
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    current_section = 'motor'
    current_product = None
    table_row = []
    brands = None
    guideline_brands = None

    for line in lines:
        if not line or len(line) < 2:
            continue

        # Detect and set period dynamically
        if "'25" in line or "SEPTEMBER" in line.upper():
            data["metadata"]["period"] = fix_ocr_text(line)

        # Detect sections
        if 'TW WHEELER' in line.upper() or 'TYPE' in line.upper():
            current_section = 'two_wheeler'
            continue
        elif 'PRIVATE CAR ACT ONLY UW GUIDELINES' in line.upper():
            current_section = 'act_only_guidelines'
            continue
        elif any(term in line.upper() for term in ['TERMS & CONDITIONS', 'FOR ', 'CONDITIONS']):
            data["notes"].append(fix_ocr_text(line))
            continue

        if current_section == 'motor':
            # Detect product headers: all upper, no %, short
            if line.isupper() and '%' not in line and 'PRODUCT' not in line.upper() and 'MAHARASTRA' not in line.upper() and len(line.split()) < 5 and len(line) > 2:
                if current_product and table_row:
                    data["products"][current_product] = {"subclasses": table_row}
                    table_row = []
                current_product = fix_ocr_text(line)
                if not current_product:  # Skip if header-like text
                    current_product = None
                continue

            # Parse subclass line
            if '%' in line:
                parts = line.split()
                subclass_parts = []
                percentages = []
                started_percentages = False
                for part in parts:
                    if '%' in part or part.replace('.', '').isdigit():  # Capture numbers as potential percentages
                        started_percentages = True
                        percentages.append(fix_percentage(part.strip('%')))
                    elif not started_percentages and part and not part.isdigit() and part != '|':
                        subclass_parts.append(part)
                subclass = ' '.join(subclass_parts)
                subclass = fix_ocr_text(subclass)
                if subclass and current_product:  # Only add if we have a valid product and subclass
                    while len(percentages) < 5:
                        percentages.append('')
                    row_data = {
                        "subclass": subclass,
                        "act_only": percentages[0],
                        "package": percentages[1],
                        "comprehensive": percentages[2],
                        "sod": percentages[3],
                        "with_ncb": percentages[4]
                    }
                    table_row.append(row_data)

        elif current_section == 'two_wheeler':
            # Detect brand header
            if 'TYPE' in line.upper() and any(brand in line.upper() for brand in ['HERO', 'TVS', 'YAMAHA', 'RE', 'HONDA', 'BAJAJ', 'OTHERS']):
                parts = line.split('|')
                brands = [fix_ocr_text(p.strip()) for p in parts[1:] if p.strip() and any(b in p.upper() for b in ['HERO', 'TVS', 'YAMAHA', 'RE', 'HONDA', 'BAJAJ', 'OTHERS'])]
                continue

            # Parse data lines
            if '%' in line and brands:
                parts = line.split('|')
                if len(parts) > 1:
                    type_ = fix_ocr_text(parts[0].strip())
                    values = [fix_percentage(p.strip('%')) for p in parts[1:] if '%' in p or p.replace('.', '').isdigit()]
                    if len(values) >= len(brands):
                        data["two_wheeler"][type_] = dict(zip(brands, values[:len(brands)]))

        elif current_section == 'act_only_guidelines':
            # Detect header
            if 'MAKE' in line.upper() and 'FUEL' in line.upper():
                parts = line.split('|')
                guideline_brands = [fix_ocr_text(p.strip()) for p in parts[2:] if p.strip() and any(b in p.upper() for b in ['MARUTI', 'HYUNDAI', 'HONDA', 'TOYOTA', 'MAHINDRA'])]
                continue

            # Parse data lines
            if guideline_brands and any(keyword in line.upper() for keyword in ['CC', 'PETROL', 'DIESEL']):
                parts = line.split('|')
                if len(parts) > 2:
                    make = fix_ocr_text(parts[0].strip())
                    fuel = fix_ocr_text(parts[1].strip())
                    prefs = [fix_percentage(fix_ocr_text(p.strip())) for p in parts[2:] if p.strip() and (p.replace('.', '').isdigit() or '%' in p)]
                    if len(prefs) >= len(guideline_brands):
                        data["act_only_guidelines"].append({
                            "make": make,
                            "fuel": fuel,
                            "preferences": dict(zip(guideline_brands, prefs[:len(guideline_brands)]))
                        })

    # Add any remaining motor data
    if current_product and table_row:
        data["products"][current_product] = {"subclasses": table_row}

    return data

# Convert to JSON
scheme_data = parse_scheme_data(text)
json_data = json.dumps(scheme_data, indent=2, ensure_ascii=False)

# Print JSON data
print("\n=== EXTRACTED JSON DATA ===")
print(json_data)

# Save to a file
output_file = f'scheme_data_{time.strftime("%Y%m%d_%H%M%S")}.json'  # Unique filename with timestamp
with open(output_file, 'w', encoding='utf-8') as json_file:
    json_file.write(json_data)
print(f"\nJSON data saved to: {output_file}")

# Instructions for future use
print("\n=== How to Use for Different Images ===")
print("1. Run this script again by executing: & C:/Reyank_tech/read_file/virenv/Scripts/python.exe c:/Reyank_tech/read_file/pdf_output/image_reading.py")
print("2. When prompted, enter the full path to the new image (e.g., C:\\path\\to\\new_image.jpg).")
print("3. The script will process the image and save the data to a new JSON file with a timestamp.")
print("4. If the output is incomplete, share the 'Extracted text preview' with the developer for further tuning.")