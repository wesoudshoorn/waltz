"""Stop unless the libraries are the ones the thresholds were set with."""
import re
from importlib.metadata import version
from pathlib import Path

LIBRARIES = {'freetype': '2.13.2', 'harfbuzz': '15.0.0'}


def check():
    want = dict(re.findall(r'^([\w-]+)==(\S+)', (Path(__file__).resolve().parent.parent / 'requirements.txt').read_text(), re.M))
    wrong = [f'{name} {version(name)} (need {v})' for name, v in want.items() if version(name) != v]
    import freetype, uharfbuzz
    have = {'freetype': '.'.join(map(str, freetype.version())), 'harfbuzz': uharfbuzz.version_string()}
    wrong += [f'{name} library {have[name]} (need {v})' for name, v in LIBRARIES.items() if have[name] != v]
    if wrong:
        raise SystemExit('referee: wrong versions, delete harness/.venv and run again: ' + ', '.join(wrong))
    return {**want, **{k + ' library': v for k, v in have.items()}}
