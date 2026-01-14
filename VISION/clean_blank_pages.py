import fitz  # PyMuPDF
import pytesseract
import numpy as np
import sys
from pdf2image import convert_from_path
import cv2
from PIL import Image
import os


def pdf_to_images(pdf_path, dpi=300, output_dir='output_dir'):
    page_counter = 0
    doc = fitz.open(pdf_path)  # open document
    for i, page in enumerate(doc):
        page_counter += 1
        pix = page.get_pixmap()  # render page to an image
        # Construct the output file path
        output_path = os.path.join(output_dir, f"page_{i}.png")
        # Save the pixmap as a PNG file
        pix.save(output_path)
    return page_counter


def process_pdf_and_remove_lines(pdf_path, output_pdf_path, output_dir):
    # Convert PDF to a list of PIL images
    page_number = pdf_to_images(pdf_path, 300, output_dir)
    # Save each page as PNG
    png_files = []
    for i in range(page_number):
        png_page_path = os.path.join(output_dir, f'page_{i}.png')
        png_files.append(png_page_path)
        image = cv2.imread(png_page_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

        # Remove horizontal
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
        detected_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        cnts = cv2.findContours(detected_lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = cnts[0] if len(cnts) == 2 else cnts[1]
        for c in cnts:
            cv2.drawContours(image, [c], -1, (255, 255, 255), 3)

        # Remove vertical
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 20))
        detected_lines = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, vertical_kernel, iterations=2)
        cnts = cv2.findContours(detected_lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = cnts[0] if len(cnts) == 2 else cnts[1]
        for c in cnts:
            cv2.drawContours(image, [c], -1, (255, 255, 255), 3)

        # Save the final processed image
        cv2.imwrite(png_page_path, image)

    # Load the first image
    first_image = Image.open(png_files[0]).convert('RGB')

    # Convert all other images to RGB mode and append them to a list
    image_list = []
    for file in png_files[1:]:
        img = Image.open(file).convert('RGB')
        image_list.append(img)
    first_image.save(output_pdf_path, save_all=True, append_images=image_list)

    # remove png files
    for file in png_files:
        os.remove(file)


def remove_table_lines_pdfs_in_folder(input_dir, output_dir):
    count_docs = 0
    for filename in sorted(os.listdir(input_dir)):
        count_docs += 1
        if filename.endswith('.pdf'):
            input_pdf_path = os.path.join(input_dir, filename)
            output_pdf_path = os.path.join(output_dir, filename)
            print(f"Removing lines of {filename}... {count_docs}/{dir_number}")
            try:
                process_pdf_and_remove_lines(input_pdf_path, output_pdf_path, output_dir)
            except Exception as e:
                print(f"Failed to process {filename} in remove_table_lines_pdfs_in_folder: {e}")
                continue


def rotate_and_save_image(image):
    # Convert PIL image to OpenCV image
    img = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Threshold the image
    thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

    # Detect the orientation of the text in the image
    osd = pytesseract.image_to_osd(thresh)
    rotation_angle = int(osd.split('\n')[2].split(':')[-1])

    # Pad the image before rotation to avoid cropping
    padded = cv2.copyMakeBorder(img, 50, 50, 50, 50, cv2.BORDER_CONSTANT, value=[255, 255, 255])

    # Rotate the image based on the detected angle range
    if 70 <= rotation_angle <= 110:
        rotated = cv2.rotate(padded, cv2.ROTATE_90_CLOCKWISE)
    elif 250 <= rotation_angle <= 290:
        rotated = cv2.rotate(padded, cv2.ROTATE_90_COUNTERCLOCKWISE)
    else:
        rotated = padded  # No rotation if the angle is outside the specified ranges

    # Remove padding
    rotated = rotated[50:-50, 50:-50]

    # Convert back to PIL image
    return Image.fromarray(rotated)


def process_pdf(input_pdf_path, output_pdf_path):
    # Convert PDF to images
    POPPLER_PATH = os.path.join(BASE_DIR, "poppler", "Library", "bin")
    pages = convert_from_path(input_pdf_path, poppler_path=POPPLER_PATH)

    # Process each page
    processed_pages = [rotate_and_save_image(page) for page in pages]

    # Save the processed pages to a new PDF
    processed_pages[0].save(output_pdf_path, save_all=True, append_images=processed_pages[1:])


def flip_pdfs_in_folder(folder_path, output_folder):
    # Ensure the output folder exists
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    count_docs = 0
    for filename in sorted(os.listdir(folder_path)):
        count_docs += 1
        if filename.endswith('.pdf'):
            input_pdf_path = os.path.join(folder_path, filename)
            output_pdf_path = os.path.join(output_folder, filename)

            print(f"Flipping pages of {filename}... {count_docs}/{dir_number}")
            try:
                process_pdf(input_pdf_path, output_pdf_path)
            except Exception as e:
                print(f"Failed to process {filename} in flip_pdfs_in_folder: {e}")
                continue


def is_blank_page(page, threshold=0.99):
    """Check if a page is visually blank based on a threshold."""
    pix = page.get_pixmap()  # Render the page as an image
    white = [255, 255, 255]
    pix_values = pix.samples
    avg = sum(pix_values) / (3 * len(pix_values) / 3)

    # If the average color is close to white, consider it blank
    return avg / 255.0 > threshold


def remove_blank_pages(input_pdf, output_pdf, threshold=0.99):
    doc = fitz.open(input_pdf)
    output = fitz.open()  # Create a new PDF document

    for i in range(len(doc)):
        page = doc[i]
        if not is_blank_page(page, threshold):
            output.insert_pdf(doc, from_page=i, to_page=i)

    output.save(output_pdf)
    output.close()


def process_pdfs_in_folder(folder_path, output_folder, threshold=0.99):
    # Ensure the output folder exists
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    count_docs = 0
    for filename in sorted(os.listdir(folder_path)):
        count_docs += 1
        if filename.endswith('.pdf'):
            input_pdf_path = os.path.join(folder_path, filename)
            output_pdf_path = os.path.join(output_folder, filename)

            print(f"Removing blank pages of {filename}... {count_docs}/{dir_number}")
            try:
                remove_blank_pages(input_pdf_path, output_pdf_path, threshold)
            except Exception as e:
                print(f"Failed to process {filename} in remove_blank_pages: {e}")
                continue


def delete_all_files_in_folder(folder_path):
    # Check if the folder exists
    if not os.path.exists(folder_path):
        print(f"The folder {folder_path} does not exist.")
        return

    # List all items in the folder
    for item in sorted(os.listdir(folder_path)):
        item_path = os.path.join(folder_path, item)
        # Check if the item is a file
        if os.path.isfile(item_path):
            os.remove(item_path)
            print(f"Deleted file: {item_path}")
        else:
            print(f"Skipping non-file item: {item_path}")


# Determine base directory — works for both .py and .exe
if getattr(sys, 'frozen', False):
    # Running as a PyInstaller .exe
    BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
else:
    # Running as a normal Python script
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Set up Tesseract path for both .py and .exe
TESSERACT_PATH = os.path.join(BASE_DIR, "tesseract", "tesseract.exe")
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
else:
    print("Tesseract not found at:", TESSERACT_PATH)


tessdata_dir = os.path.join(BASE_DIR, "tesseract", "tessdata")
os.environ["TESSDATA_PREFIX"] = tessdata_dir

# Example usage — now relative to project folder
folder_path = os.path.join(BASE_DIR, "VISION", "input")
output_folder = os.path.join(BASE_DIR, "VISION", "output")


# List all files and directories in the folder
all_items = sorted(os.listdir(folder_path))
dir_number = len(all_items)


def run_clean_blank_pages_file():
    process_pdfs_in_folder(folder_path, output_folder)
    flip_pdfs_in_folder(output_folder, folder_path)
    remove_table_lines_pdfs_in_folder(folder_path, output_folder)
    delete_all_files_in_folder(folder_path)


if __name__ == "__main__":
    run_clean_blank_pages_file()