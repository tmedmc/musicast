#!/usr/bin/env python3
"""
Musicast is a music cast system for local network
started 23.11.2026
"""

import os
import os.path as pth # TODO remove pth
import time
import subprocess
import random
import catlogger
import socket
import threading
from nicegui import Event, app, ui

app_name = 'catCast'
app_version = 'v1.2'
app_path = os.getcwd()
playlist = []
track_path = ''
log = catlogger.CatLogger(3)
flag_next = False

def get_local_ip(): # aishit from https://sky.pro/wiki/media/poluchenie-lokalnogo-ip-adresa-na-python/
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception as e:
        ip = '127.0.0.1'
        log.log(f'error getting local ip: {e}', 1)
    finally:
        s.close()
    return ip

listen_ip = get_local_ip()
listen_port = '8901'
listen_url = f'http://{listen_ip}:{listen_port}'
# aishit end


class GUI: # aishit from https://github.com/zauberzeug/nicegui/blob/main/examples/threaded_nicegui/main.py
    """
    Encapsulates NiceGUI in a separate thread with Event-based communication.
    This pattern is useful for any scenario where the main thread needs to remain available for other work.
    """
    def __init__(self) -> None:
        self.message = Event[str]()  # broadcast data to all clients currently visiting self.root
        self.track = Event[str]()

    def start(self) -> None:
        """Start the NiceGUI server in a separate thread."""
        started = threading.Event()
        app.on_startup(started.set)
        thread = threading.Thread(target=lambda: ui.run(self.root, reload=False), daemon=True)
        thread.start()
        if not started.wait(timeout=3.0):  # wait for the server to start
            raise RuntimeError('NiceGUI did not start within 3 seconds.')

    @staticmethod
    def go_next() -> None:
        global flag_next
        flag_next = True

    def root(self) -> None:
        """Create the UI for each new visitor."""
        ui.colors(primary='#585', secondary='#dfd')
        with ui.header():
            with ui.row(align_items='center'):
                ui.image('logo_s.png').props('fit=scale-down').classes('w-12 h-12')
                ui.label(app_name).classes('text-h4')
        with ui.row().classes('w-full'):
            with ui.card().classes('w-140 bg-secondary'):
                web_track = ui.input(label='now play:', placeholder='waiting data..').classes('w-full').props('outlined')
                web_path = ui.label('waiting data..').classes('text-gray-500')
                with ui.row().classes('w-full'): # TODO move inside card
                    ui.button('play').disable()
                    ui.button('next', on_click=self.go_next)
                    ui.space()
                    ui.button(text='0', icon='favorite', color='pink').disable()
                    ui.button(text='ban', icon='close', color='red').disable()
        self.message.subscribe(web_path.set_text)
        self.track.subscribe(web_track.set_value)
# aishit end


def scan_music(path: str): # scan current folder recursively
    global playlist
    for i in os.listdir(path):
        if pth.isfile(pth.join(path, i)):
            if i.endswith('.mp3'):
                playlist.append(pth.join(path, i))
        elif pth.isdir(pth.join(path, i)):
            scan_music(pth.join(path, i))

# BEGIN
log.log(f'{app_name} started cast on {listen_url}')
log.log(f'web interface on {listen_ip}:8080')
scan_music(app_path)
log.log(f'added music files: {len(playlist)}', 3)
#queue_index = QueueIndex(random.randint(0, len(playlist)-1))

def musicast():
    global track_path, flag_next
    while True:
        track_path = random.choice(playlist) #get current from playlist
        log.log(f'play {track_path}', 3)
        cmd = ['ffmpeg', '-re', '-vn', '-stream_loop', '-0', '-i', track_path, '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', '-listen', '1', listen_url]
        log.log(f'cmd: {cmd}', 4)
        time.sleep(1) # TODO remove for quick next?
        try:
            sub= subprocess.Popen(args=cmd)
        except Exception as e:
            log.log(f'some error on create subprocess {e}', 1)
        while sub.poll() is None and not flag_next:
            time.sleep(1) # main delay
        try:
            sub.terminate() # TODO change on .kill ?
        except Exception as e:
            log.log(f'some error on terminate subprocess {e}', 1)
        finally:
            flag_next = False

gui = GUI()
gui.start()

thr1 = threading.Thread(target=musicast).start()

while True:
    gui.message.emit(track_path)
    gui.track.emit(os.path.split(track_path)[1])
    time.sleep(2)