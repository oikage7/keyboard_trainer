from collections import defaultdict
import time

import ctypes

from fast_help import match, calculate_speed, read_from_json, send_to_json,\
                  get_text_from_chosen_file
from kivy_interface import KeyboardTrainApp, Keyboard



class KeyboardTrainer():
    def __init__(self):
        self.app = KeyboardTrainApp(self)
        self.app.run()
        self.keyboardInput = None


    def new_input(self, instance):
        insertedText = self.app.TextInputWidget.text
        if len(insertedText) == 0:
            return

        self.keyboardInput = Input_text(insertedText, self.app, self.end_input)
        self.app.char_for_input(self.keyboardInput, insertedText)

    def end_input(self, textLen, totalClicks, inputTime, wrongLetters):
        nowSpeed = calculate_speed(textLen, inputTime)
        nowMistakes = abs(totalClicks - textLen)

        data = read_from_json()
        if 'totalClicks' in data and data['totalClicks'] != 0:
            data['averageSpeed'] *= data['totalClicks']
            data['averageSpeed'] += totalClicks * nowSpeed
            data['totalClicks'] += totalClicks
            data['averageSpeed'] /= data['totalClicks']
            newWrongLetters = defaultdict(int)
            for letter in data['wrongLetters']:
                newWrongLetters[letter] = data['wrongLetters'][letter]
            for letter in wrongLetters:
                newWrongLetters[letter] += wrongLetters[letter]
            data['wrongLetters'] = newWrongLetters
        else:
            data['averageSpeed'] = nowSpeed
            data['totalClicks'] = totalClicks
            data['wrongLetters'] = wrongLetters
        send_to_json(data)

        self.keyboardInput = None
        self.app.end_menu(nowSpeed, nowMistakes, data['averageSpeed'])

    def interupt(self, instance):
        self.keyboardInput.interupt()

    def reset(self, instance):
        send_to_json({})
        self.end_input(0, 0, 10, {})

    def load_text_for_input(self, instance):
        text = get_text_from_chosen_file()
        if not text is None:
            self.app.insert_text(text)

class Input_text:
    letterNumber = 0
    startTime = 0
    totalClicks = 0
    needToUnbind = False
    wrongLetters = defaultdict(int)



    def __init__(self, text, app, endFunc):
        self.text = text
        self.app = app
        self.endFunc = endFunc
        self.listener = Keyboard(self.onKeyDown)

    def get_current_typing_speed(self):
        if self.startTime == 0:
            return 0

        current_time = time.time()
        elapsed_time = current_time - self.startTime

        if elapsed_time == 0:
            return 0

        current_speed = self.letterNumber / elapsed_time
        return current_speed

    def get_current_mistakes(self):
        current_mistakes = abs(self.totalClicks - self.letterNumber)
        return current_mistakes

    def is_english_layout(self):
        # Получаем текущий язык ввода для потока
        hkl = ctypes.windll.user32.GetKeyboardLayout(0)

        # Проверяем, что текущий язык - английский (0x0409 - это код английской раскладки)
        return hkl & 0xFFFF == 0x0409
    def onKeyDown(self, keycode, text, modifiers):

        if self.needToUnbind or not self.is_english_layout():
            return True

        if self.needToUnbind:
            return True

        if self.startTime == 0:
            self.startTime = time.time()

        if keycode[1] == 'enter':
            text = '\n'
        if keycode[1] == 'tab':
            text = '\t'

        if len(keycode[1]) == 1 or keycode[1] == 'spacebar' or\
           keycode[1] == 'tab' or keycode[1] == 'enter':
            self.totalClicks += 1

        #
        # is_english_layout = self.is_english_layout()
        if match(text, self.text[self.letterNumber], modifiers): # is_english_layout):
            self.letterNumber += 1
            self.app.change_char(self.letterNumber, self.text)
        else:
            self.wrongLetters[self.text[self.letterNumber]] += 1




        if len(self.text) == self.letterNumber:
            self.endInput()
            return True
        return False

    # def is_english_layout(self):
    #     lang, _ = locale.getdefaultlocale()
    #     return lang.startswith('en')
    #
    # def is_russian_layout(self):
    #     lang, _ = locale.getdefaultlocale()
    #     return lang.startswith('ru')
    def interupt(self):
        self.needToUnbind = True
        self.endInput()

    def endInput(self):
        endTime = time.time()
        self.endFunc(self.letterNumber, self.totalClicks,
                     endTime - self.startTime, self.wrongLetters)
