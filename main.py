#!/usr/bin/env python3
"""
Musicast is a music cast system for local network
started 23.11.2026
"""
import os, os.path
import time, datetime
import subprocess, threading
import random
import socket
from nicegui import Event, app, ui


class CatLogger: # CatLogger v11 from 04.12.2026
    """
    CatLogger yet another logger
    """
    def __init__(self, path: str = 'log.log', level: int = 3, to_print: bool = True, to_file: bool = True):
        self.path = path
        self.mode = (to_print, to_file) # (print, file)
        self.lol = level # Levels Of Logging: -1-disable, 0-none/reset/firstline, 1-err, 2-warn, 3-info, 4-debug
        # shrink log
        try:
            if os.path.getsize(self.path) > 1024 ** 2:
                self._reset()
        except FileNotFoundError:
            pass
        # first line
        if self.lol > -1:
            self._log('', 0)

    def _log(self, message: str, level: int = 3): # level 0-reset, 1-err, 2-warn, 3-info, 4-debug
        if level <= self.lol:
            text = datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S ') # timestamp
            match level:
                case 0: # first line
                    text += 'log by CatLogger started'
                case 1:
                    text += '[ERR] '
                case 2:
                    text += '[WARN] '
                case 3:
                    text += '[INFO] '
                case 4:
                    text += '[DEBUG] '
            text += message
            if self.mode[0]:
                print(text)
            if self.mode[1]:
                with open(self.path, 'a') as f:
                    f.write(text + '\n')

    def debug(self, message: str):
        self._log(message, 4)

    def info(self, message: str):
        self._log(message, 3)

    def warning(self, message: str):
        self._log(message, 2)

    def error(self, message: str):
        self._log(message, 1)

    def _reset(self): # reset log file
        os.rename(self.path, 'old' + self.path)
        self._log('', 0)
#
log = CatLogger(level=4)


class DataBase:
    def __init__(self, path: str = 'database.db'):
        self.path = path
        self._data = []
        # TODO check base and create if not exists

    def count(self) -> int:
        return len(self._data)

    def exists(self, key: str, val: str) -> bool:
        for item in self._data:
            if item.get(key) == val:
                return True
        return False

    def write(self, uid: int, keys: tuple, vals: tuple): # TESTME uid=-1 add new
        cnt = self.count()
        if uid in range(0, cnt): # if exists entry
            for i in range(0, len(keys)):
                self._data[uid][keys[i]] = vals[i]
        else: # if add new
            self._data.append(dict())
            for i in range(0, len(keys)):
                self._data[cnt][keys[i]] = vals[i]

    def read(self, uid: int, keys: tuple) -> list: # TESTME
        vals = list()
        if uid in range(0, self.count()):
            for key in keys:
                vals.append(self._data[uid].get(key, ''))
        else:
            vals = ['']
        return vals

    def read_line(self, uid: int):
        tmp = f'#{uid}'
        for k in self._data[uid].keys():
            tmp += f' {k}={self._data[uid].get(k, '')}'
        return tmp

    def inc(self, uid: int, key: str, val: int = 1): # increment or decrement int value (default +1)
        d = self._data[uid].get(key, '')
        if d != '':
            d = int(d)
        else:
            d = 0
        self._data[uid][key] = d + val

    def get_key(self, key: str) -> list: # get list of values from db where key=key
        l1 = []
        for i in self._data:
            if i.get(key):
                l1.append(i[key])
        return l1

    def get_tags(self) -> list: # get all tags from db
        tgs = list()
        for i in self._data:
            if i.get('tags'):
                for j in i['tags'].split(' '):
                    if j not in tgs:
                        tgs.append(j)
        return tgs

    def save(self): # save db to file
        if self.count() > 0:
            with open(self.path, 'w') as f:
                log.info(f'DB save to file..')
                for i in self._data:
                    raw = ''
                    for k in i.keys():
                        raw += f'{k}={i[k]};' # TODO refactoring for faster process
                    raw = raw[:-1] + '\n'
                    f.writelines(raw)
                log.debug(f'DB saved complete')
        else:
            log.debug(f'DB no data for save to file')

    def load(self): # load db from file
        if os.path.isfile(self.path):
            with open(self.path, 'r') as f:
                log.info(f'DB load from file..')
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
                log.debug(f'DB load complete, loaded {self.count()} items')
        else:
            log.info(f'DB file not exists')
