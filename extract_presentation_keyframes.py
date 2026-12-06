"""Extract report key frames from the supplied PowerPoint's embedded animations.

Usage: python extract_presentation_keyframes.py presentation.pptx [--media-dir DIR] [--videos]
Optional media-dir retains the exact embedded GIFs for playback/conversion.
Requires Pillow. All selected images retain the original frame size and aspect ratio.
"""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile
import subprocess
import tempfile
from io import BytesIO
from PIL import Image

ROOT = Path(__file__).resolve().parent
SELECTIONS = [
    ('pick', 9, 'image10.gif', [0, 40, 70, 110]),
    ('pick_and_place', 9, 'image6.gif', [0, 50, 90, 150]),
    ('drawer', 9, 'image5.gif', [0, 28, 48, 77]),
    ('hardware_trial1', 13, 'image14.gif', [0, 35, 65, 88]),
    ('hardware_trial2', 13, 'image7.gif', [0, 30, 58, 91]),
]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('presentation', type=Path)
    parser.add_argument('--media-dir', type=Path)
    parser.add_argument('--videos', action='store_true', help='Also create MP4 playback copies (requires ffmpeg/ffprobe).')
    args = parser.parse_args()
    videos = []
    output = ROOT / 'source_assets' / 'keyframes'
    output.mkdir(parents=True, exist_ok=True)
    if args.media_dir:
        args.media_dir.mkdir(parents=True, exist_ok=True)
    manifest = {'source': args.presentation.name,
                'source_sha256': hashlib.sha256(args.presentation.read_bytes()).hexdigest(),
                'time_convention': 'Frame-start time from cumulative embedded GIF delays, in seconds; zero-based frame indices.',
                'selection': 'Four chronological key frames per clip, chosen after viewing a 12-frame contact sheet. No new simulation or synthetic image content.',
                'scope': 'Slide 9 clips are randomized-rendering replays, not identified visual-student evaluation episodes. Slide 13 clips are qualitative hardware trials.',
                'clips': []}
    with zipfile.ZipFile(args.presentation) as archive:
        for name, slide, member, selected in SELECTIONS:
            payload = archive.read('ppt/media/' + member)
            if args.media_dir:
                (args.media_dir / member).write_bytes(payload)
            clip = Image.open(BytesIO(payload))
            entry = {'name': name, 'slide': slide, 'pptx_member': 'ppt/media/' + member,
                     'source_sha256': hashlib.sha256(payload).hexdigest(),
                     'dimensions': list(clip.size), 'frame_count': clip.n_frames,
                     'frames': []}
            elapsed = 0
            for index in range(clip.n_frames):
                clip.seek(index)
                if index in selected:
                    image = clip.convert('RGB')
                    path = output / f'{name}_{index:04d}.png'
                    image.save(path)
                    entry['frames'].append({'frame_index': index, 'time_seconds': round(elapsed / 1000, 6),
                                            'path': str(path.relative_to(ROOT)),
                                            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
                elapsed += clip.info.get('duration', 100)
            entry['duration_seconds'] = elapsed / 1000
            assert len(entry['frames']) == len(selected)
            manifest['clips'].append(entry)
            if args.videos:
                media = ROOT / 'media'
                media.mkdir(exist_ok=True)
                dest = media / (name + '.mp4')
                with tempfile.NamedTemporaryFile(suffix='.gif') as temp:
                    temp.write(payload); temp.flush()
                    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', temp.name,
                                    '-an', '-vsync', 'vfr', '-c:v', 'libx264', '-crf', '18',
                                    '-preset', 'medium', '-threads', '2', '-pix_fmt', 'yuv420p',
                                    '-movflags', '+faststart', str(dest)], check=True)
                info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames',
                    '-show_entries', 'stream=width,height,nb_read_frames:format=duration',
                    '-of', 'json', str(dest)], text=True))
                stream = info['streams'][0]
                assert [stream['width'], stream['height']] == entry['dimensions']
                assert int(stream['nb_read_frames']) == entry['frame_count']
                assert abs(float(info['format']['duration']) - entry['duration_seconds']) < .05
                videos.append({'name': name, 'path': str(dest.relative_to(ROOT)),
                    'sha256': hashlib.sha256(dest.read_bytes()).hexdigest(),
                    'source_member': entry['pptx_member'], 'source_sha256': entry['source_sha256'],
                    'frames': int(stream['nb_read_frames']), 'duration_seconds': float(info['format']['duration']),
                    'dimensions': entry['dimensions'], 'bytes': dest.stat().st_size})
    (ROOT / 'keyframe_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    if videos:
        (ROOT/'media'/'manifest.json').write_text(json.dumps({
            'conversion': 'GIF to H.264 MP4, CRF18, no crop/resize, variable frame timing, no audio in source',
            'clips': videos}, indent=2) + '\n')
        print('Verified five MP4 copies:', sum(c['bytes'] for c in videos), 'bytes total')
    print('Extracted 20 unresized key frames from five embedded animations.')

if __name__ == '__main__':
    main()
