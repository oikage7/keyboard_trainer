import json
import easygui


from keys_for_program import e2E, e2r, e2R


MAX_SPEED = 1000
STAT_FILE_NAME = 'stat.json'
BACKGROUND_COLOR = (52, 164, 161, 1)

def match(key, target, mod):
    if key == target:
        return True
    if key not in e2E:
        return False

    if ('shift' in mod) ^ ('capslock' in mod):
        return target in (e2R[key], e2E[key])
    return target in (key, e2r[key])


# def match(key, target, mod, is_english_layout):
#     # Если ключ соответствует цели, возвращаем True
#     if key == target:
#         return True
#
#     # Если ключ не соответствует ни одному из известных мэпингов, возвращаем False
#     if key not in e2E and key not in e2R:
#         return False
#
#     # Если включен shift или capslock, но не оба одновременно
#     if ('shift' in mod) ^ ('capslock' in mod):
#         # Для английской раскладки
#         if is_english_layout:
#             return target in (e2E.get(key, ""), e2E.get(key.lower(), "").upper())
#         # Для русской раскладки
#         else:
#             return target in (e2R.get(key, ""), e2R.get(key.lower(), "").upper())
#
#     # Если shift и capslock не активны, или активны оба
#     # Проверка на соответствие маленькой и большой буквы
#     if is_english_layout:
#         return target in (key, key.upper())
#     else:
#         return target in (e2R.get(key, key), e2R.get(key, key).upper())


# def match(key, target, mod, is_russian_layout):
#     if key == target:
#         return True
#     if key not in e2E:
#         return False
#
#     if ('shift' in mod) ^ ('capslock' in mod):
#         if is_russian_layout:
#             return target in (e2R[key], e2r[key])
#         else:
#             return target in (e2R[key], e2E[key])
#     if is_russian_layout:
#         return target in (key, e2r[key])
#     else:
#         return target in (key, e2E[key])



def calculate_speed(lettersNumber, time):
    return 60 * lettersNumber / time


def read_from_json():
    file = open(STAT_FILE_NAME, 'r')
    data = json.load(file)
    file.close()
    return data


def send_to_json(data):
    file = open(STAT_FILE_NAME, 'w')
    json.dump(data, file)
    file.close()


def form_speed(speed):
    if speed < MAX_SPEED:
        return str(round(speed, 1))
    return '>' + str(MAX_SPEED)




def get_text_from_chosen_file():
    file_name = easygui.fileopenbox()
    if file_name is None:
        return None
    file = open(file_name, 'r', encoding='utf-8')
    text = file.read()

    file.close()
    return text

def get_textfrom_lessons(nameFile):
    file = open(nameFile, 'r', encoding='utf-8')
    text = file.read()
    file.close()
    return text



def most_miss_buttons():
    data = read_from_json()
    if 'wrongLetters' in data:
        mp = [(-c, l) for (l, c) in data['wrongLetters'].items()]
        mp.sort()
        return ' '.join([str(x[1]) for x in mp][:5])
    return 'No statistics yet'

