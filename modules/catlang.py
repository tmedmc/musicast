"""
language class for Musicast
"""
import os

class CatLang:
    def __init__(self, path: str = ''):
        self.path = os.path.join(path, 'src/language.inf') # path to config file
        self.words = dict() # english=russian
        self.mode = 'English'
        # check file
        if not os.path.isfile(self.path):
            self.save() # create if not exists

    def select(self, lang: str = 'English' or 'Русский'):
        if lang == 'English':
            self.mode = 'English'
        else:
            self.mode = 'Русский'

    def get(self, word: str) -> str:
        if self.mode == 'English':
            if self.words.get(word, '') == '':
                self.words[word] = '?'
            return word
        else:
            tmp = self.words.get(word, '')
            if tmp in ['', '?']:
                self.words[word] = '?'
                return word
            else:
                return tmp

    def save(self):  # save to file
        with open(self.path, 'w', encoding='utf-8') as f:
            with open(self.path, 'w', encoding='utf-8') as f:
                for key in self.words.keys():
                    f.writelines(f'{key} = {self.words[key]} \n')

    def load(self):  # load from file
        self.words.clear()
        with open(self.path, 'r', encoding='utf-8') as f:
            tmp = f.readline()
            while tmp != '':
                tmp = tmp.strip()
                k = tmp.split('=')[0]
                v = tmp.split('=')[1]
                self.words[k.strip()] = v.strip()
                tmp = f.readline()