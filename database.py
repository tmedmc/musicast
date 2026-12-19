import os


class DataBase:
    """
    Database class for Musicast
    """
    def __init__(self, path: str = ''):
        self._path = os.path.join(path, 'database.db')
        self._data = []
        # TODO check base and create if not exists

    def __str__(self):
        return f'#{self.count()} {self._data[self.count()-1]}'

    def count(self) -> int:
        return len(self._data)

    def exists(self, key: str, val: str) -> bool:
        for item in self._data:
            if item.get(key) == val:
                return True
        return False

    def find(self, key: str, val: str) -> int:
        l = self.count()
        for i in range(0, l):
            if self._data[i].get(key) == val:
                return i
        return -1

    def filter(self, filtre: str) -> list:
        filtre = filtre.strip()
        if filtre == '':
            tmp = list(range(0, self.count()))
        else:
            tmp = list()
            #print(f'filter = {filtre}')
            for word in filtre.split(' '):
                if len(word) > 0:
                    if word[0] == '!':
                        word = word[1:]
                        #print(f'exclude word = {word}')
                        exclude = True
                    else:
                        exclude = False
                    for i in range(0, self.count()):
                        match word:
                            case 'no-tags':
                                if self.read(i, 'tags') in ['', '0']:
                                    tmp.append(i)
                            case 'no-dis':
                                if self.read(i, 'dis') in ['', '0']:
                                    tmp.append(i)
                            case 'no-play-skip':
                                if self.read(i, 'play') in ['', '0']:
                                    if self.read(i, 'skip') in ['', '0']:
                                        tmp.append(i)
                            case 'no-skip':
                                if self.read(i, 'skip') in ['', '0']:
                                    tmp.append(i)
                            case _:
                                if self.read_line(i).find(word) != -1:  # if found
                                    if exclude:
                                        if i in tmp:
                                            tmp.remove(i)
                                    else:  # include mode
                                        if i not in tmp:
                                            tmp.append(i)

        if len(tmp) == 0:  # if no one filtered, return [-1]
            tmp = [-1]
        else:
            tmp.sort()
        return tmp

    def write(self, uid: int, keys: tuple, vals: tuple): # uid=-1 its no track position and skip, uid>=db.count -> add new
        cnt = self.count()
        if uid in range(0, cnt): # if exists entry
            for i in range(0, len(keys)):
                self._data[uid][keys[i]] = str(vals[i]).strip()
        elif uid != -1: # if add new
            self._data.append(dict())
            for i in range(0, len(keys)-1):
                self._data[cnt][keys[i]] = str(vals[i]).strip()

    def read(self, uid: int, key: str) -> str:
        val = ''
        if uid in range(0, self.count()):
            val = self._data[uid].get(key, '')
        return val

    def read_line(self, uid: int):
        tmp = ''
        for k in self._data[uid].keys():
            tmp += ' ' + str(self._data[uid][k])
        return tmp

    def inc(self, uid: int, key: str, val: int = 1):  # increment or decrement int value (default +1)
        d = self._data[uid].get(key, '')
        if d != '':
            d = int(d)
        else:
            d = 0
        self._data[uid][key] = d + val

    def get_key(self, key: str) -> list:  # get list of values from db where key=key
        l1 = []
        for i in self._data:
            if i.get(key):
                l1.append(i[key])
        return l1

    def get_tags(self) -> list:  # get all tags from db
        tgs = list()
        for i in self._data:
            if i.get('tags'):
                for j in i['tags'].split(' '):
                    if j not in tgs:
                        tgs.append(j)
        tgs.sort()
        return tgs

    def save(self) -> bool:  # save db to file
        if self.count() > 0 and self._path != '':
            with open(self._path, 'w') as f:
                for i in self._data:
                    raw = ''
                    for k in i.keys():
                        raw = raw + str(k) + '=' + str(i[k]) + ';'
                    raw = raw[:-1] + '\n'
                    f.writelines(raw)
                return True
        else:
            return False

    def load(self) -> bool:  # load db from file
        if os.path.isfile(self._path):
            with open(self._path, 'r') as f:
                cnt = 0
                self._data = []
                raw = f.readline()
                raw = raw.strip()
                while len(raw) > 3:
                    raw = raw.split(';')
                    self._data.append(dict())
                    for kw in raw:
                        if len(kw) > 1:
                            self._data[cnt][kw.split('=')[0]] = kw.split('=')[1]
                    cnt += 1
                    raw = f.readline()
                    raw = raw.strip()
                return True
        else:
            return False
