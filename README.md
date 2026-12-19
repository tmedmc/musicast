
# Musicast
Music cast service with web interface for local music storage in home network  

<img width="164" height="320" alt="screenshot110" src="https://github.com/user-attachments/assets/3d584aec-94a7-44aa-90da-fb5b75dc63fb" />  

## Quick start with Docker
on Debian-like
``` bash
apt install docker.io docker-compose
nano compose.yaml
```
copy-paste this:
``` yaml 
services:
  musicast:
    image: tmedmc/musicast:v1.10
    container_name: musicast
    restart: unless-stopped
    ports:
      - '8080:8080'
      - '8901:8901'
    volumes:
      - /music:/musicast/music:ro
      - /data:/musicast/data
```
change "/music" to your music folder (also "/" work, but too slow)

ctrl+s, ctrl+x
``` bash
docker-compose up -d
```
## Connect to web interface
- Open web-browser and go to "your_server_ip:8080"

## Connect to cast
- Open music player with support for internet radio, i.e. AIMP, VLC
- create new playlist and add URL "httр://your_server_ip:8901"
- Enable repeat mode

## QA
Q: why music tracks quick changes and no play?    
A: wrong paths in db after change path to music or problems with permissions

## What's new
- v1.10 - toggle endless scan, rework filter
- v1.9 - deploy in docker ,endless lazy scan music folder
- v1.8 - new tabbed interface, config.ini
- v1.6 - added tags and filter
