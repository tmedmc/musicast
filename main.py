#!/usr/bin/env python3
"""
Musicast is a music cast system for local network
started 23.11.2026
"""
import datetime
import os, os.path
import time
import subprocess, threading
import random
import socket
import hashlib
from nicegui import Event, app, ui
from catlogger import CatLogger
from catconfig import CatConfig
from catlang import CatLang
from flags import Flags


class DataBase:
    def __init__(self, path: str = ''):
        self._path = os.path.join(path, 'database.db')
        self._data = []
        # TODO check base and create if not exists

    def get_path(self):
        return self._path

    def set_path(self, path: str) -> bool:  # set new database path
        #check valid
        if os.path.exists(os.path.split(path)[0]):
            #set
            self._path = path
            return True
        else:
            return False

    def move(self,path):
        old = self._path
        self._path = os.path.join(path, 'database.db')
        os.rename(old, self._path)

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

    def write(self, uid: int, keys: tuple, vals: tuple): # TESTME uid=-1 add new
        cnt = self.count()
        if uid in range(0, cnt): # if exists entry
            for i in range(0, len(keys)):
                self._data[uid][keys[i]] = vals[i]
        else: # if add new
            self._data.append(dict())
            for i in range(0, len(keys)):
                self._data[cnt][keys[i]] = vals[i]

    def read(self, uid: int, key: str) -> str:
        val = ''
        if uid in range(0, self.count()):
            val = self._data[uid].get(key, '')
        return val

    def read_line(self, uid: int):
        tmp = f'#{uid}'
        for k in self._data[uid].keys():
            tmp += f' {k}={self._data[uid].get(k, '')}'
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
                while raw != '':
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


