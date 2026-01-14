import os

orgs = [
    "ПП Вегамакс",
    "ПП Укрконтрактбуд",
    "ПП Укрросконтрактбуд",
    "ТОВ АСКБ",
    "ТОВ Балкантех",
    "ТОВ Вентто",
    "ТОВ Дамиріс",
    "ТОВ Контрактбудпостач",
    "ТОВ Лідер-буд-ЛТД",
    "ТОВ Міханбуд",
    "ТОВ НВК Східбуд",
    "ТОВ НВО Агроспецсервіс Логістик",
    "ТОВ НВП Век-тор",
    "ТОВ НВФ Технології енергозбереження",
    "ТОВ СПБО Східцивільпромбуд",
    "ТОВ Схід Девелопмент",
    "ТОВ Східтеплоенерго",
    "ТОВ Трейд контрол",
    "ТОВ Феліта",
    "ФОП Вітренко В. В.",
    "ФОП Гриценко А. В.",
    "ФОП Женеску Н. В.",
    "ФОП Кожевніков С. В.",
    "ФОП Корх С. В.",
    "ФОП Ларіна І. Ю.",
    "ФОП Лученцов О. О.",
    "ФОП Мірюк Г. В.",
    "ФОП Ольховська О. А.",
    "ФОП Підкопай В. В.",
    "ФОП Пінчук О. О.",
    "ФОП Поливаний О. М.",
    "ФОП Сарвілов А. О.",
    "ФОП Сарвілов М. О.",
    "ФОП Солохіна В. В.",
    "ФОП Толдінова Н. В.",
    "ФОП Хихля В. П.",
    "ФОП Ярмолюк М. М."
]


def is_all_caps(s):
    # Filter only alphabetic characters and check if all are uppercase
    return s.isupper() and all(c.isalpha() for c in s)


def safe_index(lst, value, start=0):
    try:
        return lst.index(value, start)
    except ValueError:
        return -1


def is_number(s):
    # Replace decimal point with empty string
    s = s.replace('.', '', 1)
    return s.isdigit()


def extract_companies(name):
    words_lst = name.split(" ")
    first_vid_occurrence = safe_index(words_lst, "від")
    second_vid_occurrence = safe_index(words_lst, "від", first_vid_occurrence + 1)
    na_occurrence = safe_index(words_lst, "на")
    number_occurrence = safe_index(words_lst, "№")

    # If there is a reference to dog in the name
    companies_start_index = -1
    if "до дог" in name:
        if second_vid_occurrence != -1:
            companies_start_index = second_vid_occurrence + 2
        elif first_vid_occurrence != -1:
            companies_start_index = first_vid_occurrence + 2
        else:
            return None, None
    elif na_occurrence != -1:
        index_of_num = na_occurrence + 1
        for i in range(index_of_num, len(words_lst)):
            word = words_lst[i]
            if not is_number(word):
                companies_start_index = i
                break
        if companies_start_index == -1:
            return None, None
    elif first_vid_occurrence != -1:
        companies_start_index = first_vid_occurrence + 2
    elif number_occurrence != -1:
        companies_start_index = number_occurrence + 2
    else:
        return None, None
    companies_lst = words_lst[companies_start_index:]
    companies_str = " ".join(companies_lst)
    final_companies_lst = companies_str.split(" - ")
    return final_companies_lst[0], final_companies_lst[1]


def update_acr_lst(name):
    split_name = name.split(" ")
    for word in split_name:
        if is_all_caps(word):
            in_lst = False
            for entry in companies_acr_lst:
                acronym = entry.split(" : ")[0]
                if word == acronym:
                    in_lst = True
            if not in_lst:
                companies_acr_lst.append(f'{word} : ')


def update_companies_set(folder):
    lst_folder = os.listdir(folder)
    for filename in lst_folder:
        if filename.endswith(".pdf"):
            filename = filename[:-4]
            company1, company2 = extract_companies(filename)
            if company1 is None:
                continue
            companies_set.add(company1)
            companies_set.add(company2)
            update_acr_lst(company1)
            update_acr_lst(company2)


# ---------------------------- MAIN ----------------------------
file_path_database = 'database.txt'
file_path_acronym = 'database_acronym.txt'
folder_with_renamed_docs = r'C:\Users\38095\Desktop\trainingset\Wholeset\2024_09_08'

# Check if the file exists
if os.path.exists(file_path_database) and os.path.exists(file_path_acronym):
    # If the file exists, read its content
    with open(file_path_database, 'r', encoding='utf-8') as file:
        content = file.read()
    with open(file_path_acronym, 'r', encoding='utf-8') as file:
        content_acr = file.read()
    splitted = content.split("\n")
    companies_set = set(splitted)
    companies_acr_lst = content_acr.split("\n")
    companies_acr_lst_len = len(companies_acr_lst)
    update_companies_set(folder_with_renamed_docs)
    print("Added " + str(len(companies_set) - len(splitted)) + " New Companies")
    print("Added " + str(len(companies_acr_lst) - companies_acr_lst_len) + " New Companies Acronym")
    companies = sorted(list(companies_set))
    companies_acr = sorted(companies_acr_lst)
    # Appending content to the same file
    with open(file_path_database, 'w', encoding='utf-8') as file:
        file.write("\n".join(companies))
    with open(file_path_acronym, 'w', encoding='utf-8') as file:
        file.write("\n".join(companies_acr))
elif not os.path.exists(file_path_database) and not os.path.exists(file_path_acronym):
    # If the file doesn't exist, create it and write initial content
    companies_set = set(orgs)
    companies_acr_lst = []
    for org in orgs:
        update_acr_lst(org)
    update_companies_set(folder_with_renamed_docs)
    print("Added " + str(len(companies_set)) + " New Companies")
    print("Added " + str(len(companies_acr_lst)) + " New Companies Acronym")
    companies = sorted(list(companies_set))
    companies_acr = sorted(companies_acr_lst)
    with open(file_path_database, 'w', encoding='utf-8') as file:
        file.write("\n".join(companies))
    with open(file_path_acronym, 'w', encoding='utf-8') as file:
        file.write("\n".join(companies_acr))
else:
    print("Both files must exist, or not exists.")
