# General Imports
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

# Project Imports
from classes.round import BADGES, MODES


def valid_result(row):
    return (isinstance(row, dict)
            and row.get('mode') in MODES
            and row.get('outcome') in ('clear', 'over', 'bust')
            and all(type(row.get(key)) is int and 0 <= row[key] < 10**12
                    for key in ('score', 'hits', 'elapsed')))


class Profile:
    """Load and save the local scores, badges, and options."""

    def __init__(self, path=None):
        self.path = path or Path.home() / '.py-target-shooter' / 'profile.json'
        self.sound = self.effects = True
        self.fullscreen = False
        self.badges = set()
        self.recent = []
        self.boards = {mode: [] for mode in MODES}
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
        badges = data.get('badges')
        if isinstance(badges, list):
            self.badges = {key for key in BADGES if key in badges}
        for key in (*MODES, 'recent'):
            rows = data.get(key)
            if isinstance(rows, list):
                valid = [row for row in rows if valid_result(row)]
                if key == 'recent':
                    self.recent = valid[:5]
                else:
                    self.boards[key] = [row for row in valid if row['mode'] == key][:5]

    def save(self):
        if self.warning:
            return
        data = dict(self.boards, recent=self.recent, sound=self.sound,
                    effects=self.effects, fullscreen=self.fullscreen,
                    badges=sorted(self.badges))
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

    def best(self, mode):
        board = self.boards[mode]
        return board[0]['score'] if board else 0

    def record(self, run):
        row = dict(mode=run.mode, score=run.score, elapsed=run.elapsed,
                   hits=run.hits, outcome=run.outcome)
        self.recent = [row, *self.recent[:4]]
        if run.outcome != 'bust':
            board = self.boards[run.mode]
            # Start with the newest score so it comes first if there is a tie.
            board.insert(0, row)
            board.sort(key=lambda item: item['score'], reverse=True)
            del board[5:]
        self.save()
