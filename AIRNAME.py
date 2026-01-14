from openai import OpenAI
import os
import sys
from difflib import SequenceMatcher
from functools import partial
import string
import re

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


def safe_print(text):
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('utf-8', errors='replace').decode('utf-8'))


def capitalize_first_letter_companies(text):
    # Use a list comprehension to capitalize the first letter of each word
    acronym_list = list(abbreviation_dict.values())
    words_list = text.split(" ")
    capitalized_text_lst = []
    for word in words_list:
        if word.upper() in manual_acronym_list:
            capitalized_text_lst.append(word.upper())
        else:
            capitalized_text_lst.append(word.capitalize())
    return " ".join(capitalized_text_lst)


def replace_multiple_spaces(text):
    # Use regex to replace 2 or more consecutive spaces with a single space
    return re.sub(r'\s{2,}', ' ', text)


def remove_punctuation(text):
    additional_punctuation = '«»“”'  # Add any additional punctuation characters here
    all_punctuation = string.punctuation + additional_punctuation
    return ''.join([char for char in text if char not in all_punctuation])


def preprocess(company, abbr_dict):
    company = company.lower()
    if ("фізична" in company) or ("фоп" in company) or ("фо-п" in company):
        company = company.replace(" фоп", "")
        company = company.replace(" фо-п", "")
        company = company.replace(" фізична", "")
        company = company.replace("фоп ", "")
        company = company.replace("фо-п ", "")
        company = company.replace("фізична ", "")
        company = ''.join(char for char in company if char not in string.punctuation or char == '.')
        company_words = re.split(r'[ .]', company)
        company_words = [word for word in company_words if word]
        # taking the three last words in split_line
        last_word = company_words[-1]
        second_to_last_word = company_words[-2]
        third_to_last_word = company_words[-3].capitalize()
        # take only the first letter and capitalize it.
        second_to_last_word = second_to_last_word[0].capitalize()
        # take only the first letter and capitalize it.
        last_word = last_word[0].capitalize()
        company = f"ФОП {third_to_last_word} {second_to_last_word}. {last_word}."
    company = company.replace("-", " ")
    company = company.replace(" 3 ", " з ")
    company = remove_punctuation(company)
    company = replace_multiple_spaces(company)
    # Get the list of keys
    keys_list = list(abbr_dict.keys())
    # Sort the keys by the length of the strings, longest first
    sorted_keys = sorted(keys_list, key=len, reverse=True)
    for full_name in sorted_keys:
        if full_name.lower() in company and full_name != '':
            company = company.replace(full_name.lower(), abbr_dict[full_name])
    return company


def comparison_seqmatch(comp2, comp1):
    comp2 = preprocess(comp2, abbreviation_dict).lower()
    comp1 = preprocess(comp1, abbreviation_dict).lower()
    s = SequenceMatcher(None, comp1, comp2)
    return s.ratio()


def new_company_fix(company):
    if company == "ПП Укрросконтрактбуд":
        return "ПП Укрконтрактбуд"
    return company


def manual_abbreviation(company):
    company = company.lower()
    # If this is a one-man company
    if ("фізична" in company) or ("фоп" in company) or ("фо п" in company):
        company = company.replace(" фоп", "")
        company = company.replace(" фо-п", "")
        company = company.replace(" фізична", "")
        company = company.replace("фоп ", "")
        company = company.replace("фо-п ", "")
        company = company.replace("фізична ", "")
        company = ''.join(char for char in company if char not in string.punctuation or char == '.')
        company_words = re.split(r'[ .]', company)
        company_words = [word for word in company_words if word]
        # taking the three last words in split_line
        last_word = company_words[-1]
        second_to_last_word = company_words[-2]
        third_to_last_word = company_words[-3].capitalize()
        # take only the first letter and capitalize it.
        second_to_last_word = second_to_last_word[0].capitalize()
        # take only the first letter and capitalize it.
        last_word = last_word[0].capitalize()
        company = f"ФОП {third_to_last_word} {second_to_last_word}. {last_word}."
        return company
    else:
        company = company.replace("-", " ")
        company = remove_punctuation(company)
        company = replace_multiple_spaces(company)
        # Get the list of keys
        keys_list = list(abbreviation_dict.keys())
        # Sort the keys by the length of the strings, longest first
        sorted_keys = sorted(keys_list, key=len, reverse=True)
        for full_name in sorted_keys:
            if full_name.lower() in company and full_name != '':
                company = company.replace(full_name.lower(), abbreviation_dict[full_name])
        return capitalize_first_letter_companies(company)


