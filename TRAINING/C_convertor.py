import json


def read_file_and_replace_newline(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            # Read the entire content of the file
            file_content = file.read()

            # Replace newline characters with '\n'
            file_content_with_newline_replaced = file_content.replace('\n', '\\n')

            return file_content_with_newline_replaced
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")


file_path = r"C:\Users\38095\PycharmProjects\AIRNAME\PROMPTS\prompt СЧ.txt"  # Change this to the path of your text file

# Read the file and replace newline characters
prompt = read_file_and_replace_newline(file_path)


# Open the input and output files
with open(r'output\samples.txt', 'r', encoding='utf-8') as input_file, open('trainingset.jsonl', 'w', encoding='utf-8') as output_file:
    # Read all lines from the input file
    lines = input_file.readlines()

    # Process lines to generate JSONL data
    i = 0
    while i < len(lines):
        # Check if there are enough lines to extract content for each role
        if i + 2 < len(lines):
            # Extract content for each role
            system_text = ''
            user_text = ''
            assistant_text = ''

            # Extract system text
            if lines[i].startswith("SYSTEM"):
                system_text += lines[i].split(":", 1)[1].strip()
                i += 1
                while i < len(lines) and not lines[i].startswith(("USER", "ASSISTANT")):
                    system_text += '\n' + lines[i].strip()  # Add newline between lines
                    i += 1

            # Extract user text
            if i < len(lines) and lines[i].startswith("USER"):
                user_text += lines[i].split(":", 1)[1].strip()
                i += 1
                while i < len(lines) and not lines[i].startswith(("SYSTEM", "ASSISTANT")):
                    user_text += '\n' + lines[i].strip()  # Add newline between lines
                    i += 1

            # Extract assistant text
            if i < len(lines) and lines[i].startswith("ASSISTANT"):
                assistant_text += lines[i].split(":", 1)[1].strip()
                i += 1
                while i < len(lines) and not lines[i].startswith(("SYSTEM", "USER")):
                    assistant_text += '\n' + lines[i].strip()  # Add newline between lines
                    i += 1

            # Replace new lines with '\n' in the original text
            system_text = system_text.replace('\n', r'\n')
            user_text = user_text.replace('\n', r'\n')
            user_text = f"{prompt}\n{user_text}"
            assistant_text = assistant_text.replace('\n', r'\n')

            # Create the JSON object
            data = {
                "messages": [
                    {"role": "system", "content": system_text},
                    {"role": "user", "content": user_text},
                    {"role": "assistant", "content": assistant_text}
                ]
            }

            # Replace escaped characters '\\n' with '\n'
            for message in data["messages"]:
                message["content"] = message["content"].replace(r'\n', '\n')

            # Write the JSON object to the JSONL file
            json.dump(data, output_file, ensure_ascii=False)
            output_file.write('\n')  # Add a newline character to separate JSON objects
        else:
            print("Incomplete unit at the end of the file.")
            break  # Exit the loop if we don't have enough lines for a complete unit
