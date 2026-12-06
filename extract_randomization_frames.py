"""Extract eight appearance examples from the supplied PowerPoint animations.

Usage: python extract_randomization_frames.py 'VLA class presentation.pptx'
Requires Pillow. Frames are unmodified RGB conversions of the embedded GIFs.
"""
from pathlib import Path
from io import BytesIO
import argparse
import hashlib
import json
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parent
SELECTIONS = [
    ('pick_and_place', 'Pick and place', 'image6.gif', [0, 5, 15, 20]),
    ('drawer', 'Open drawer', 'image5.gif', [0, 5, 10, 20]),
]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('presentation', type=Path)
    args = parser.parse_args()
    output = ROOT / 'source_assets' / 'randomization'
    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        'source': args.presentation.name,
        'source_sha256': hashlib.sha256(args.presentation.read_bytes()).hexdigest(),
        'slide': 9,
        'selection': 'Four visually distinct appearance examples per task, chosen from the first two seconds of each supplied replay. Nearby playback times, not identical-state counterfactual renders.',
        'scope': 'Randomized dataset replays. No new simulation, recoloring, warping, or synthetic image content. Third-person views do not measure ego-camera extrinsic perturbations.',
        'time_convention': 'Elapsed frame-start time from embedded GIF delays; zero-based frame indices.',
        'clips': [],
    }
    with zipfile.ZipFile(args.presentation) as archive:
        for name, title, member, selected in SELECTIONS:
            payload = archive.read('ppt/media/' + member)
            clip = Image.open(BytesIO(payload))
            entry = {'name': name, 'title': title, 'pptx_member': 'ppt/media/' + member,
                     'source_sha256': hashlib.sha256(payload).hexdigest(),
                     'dimensions': list(clip.size), 'frame_count': clip.n_frames, 'frames': []}
            elapsed_ms = 0
            for index in range(max(selected) + 1):
                clip.seek(index)
                if index in selected:
                    path = output / f'{name}_{index:04d}.png'
                    clip.convert('RGB').save(path)
                    entry['frames'].append({'frame_index': index, 'time_seconds': elapsed_ms / 1000,
                                            'path': str(path.relative_to(ROOT)),
                                            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
                elapsed_ms += clip.info.get('duration', 100)
            assert len(entry['frames']) == 4
            manifest['clips'].append(entry)
    (ROOT/'randomization_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Extracted eight original-size appearance frames from slide 9.')

if __name__ == '__main__':
    main()