class GUI: # template from https://github.com/zauberzeug/nicegui/blob/main/examples/threaded_nicegui/main.py
    """
    Encapsulates NiceGUI in a separate thread with Event-based communication.
    This pattern is useful for any scenario where the main thread needs to remain available for other work.
    """
    def __init__(self) -> None:
        # broadcast data to all clients currently visiting self.root
        self.track_path = Event[str]()
        self.stats = Event[str]()
        self.filter = Event[str]()
        self.thread = threading.Thread
        self.scan = Event[str]()
        self.scan_error = Event[str]()

    def start(self) -> None: # Start the NiceGUI server in a separate thread
        started = threading.Event()
        app.on_startup(started.set)
        self.thread = threading.Thread(target=lambda: ui.run(self.root, host=ip_local, port=int(port_web), title=app_name,
                                                        reload=False, show=False, show_welcome_message=False), daemon=True)
        self.thread.start()
        if not started.wait(timeout=3.0):  # wait for the server to start
            raise RuntimeError('NiceGUI did not start within 3 seconds.')

    def root(self) -> None: # Create the UI for each new visitor

        def go_next():
            log.debug('GUI go_next')
            global track
            flag.to_cast('next')
            track['playd'] = -1

        def go_exit():
            log.debug('GUI go_exit')
            flag.to_all('exit')
            ui.notify(txt.get('Shutdown') + ' ' + app_name)

        def go_like():
            log.debug('GUI go_like')
            global track
            if track['liked'] == 1:
                ui.notify(txt.get('Already liked'))
            else:
                track['liked'] = 1
                but_like.set_background_color('red')
                but_dis.set_background_color('grey')

        def go_dis():
            log.debug('GUI go_dis')
            global track
            if track['liked'] == -1:
                ui.notify(txt.get('Already disliked'))
            else:
                track['liked'] = -1
                but_like.set_background_color('grey')
                but_dis.set_background_color('red')

        def go_save():
            log.debug('GUI go_save')
            flag.to_main('need_save')

        def go_color():
            #585#dfd:basic #494be9: green, 84ebad: uv, e73ecc: ora, 778fc6: pillar
            col_name = set_col.value
            match col_name:
                case 'basic':
                    pri = f'#{colcode[0].split('-')[0]}'
                    sec = f'#{colcode[0].split('-')[1]}'
                    config.set('colors', str(0))
                case 'uv':
                    pri = f'#{colcode[1].split('-')[0]}'
                    sec = f'#{colcode[1].split('-')[1]}'
                    config.set('colors', str(1))
                case 'ora':
                    pri = f'#{colcode[2].split('-')[0]}'
                    sec = f'#{colcode[2].split('-')[1]}'
                    config.set('colors', str(2))
                case 'grin':
                    pri = f'#{colcode[3].split('-')[0]}'
                    sec = f'#{colcode[3].split('-')[1]}'
                    config.set('colors', str(3))
                case 'pillar':
                    pri = f'#{colcode[4].split('-')[0]}'
                    sec = f'#{colcode[4].split('-')[1]}'
                    config.set('colors', str(4))
            ui.colors(primary=pri, secondary=sec)


        def go_save_settings():
            global scan_permission_error
            log.debug('GUI go_save_settings')
            tmp = set_music_path.value
            if tmp != config.get('music_path'):
                if os.path.exists(tmp):
                    config.set('music_path', set_music_path.value)
                    scan_permission_error = False
                    flag.to_scan('reset')
                    log.info(f'Path to music changed to {tmp}')
                else:
                    ui.notify(txt.get('Wrong path'), type='negative')
            config.set('lang', set_lang.value)
            txt.select(config.get('lang'))
            go_color()
            config.save()
            ui.navigate.reload()
            ui.notify(txt.get('Settings applied and saved'))

        def go_save_tags():  # load tags from form to var
            global track
            track['tags'] = list2str(edit_tags.value)

        def go_load_tags():  # load tags in form
            t = str2list(track['tags'])
            edit_tags.set_value(t)

        def go_refresh():
            t = track['path']
            web_path.set_text(t)
            t = f'{os.path.split(t)[1]}'
            t = t[:-4]  # fixme cut extension
            #t = f'{track['n']}. {t}'
            web_display.set_text(t)
            # set likes
            but_like.set_text(db.read(track['n'], 'like'))
            if track['liked'] == 1:
                but_like.set_background_color('red')
            else:
                but_like.set_background_color('grey')
            but_dis.set_text(db.read(track['n'], 'dis'))
            if track['liked'] == -1:
                but_dis.set_background_color('red')
            else:
                but_dis.set_background_color('grey')
            # set plays
            but_play.set_text(db.read(track['n'], 'play'))
            but_skip.set_text(db.read(track['n'], 'skip'))
            #
            #if flag.gui('refresh', True):
            go_load_tags()
            #todo card_area.set_text
            #tabdb_stats.set_text(self.stats)

        def go_filter_note():
            tmp = apply_filter(playlist_filter)
            if tmp == [-1]:
                web_filter_note.set_text(f'{txt.get('Filtered')}: 0/{db.count()} ')
            else:
                web_filter_note.set_text(f'{txt.get('Filtered')}: {len(tmp)}/{db.count()} ')

        def go_filter():
            global playlist_filter
            playlist_filter = web_filter.value
            config.set('filter', playlist_filter)
            go_filter_note()


        ui.colors(primary='#'+colcode[int(config.get('colors'))].split('-')[0], secondary='#'+colcode[int(config.get('colors'))].split('-')[1]) #585 #dfd
        with ui.header(elevated=True):
            with ui.row(align_items='center').classes('w-full'):
                ui.image('src/logo_s.png').props('fit=scale-down').classes('w-9 h-9')
                ui.label(app_name).classes('text-h4')
                ui.space()
                with ui.button(icon='menu'):
                    with ui.menu() as menu:
                        ui.menu_item(txt.get('Save db'), go_save)
                        ui.separator()
                        ui.menu_item(txt.get('Shutdown'), go_exit)

        with ui.tabs().classes('w-full') as tabs:
            tab_play = ui.tab(txt.get('Playlist'))
            tab_edit = ui.tab(txt.get('Edit'))
            tab_set = ui.tab(txt.get('Settings'))
            tab_info = ui.tab(txt.get('Info'))

        with (ui.tab_panels(tabs, value=tab_set).classes('w-full')):
            # tab playlist
            with ui.tab_panel(tab_play):
                ui.label(txt.get('Playlist'))
                web_filter = ui.select(options=['', 'no-dis', 'no-play-skip', 'no-skip'], value=playlist_filter,
                                       with_input=True, new_value_mode='add-unique', on_change=go_filter).classes('w-full').props('outlined clearable')
                web_filter_note = ui.label('')
                go_filter_note()

            # tab edit
            with ui.tab_panel(tab_edit):
                ui.label(txt.get('Edit'))
                edit_tags = ui.select(options=all_tags, value=str2list(track['tags']), with_input=True, on_change=go_save_tags,
                                      new_value_mode='add-unique', multiple=True).classes('w-full').props('use-chips outlined')

            # tab settings
            with ui.tab_panel(tab_set):
                ui.label(txt.get('Settings'))
                set_music_path = ui.input(label=txt.get('Path to music'), value=config.get('music_path', app_path)
                                          ).classes('w-full').props('outlined')
                with ui.row().classes('w-full'):
                    ui.label(txt.get('Scan music progress'))
                    set_error = ui.label(txt.get('Permission error in some paths!')).classes('text-negative')
                set_scan = ui.linear_progress(value=scan_progress, size='20px', show_value=False).classes('w-full')
                set_lang = ui.select(label=txt.get('Language'), options=['English', 'Русский'], value=config.get('lang')
                                     ).classes('w-full').props('outlined')
                #set_col = ui.input(label=txt.get('Colors'), value=config.get('col1')[1:]+config.get('col2')[1:]).classes('w-full').props('outlined')
                set_col = ui.select(label=txt.get('Colors'), options=colors, value=colors[int(config.get('colors'))]
                                    ).classes('w-full').props('outlined')
                ui.button(text=txt.get('Apply'), on_click=go_save_settings)

            # tab info
            with ui.tab_panel(tab_info):
                ui.label(txt.get('About'))
                ui.label(f'{app_name} {app_version}').classes('text-h6')
                ui.markdown('''
                > my pet-project
                > 
                > music cast system for local network with web interface
                > 
                > @tmedmc
                > 
                > started 23.11.2026
                ''')

        with ui.footer(fixed=True, elevated=True).classes('bg-secondary'):
            web_display = ui.button('...').classes('p-3 w-full text-h6').props('')#.disable()
            web_path = ui.label('').classes('text-gray-500')
            with ui.row().classes('w-full'):
                with ui.button_group().props(''):
                    but_like = ui.button(text='0', icon='favorite', color='grey', on_click=go_like)
                    but_dis = ui.button(text='0', icon='heart_broken', color='grey', on_click=go_dis)
                ui.space()
                with ui.button_group().props(''):
                    but_play = ui.button(text='0', icon='play_arrow').disable()
                    but_skip = ui.button(text='0', icon='fast_forward', on_click=go_next)
        self.filter.subscribe(web_filter.set_value)
        self.scan.subscribe(set_scan.set_value)
        self.track_path.subscribe(lambda: go_refresh())
        self.scan_error.subscribe(set_error.set_text)