#
db = DataBase()


class GUI: # template from https://github.com/zauberzeug/nicegui/blob/main/examples/threaded_nicegui/main.py
    """
    Encapsulates NiceGUI in a separate thread with Event-based communication.
    This pattern is useful for any scenario where the main thread needs to remain available for other work.
    """
    def __init__(self) -> None:
        # broadcast data to all clients currently visiting self.root
        self.track_path = Event[str]()
        self.track = ''
        self.tab_data = Event[str]()
        self.likes = Event[str]()
        self.dislikes = Event[str]()
        self.tags = Event[str]()
        self.filter = Event[str]()

    def start(self) -> None: # Start the NiceGUI server in a separate thread
        started = threading.Event()
        app.on_startup(started.set)
        thread = threading.Thread(target=lambda: ui.run(self.root, host=ip_local, port=int(port_web), title=app_name,
                                                        reload=False, show=False, show_welcome_message=False), daemon=True)
        thread.start()
        if not started.wait(timeout=3.0):  # wait for the server to start
            raise RuntimeError('NiceGUI did not start within 3 seconds.')

    def root(self) -> None: # Create the UI for each new visitor

        def go_next():
            log.debug('GUI go_next')
            global flag
            flag['next'] = True
            flag['add_skip'] = True

        def go_exit():
            log.debug('GUI go_exit')
            global flag
            flag['exit'] = True
            ui.notify(f'Shutdown {app_name} ')

        def go_like():
            log.debug('GUI go_like')
            global flag
            if flag['liked']:
                ui.notify('already liked')
            else:
                flag['like'] = True

        def go_dis():
            log.debug('GUI go_dis')
            global flag
            if flag['liked']:
                ui.notify('already liked')
            else:
                flag['dis'] = True

        def go_save():
            log.debug('GUI go_save')
            db.save()

        def go_tags():
            global flag
            flag['tags'] = list2str(web_tags.value)
            log.debug(f'GUI go_tags {flag["tags"]}')

        def go_load_tags():
            global flag
            if flag['new_tags']:
                tg = db.read(int(track['n']), ('tags',))[0]
                web_tags.set_value(str2list(tg))
                log.debug(f'tags loaded: {str2list(tg)}')
                flag['new_tags'] = False

        def go_set_track_name():
            t = f'{str(os.path.split(track['path'])[1])}'
            t = t[:-4] #fixme
            #t = f'{track['n']}. {t}'
            web_track.set_text(t)
            pl = db.read(int(track['n']), ('play',))[0]
            if pl == '':
                pl = '0'
            sk = db.read(int(track['n']), ('skip',))[0]
            if sk == '':
                sk = '0'
            but_play.set_text(pl)
            but_skip.set_text(sk)

        def go_filter_note():
            tmp = apply_filter(playlist_filter)
            if tmp == [-1]:
                web_filter_note.set_text(f'filtered: 0/{db.count()} ')
            else:
                web_filter_note.set_text(f'filtered: {len(tmp)}/{db.count()} ')

        def go_filter():
            global playlist_filter
            playlist_filter = web_filter.value
            go_filter_note()

        ui.colors(primary='#585', secondary='#dfd', accent='#975')
        with ui.header(elevated=True):
            with ui.row(align_items='center').classes('w-full'):
                ui.image('logo_s.png').props('fit=scale-down').classes('w-9 h-9')
                ui.label(app_name).classes('text-h4')
                ui.space()
                with ui.button(icon='menu'):
                    with ui.menu() as menu:
                        ui.menu_item('Save data', go_save)
                        ui.separator()
                        ui.menu_item('Shutdown', go_exit)

        with ui.row().classes('w-full'):
            # card filtre
            with ui.card().classes('w-130 bg-secondary'):
                ui.chip('Filter', icon='filter_alt')
                web_filter = ui.select(options=['', 'no-dis', 'no-play', 'no-skip'], value=playlist_filter,
                                       with_input=True, new_value_mode='add-unique', on_change=go_filter).classes('w-full').props('outlined clearable')
                web_filter_note = ui.label('')
                go_filter_note()
            # card cast
            with ui.card().classes('w-130 bg-secondary'):
                ui.chip('Casting', icon='rss_feed')
                #web_track = ui.input(label='now play:', placeholder='waiting data..').classes('w-full').props('outlined')
                # with ui.element().classes('w-full border').props(''):
                #     web_track = ui.label(text='').classes('text-h6 m-3')
                web_track = ui.button('').classes('p-3 w-full text-h6').props('outlined').disable()
                web_path = ui.label('').classes('text-gray-500')
                with ui.row().classes('w-full'):
                    with ui.button_group().props(''):
                        but_like = ui.button(text='0', icon='favorite', color='red', on_click=go_like)
                        but_dis = ui.button(text='0', icon='heart_broken', color='grey', on_click=go_dis)
                    ui.space()
                    with ui.button_group().props(''):
                        but_play = ui.button(text='0', icon='play_arrow').disable()
                        but_skip = ui.button(text='0', icon='fast_forward', on_click=go_next)
            # card tags
            with ui.card().classes('w-130 bg-secondary'):
                ui.chip('Tags', icon='tag')
                web_tags = ui.select(options=all_tags, value=str2list(db.read(int(track['n']), ('tags',))[0]), with_input=True, new_value_mode='add-unique',
                                     multiple=True).classes('w-full').props('use-chips outlined')
                ui.button('save', on_click=go_tags)
            # card database
            with ui.card().classes('w-130 bg-secondary'):
                ui.chip('Database', icon='data_array')
                #card_area = ui.textarea('').classes('w-full h-full').props('outlined no-border').disable()
                card_area = ui.label('').classes('w-full h-full')
        self.track_path.subscribe(web_path.set_text)
        self.tab_data.subscribe(card_area.set_text)
        self.likes.subscribe(but_like.set_text)
        self.dislikes.subscribe(but_dis.set_text)
        self.tags.subscribe(lambda: go_load_tags())
        self.filter.subscribe(web_filter.set_value)
        self.track_path.subscribe(lambda: go_set_track_name())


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

