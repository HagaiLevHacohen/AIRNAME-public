import os
import sys


def is_first_word_in_sentences(text, word):
    # Split the text into sentences
    sentences = text.split('\n')

    # Check if the word is the first word of any sentence
    for sentence in sentences:
        if sentence.startswith(word):
            return True
    return False


def first_n_lines(text, n):
    # Split the text into lines using newline character
    lines = text.split('\n')
    # Get the first n lines
    first_lines = lines[:n]
    # Join the lines back into a single string with newline characters
    result = '\n'.join(first_lines)
    return result


def search_by_words(text, searched_word):
    lines = text.split("\n")
    for line in lines:
        words = line.split(" ")
        for word in words:
            if word == searched_word:
                return True
    return False


def find_type(text):
    text_five_lines = first_n_lines(text, 5)
    text_full = text
    text = text.lower()
    if "ТОВАРНО-ТРАНСПОРТНА НАКЛАДНА".lower() in text:
        return "ттн"
    elif "Талон замовника".lower() in text:
        return "талон замовника"
    elif is_first_word_in_sentences(text, "ДОГОВІРНА ЦІНА".lower()):
        return "дц"
    elif is_first_word_in_sentences(text, "ДОВІРЕНІСТЬ".lower()):
        return "дов"
    elif "ДОДАТКОВА УГОДА".lower() in text_five_lines.lower():
        return "ду"
    elif "Передача готової продукції".lower() in text:
        return "пгп"
    elif " Вих. ".lower() in text:
        return "лист"
    elif "предмет договору" in text or "загальні положення" in text:
        return "дог"
    elif "СПЕЦИФІКАЦІЯ".lower() in first_n_lines(text, 8).lower():
        return "специфікація"
    elif "КБ-3".lower() in text or "КБ - 3".lower() in text or "КБ3".lower() in text or "КБ 3".lower() in text or search_by_words(text, "акт"):
        if "КБ-3".lower() in text or "КБ - 3".lower() in text or "КБ3".lower() in text or "КБ 3".lower() in text or "приймання виконаних робіт".lower() in text or "приймання виконаних будівельних робіт".lower() in text:
            return "акт_4"
        elif "приймання-передачі".lower() in text or "прийому-передачі".lower() in text:
            return "акт пп_"
        elif "звірки".lower() in text:
            return "акт звірки_2"
        elif "прихованих робіт".lower() in text:
            return "акт на закриття прихованих робіт_2"
        else:
            return "акт_1"
    elif "видаткова накладна".lower() in text or "накладна".lower() in text:
        return "вн"
    elif "рахунок".lower() in text or "Рахунок-фактура".lower() in text or "Рахунок - фактура".lower() in text:
        return "сч"
    elif "додаток".lower() in text:
        return "додаток"
    return "інше"


def test(input_dir):
    total = 0
    wrong = 0
    string_to_write = ""
    types = ["специфікація", "додаток", "талон замовника", "акт приймання виконаних робіт","акт на закриття прихованих робіт", "акт звірки", "акт пп", "сч", "вн", "пгп", "дог", "ду", "дов", "дц", "ттн", "акт"]
    types_num = len(types)
    list_of_dicts = []
    # Creating the list of dictionary
    for i in range(types_num):
        dictionary = {}
        for type in types:
            dictionary[type] = 0
        list_of_dicts.append(dictionary)
    for filename in sorted(os.listdir(input_dir)):
        # Read the content of the text file
        file_path = os.path.join(input_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as file:
            text_content = file.read()
        true_type = ""
        for type in types:
            if filename.startswith(type):
                true_type = type
                break
        predict_type = find_type(text_content)
        if predict_type == "":
            continue
        if predict_type != true_type:
            wrong += 1
            string_to_write += "\n" + predict_type + ":" + filename
        if true_type in types:
            total += 1
            idx_true_label = types.index(true_type)
            dict = list_of_dicts[idx_true_label]
            dict[predict_type] += 1
    for i in range(len(list_of_dicts)):
        print(types[i])
        print(list_of_dicts[i])
    # Open the file in write mode ('w')
    with open("type_test.txt", 'w', encoding='utf-8') as file:
        # Write the string to the file
        file.write(string_to_write)
        percent = (total - wrong) / total
        print("wrong = " + str(wrong) + "\n" + "right = " + str(total) + "\n" + "% = " + str(percent))


def run_TypeFinder_file():
    if getattr(sys, 'frozen', False):
        # Running as a PyInstaller .exe
        BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
    else:
        # Running as a normal Python script
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    input_dir = os.path.join(BASE_DIR, "input")
    output_dir = os.path.join(BASE_DIR, "output")

    for filename in sorted(os.listdir(input_dir)):
        # Read the content of the text file
        file_path_input = os.path.join(input_dir, filename)
        file_path_output = os.path.join(output_dir, filename[:-4] + ".pdf")
        with open(file_path_input, 'r', encoding='utf-8') as file:
            text_content = file.read()
        predict_type = find_type(text_content)
        file_number = filename[:-4].split("_")[1]
        new_filename_input = os.path.join(input_dir, f"{file_number}_{predict_type}.txt")
        os.rename(file_path_input, new_filename_input)
        new_filename_output = os.path.join(output_dir, f"{file_number}_{predict_type}.pdf")
        os.rename(file_path_output, new_filename_output)


if __name__ == "__main__":
    run_TypeFinder_file()