def abbreviate_company(company):
    if company == "@":
        return "@"
    threshold = 0.9
    fixed_function_seqmatch = partial(comparison_seqmatch, comp1=company)
    sorted_seqmatch = sorted(companies_list, key=fixed_function_seqmatch, reverse=True)
    if debugger_flag:
        print(f"Seqmatch of {company}:")
        for item in sorted_seqmatch[:5]:
            print(f"Value: {item}, Result: {fixed_function_seqmatch(item)}")
    best_match = sorted_seqmatch[0]
    best_match_score = fixed_function_seqmatch(best_match)
    if best_match_score < threshold:
        return new_company_fix(manual_abbreviation(company))
    else:
        return new_company_fix(best_match)


def find_dog(company_1, company_2):
    list_index = len(already_renamed_list) - 1
    while list_index != -1:
        previous_rename = already_renamed_list[list_index]
        previous_answers = already_made_answers[list_index]
        previous_company_1 = previous_answers[-2]
        previous_company_2 = previous_answers[-1]
        if (company_1 == previous_company_1 and company_2 == previous_company_2) or (company_1 == previous_company_2 and company_2 == previous_company_1):
            if "до дог" in previous_rename:
                previous_dog_number = previous_answers[-4]
                previous_dog_date = previous_answers[-3]
                return previous_dog_number, previous_dog_date
            elif "дог" in previous_rename:
                previous_dog_number = previous_answers[0]
                previous_dog_date = previous_answers[1]
                return previous_dog_number, previous_dog_date
        else:
            return "@", "@"
        list_index = list_index - 1


def company_place(company_1, company_2):
    flag_1 = False
    flag_2 = False
    for company in orgs:
        if company in company_1:
            flag_1 = True
        if company in company_2:
            flag_2 = True
    if flag_1 and flag_2:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_2 = previous_answers[-1]
            if company_1 == previous_company_2:
                return company_2, company_1
            elif company_2 == previous_company_2:
                return company_1, company_2
            else:
                return company_1, company_2
        else:
            return company_1, company_2
    elif flag_1:
        return company_2, company_1
    elif flag_2:
        return company_1, company_2
    else:
        return company_1, company_2