def col_code(strin: str) -> str:
    tmp = '#'
    code = 0
    for i in strin:
        code += ord(i)
    code = code % 999
    tmp += str(code)
    log.debug(f'col code: {tmp} = 111 + {code}')
    return tmp

def str2list(s: str|None) -> list:
    if s is not None:
        lst = s.split(' ')
        if len(lst) < 1:
            lst = []
        return lst
    else:
        return []

def list2str(lst: list) -> str:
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
                    if str(db.read(i, ('dis',))[0]) in ['', '0']:
                        tmp.append(i)
                case 'no-play':
                    if str(db.read(i, ('play',))[0]) in ['', '0']:
                        tmp.append(i)
                case 'no-skip':
                    if str(db.read(i, ('skip',))[0]) in ['', '0']:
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
    tmp = db.read(n, ('path',))
    if len(tmp) > 0:
        path = str(tmp[0])
    else:
        path = ''
        n = 0
    log.info(f'next_track #{n}: {path}')
    return {'n': str(n), 'path': path}


def scan_process(): # scan dir process
    log.debug(f'SCAN thread start')
    global flag
    scan_list = []
    first = (db.count() == 0)
    log.debug(f'SCAN first: {first} ')
    if not first:
        flag['next_track'] = True

    def scan_delay(delay: int = 1):
        nonlocal first
        if not first:
            if flag['exit']:
                return
            time.sleep(delay)

    def scan_dir(path: str):  # scan directories recursively
        nonlocal scan_list
        for name in os.listdir(path):
            if os.path.isfile(os.path.join(path, name)):
                if name.endswith('.mp3'):
                    scan_list.append(os.path.join(path, name))
            elif os.path.isdir(os.path.join(path, name)):
                scan_dir(os.path.join(path, name))

    while flag['scan'] and not flag['exit']:
        #scan to scan_list
        scan_list = []
        scan_dir(app_path)
        scan_delay(3)
        #push to DB
        for pth in scan_list:
            scan_delay(3)
            if not db.exists('path', pth): # TODO check hash
                db.write(-1, ('path',), (pth,))
                flag['need_save'] = True
        log.debug(f'SCAN process end, db count = {db.count()}')
        if first:
            flag['next_track'] = True
            first = False
        else:
            scan_delay(3)
        time.sleep(1)


