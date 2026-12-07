#!/usr/bin/env python3
"""
Musicast is a music cast system for local network
started 23.11.2026
"""

import os
import os.path
import time
import subprocess
import random
import logging
import socket
import threading
from nicegui import Event, app, ui

app_name = 'catCast'
app_version = 'v1.3'
app_path = os.getcwd()
playlist = []
track_path = ''
flag_next = False
flag_exit = False

# Critical Error Warning Info Debug
log = logging.getLogger('default')
log.setLevel(logging.DEBUG)
# настройка обработчика и форматировщика для logger2
handler2 = logging.FileHandler('log.log', mode='w')
formatter2 = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
handler2.setFormatter(formatter2)
log.addHandler(handler2)
#log.basicConfig(level=log.INFO, filename='log.log',filemode='w', format='%(asctime)s [%(levelname)s] %(message)s')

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

ip_local = get_local_ip()
port_cast = '8901'
port_web = '8080'
listen_url = f'http://{ip_local}:{port_cast}'


class GUI: # template from https://github.com/zauberzeug/nicegui/blob/main/examples/threaded_nicegui/main.py
    # Encapsulates NiceGUI in a separate thread with Event-based communication.
    # This pattern is useful for any scenario where the main thread needs to remain available for other work.
    def __init__(self) -> None:
        self.message = Event[str]()  # broadcast data to all clients currently visiting self.root
        self.track = Event[str]()

    def start(self) -> None: # Start the NiceGUI server in a separate thread
        started = threading.Event()
        app.on_startup(started.set)
        thread = threading.Thread(target=lambda: ui.run(self.root, title=app_name, reload=False), daemon=True)
        thread.start()
        if not started.wait(timeout=3.0):  # wait for the server to start
            raise RuntimeError('NiceGUI did not start within 3 seconds.')

    @staticmethod
    def go_next() -> None:
        global flag_next
        flag_next = True

    @staticmethod
    def go_exit() -> None:
        global flag_exit
        flag_exit = True

    def root(self) -> None: # Create the UI for each new visitor
        ui.colors(primary='#585', secondary='#dfd')
        with ui.header():
            with ui.row(align_items='center').classes('w-full'):
                ui.image('logo_s.png').props('fit=scale-down').classes('w-12 h-12')
                ui.label(app_name).classes('text-h4')
                ui.space()
                ui.button(icon='close', on_click=self.go_exit)
        with ui.row().classes('w-full'):
            with ui.card().classes('w-140 bg-secondary'):
                web_track = ui.input(label='now play:', placeholder='waiting data..').classes('w-full').props('outlined')
                web_path = ui.label('waiting data..').classes('text-gray-500')
                with ui.row().classes('w-full'):
                    ui.button('play').disable()
                    ui.button('next', on_click=self.go_next)
                    ui.space()
                    ui.button(text='0', icon='favorite', color='pink').disable()
                    ui.button(text='ban', icon='close', color='red').disable()
        self.message.subscribe(web_path.set_text)
        self.track.subscribe(web_track.set_value)


def scan_music(path: str): # scan current folder recursively
    global playlist
    for i in os.listdir(path):
        if os.path.isfile(os.path.join(path, i)):
            if i.endswith('.mp3'):
                playlist.append(os.path.join(path, i))
        elif os.path.isdir(os.path.join(path, i)):
            scan_music(os.path.join(path, i))

def musicast():
    global track_path, flag_next
    while not flag_exit:
        track_path = random.choice(playlist) #get current from playlist
        log.info(f'play {track_path}')
        cmd = ['ffmpeg', '-re', '-vn', '-stream_loop', '-0', '-i', track_path, '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', '-listen', '1', listen_url]
        log.debug(f'cmd: {''.join(cmd)}')
        try:
            sub = subprocess.Popen(args=cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            log.warning(f'some error on create subprocess {e}')
        while sub.poll() is None and not flag_next and not flag_exit:
            time.sleep(1) # main delay while track cast
        try:
            sub.terminate() # TESTME changed on .kill ? sub.terminate()
        except Exception as e:
            log.warning(f'some error on terminate subprocess {e}')
        finally:
            log.info(f'next button pressed')
            flag_next = False

# BEGIN
log.info(f'{app_name} started cast on {listen_url}, web interface on http://{ip_local}:{port_web}')
print(f'{app_name} started cast on {listen_url}, web interface on http://{ip_local}:{port_web}')
scan_music(app_path)
log.info(f'added music files: {len(playlist)}')

gui = GUI()
gui.start()

thr1 = threading.Thread(target=musicast)
thr1.start()

while True: # main loop
    gui.message.emit(track_path)
    gui.track.emit(os.path.split(track_path)[1])
    time.sleep(1)
    if flag_exit:
        log.info('program exit by button')
        time.sleep(3)
        os._exit(0)