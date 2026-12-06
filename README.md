# VLA project report

**From Language to Dexterous Humanoid Manipulation: Agent-Generated References, Physical Teachers, and Visual Students**

Dvij Kalaria and Zi Wang

- [Read the full report (PDF)](report.pdf): 8 pages, a one-page extended abstract followed by the report.
- [Read the extended abstract](extended_abstract.pdf).
- [Edit the LaTeX source](main.tex).

The report describes agent-guided kinematic reference generation, SONIC residual RL teachers with Wuji finger control, the dataset dump with randomized rendering, ego-view visual students, closed-loop simulation results, and real-robot deployment.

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

Both commands produce `main.pdf`. The checked-in `report.pdf` is the compiled report.

## Reproduce the figures

Prebuilt PDF and 600-DPI PNG figures are in `figures/`; their source images are in `source_assets/`. PDFs preserve native image pixels without downsampling, and keep labels, charts, and diagrams as vector artwork. All figures share one palette (green accent `#76A51F`, neutral greys) and one typeface (Liberation Sans), and are built at their printed size.

```bash
uv run make_pipeline.py   # Figure 1: vector pipeline schematic (editable figures/pipeline.svg)
uv run make_figures.py    # Figures 2-7: task, reference, teacher, randomization, results, hardware
```

`presentation_results.csv` holds the closed-loop student counts. `keyframe_manifest.json` and `randomization_manifest.json` record the source frames of the image figures.

## Extracted presentation clips

The PowerPoint embeds animated GIFs rather than MP4 video files. Five relevant animations are provided as full-duration MP4 playback copies in [media/](media/), with their original dimensions and timing retained. The figures retain lossless PNG frames extracted from the embedded GIFs. For the pick row in Figure 2, matched frames from the original 1280×720 showcase video replace the 640×360 GIF copies; `high_resolution_sources.json` records the source hash, exact frame alignment, and comparison error. The other rows retain their native presentation pixels. No AI upscaling or synthetic detail is used. The PowerPoint itself is not duplicated in the repository.

To re-extract the exact key frames from the original attachment:

```bash
python extract_presentation_keyframes.py "VLA class presentation.pptx" --media-dir /tmp/vla-presentation-media --videos
python extract_randomization_frames.py "VLA class presentation.pptx"
python make_figures.py
```

The higher-resolution pick frames are included. To recover them again from the original video (requires FFmpeg/ffprobe), run:

```bash
python recover_high_resolution_frames.py /path/to/g1_wuji_pick_texture_variations_20s.mp4
python make_figures.py
```

`figure_resolution_audit.json` records native embedded image dimensions before and after the export fix. In the current report, Figure 3 preserves the 1200-pixel-wide reference screenshots; Figure 4 preserves all 640×480 source pixels; Figure 2 preserves 1280×720 pick frames and 640×360 pick-and-place/drawer frames. The hardware clips remain limited by their original 360×640 recording. A 600-DPI export improves labels and composition but does not invent additional source-image detail.

The simulated sequences come from slide 9's randomized data replays. Hardware clips come from slide 13.