def cast_process():
    log.debug(f'CAST thread start')
    global flag, track
    while not flag['exit']:
        while track['path'] == '' or flag['next_track']:
            if flag['exit']:
                return
            time.sleep(1)
        cast_path = track['path']
        cmd = ['ffmpeg', '-re', '-vn', '-stream_loop', '-0', '-i', cast_path, '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', '-listen', '1', url_cast]
        log.debug(f'CAST cmd: {' '.join(cmd)}')
        try:
            sub = subprocess.Popen(args=cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            while sub.poll() is None and not flag['next'] and not flag['exit']:
                time.sleep(1)  # main delay while track cast
            log.debug(f'CAST play end')
            flag['add_play'] = True
            flag['next'] = False
            flag['next_track'] = True
            try:
                sub.terminate()  # TESTME changed on .kill ? sub.terminate()
            except Exception as e:
                log.warning(f'CAST error on terminate subprocess {e}')
        except Exception as e:
            log.warning(f'CAST error on create subprocess {e}')

# GLOBAL
app_name = 'Musicats'
app_version = 'v1.6'
app_path = os.getcwd()
track = {'n': '0', 'path': ''}
flag = {'new_tags': False, 'tags': '', 'need_save': False, 'scan': True, 'next': False, 'next_track': False, 'add_skip': False, 'add_play': False,
        'liked': False, 'like': False, 'dis': False, 'exit': False}
playlist_filter = ''
ip_local = get_local_ip()
port_cast = '8901'
port_web = '8080'
url_cast = f'http://{ip_local}:{port_cast}'
url_web = f'http://{ip_local}:{port_web}'

# BEGIN
log.info(f'{app_name} started cast on {url_cast}, web interface on {url_web}')
# scan_music(app_path)
# log.info(f'added music files: {len(playlist)}')
db.load()
all_tags = db.get_tags()
log.debug(f'all_tags: {all_tags}')

thr_scan = threading.Thread(target=scan_process)
thr_scan.start()

thr_cast = threading.Thread(target=cast_process)
thr_cast.start()

thr_gui = GUI()
thr_gui.start()

while True: # main loop
    if not flag['liked']: # reacts
        if flag['like']:
            db.inc(int(track['n']), 'like')
            flag['like'] = False
        if flag['dis']:
            db.inc(int(track['n']), 'dis')
            flag['dis'] = False
        flag['liked'] = True
    if flag['tags'] != '': # write tags
        db.write(int(track['n']), ('tags',), (flag['tags'],))
        flag['tags'] = ''

    if flag['next_track']: # select next track
        # add played/skipped
        if flag['add_skip']:
            db.inc(int(track['n']), 'skip')
        elif flag['add_play']:
            db.inc(int(track['n']), 'play')
        flag['add_skip'] = False
        flag['add_play'] = False
        #
        track = next_track()
        flag['liked'] = False
        flag['new_tags'] = True
        flag['next_track'] = False
        # save if it need
        if flag['need_save']: #save db
            db.save()
            flag['need_save'] = False
    # emits to GUI thread
    tg = db.read(int(track['n']), ('tags',))[0]
    thr_gui.tags.emit(tg.split(' '))
    thr_gui.track_path.emit(track['path'])
    thr_gui.likes.emit(db.read(int(track['n']), ('like',))[0])
    thr_gui.dislikes.emit(db.read(int(track['n']), ('dis',))[0])
    thr_gui.tab_data.emit(total_data())
    thr_gui.filter.emit(playlist_filter)
    time.sleep(1)
    if flag['exit']:
        log.debug('exit program, waiting threads')
        while thr_scan.is_alive() or thr_cast.is_alive():
            time.sleep(1)
        os._exit(0)