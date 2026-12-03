#gui version
#started 30.11.2026

from nicegui import app, ui
import os
import random
import time

app_name = "Musicast ui"
pwd_path = os.getcwd()
#pwd_path = os.path.dirname(pwd_path)
playlist = []

def go_next():
    global play_path
    play_path = random.choice(playlist)
    if_play.set_source(play_path)
    if_play.play()
    time.sleep(2)
    if_name.set_text(str(os.path.split(play_path)[1]))
    if_full.set_content(play_path)

def go_stop():
    if_play.pause()
    if_play.seek(0)
    if_play.set_source('')

def go_like():
    pass

def scan_music(path: str): # scan current folder recursively
    global playlist
    for i in os.listdir(path):
        if os.path.isfile(os.path.join(path, i)):
            if i.endswith('.mp3'):
                playlist.append(os.path.join(path, i))
        elif os.path.isdir(os.path.join(path, i)):
            scan_music(os.path.join(path, i))

def go_scan():
    global playlist
    playlist = []
    app.add_media_files(if_path.value, if_path.value)
    scan_music(if_path.value)
    if_size.set_text(f'playlist size: {len(playlist)}')
    ui.notify('scan completed!')
    go_next()

scan_music(pwd_path)
play_path = random.choice(playlist)

with ui.header():
    ui.markdown(f'### **{app_name}**')

with ui.row().classes('w-full'):
    if_path = ui.input(label='Path to music', value='/mnt/datahdd/music').classes('w-120')
    ui.button(text='Scan', on_click=go_scan)

with ui.card().classes('w-full'):
    if_name = ui.label(text=str(os.path.split(play_path)[1])).classes('text-h5')
    if_full = ui.markdown(play_path)
    if_play = ui.audio(src=play_path, controls=True).classes('w-full')
    if_play.on('play', go_next)
    if_play.on('ended', go_next)
    with ui.row():
        but_stop = ui.button(icon='stop', on_click=go_stop)
        but_next = ui.button(icon='skip_next', on_click=go_next)
        but_like = ui.button(text='0', icon='favorite', color='red', on_click=go_like).disable()

with ui.card().classes('w-full'):
    if_size = ui.label()

ui.run(title=app_name)