def company_place_ttn(company_1, company_2, company_3):
    flag_1 = False
    flag_2 = False
    flag_3 = False
    for company in orgs:
        if company in company_1:
            flag_1 = True
        if company in company_2:
            flag_2 = True
        if company in company_3:
            flag_3 = True
    if flag_1 and flag_2 and flag_3:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_1 = previous_answers[-2]
            previous_company_2 = previous_answers[-1]
            if company_1 == previous_company_2:
                if company_2 == previous_company_1:
                    return company_2, company_1
                else:
                    return company_3, company_1
            elif company_2 == previous_company_2:
                if company_1 == previous_company_1:
                    return company_1, company_2
                else:
                    return company_3, company_2
            elif company_3 == previous_company_2:
                if company_1 == previous_company_1:
                    return company_1, company_3
                else:
                    return company_2, company_3
            else:
                return company_2, company_3
        else:
            return company_2, company_3
    elif flag_1 and flag_2:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_2 = previous_answers[-1]
            if company_1 == previous_company_2:
                return company_3, company_1
            elif company_2 == previous_company_2:
                return company_3, company_2
            else:
                return company_3, company_2
        else:
            return company_3, company_2
    elif flag_1 and flag_3:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_2 = previous_answers[-1]
            if company_1 == previous_company_2:
                return company_2, company_1
            elif company_3 == previous_company_2:
                return company_2, company_3
            else:
                return company_2, company_3
        else:
            return company_2, company_3
    elif flag_2 and flag_3:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_2 = previous_answers[-1]
            if company_2 == previous_company_2:
                return company_1, company_2
            elif company_3 == previous_company_2:
                return company_1, company_3
            else:
                return company_1, company_2
        else:
            return company_1, company_2
    elif flag_1:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_1 = previous_answers[-2]
            if company_2 == previous_company_1:
                return company_2, company_1
            elif company_3 == previous_company_1:
                return company_3, company_1
            else:
                return company_2, company_1
        else:
            return company_2, company_1
    elif flag_2:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_1 = previous_answers[-2]
            if company_1 == previous_company_1:
                return company_1, company_2
            elif company_3 == previous_company_1:
                return company_3, company_2
            else:
                return company_3, company_2
        else:
            return company_3, company_2
    elif flag_3:
        if len(already_made_answers) != 0:
            previous_answers = already_made_answers[-1]
            previous_company_1 = previous_answers[-2]
            if company_1 == previous_company_1:
                return company_1, company_3
            elif company_2 == previous_company_1:
                return company_2, company_3
            else:
                return company_2, company_3
        else:
            return company_2, company_3
    else:
        return company_2, company_3


