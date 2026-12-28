"""Offline HeyGen recordings, one self-contained MP3 per question."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'voicepacks'


def member(key, script):
    # A changed question must never play an obsolete recording.
    tag = hashlib.sha256(script.encode('utf-8')).hexdigest()[:16]
    return f'{key}-{tag}.mp3'


def catalogue(bank):
    try:
        speakers = json.loads((ROOT / 'speakers.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}, {}
    locations, voices = {}, {}
    for pack, speaker in speakers.items():
        path = ROOT / (pack + '.zip')
        try:
            with zipfile.ZipFile(path) as archive:
                for name in archive.namelist():
                    key = name.partition('-')[0]
                    script = bank.get(key, {}).get('audio')
                    if script and name == member(key, script):
                        locations[key] = (path, name)
                        voices[key] = speaker
        except (OSError, zipfile.BadZipFile):
            # The app can still open saved results if a download is incomplete.
            continue
    return locations, voices


def read(location):
    path, name = location
    with zipfile.ZipFile(path) as archive:
        return archive.read(name)