def get_local_ip(): # aishit from https://sky.pro/wiki/media/poluchenie-lokalnogo-ip-adresa-na-python/
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception as e:
        ip = '127.0.0.1'
        log.error(f'error getting local ip: {e}')
    finally:
        s.close()
    return ip

def str2list(s: str|None) -> list:  # string format tags convert to list
    if s is not None:
        lst = s.split(' ')
        if len(lst) < 1:
            lst = []
        return lst
    else:
        return []

def list2str(lst: list) -> str:  # list format tags convert to string
    if len(lst) < 1:
        s = ' '
    else:
        s = ' '.join(lst)
    return s

def total_data():
    tmp = f'total tracks: {db.count()}, '
    tpe = db.get_key('like')
    tl = 0
    for i in tpe:
        tl += int(i)
    tpe = db.get_key('dis')
    td = 0
    for i in tpe:
        td += int(i)
    tmp += f'total likes/dislikes: {tl}/{td}, '
    tpe = db.get_key('play')
    tp = 0
    for i in tpe:
        tp += int(i)
    tpe = db.get_key('skip')
    ts = 0
    for i in tpe:
        ts += int(i)
    tmp += f'total played/skipped: {tp}/{ts}'
    return tmp

def apply_filter(filtre: str) -> list:
    tmp = list()
    if filtre is None:
        fil = ''
    else:
        fil = str(filtre)
    if len(fil) > 1:
        for i in range(0, db.count()):
            match fil:
                case 'no-dis':
                    if db.read(i, 'dis') in ['', '0']:
                        tmp.append(i)
                case 'no-play-skip':
                    if db.read(i, 'play') in ['', '0']:
                        if db.read(i, 'skip') in ['', '0']:
                            tmp.append(i)
                case 'no-skip':
                    if db.read(i, 'skip') in ['', '0']:
                        tmp.append(i)
                case _:
                    if db.read_line(i).find(fil) != -1:
                        tmp.append(i)
    else:
        tmp = []
        for i in range(0, db.count()):
            tmp.append(i)
    if len(tmp) == 0:
        tmp = [-1]
    return tmp

