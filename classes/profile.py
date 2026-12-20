# General Imports
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

class Profile:
    """Load and save the local scores, badges, and options."""

    def __init__(self, path=None):
        self.path = path or Path.home() / '.py-target-shooter' / 'profile.json'
        self.sound = self.effects = True
        self.fullscreen = False
        self.warning = ''
        try:
            data = json.loads(self.path.read_text(encoding='utf-8'))
        except FileNotFoundError:
            return
        except (ValueError, OSError, RecursionError):
            self.warning = 'Save unreadable - session only'
            return
        if not isinstance(data, dict):
            self.warning = 'Save unreadable - session only'
            return
        self.sound = data.get('sound') is not False
        self.effects = data.get('effects') is not False
        self.fullscreen = data.get('fullscreen') is True

    def save(self):
        if self.warning:
            return
        data = dict(sound=self.sound, effects=self.effects, fullscreen=self.fullscreen)
        temp = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile('w', dir=self.path.parent, delete=False) as stream:
                temp = Path(stream.name)
                json.dump(data, stream)
            # Replace the previous save once the new file has been written.
            temp.replace(self.path)
        except OSError:
            self.warning = 'Save failed - session only'
            if temp:
                try:
                    temp.unlink(missing_ok=True)
                except OSError:
                    pass
