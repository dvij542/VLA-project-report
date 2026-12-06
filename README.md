# VLA project report

**From Language to Dexterous Humanoid Manipulation: Agent-Generated References, Physical Teachers, and Visual Students**

Dvij Kalaria and Zi Wang

- [Read the full report (PDF)](report.pdf) — 13 pages, including the one-page extended abstract.
- [Read the extended abstract](extended_abstract.pdf).
- [Edit the LaTeX source](main.tex).

The report describes agent-guided kinematic reference generation, SONIC residual RL teachers with Wuji finger control, successful-rollout collection and randomized rendering, ego-view visual students, simulation evaluation, and qualitative hardware deployment.

## Build

In Overleaf, select `main.tex` as the main document and **XeLaTeX** as the compiler. All referenced figures and bibliography files are included.

Locally, run either:

```bash
latexmk -xelatex main.tex
```

or:

```bash
tectonic main.tex
```

Both commands produce `main.pdf`. The checked-in `report.pdf` is the validated report snapshot.

## Reproduce the figures

Prebuilt PDF and PNG figures are in `figures/`; their source images are in `source_assets/`. Task and hardware figures use four timestamped key frames per clip from the supplied PowerPoint; `keyframe_manifest.json` records the exact source members, frame indices, timestamps, and hashes. The success-rate chart remains quantitative and separate. A dedicated eight-panel visual-randomization figure compares early pick-and-place and drawer replay frames; `randomization_manifest.json` records its provenance.

```bash
python -m pip install matplotlib numpy Pillow
python make_figures.py
```

`presentation_results.csv` preserves the presentation counts and the subsequent author-supplied pick-and-place counts. `figure_provenance.json`, `evidence_manifest.json`, and `validation.json` document figure sources, evidence boundaries, and report checks. Paths to experiment records in the evidence manifest refer to the original experiment workspace; these records and training datasets are not bundled here.

## Extracted presentation clips

The PowerPoint embeds animated GIFs rather than MP4 video files. Five relevant animations are provided as full-duration MP4 playback copies in [media/](media/), with their original dimensions and timing retained. The figures use lossless PNG frames extracted directly from the embedded GIFs, not from the MP4 conversions. The PowerPoint itself is not duplicated in the repository.

To re-extract the exact key frames from the original attachment:

```bash
python extract_presentation_keyframes.py "VLA class presentation.pptx" --media-dir /tmp/vla-presentation-media --videos
python extract_randomization_frames.py "VLA class presentation.pptx"
python make_figures.py
```

The simulated sequences come from slide 9's randomized data replays. They are not additional visual-student evaluation trials. Hardware clips come from slide 13.

## Evidence and remaining author updates

- Pick and drawer student results are transcribed from the supplied presentation, with their original denominators.
- Pick-and-place results supplied by the authors: KD **10/20 (50%)**, N1.7 ES **13/20 (65%)**, N1.7 CR **9/20 (45%)**.
- Hardware examples are qualitative because a scored hardware trial set was not supplied.
- Teacher rollout yield, student evaluation results, and hardware examples are reported separately.
- The implemented KD baseline uses flow matching and Euler sampling; the report identifies it as a diffusion-family baseline.
- The novelty claim focuses on the reference-generation interface and integrated pipeline rather than claiming the first whole-body dexterous manipulation system.

See [README.txt](README.txt) for the detailed source-package notes and author follow-ups.
