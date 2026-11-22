# Practice 09 — Pygame

Install: `py -3.13 -m pip install -r requirements.txt`

| Application | Command | Controls |
| --- | --- | --- |
| Clock | `py -3.13 mickeys_clock/main.py` | Right glove shows minutes, left glove shows seconds |
| Music Player | `py -3.13 music_player/main.py` | P play, S stop, N next, B previous, Q quit |
| Moving Ball | `py -3.13 moving_ball/main.py` | Arrow keys move the ball by 20 px |

The clock includes original cartoon glove PNGs. To use course-supplied clock graphics, replace the files in `mickeys_clock/images` while keeping their filenames and dimensions (36×110 for the right hand, 36×155 for the left). Orient the gloves upward with the rotation anchor at the bottom center.

The player includes two original sample WAV tracks. Put additional WAV, MP3 or OGG tracks in `music_player/music` and restart the player to update the playlist.
