
# Musicast
music cast service with web interface for local network

## Quick start with Docker
``` bash
apt install docker.io docker-compose
nano compose.yaml
```
``` yaml 
services:
  musicast:
    image: tmedmc/musicast:v1.9
    container_name: musicast
    restart: unless-stopped
    ports:
      - '8080:8080' 
      - '8901:8901'
    volumes:
      - /music:/musicast/music:ro
      - /data:/musicast/data
```
``` bash
docker-compose up -d
```
## Connect to web interface

## Connect to cast
