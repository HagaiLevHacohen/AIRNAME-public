import os
import sys

# Cutting text from [pos_B, pos_C] where A must be in the middle
def find_substrings_v2(text, A, B_list, C_list):

    # Find the position of substring A
    pos_A = text.find(A)

    # If A is not in text, return the first 1000 words
    if pos_A == -1:
        x_words = 500
        words = text.split()
        if len(words) > x_words:
            return ' '.join(words[:x_words])
        return text

    max_B = -1
    for B in B_list:
        # Find the last occurrence of B before A
        B_position = text.rfind(B, 0, pos_A)
        max_B = max(max_B, B_position)
    pos_B = max_B

    min_C = -1
    for C in C_list:
        # Find the last occurrence of C after A
        C_position = text.find(C, pos_A + len(A))
        if C_position == -1:
            continue
        elif min_C == -1:
            min_C = C_position
        else:
            min_C = min(min_C, C_position)
    pos_C = min_C

    if pos_B == -1:
        x_words = 50
        text_B = text[:pos_A]
        words = text_B.split()
        if len(words) > x_words:
            partB = ' '.join(words[len(words) - x_words:]) + ' '
        else:
            partB = text_B
    else:
        partB = text[pos_B:pos_A]

    if pos_C == -1:
        partC = text[pos_A:]
    else:
        partC = text[pos_A:pos_C]

    return partB + partC


def akt_comp_cutter(text_content):
    before = ["Будівельні Технології"]
    after = ["ДОВІДКА ПРО ВАРТІСТЬ", "ВІДОМІСТЬ РЕСУРСІВ", "РОЗРАХУНОК"]
    word = "AKT"
    new_text = find_substrings_v2(text_content, word, before, after)
    pos_B = new_text.rfind("Будівельні Технології", 0,  new_text.rfind("Будівельні Технології"))
    pos_A = new_text.find(word)
    if pos_B < pos_A + 150:
        return new_text
    else:
        return new_text[:pos_A + 150] + "\n" + new_text[pos_B:]


def dog_cutter(text):
    main_string = text.lower()
    substring1 = "загальні положення"
    substring2 = "предмет договору"
    index1 = main_string.find(substring1)
    index2 = main_string.find(substring2)

    if index1 == -1 and index2 == -1:
        x_words = 1000
        words = text.split()
        if len(words) > x_words:
            return ' '.join(words[:x_words])
        return text

    if index1 == -1:
        return text[:index2]

    if index2 == -1:
        return text[:index1]

    # Both substrings found, take the first one
    if index1 < index2:
        return text[:index1]
    else:
        return text[:index2]


# Cutting text from [pos_B, pos_C] where A must be in the middle
def find_substrings(text, A, B_list, C_list):

    # Find the position of substring A
    pos_A = text.find(A)

    # If A is not in text, return the first 1000 words
    if pos_A == -1:
        x_words = 3000
        words = text.split()
        if len(words) > x_words:
            return ' '.join(words[:x_words])
        return text

    max_B = -1
    for B in B_list:
        # Find the last occurrence of B before A
        B_position = text.rfind(B, 0, pos_A)
        max_B = max(max_B, B_position)
    pos_B = max_B

    min_C = -1
    for C in C_list:
        # Find the last occurrence of C after A
        C_position = text.find(C, pos_A + len(A))
        if C_position == -1:
            continue
        elif min_C == -1:
            min_C = C_position
        else:
            min_C = min(min_C, C_position)
    pos_C = min_C

    if pos_B == -1:
        x_words = 50
        text_B = text[:pos_A]
        words = text_B.split()
        if len(words) > x_words:
            partB = ' '.join(words[len(words) - x_words:]) + ' '
        else:
            partB = text_B
    else:
        partB = text[pos_B:pos_A]

    if pos_C == -1:
        x_words = 3000
        text_C = text[pos_A:]
        words = text_C.split()
        if len(words) > x_words:
            partC = ' '.join(words[:x_words])
        else:
            partC = text_C
    else:
        partC = text[pos_A:pos_C]

    return partB + partC


def dx_cutter(text_content):
    before = ['Додаток', '_дц', "Будівельні Технології", "Строительные Технологии"]
    after = [ "Локальний кошторис", "ДЕФЕКТНИЙ АКТ", "ВІДОМІСТЬ РЕСУРСІВ", "РОЗРАХУНОК", "ВІДОМІСТЬ РОБІТ", "ВІДОМІСТЬ ОБ", "ЄКТНИЙ КОШТОРИС", "загальновиробничих витрат"]
    word = 'ДОГОВІРНА ЦІНА'
    return find_substrings(text_content, word, before, after)


def ttn_cutter(text_content):
    pos_A = text_content.find("ВІДОМОСТІ ПРО ВАНТАЖ")
    if pos_A == -1:
        pos_B = text_content.find("Супровідні документи")
        if pos_B == -1:
            return text_content
        else:
            return text_content[:pos_B]
    return text_content[:pos_A]


def talon_cutter(text):
    text_lower = text.lower()
    talon_pos = text_lower.find("Талон замовника".lower())
    pos1 = text_lower.find("прізвище".lower())
    pos2 = text_lower.find("батькові".lower())
    pos = max(pos1, pos2)
    if talon_pos == -1 and pos != -1:
        return text[:pos]
    elif talon_pos != -1 and pos == -1:
        return text[talon_pos:]
    elif talon_pos != -1 and pos != -1:
        return text[talon_pos:pos]
    else:
        return text


def run_cutter_file():
    if getattr(sys, 'frozen', False):
        BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
    else:
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Input and output directories relative to project root
    input_dir = os.path.join(BASE_DIR, "input")

    for filename in sorted(os.listdir(input_dir)):
        # Read the content of the text file
        file_path = os.path.join(input_dir, filename)
        with open(file_path, 'r', encoding='utf-8') as file:
            text_content = file.read()
        idx_type = filename.find("_")
        type = (filename[idx_type + 1:])[:-4]
        new_text_content = text_content
        if type == "дог":
            new_text_content = dog_cutter(text_content)
        elif type == "дц":
            new_text_content = dx_cutter(text_content)
        elif type == "талон замовника":
            new_text_content = talon_cutter(text_content)
        elif type == "акт_4":
            new_text_content = akt_comp_cutter(text_content)
        elif type == "ттн":
            new_text_content = ttn_cutter(text_content)


        # Write the new content back to the file
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(new_text_content)


if __name__ == "__main__":
    run_cutter_file()