def next_track() -> dict: # TODO no-allow-same-track
    n = random.choice(apply_filter(playlist_filter))
    path = db.read(n, 'path')
    if path == '':
        n = 0
    log.info(f'next_track #{n}: {path}')
    return {'n': n, 'path': path, 'tags': db.read(n, 'tags'), 'playd': 0, 'liked': 0}

# lazy scan (detect duplicates, hash, add_date) +scan progress
def scan_process():  # scan dir process
    log.debug(f'SCAN thread start')
    global scan_progress
    scan_list = []

    def scan_dir(path: str):  # scan directories recursively
        if flag.scan('reset'):
            return
        global scan_permission_error
        nonlocal scan_list
        try:
            for name in os.listdir(path):
                if os.path.isfile(os.path.join(path, name)):
                    if name.endswith('.mp3'):
                        scan_list.append(os.path.join(path, name))
                elif os.path.isdir(os.path.join(path, name)):
                    scan_dir(os.path.join(path, name))
        except PermissionError as e:
            scan_permission_error = True
            log.info(f'SCAN Permission denied at {path}')

    # aishit
    def get_file_hash(path: str) -> str:
        with open(path, "rb") as f:
            return hashlib.file_digest(f, 'sha256').hexdigest()

    while not flag.scan('exit'):
        # scan paths to scan_list: list
        scan_list = []
        scan_dir(config.get('music_path', os.path.join(app_path, 'music')))
        scan_count = len(scan_list) + 1
        if flag.scan('exit'):
            return
        else:
            time.sleep(1)
        # push to DB
        scan_progress = 0.0
        i = 0  # item
        ch = False  # changes
        for f_path in scan_list:
            if flag.scan('reset'):
                continue
            f_hash = get_file_hash(f_path)
            if db.exists('hash', f_hash):
                uid = db.find('hash', f_hash)
                if not os.path.exists(db.read(uid, 'path')):  # if path in db not exists
                    db.write(uid, ('path',), (f_path,))  # refresh path to exists
                    ch = True
            else:  # hash not exists
                if db.exists('path', f_path):
                    uid = db.find('path', f_path)
                    db.write(uid, ('hash',), (f_hash,))  # refresh hash to exists path
                else:
                    f_date = datetime.datetime.now()
                    db.write(-1, ('path', 'hash', 'add_date'), (f_path, f_hash, f_date))  # new item
                ch = True
            if flag.scan('exit'):
                return
            else:
                if ch:
                    flag.to_main('need_save')
                ch = False
                i += 1
                scan_progress = i / scan_count
                time.sleep(1)
        scan_progress = 1.0
        if flag.scan('reset', True):
            log.debug('SCAN was reset')
        else:
            log.debug(f'SCAN iteration done, db count = {db.count()}')
        time.sleep(1)


