import os
import sys
import json
from google.cloud import vision
from google.cloud import storage
from pdf2image import convert_from_path
from tesserocr import PyTessBaseAPI
from google.oauth2 import service_account

if getattr(sys, 'frozen', False):
    # Running as a PyInstaller .exe
    BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
else:
    # Running as a normal Python script
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# Paths
tessdata_path = os.path.join(BASE_DIR, "VISION", "tessdata")
bucket_name = os.getenv("VISION_BUCKET_NAME")
credentials_path = os.path.join(BASE_DIR, "VISION", "visionapitest.json") # REPLACE HERE WITH REAL VALUE

if not bucket_name:
    raise RuntimeError("Missing VISION environment variables")


# Create credentials object
credentials = service_account.Credentials.from_service_account_file(credentials_path)

# Instantiate clients with the provided credentials
storage_client = storage.Client(credentials=credentials)
vision_client = vision.ImageAnnotatorClient(credentials=credentials)

# Instantiate a client for the client libraries 'storage' and 'vision', and the services you want to use, i.e. the DOCUMENT_TEXT_DETECTION of the ImageAnnotator service
bucket = storage_client.get_bucket(bucket_name)
feature = vision.Feature(type_=vision.Feature.Type.DOCUMENT_TEXT_DETECTION)

# The file format used (the alternative is 'image/tiff' if you are working with .tiff image files instead of PDFs).
mime_type = 'application/pdf'

# The number of pages that will be grouped in each JSON response file
batch_size = 2


def JSON_OCR(input_dir, filename):
    # Create a remote path.
    remote_subdir = os.path.basename(os.path.normpath(input_dir))
    rel_remote_path = os.path.join(remote_subdir, filename)

    # Upload file to your Google Cloud Bucket as a blob.
    blob = bucket.blob(rel_remote_path)
    blob.upload_from_filename(os.path.join(input_dir, filename))

    # Remote path to the file.
    gcs_source_uri = f'gs://{bucket_name}/{rel_remote_path}'

    # Input source and input configuration.
    gcs_source = vision.GcsSource(uri=gcs_source_uri)
    input_config = vision.InputConfig(gcs_source=gcs_source, mime_type=mime_type)

    # Image context with language hints.
    image_context = vision.ImageContext(language_hints=['uk'])

    # Path to the response JSON files in the Google Cloud Storage.
    gcs_destination_uri = f'gs://{bucket_name}/{remote_subdir}/json_output/{filename[:30]}_'

    # Output destination and output configuration.
    gcs_destination = vision.GcsDestination(uri=gcs_destination_uri)
    output_config = vision.OutputConfig(gcs_destination=gcs_destination, batch_size=batch_size)

    # Instantiate OCR annotation request.
    async_request = vision.AsyncAnnotateFileRequest(
        features=[feature], input_config=input_config, output_config=output_config)

    # The timeout variable is used to dictate when a process takes too long and should be aborted.
    # If the OCR process fails due to timeout, you can try and increase this threshold.
    operation = vision_client.async_batch_annotate_files(requests=[async_request])
    operation.result(timeout=180)

    return gcs_destination_uri


def l_blobs(gcs_destination_uri):
    # Identify the 'prefix' of the response JSON files.
    prefix = '/'.join(gcs_destination_uri.split('//')[1].split('/')[1:])

    # Use this prefix to extract the correct JSON response files from your bucket and store them as 'blobs' in a list.
    blobs_list = list(bucket.list_blobs(prefix=prefix))

    # Order the list by length before sorting it alphabetically so that the text appears in the correct order in the output file.
    blobs_list = sorted(blobs_list, key=lambda blob: len(blob.name))

    return blobs_list

def local_file(blobs_list, filename, output_dir):
    # If the output directory does not exist, create it.
    if not os.path.exists(output_dir):
        os.mkdir(output_dir)

    # Create an empty string to store the text.
    output = ''

    # Iterate through the list created in the previous function and extract the 'full_text_response' (i.e. the OCRed text) for each page to append it to the output string.
    for blob in blobs_list:
        json_string = blob.download_as_string()
        response = json.loads(json_string)
        full_text_response = response['responses']

        for text in full_text_response:
            try:
                annotation = text['fullTextAnnotation']
                # Append the text to the output string
                output += annotation['text'] + '\n'  # Add a newline character after each page
            except Exception as e:
                print(f"Error: {e}")

    # Create the path and name of the output file.
    output_file = os.path.join(output_dir, filename.split('.')[0] + '.txt')

    # Open the file with UTF-8 encoding and handle errors gracefully
    with open(output_file, 'w', encoding='utf-8', errors='ignore') as f:
        f.write(output)


def vision_method(input_dir, output_dir, filename):
    # Assign the remote path to the response JSON files to a variable.
    gcs_destination_uri = JSON_OCR(input_dir, filename)

    # Create an ordered list of blobs from these remote JSON files.
    blobs_list = l_blobs(gcs_destination_uri)

    # Read these blobs one by one to create a full-text string and write it to a local file.
    local_file(blobs_list, filename, output_dir)


def batch_vision_method(input_dir, output_dir):
    for filename in os.listdir(input_dir):
        if filename.endswith('.pdf'):
            print(filename)
            vision_method(input_dir, output_dir, filename)


