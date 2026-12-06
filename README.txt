Agent-Generated Dexterous Humanoid Manipulation — class-project report
Authors: Dvij Kalaria and Zi Wang (as named in the supplied presentation)
Prepared December 5, 2026

CONTENTS
main.tex              Editable report; first page is the required extended abstract
references.bib        References, including the supplied prior manuscript and slides
figures/              Seven native-image/vector PDF and 600-DPI PNG figure sets
source_assets/        Only the project image assets used to reproduce figures
make_figures.py       Deterministic figure and Wilson-interval generation
presentation_results.csv  Presentation and author-supplied counts, preserving denominators
figure_provenance.json    Origin and interpretation of every figure
evidence_manifest.json   Source files, hashes, inspected contracts, and claim limits
validation.json          Build, page, count, and citation checks
extended_abstract.pdf     Standalone first page

BUILD
Use XeLaTeX in Overleaf; upload this directory and select main.tex as the root.
Standard local build: latexmk -xelatex main.tex
Alternative: tectonic main.tex
This report was compiled with a locally available Tectonic 0.15.0 executable.
The included main.bbl permits reference inspection without running BibTeX.

REMAKE FIGURES (optional; prebuilt PDFs are included)
Python dependencies: matplotlib, numpy, Pillow
Run: python make_figures.py
All image inputs needed by this script are included. Task and hardware figures
use four timestamped key frames per clip; see keyframe_manifest.json and
extract_presentation_keyframes.py. The visual-randomization figure adds eight
frames from nearby early replay times, recorded in randomization_manifest.json
and regenerated with extract_randomization_frames.py. Full-duration MP4 copies
are in media/. Figures preserve image
aspect ratios. Pick key frames now use matched native 1280x720 original-video
frames (high_resolution_sources.json); all other embedded images retain their
full native pixels, without the prior PDF downsampling. PDF labels and diagrams
remain vector. See figure_resolution_audit.json for resolution checks. No new
simulation or generated experimental imagery is involved.

AUTHOR ITEMS TO COMPLETE
1. Pick-and-place counts were subsequently supplied by the authors:
   KD 10/20 (50%), N1.7 ES 13/20 (65%), N1.7 CR 9/20 (45%).
2. Hardware slide contains two clips but no scored trial set; no hardware rate
   has been inferred from those images.
3. Main result cells use presentation and subsequent author-supplied counts. Link each
   cell to its exact checkpoint, seed/pose manifest, hold and inference mode,
   and scoring contract before treating the table as a controlled benchmark.
4. The broad 'first whole-body + dexterous manipulation' claim was narrowed in
   view of HumDex and DexWeave. The contribution is the agent-reference interface
   and its integration with physical teachers and ego-only visual students.
5. The implemented KD baseline uses a flow-matching loss and Euler sampling;
   it is labeled DP/KD as a diffusion-family baseline, not an exact reproduction
   of the original Diffusion Policy algorithm.

SCOPE
The pick teacher's 8966/9600 data yield, the three-case RL teacher diagnostic,
the presentation/author-supplied student counts, and hardware examples
are kept separate. The supplied ForceMan manuscript's nine-task hardware
results are not imported into this class-project report.

The existing docs/rss2027/paper directory and all training/evaluation runs were
left untouched. This task created a report from existing evidence only.
