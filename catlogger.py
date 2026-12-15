import datetime
import os


class CatLogger: # CatLogger v11 from 04.12.2026
    """
    CatLogger yet another logger
    """
    def __init__(self, path: str = '', level: int = 3, to_print: bool = True, to_file: bool = True):
        self.path = os.path.join(path, 'data/log.log')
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