def region_segmentation(input_dir, filename):

    #Initiate empty dictionary.
    dict_pages={}

    #Convert PDF to list of images.
    POPPLER_PATH = os.path.join(BASE_DIR, "poppler", "Library", "bin")
    pages = convert_from_path(os.path.join(input_dir, filename), poppler_path=POPPLER_PATH)

    #Initiate page count.
    pn=0
    for p in pages:
        pn+=1
        with PyTessBaseAPI(path=tessdata_path, lang='ukr') as api:
            api.SetImage(p)

            #The "regions" variable is a list of tuples. Each tuple contains an image of a text region and a dictionary containing the coordinates of the same text region.
            regions = api.GetRegions()

            #Assign to a variable the list of dictionaries containing the coordinates of each text region of the page.
            r=[region[1] for region in regions]

            #Add to the dictionary initiated above the page number as key and the list of dictionaries as value.
            dict_pages[pn]=r

            #Add keys and values for the width and height of the page.
            dict_pages[str(pn)+'_width'], dict_pages[str(pn)+'_height']=p.size

    return dict_pages



def local_file_region(blobs_list, dict_pages, output_dir, filename):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    text = ''

    # Initiate page count.
    n = 1

    # For each page of each JSON file, store the list of text blocks (according to Google Vision), the width and height of the page, and the list of text regions coordinates (according to Tesseract).
    for blob in blobs_list:
        json_string = blob.download_as_string()
        response = json.loads(json_string)

        for page in response['responses']:
            if 'fullTextAnnotation' in page:
                blocks = page['fullTextAnnotation']['pages'][0]['blocks']
            else:
                continue
            if str(n) +'_width' in dict_pages:
                p_width = dict_pages[str(n)+'_width']
                p_height = dict_pages[str(n)+'_height']
                r = dict_pages[n]

            # For each text region, we look through each word of the corresponding page in the JSON file to see if it fits within the region coordinates provided by Tesseract.
            for reg in r:
                x1 = reg['x'] / p_width
                y1 = reg['y'] / p_height
                x2 = (reg['x'] + reg['w']) / p_width
                y2 = (reg['y'] + reg['h']) / p_height

                for block in blocks:
                    for paragraph in block['paragraphs']:
                        for word in paragraph['words']:
                            try:
                                min_x = min(word['boundingBox']['normalizedVertices'][0]['x'], word['boundingBox']['normalizedVertices'][1]['x'], word['boundingBox']['normalizedVertices'][2]['x'], word['boundingBox']['normalizedVertices'][3]['x']) + 0.01
                                max_x = max(word['boundingBox']['normalizedVertices'][0]['x'], word['boundingBox']['normalizedVertices'][1]['x'], word['boundingBox']['normalizedVertices'][2]['x'], word['boundingBox']['normalizedVertices'][3]['x']) - 0.01
                                min_y = min(word['boundingBox']['normalizedVertices'][0]['y'], word['boundingBox']['normalizedVertices'][1]['y'], word['boundingBox']['normalizedVertices'][2]['y'], word['boundingBox']['normalizedVertices'][3]['y']) + 0.01
                                max_y = max(word['boundingBox']['normalizedVertices'][0]['y'], word['boundingBox']['normalizedVertices'][1]['y'], word['boundingBox']['normalizedVertices'][2]['y'], word['boundingBox']['normalizedVertices'][3]['y']) - 0.01
                                for symbol in word['symbols']:
                                    if (min_x >= x1 and max_x <= x2 and min_y >= y1 and max_y <= y2):
                                        text += symbol['text']
                                        try:
                                            if (symbol['property']['detectedBreak']['type'] == 'SPACE'):
                                                text += ' '
                                            if (symbol['property']['detectedBreak']['type'] == 'HYPHEN'):
                                                text += '-\n'
                                            if (symbol['property']['detectedBreak']['type'] == 'LINE_BREAK' or symbol['property']['detectedBreak']['type'] == 'EOL_SURE_SPACE'):
                                                text += '\n'
                                        except:
                                            pass
                            except:
                                pass
            n += 1

    # Replace the ".pdf" extension with ".txt" in the filename
    output_file = os.path.join(output_dir, filename.replace('.pdf', '.txt'))

    # Open the file using UTF-8 encoding and ignore errors.
    with open(output_file, 'w', encoding='utf-8', errors='ignore') as f:
        f.write(text)


def combined_method_II(input_dir, output_dir, filename):
    gcs_destination_uri=JSON_OCR(input_dir, filename)
    blobs_list=l_blobs(gcs_destination_uri)
    dict_pages=region_segmentation(input_dir, filename)
    local_file_region(blobs_list, dict_pages, output_dir, filename)


def batch_combined_method_II(input_dir, output_dir):
    for filename in os.listdir(input_dir):
        if filename.endswith('.pdf'):
            print(filename)
            try:
                combined_method_II(input_dir, output_dir, filename)
            except Exception as e:
                print(f"Failed to process {filename}: {e}")
                continue  # Skip to the next file


def run_AIVISION_file():
    # Directories relative to BASE_DIR
    input_dir_cm2 = os.path.join(BASE_DIR, "VISION", "input")
    output_dir_cm2 = os.path.join(BASE_DIR, "VISION", "output")
    batch_combined_method_II(input_dir_cm2, output_dir_cm2)


if __name__ == "__main__":
    run_AIVISION_file()


