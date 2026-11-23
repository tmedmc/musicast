#Musicast is a music cast system for local network
#started 23.11.2026

'''
+play music thru ffmpeg
+set track queue
release v1.0
+add queue
+add catlogger
release v1.1
+own files scan
+getting correct local ip

-add web interface
-daemon
-database
-endless scan
-add auto install ffmpeg
'''

import os
import subprocess
import random
import catlogger
import time
import os.path as pth
import socket

app_name = 'Musicast v1.1'
pwd_path = os.getcwd()
playlist_path = 'play.m3u'
playlist = []
log = catlogger.CatLogger(4)

def get_local_ip(): # from https://sky.pro/wiki/media/poluchenie-lokalnogo-ip-adresa-na-python/
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

listen_ip = get_local_ip()
listen_port = '8901'
listen_url = f'http://{listen_ip}:{listen_port}'

class QueueIndex:
    def __init__(self, init: int):
        self.queue = [0, init]

    def set(self, num: int):
        self.queue.append(num)
        if len(self.queue) > 3:
            self.queue.pop(0)
            #log.log(f'queue is {self.queue}', 4)

    def get(self, n: int = 0): # -1-prev, 0-current, 1-next
        match n:
            case -1:
                return self.queue[0]
            case 0:
                return self.queue[1]
            case 1:
                return self.queue[2]
            case _:
                return -1
#class QueueIndex

def scan_music(path: str): # scan current folder recursively
    global playlist
    for i in os.listdir(path):
        if pth.isfile(pth.join(path, i)):
            if i.endswith('.mp3'):
                playlist.append(pth.join(path, i))
        elif pth.isdir(pth.join(path, i)):
            scan_music(pth.join(path, i))

def scan_playlist(path: str): # scan *.m3u
    log.log(f'start scan playlist {path}', 3)
    tmp = list()
    with open(path, 'r') as f:
        for line in f:
            if not line[0] in ['\r', '\n', ' ', '#']: # if isfile(f'"{line}"'): - not work
                tmp.append(line.strip()) # ..and cut \n
    log.log(f'files added: {len(tmp)}', 3)
    return tmp

# BEGIN

log.log(f'{app_name} started on {listen_url}')
scan_music(pwd_path)
log.log(f'added music files: {len(playlist)}', 3)
queue_index = QueueIndex(random.randint(0, len(playlist)-1))

while True:
    queue_index.set(random.randint(0, len(playlist)-1)) #set random to next
    trek_path = playlist[queue_index.get()] #get current from queue
    log.log(f'play #{queue_index.get()}: {trek_path}', 3)
    time.sleep(1)
    try:
        thread = subprocess.run(
            args=['ffmpeg', '-re', '-vn', '-stream_loop', '-0', '-i', trek_path, '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', '-listen', '1', listen_url],
            capture_output=True
        )
    except subprocess.CalledProcessError:
        log.log(f'subprocess error on #{queue_index.get()}: {playlist[queue_index.get()]}, file removed from queue', 2)
        playlist.pop(queue_index.get())