def get_new_name(content, filename):
    get_filename_parts = filename.split("_")
    number = get_filename_parts[0]
    file_type = get_filename_parts[1]
    akt_type = ""
    if "акт" in file_type:
        akt_type = get_filename_parts[2]
        if akt_type == "":
            return ""
    if file_type == "ттн":
        processed_content = chat_gpt(content, ttn_prompt, ttn_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 6:
            print("ттн Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[3]
        company_2 = splitted[4]
        company_3 = splitted[5]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        if company_3 == "@":
            company_1, company_2 = company_place(company_1, company_2)
            splitted.pop(5)
        else:
            company_3 = abbreviate_company(company_3)
            if company_1 == company_2:
                company_1, company_2 = company_place(company_1, company_3)
                splitted.pop(4)
            elif company_2 == company_3:
                company_1, company_2 = company_place(company_1, company_2)
                splitted.pop(5)
            elif company_3 == company_1:
                company_1, company_2 = company_place(company_1, company_2)
                splitted.pop(5)
            else:
                company_1_holder, company_2_holder = company_place_ttn(company_1, company_2, company_3)
                if (company_1_holder == company_1 and company_2_holder == company_2) or (company_1_holder == company_2 and company_2_holder == company_1):
                    splitted.pop(5)
                    company_1, company_2 = company_1_holder, company_2_holder
                elif (company_1_holder == company_1 and company_2_holder == company_3) or (company_1_holder == company_3 and company_2_holder == company_1):
                    splitted.pop(4)
                    company_1, company_2 = company_1_holder, company_2_holder
                else:
                    splitted.pop(3)
                    company_1, company_2 = company_1_holder, company_2_holder
        splitted[3] = company_1
        splitted[4] = company_2
        if splitted[2] == "@":
            splitted.pop(2)
            rename = f"ттн № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
            if rename in already_renamed_list:
                splitted[2] = company_2
                splitted[3] = company_1
                rename = f"ттн № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        else:
            rename = f"ттн № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
            if rename in already_renamed_list:
                splitted[3] = company_2
                splitted[4] = company_1
                rename = f"ттн № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "дц":
        processed_content = chat_gpt(content, dx_prompt, dx_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 6:
            print("дц Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[4]
        company_2 = splitted[5]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[4] = company_1
        splitted[5] = company_2
        dog_number = splitted[2]
        if dog_number != "@":
            rename = f"дц № {splitted[0]} на {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[2] = dog_number
            splitted[3] = dog_date
            rename = f"дц № {splitted[0]} на {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        if rename in already_renamed_list:
            splitted[4] = company_2
            splitted[5] = company_1
            rename = f"додаток № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "дов":
        processed_content = chat_gpt(content, dov_prompt, dov_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 4:
            print("дов Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[2]
        company_2 = splitted[3]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[2] = company_1
        splitted[3] = company_2
        rename = f"дов № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        if rename in already_renamed_list:
            splitted[2] = company_2
            splitted[3] = company_1
            rename = f"дов № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "ду":
        processed_content = chat_gpt(content, du_prompt, dod_du_speci_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 6:
            print("ду Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[4]
        company_2 = splitted[5]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[4] = company_1
        splitted[5] = company_2
        dog_number = splitted[2]
        flag_no_date = False
        if dog_number != "@":
            date = splitted[1]
            dog_date = splitted[3]
            if dog_date != "@" and date == "@":
                rename = f"ду № {splitted[0]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
                flag_no_date = True
            else:
                rename = f"ду № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[2] = dog_number
            splitted[3] = dog_date
            rename = f"ду № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        if rename in already_renamed_list:
            if flag_no_date:
                splitted[4] = company_2
                splitted[5] = company_1
                rename = f"ду № {splitted[0]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
            else:
                splitted[4] = company_2
                splitted[5] = company_1
                rename = f"ду № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "пгп":
        processed_content = chat_gpt(content, pgp_prompt, bn_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 4:
            print("пгп Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[2]
        company_2 = splitted[3]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[2] = company_1
        splitted[3] = company_2
        rename = f"пгп № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        if rename in already_renamed_list:
            splitted[2] = company_2
            splitted[3] = company_1
            rename = f"пгп № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "лист":
        return ""

    elif file_type == "дог":
        processed_content = chat_gpt(content, dog_prompt, dog_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 4:
            print("дог Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[2]
        company_2 = splitted[3]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[2] = company_1
        splitted[3] = company_2
        rename = f"дог № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        if rename in already_renamed_list:
            splitted[2] = company_2
            splitted[3] = company_1
            rename = f"дог № {splitted[0]} від {splitted[1]} {splitted[2]} - {splitted[3]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "специфікація":
        processed_content = chat_gpt(content, specification_prompt, dod_du_speci_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 7:
            print("специфікація Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[5]
        company_2 = splitted[6]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[5] = company_1
        splitted[6] = company_2
        dog_number = splitted[3]
        flag_no_date = False
        if dog_number != "@":
            date = splitted[1]
            dog_date = splitted[4]
            if dog_date != "@" and date == "@":
                rename = f"специфікація № {splitted[0]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
                flag_no_date = True
            else:
                rename = f"специфікація № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[3] = dog_number
            splitted[4] = dog_date
            rename = f"специфікація № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        if rename in already_renamed_list:
            if flag_no_date:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"специфікація № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
            else:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"специфікація № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif akt_type == "4":
        processed_content = chat_gpt(content, complicated_akt_prompt, complicated_akt_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 5:
            print("акт приймання виконаних робіт Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[3]
        company_2 = splitted[4]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[3] = company_1
        splitted[4] = company_2
        rename = f"акт № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        if rename in already_renamed_list:
            splitted[3] = company_2
            splitted[4] = company_1
            rename = f"акт № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif akt_type == "1":
        processed_content = chat_gpt(content, akt_prompt, akt_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 7:
            print("акт type 1 Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[5]
        company_2 = splitted[6]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[5] = company_1
        splitted[6] = company_2
        rename = f"{file_type} № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[5]} - {splitted[6]}"
        if rename in already_renamed_list:
            splitted[5] = company_2
            splitted[6] = company_1
            rename = f"{file_type} № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[5]} - {splitted[6]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif akt_type == "2":
        processed_content = chat_gpt(content, akt_prompt, akt_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 7:
            print("акт type 2 Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[5]
        company_2 = splitted[6]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[5] = company_1
        splitted[6] = company_2
        dog_number = splitted[3]
        flag_no_date = False
        if dog_number != "@":
            date = splitted[1]
            dog_date = splitted[4]
            if dog_date != "@" and date == "@":
                rename = f"{file_type} № {splitted[0]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
                flag_no_date = True
            else:
                rename = f"{file_type} № {splitted[0]} від {splitted[1]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[3] = dog_number
            splitted[4] = dog_date
            rename = f"{file_type} № {splitted[0]} від {splitted[1]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        if rename in already_renamed_list:
            if flag_no_date:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"{file_type} № {splitted[0]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
            else:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"{file_type} № {splitted[0]} від {splitted[1]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif akt_type == "3":
        processed_content = chat_gpt(content, akt_prompt, akt_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 7:
            print("акт type 3 Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[5]
        company_2 = splitted[6]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[5] = company_1
        splitted[6] = company_2
        dog_number = splitted[3]
        flag_no_date = False
        if dog_number != "@":
            date = splitted[1]
            dog_date = splitted[4]
            if dog_date != "@" and date == "@":
                rename = f"{file_type} № {splitted[0]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
                flag_no_date = True
            else:
                rename = f"{file_type} № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[3] = dog_number
            splitted[4] = dog_date
            rename = f"{file_type} № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        if rename in already_renamed_list:
            if flag_no_date:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"{file_type} № {splitted[0]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
            else:
                splitted[5] = company_2
                splitted[6] = company_1
                rename = f"{file_type} № {splitted[0]} від {splitted[1]} на {splitted[2]} до дог № {splitted[3]} від {splitted[4]} {splitted[5]} - {splitted[6]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "талон замовника":
        processed_content = chat_gpt(content, talon_prompt, talon_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 3:
            print("талон замовника Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[1]
        company_2 = splitted[2]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[1] = company_1
        splitted[2] = company_2
        pair_1 = f"{splitted[0]} {splitted[1]} {splitted[2]}"
        pair_2 = f"{splitted[0]} {splitted[2]} {splitted[1]}"
        if (pair_1 in talon_dict) or (pair_2 in talon_dict):
            talon_dict[pair_1] = talon_dict[pair_1] + 1
            talon_dict[pair_2] = talon_dict[pair_2] + 1
        else:
            talon_dict[pair_1] = 1
            talon_dict[pair_2] = 1
        talon_number = talon_dict[pair_1]
        rename = f"талон замовника № {talon_number} від {splitted[0]} {splitted[1]} - {splitted[2]}"
        if rename in already_renamed_list:
            splitted[1] = company_2
            splitted[2] = company_1
            rename = f"талон замовника № {talon_number} від {splitted[0]} {splitted[1]} - {splitted[2]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "вн":
        processed_content = chat_gpt(content, bn_prompt, bn_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 5:
            print("вн Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[3]
        company_2 = splitted[4]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[3] = company_1
        splitted[4] = company_2
        rename = f"вн № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        if rename in already_renamed_list:
            splitted[3] = company_2
            splitted[4] = company_1
            rename = f"вн № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "сч":
        processed_content = chat_gpt(content, ch_prompt, ch_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 5:
            print("сч Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[3]
        company_2 = splitted[4]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[3] = company_1
        splitted[4] = company_2
        rename = f"сч № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        if rename in already_renamed_list:
            splitted[3] = company_2
            splitted[4] = company_1
            rename = f"сч № {splitted[0]} від {splitted[1]} на {splitted[2]} {splitted[3]} - {splitted[4]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    elif file_type == "додаток":
        processed_content = chat_gpt(content, dod_prompt, dod_du_speci_model)
        splitted = processed_content.split(" ! ")
        if len(splitted) != 6:
            print("додаток Problem - invalid number of items returned by GPT")
            return ""
        company_1 = splitted[4]
        company_2 = splitted[5]
        company_1 = abbreviate_company(company_1)
        company_2 = abbreviate_company(company_2)
        company_1, company_2 = company_place(company_1, company_2)
        splitted[4] = company_1
        splitted[5] = company_2
        dog_number = splitted[2]
        flag_no_date = False
        if dog_number != "@":
            date = splitted[1]
            dog_date = splitted[3]
            if dog_date != "@" and date == "@":
                rename = f"додаток № {splitted[0]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
                flag_no_date = True
            else:
                rename = f"додаток № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        else:
            dog_number, dog_date = find_dog(company_1, company_2)
            splitted[2] = dog_number
            splitted[3] = dog_date
            rename = f"додаток № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        if rename in already_renamed_list:
            if flag_no_date:
                splitted[4] = company_2
                splitted[5] = company_1
                rename = f"додаток № {splitted[0]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
            else:
                splitted[4] = company_2
                splitted[5] = company_1
                rename = f"додаток № {splitted[0]} від {splitted[1]} до дог № {splitted[2]} від {splitted[3]} {splitted[4]} - {splitted[5]}"
        already_made_answers.append(splitted)
        already_renamed_list.append(rename)
        return rename

    else:
        return ""


def debug_file(input_dir, filename):
    file_path = os.path.join(input_dir, filename)
    with open(file_path, 'r', encoding='utf-8') as file:
        text_content = file.read()
    new_name = get_new_name(text_content, filename)
    print(new_name)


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
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY not set")
    
    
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
    if model == companies_model:
        reply = new_company_fix(reply)
    return reply


def process_txt_files(input_dir, output_dir):
    # Iterate through all files in the input directory
    lst_input_dir = os.listdir(input_dir)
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
            new_name = get_new_name(text_content, filename[:-4])
            if debugger_flag:
                print(new_name)
                continue
            if new_name == "":
                continue
            # Get the corresponding PDF file
            pdf_filename = os.path.splitext(filename)[0] + ".pdf"
            pdf_file_path = os.path.join(output_dir, pdf_filename)

            # Rename the PDF file with the new name from the processed content
            new_pdf_filename = os.path.join(output_dir, new_name + ".pdf")
            os.rename(pdf_file_path, new_pdf_filename)

            print(f"Renamed Document Number: {doc_counter - 1}")


# MAIN
# all prompt paths
ttn_prompt_path = r"PROMPTS\prompt ТТН.txt"
akt_prompt_path = "PROMPTS\prompt АКТ ЗАГАЛЬНИЙ.txt"
complicated_akt_prompt_path = "PROMPTS\prompt АКТ БУДІВЕЛЬНИЙ.txt"
bn_prompt_path = "PROMPTS\prompt ВН.txt"
ch_prompt_path = "PROMPTS\prompt СЧ.txt"
dog_prompt_path = "PROMPTS\prompt ДОГ.txt"
dx_prompt_path = "PROMPTS\prompt ДЦ.txt"  # Aka Detze
dov_prompt_path = "PROMPTS\prompt ДОВ.txt"
pgp_prompt_path = "PROMPTS\prompt ПГП.txt"
talon_prompt_path = "PROMPTS\prompt ТАЛОН ЗАМОВНИКА.txt"
dod_prompt_path = "PROMPTS\prompt ДОДАТОК.txt"
du_prompt_path = "PROMPTS\prompt ДУ.txt"
specification_prompt_path = "PROMPTS\prompt СПЕЦИФІКАЦІЯ.txt"
companies_prompt_path = "PROMPTS\prompt COMPANY.txt"

# Read prompt file and replace newline characters
ttn_prompt = read_file_and_replace_newline(ttn_prompt_path)
akt_prompt = read_file_and_replace_newline(akt_prompt_path)
complicated_akt_prompt = read_file_and_replace_newline(complicated_akt_prompt_path)
bn_prompt = read_file_and_replace_newline(bn_prompt_path)
ch_prompt = read_file_and_replace_newline(ch_prompt_path)
dog_prompt = read_file_and_replace_newline(dog_prompt_path)
dx_prompt = read_file_and_replace_newline(dx_prompt_path)  # Aka Detze
dov_prompt = read_file_and_replace_newline(dov_prompt_path)
pgp_prompt = read_file_and_replace_newline(pgp_prompt_path)
talon_prompt = read_file_and_replace_newline(talon_prompt_path)
dod_prompt = read_file_and_replace_newline(dod_prompt_path)
du_prompt = read_file_and_replace_newline(du_prompt_path)
specification_prompt = read_file_and_replace_newline(specification_prompt_path)
companies_prompt = read_file_and_replace_newline(companies_prompt_path)

# All fine-tuned models
ttn_model = "ft:gpt-4o-mini-2024-07-18:personal:ttnmini2:A1znDIcW"
akt_model = "ft:gpt-4o-mini-2024-07-18:personal:actovemini1:A3oRPu7w"
complicated_akt_model = "ft:gpt-4o-mini-2024-07-18:personal:actconmini1:A1KBID4U"
bn_model = "ft:gpt-4o-mini-2024-07-18:personal:bhmini1:A0pvu57p"
ch_model = "ft:gpt-4o-mini-2024-07-18:personal:cxmini3:A5YSSGp7"
dog_model = "ft:gpt-4o-mini-2024-07-18:personal:dogmini1:A4SpIoFw"
dx_model = "ft:gpt-4o-mini-2024-07-18:personal:dzmini1:A0qaTgxE"  # Aka Detze
dov_model = "ft:gpt-4o-mini-2024-07-18:personal:dovmini1:A4T97zbZ"
talon_model = "ft:gpt-4o-mini-2024-07-18:personal:tzmini1:A0xoGhNs"
dod_du_speci_model = "ft:gpt-4o-mini-2024-07-18:personal:dod-du-specmini1:A4Ruo7xI"
companies_model = "ft:gpt-4o-mini-2024-07-18:personal:companiesmini1:A4rV2hOi"

# list of already renamed documents
already_renamed_list = []
already_made_answers = []

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)  # Use folder where the exe is
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Example usage — now relative to the project folder
input_directory = os.path.join(BASE_DIR, "input")   # input folder next to this script
output_directory = os.path.join(BASE_DIR, "output") # output folder next to this script

# Global variables
talon_dict = {}

# Load the databases of companies and database of acronyms — also relative
database_path = os.path.join(BASE_DIR, "COMPANIES", "database.txt")
database_acr = os.path.join(BASE_DIR, "COMPANIES", "database_acronym_WIP.txt")

with open(database_path, 'r', encoding='utf-8') as file:
    content_database = file.read()
with open(database_acr, 'r', encoding='utf-8') as file:
    content_acr = file.read()
entries = content_acr.split("\n")
manual_acronym_list = [entry.split(" : ")[0] for entry in entries]
abbreviation_dict = dict()
for entry in entries:
    pair = entry.split(" : ")
    value = pair[0]
    key = pair[1]
    abbreviation_dict[key] = value
companies_list = content_database.split("\n")


debugger_flag = False


def run_DEBUG():
    global debugger_flag
    command = input("Insert a command (1 - run normally, 0 - enter debug mode): ")
    if command == "1":
        # Apply the function to process the text files
        process_txt_files(input_directory, output_directory)
    elif command == "0":
        debugger_flag = True
        debug_command = input("Insert a file name (without .txt) to debug a file *OR* press ENTER to debug all files: ")
        if debug_command == "":
            process_txt_files(input_directory, output_directory)
        else:
            debug_file(input_directory, debug_command + ".txt")
    else:
        print("Invalid command: " + command)


def run_AIRNAME_file(debug_flag):
    # Initialization
    global debugger_flag
    debugger_flag = debug_flag
    process_txt_files(input_directory, output_directory)


if __name__ == "__main__":
    run_DEBUG()
