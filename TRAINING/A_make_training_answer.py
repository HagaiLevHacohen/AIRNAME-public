import re
import os


def process_txt_files(input_folder, output_folder, process_function):
    # Ensure the output folder exists, if not, create it
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Iterate through each file in the input folder
    for filename in sorted(os.listdir)(input_folder):
        if filename.endswith('.txt'):
            # Apply the custom function to the filename
            output_filename = process_function(filename)

            # Construct the output file path
            output_file_path = os.path.join(output_folder, filename)

            # Write an empty file to the output folder with the processed filename
            with open(output_file_path, 'w', encoding='utf-8') as file:
                file.write(output_filename)

            print(f"Processed {filename} and saved to {output_file_path}")


def is_number(s):
    # Replace decimal point with empty string
    s = s.replace('.', '', 1)
    return s.isdigit()


# Example function to use filename as output
def use_filename_as_output(filename):
    # Define the regular expression pattern for delimiters
    splitted_name = filename.split(" ")
    index_of_number = splitted_name.index("№") + 1
    index_of_date = splitted_name.index("від") + 1
    number = splitted_name[index_of_number]
    date = splitted_name[index_of_date]
    try:
        index_of_number2 = splitted_name.index("№", index_of_number) + 1
        number2 = splitted_name[index_of_number2]
    except ValueError:
        index_of_number2 = -1
        number2 = "@"
    try:
        index_of_date2 = splitted_name.index("від", index_of_date) + 1
        date2 = splitted_name[index_of_date2]
    except ValueError:
        index_of_date2 = -1
        date2 = "@"
    return f"{number} ! {date} ! {number2} ! {date2} ! * ! *"





# Example usage:
input_folder = 'input'  # .txt files from VISION
output_folder = 'answers'

process_txt_files(input_folder, output_folder, use_filename_as_output)