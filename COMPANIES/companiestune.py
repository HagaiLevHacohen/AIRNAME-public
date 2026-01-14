from openai import OpenAI
import os
import sys

orgs = [
    "Вегамакс",
    "Укрконтрактбуд",
    "Укрросконтрактбуд",
    "АСКБ",
    "Балкантех",
    "Вентто",
    "Дамиріс",
    "Контрактбудпостач",
    "Лідер-буд-ЛТД",
    "Міханбуд",
    "Східбуд",
    "Агроспецсервіс Логістик",
    "Век-тор",
    "Технології енергозбереження",
    "Східцивільпромбуд",
    "Схід Девелопмент",
    "Східтеплоенерго",
    "Трейд контрол",
    "Феліта",
    "Вітренко В",
    "Гриценко А",
    "Женеску Н",
    "Кожевніков С",
    "Корх С",
    "Ларіна І",
    "Лученцов О",
    "Мірюк Г",
    "Ольховська О",
    "Підкопай В",
    "Пінчук О",
    "Поливаний О",
    "Сарвілов А",
    "Сарвілов М",
    "Солохіна В",
    "Толдінова Н",
    "Хихля В",
    "Ярмолюк М"
]

dict_comp = dict()


def initialize():
    lst_input_dir = sorted(os.listdir(initialize_input_directory))
    for filename in lst_input_dir:
        filename = filename[:-4]
        splitted = filename.split("_")
        abbriviation = splitted[0]
        number = int(splitted[1])
        if abbriviation in dict_comp:
            dict_num = dict_comp[abbriviation]
            if number > dict_num:
                dict_comp[abbriviation] = number
        else:
            dict_comp[abbriviation] = number


def is_number(s):
    # Replace decimal point with empty string
    s = s.replace('.', '', 1)
    return s.isdigit()


def get_companies_file(content, filename):
    processed_content = chat_gpt(content, prompt, model)
    with open(os.path.join(saved_directory, filename), 'w', encoding='utf-8') as file:
        file.write(processed_content)
    splitted = processed_content.split(" ! ")
    if len(splitted) == 2:
        first = splitted[0]
        second = splitted[1]
        return first, second
    else:
        return None, None


def get_companies_name(filename):
    filename = filename[:-4]
    lst = filename.split()
    index = -1
    for i, item in enumerate(reversed(lst)):
        if is_number(item):
            index = len(lst) - 1 - i
            break
    if index == -1:
        return None, None
    lst = (" ".join(lst[index + 1:])).split(" - ")
    if len(lst) == 2:
        first = lst[0]
        second = lst[1]
        return first, second
    else:
        return None, None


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


def chat_gpt(text, prompt, model):
    user_input = f"{prompt}\n{text}"
    client = OpenAI(
        # This is the default and can be omitted
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    chat_completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": user_input},
        ],

    )
    reply = chat_completion.choices[0].message.content
    reply = reply.replace("/", "-")
    reply = reply.replace("\\", "-")
    return reply


def process_txt_files(input_dir, output_dir):
    # Iterate through all files in the input directory
    lst_input_dir = sorted(os.listdir(input_dir))
    doc_num = len(lst_input_dir)
    doc_counter = 1
    for filename in lst_input_dir:
        if filename.endswith(".txt"):
            print(f"Processing {doc_counter}/{doc_num}")
            doc_counter += 1
            # Read the content of the text file
            file_path = os.path.join(input_dir, filename)
            with open(file_path, 'r', encoding='utf-8') as file:
                text_content = file.read()
            # Apply the specified function to the text content
            first_full, second_full = get_companies_file(text_content, filename)
            if first_full is None:
                print("Problem with get_companies_file: " + filename)
                os.remove(file_path)
                continue
            first_abb, second_abb = get_companies_name(filename)

            if first_abb is None:
                print("Problem with get_companies_name: " + filename)
                os.remove(file_path)
                continue
            first_full_lower = first_full.lower()
            second_full_lower = second_full.lower()
            first_abb_lower = first_abb.lower()
            second_abb_lower = second_abb.lower()

            index = 0
            for our_org in orgs:
                our_org_lower = our_org.lower()
                if our_org_lower in second_abb_lower:
                    break
                index += 1
            if index == len(orgs):
                print("Problem couldn't find out org: " + filename)
                os.remove(file_path)
                continue
            our_org_lower = orgs[index].lower()
            flag = 0
            if our_org_lower in first_full_lower:
                first_full, second_full = second_full, first_full
                flag += 1
            # Get the corresponding PDF file
            if our_org_lower in second_full_lower:
                flag += 1
            if flag != 1:
                print("Problem couldn't connect the dots: " + filename)
                os.remove(file_path)
                continue

            if first_abb in dict_comp:
                dict_comp[first_abb] += 1
                name_match_1 = first_abb + "_" + str(dict_comp[first_abb]) + ".txt"
            else:
                dict_comp[first_abb] = 1
                name_match_1 = first_abb + "_" + str(dict_comp[first_abb]) + ".txt"
            with open(os.path.join(input_dir, name_match_1), 'w', encoding='utf-8') as file:
                file.write(first_full)
            with open(os.path.join(output_dir, name_match_1), 'w', encoding='utf-8') as file:
                file.write(first_abb)

            if second_abb in dict_comp:
                dict_comp[second_abb] += 1
                name_match_2 = second_abb + "_" + str(dict_comp[second_abb]) + ".txt"
            else:
                dict_comp[second_abb] = 1
                name_match_2 = second_abb + "_" + str(dict_comp[second_abb]) + ".txt"
            with open(os.path.join(input_dir, name_match_2), 'w', encoding='utf-8') as file:
                file.write(second_full)
            with open(os.path.join(output_dir, name_match_2), 'w', encoding='utf-8') as file:
                file.write(second_abb)

            os.remove(file_path)


# MAIN
# all prompt paths
prompt_path = r"C:\Users\38095\PycharmProjects\AIRNAME\PROMPTS\prompt ВН companies only.txt"
prompt = read_file_and_replace_newline(prompt_path)
model = "ft:gpt-4o-mini-2024-07-18:personal:bhmini1:A0pvu57p"

# Example usage
input_directory = r"C:\Users\38095\PycharmProjects\AIRNAME\COMPANIES\input"  # Path to the directory containing the input .txt files
output_directory = r"C:\Users\38095\PycharmProjects\AIRNAME\COMPANIES\output"  # Path to the directory where the output PDF files will be saved
saved_directory = r"C:\Users\38095\PycharmProjects\AIRNAME\COMPANIES\saved"


initialize_input_directory = r"C:\Users\38095\PycharmProjects\AIRNAME\TRAINING\training sets\COMPANIES\INPUT"
initialize()
process_txt_files(input_directory, output_directory)
