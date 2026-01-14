import sys
import os
import shutil
from VISION.clean_blank_pages import run_clean_blank_pages_file
from VISION.AIVISION import run_AIVISION_file
from TYPEFINDING.TypeFinder import run_TypeFinder_file
from CUTS.cutter import run_cutter_file
from AIRNAME import run_AIRNAME_file
from dotenv import load_dotenv

load_dotenv()

# ------------------------------
# 🔧 BASE DIRECTORY (auto-detect)
# ------------------------------
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ------------------------------
# 📁 Directory paths (relative)
# ------------------------------
dir_clear_pages = os.path.join(BASE_DIR, "VISION")
dir_AIVISION = os.path.join(BASE_DIR, "VISION")
dir_AIRNAME = BASE_DIR
dir_cutter = os.path.join(BASE_DIR, "CUTS")
dir_TypeFinder = os.path.join(BASE_DIR, "TYPEFINDING")

# ------------------------------
# 📂 Input and Output folders
# ------------------------------
clear_pages_input_path = os.path.join(dir_clear_pages, "input")
clear_pages_output_path = os.path.join(dir_clear_pages, "output")
AIVISION_input_path = os.path.join(dir_AIVISION, "input")
AIVISION_output_path = os.path.join(dir_AIVISION, "output")
AIRNAME_input_path = os.path.join(dir_AIRNAME, "input")
AIRNAME_output_path = os.path.join(dir_AIRNAME, "output")
cutter_input_path = os.path.join(dir_AIRNAME, "input")
cutter_output_path = os.path.join(dir_AIRNAME, "output")


def copy_files(source_folder, destination_folder):
    # Check if the source folder exists
    if not os.path.exists(source_folder):
        print(f"The source folder {source_folder} does not exist.")
        return

    # Check if the destination folder exists, if not, create it
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        print(f"Created destination folder: {destination_folder}")

    # List all items in the source folder
    for item in sorted(os.listdir(source_folder)):
        item_path = os.path.join(source_folder, item)
        # Check if the item is a file
        if os.path.isfile(item_path):
            # Copy the file to the destination folder
            shutil.copy2(item_path, destination_folder)


def transfer_files(source_folder, destination_folder):
    # Check if the source folder exists
    if not os.path.exists(source_folder):
        print(f"The source folder {source_folder} does not exist.")
        return

    # Check if the source and destination folders are the same
    if os.path.abspath(source_folder) == os.path.abspath(destination_folder):
        return

    # Check if the destination folder exists, if not, create it
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)
        print(f"Created destination folder: {destination_folder}")

    # List all items in the source folder
    for item in sorted(os.listdir(source_folder)):
        item_path = os.path.join(source_folder, item)
        # Check if the item is a file
        if os.path.isfile(item_path):
            # Move the file to the destination folder
            shutil.move(item_path, destination_folder)


def run_clear_pages():
    print("----------------------------------- CLEAN BLANK PAGES STARTING -----------------------------------")
    run_clean_blank_pages_file()
    print("----------------------------------- CLEAN BLANK PAGES COMPLETED -----------------------------------")

    # Transferring files from preprocess output to vision input
    transfer_files(clear_pages_output_path, AIVISION_input_path)


def run_AIVISION():
    print("----------------------------------- VISION STARTING -----------------------------------")
    run_AIVISION_file()
    print("----------------------------------- VISION COMPLETED -----------------------------------")

    # Transferring files from preprocess output to vision input
    transfer_files(AIVISION_output_path, AIRNAME_input_path)


def run_Type_Finder():
    print("----------------------------------- TypeFinder STARTING -----------------------------------")
    run_TypeFinder_file()
    print("----------------------------------- TypeFinder COMPLETED -----------------------------------")


def align_types():
    input_list = sorted(os.listdir(AIRNAME_input_path))
    output_list = sorted(os.listdir(AIRNAME_output_path))
    string_to_remove = 'desktop.ini'
    input_list = [item for item in input_list if item != string_to_remove]
    output_list = [item for item in output_list if item != string_to_remove]

    if len(input_list) != len(output_list):
        print("align_types Failed: input folder and output folder don't have the same number of documents in them.")
        exit(1)
    for i in range(len(input_list)):
        txt_file_name = input_list[i]
        pdf_file_name = output_list[i]
        txt_file_number = txt_file_name.split('_')[0]
        pdf_file_number = pdf_file_name.split('_')[0]
        if txt_file_number != pdf_file_number:
            print("align_types Failed: The following documents aren't aligned " + txt_file_number + " " + pdf_file_number)
            exit(1)
        # Renaming txt document with the name of the pdf document
        txt_old_path = os.path.join(AIRNAME_input_path, txt_file_name)
        txt_new_path = os.path.join(AIRNAME_input_path, pdf_file_name[:-4] + ".txt")
        os.rename(txt_old_path, txt_new_path)
    return


def cutter():
    print("----------------------------------- cutter STARTING -----------------------------------")
    run_cutter_file()
    print("----------------------------------- cutter COMPLETED -----------------------------------")


def AIRNAME(debug=False):
    print("----------------------------------- AIRNAME STARTING -----------------------------------")
    run_AIRNAME_file(debug)
    print("----------------------------------- AIRNAME COMPLETED -----------------------------------")


# MAIN
python_executable = sys.executable
user_input = input("Enter a command (0 - Run part A, 1 - Run part B, 5 - Debugging):")
copy_files(AIRNAME_output_path, clear_pages_input_path)
if user_input == '0':
    run_clear_pages()
    run_AIVISION()
    run_Type_Finder()
elif user_input == '1':
    align_types()
    cutter()
    AIRNAME()
elif user_input == '5':
    align_types()
    AIRNAME(True)
else:
    print("Invalid command: " + user_input)
