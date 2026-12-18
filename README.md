
## Musicast is a music cast system with web interface for local network
started 23.11.2026


``` yaml 
services:
  musicast:
    image: tmedmc/musicast:v1.9
    container_name: musicast
    restart: unless-stopped
    environment:
      - TZ=Asia/Yekaterinburg
    ports:
      - '8080:8080'
      - '8901:8901'
    volumes:
      - /music:/musicast/music:ro
      - /data:/musicast/data
```

## 

+ play music thru ffmpeg
+ set track queue
### [release v1.0] on 23.11.2026

+ add queue
+ add catlogger
### [release v1.1]

+ own files scan
+ getting correct local ip
+ queue removed
+ add web interface
+ add skip to next
### [release v1.2] at 06.12.2026

+ edit web interface
+ icon
+ make README.md
+ use native python logger
+ shutdown button
### [release v1.3] on 07.12.2026

+ return on catLogger
+ database class
+ new scan, endless scan, detect duplicates
+ database card
### [release v1.4] on 09.12.2026

+ database save to file
+ add likes/dislikes, played/skipped counters
+ card-database -> DB statistics
+ fix unlimited likes
### [release v1.5] on 10.12.2026

+ add save/shutdown to menu
+ add tags
+ add filter
+ fix scan thread (too long not first)
### [release v1.6] on 12.12.2026

+ fixed reset filtre and tags on refresh page
+ fixed played+skipped in same time
+ save db on select next track
+ correct ui
### [released v1.7] on 13.12.2026

+ fixed reacts
+ flags class
+ change like-dislike
+ config.ini
+ tabbed interface
+ settings tab (music paths, scan mode, language)
+ language eng/rus
### [released v1.8] on 14.12.2026

+ fix save filter
+ fix next_track
+ extend filter 'no-play'
+ fix edit tags, remove button save
+ fix lang
+ lazy scan (detect duplicates, hash, add_date) +scan progress
+ fix permission denied
### [released v1.9] on 15.12.2026
 
+ add docker
+ add colors select
+ fix tags
+ fix docker deploy


- extend filter with multiplie and "!"
- add scan endless mode toggle
- add ports to sets
- issue: not closed cast thread hold port
- detect not-exists in next_track process → delete path, but only path
- detect duplicates -> merge in older
- issue: sometime slow start (from scan?) = solved?
- add statistics 
(total files, base file size, total played, skipped, liked, disliked, total tags, unique tags, uptime)
- add restart
- track class
- add playlist history 3-5
- add playlist goto
- use https
- convert tags/filter to lowcase
- EXIFs ?
- add more formats
- add current uptime/total
- Docker
- auth+users
- rename track file