def cast_process():
    log.debug(f'CAST thread start')
    global track
    while not flag.cast('exit'):
        while track['path'] == '' or flag.main('next_track'):
            if flag.cast('exit'):
                return
            time.sleep(1)
        cast_path = track['path']
        cmd = ['ffmpeg', '-re', '-vn', '-stream_loop', '-0', '-i', cast_path, '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', '-listen', '1', url_cast]
        log.debug(f'CAST cmd: {' '.join(cmd)}')
        try:
            sub = subprocess.Popen(args=cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while sub.poll() is None and not flag.cast('next', True) and not flag.cast('exit'):
                time.sleep(1)  # main delay while track cast
            log.debug(f'CAST play end')
            if track['playd'] == 0:
                track['playd'] = 1
            flag.to_main('next_track')
            try:
                sub.terminate()  # change on .kill ?
            except Exception as e:
                log.warning(f'CAST error on terminate subprocess {e}')
        except Exception as e:
            log.warning(f'CAST error on create subprocess {e}')

''' GLOBAL '''
app_name = 'Musicats'
app_version = 'v1.9'
app_path = os.getcwd()
data_path = os.path.join(app_path, 'data')  # FIXME for docker
# TESTME os.mkdir(data_path)
scan_progress = 0.0
scan_permission_error = False

config = CatConfig(data_path)  # 'loglevel', 'music_path', 'lang', 'filter', 'port_cast', 'port_web'
config.load()
log = CatLogger(path=data_path, level=int(config.get('loglevel', '3')))
txt = CatLang(app_path)
txt.load()
txt.select(config.get('lang', 'English'))
db = DataBase(data_path)
track = {'n': 0, 'path': '', 'tags': '', 'playd': 0, 'liked': 0}
colors = ['basic', 'uv', 'ora', 'grin', 'pillar']
colcode = ['585-dfd', '84e-bad', 'e73-ecc', '494-be9', '778-fc6']
config.get('colors', '0')
flag = Flags()
flag.to_main('next_track')
playlist_filter = config.get('filter', '')
ip_local = "0.0.0.0"  # get_local_ip()
port_cast = config.get('port_cast', '8901')
port_web = config.get('port_web', '8080')
url_cast = f'http://{ip_local}:{port_cast}'
url_web = f'http://{ip_local}:{port_web}'

''' BEGIN '''
log.info(f'{app_name} started cast on {url_cast}, web interface on {url_web}')
if db.load():
    all_tags = db.get_tags()
else:
    all_tags = []
log.debug(f'all_tags: {all_tags}')

thr_scan = threading.Thread(target=scan_process)
thr_scan.start()

thr_cast = threading.Thread(target=cast_process)
thr_cast.start()

thr_gui = GUI()
thr_gui.start()

while True:  # main loop

    if flag.main('next_track'):  # select next track
        c = False  # changes
        # add playd
        match track['playd']:
            case 1:
                db.inc(track['n'], 'play')
                c = True
            case -1:
                db.inc(track['n'], 'skip')
                c = True
        # add liked
        match track['liked']:
            case 1:
                db.inc(track['n'], 'like')
                c = True
            case -1:
                db.inc(track['n'], 'dis')
                c = True
        # add tags
        db.write(track['n'], ('tags',), (track['tags'],))
        #
        if c:
            db.save()  # save db if changes
        track = next_track()
        flag.to_gui('refresh')
        if track['path'] != '':  # reset flag if path founded
            flag.main('next_track', True)
        else:
            time.sleep(1)

    # emits to GUI thread
    thr_gui.track_path.emit(track['path'])
    thr_gui.stats.emit(total_data())
    thr_gui.filter.emit(playlist_filter)
    thr_gui.scan.emit(str(scan_progress))
    if scan_permission_error:
        thr_gui.scan_error.emit(txt.get('Permission error in some paths!'))
    else:
        thr_gui.scan_error.emit('')
    #
    if flag.main('need_save', True):
        if db.save():
            log.info('database saved to file')
        else:
            log.error('error save database to file')
        all_tags = db.get_tags()
        config.save()
        txt.save()
    time.sleep(1)
    if flag.main('exit'):
        log.info('exit program, waiting threads')
        while thr_scan.is_alive() or thr_cast.is_alive():
            time.sleep(1)
        os._exit(0)