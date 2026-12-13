"""
another config by cat
v09 from 05.12.2026 (need test)
"""
import os

class CatConfig:
    def __init__(self, path: str = os.path.join(os.getcwd(), 'config.ini'), title:str = ''):
        self.path = path # path to config file
        self.title = title # first line in config file
        self.config = dict() # config dictionary
        # check file
        if not os.path.isfile(self.path):
            self.save() # create if not exists

    def set(self, key: str, value: str):
        self.config[key] = value

    def get(self, key: str, default: str = '') -> str:  # get value of key
        tmp = self.config.get(key, '')
        if tmp == '':
            if default != '':
                self.config[key] = default
            return default
        else:
            return tmp

    def save(self): # TESTME save config to file
        # TODO first line with title
        with open(self.path, 'w', encoding='utf-8') as f:
            for key in self.config.keys():
                f.writelines(f'{key} = {self.config[key]} \n')

    def load(self): # TESTME load config from file
        self.config.clear()
        with open(self.path, 'r', encoding='utf-8') as f:
            tmp = f.readline()
            while tmp != '':
                tmp = tmp.strip()
                tmp = tmp.replace(' ', '')
                self.config[tmp.split('=')[0]] = tmp.split('=')[1]
                tmp = f.readline()