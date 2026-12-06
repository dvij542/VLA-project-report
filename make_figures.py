"""Reproducible report figures, using supplied slides and existing experiment frames.

No synthetic evidence, new simulation, or image stretching is used.
Run with the repository .venv Python (matplotlib, numpy, Pillow).
"""
from pathlib import Path
import csv
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent
FIG = ROOT / 'figures'
FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9,
                     'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'image.interpolation': 'none', 'image.resample': False})
BLUE, TEAL, ORANGE, DARK = '#315b88', '#237e78', '#c47a29', '#22313e'

def save(fig, name):
    # PDF keeps source image pixels intact; typography and geometry remain vector.
    fig.savefig(FIG / (name+'.pdf'), dpi=600, bbox_inches='tight', pad_inches=.035)
    fig.savefig(FIG / (name+'.png'), dpi=600, bbox_inches='tight', pad_inches=.035)
    plt.close(fig)

def box(ax, x, y, w, h, heading, body, color):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.018,rounding_size=0.04',
                              facecolor=color+'12', edgecolor=color, linewidth=1.2))
    ax.text(x+w/2,y+h-.20,heading,ha='center',va='center',weight='bold',color=color,fontsize=12)
    ax.text(x+w/2,y+h/2-.13,body,ha='center',va='center',fontsize=11.5,linespacing=1.35,color=DARK)

fig, ax = plt.subplots(figsize=(13,4.5))
ax.set_position([0,0,1,1])
ax.set_xlim(0,13); ax.set_ylim(0,4.5); ax.axis('off')
box(ax,.12,2.08,2.7,2.02,'1  GENERATE REFERENCES',
    'Task + scene assets\nAgent + human review\nMotion tools / contact IK\nRobot + object references', BLUE)
box(ax,3.4,2.08,2.7,2.02,'2  PHYSICAL TEACHER',
    'Reference + live state\nLatent + finger residuals\nSONIC + Wuji drives\nFree robot and object', TEAL)
box(ax,6.68,2.08,2.7,2.02,'3  RECORD & RENDER',
    'Keep successful rollouts\nExecuted states + actions\nRandomize appearance\nLeRobot episodes', ORANGE)
box(ax,9.96,2.08,2.85,2.02,'4  VISUAL STUDENT',
    'Ego RGB + body state\nDP/KD or N1.7 ES / CR\n64D token + 40 hand targets\nPhysics / hardware control', BLUE)
for x in [2.85,6.13,9.41]:
    ax.add_patch(FancyArrowPatch((x,3.09),(x+.5,3.09),arrowstyle='-|>',mutation_scale=15,color=DARK))
ax.text(1.47,1.82,'KINEMATIC INTENT',ha='center',weight='bold',color=BLUE,fontsize=10)
ax.text(4.75,1.82,'PHYSICAL FEASIBILITY',ha='center',weight='bold',color=TEAL,fontsize=10)
ax.text(8.03,1.82,'EXECUTED DATA',ha='center',weight='bold',color=ORANGE,fontsize=10)
ax.text(11.39,1.82,'DEPLOYABLE INPUTS',ha='center',weight='bold',color=BLUE,fontsize=10)
ax.plot([.2,12.8],[1.52,1.52],color='#c9d1d8',lw=.8)
ax.text(.22,1.17,'Shared action interface',weight='bold',color=DARK,fontsize=12)
ax.text(.22,.72,r'$z_t=\mathrm{FSQ}(E(\bar\tau,t)+0.1\,\Delta z_t)$'+'\nTeacher corrects references; student predicts applied commands.',fontsize=12,color=DARK,va='center')
ax.text(8.0,.78,'Frozen SONIC → 29 body targets\nWuji drives → 20 targets per hand',fontsize=12,color=DARK,va='center')
save(fig,'pipeline')

# Preserve native source pixels; use matched original-video frames when available.
high_resolution = json.loads((ROOT/'high_resolution_sources.json').read_text())
image_overrides = high_resolution['overrides']

def source_image(path):
    return Image.open(ROOT / image_overrides.get(path, {}).get('path', path))

# Qualitative filmstrips correspond to the supplied PPTX animations.
keyframes = json.loads((ROOT/'keyframe_manifest.json').read_text())
clips = {clip['name']: clip for clip in keyframes['clips']}

def filmstrip(names, titles, figsize, figure_name):
    fig, axes = plt.subplots(len(names), 4, figsize=figsize, squeeze=False)
    for row, (name, title) in enumerate(zip(names, titles)):
        clip = clips[name]
        for col, frame in enumerate(clip['frames']):
            ax = axes[row, col]
            ax.imshow(source_image(frame['path']))
            ax.set_xticks([]); ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_edgecolor('#d6dde3'); spine.set_linewidth(.7)
            ax.set_title(f"t = {frame['time_seconds']:.2f} s", fontsize=12, color=DARK, pad=5)
            if col == 0:
                ax.set_ylabel(title, fontsize=12, color=DARK, weight='bold', labelpad=12)
    fig.subplots_adjust(left=.085, right=.995, bottom=.025, top=.95, wspace=.045, hspace=.28)
    save(fig, figure_name)

filmstrip(['pick', 'pick_and_place', 'drawer'],
          ['Pick', 'Pick and place', 'Open drawer'], (12, 6.0), 'tasks')

fig, axs = plt.subplots(1,2,figsize=(6,2.55))
for ax,idx,title in zip(axs,[8,7],['Pick-and-place reference','Drawer reference']):
    ax.imshow(Image.open(ROOT/'source_assets'/f'slide-{idx:03d}.jpg'));ax.axis('off');ax.set_title(title,fontsize=12,color=DARK)
fig.subplots_adjust(wspace=.03)
save(fig,'references')

frame_root=ROOT/'source_assets'/'teacher_episode00'
fig,axs=plt.subplots(1,3,figsize=(12,3.0))
for ax,frame,label in zip(axs,[0,350,700],['Start / initial hold','Approach and grasp','Terminal pickup and hold']):
    ax.imshow(Image.open(frame_root/f'third_person_{frame:04d}.png'));ax.axis('off');ax.set_title(label,fontsize=13,color=DARK)
fig.subplots_adjust(wspace=.02)
save(fig,'physical_teacher')

rows=[('Pick','DP/KD',15,20),('Pick','N1.7 ES',17,20),('Pick','N1.7 CR',13,30),
      ('Pick and place','DP/KD',10,20),('Pick and place','N1.7 ES',13,20),('Pick and place','N1.7 CR',9,20),
      ('Drawer','DP/KD',11,20),('Drawer','N1.7 ES',8,20),('Drawer','N1.7 CR',6,20)]
def wilson(k,n):
    z=1.959963984540054; p=k/n;den=1+z*z/n
    c=(p+z*z/(2*n))/den;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return c-h,c+h
with (ROOT/'presentation_results.csv').open('w') as f:
    w=csv.writer(f, lineterminator='\n');w.writerow(['task','student','successes','trials','fraction','wilson95_low','wilson95_high','source'])
    for task,model,k,n in rows:
        source = 'Author-supplied pick-and-place counts (report update)' if task == 'Pick and place' else 'VLA class presentation.pdf, slide 11'
        w.writerow([task,model,k,n,k/n,*wilson(k,n),source])
fig,axs=plt.subplots(1,3,figsize=(9,3.5),sharey=True)
for ax,task in zip(axs,['Pick','Pick and place','Drawer']):
    for i,(_,model,k,n) in enumerate(r for r in rows if r[0]==task):
        p=k/n;lo,hi=wilson(k,n)
        ax.bar(i,p,width=.59,color=[BLUE,TEAL,ORANGE][i],alpha=.9)
        ax.errorbar(i,p,yerr=np.array([[p-lo],[hi-p]]),fmt='none',ecolor=DARK,capsize=4,lw=1.2)
        ax.text(i,.045,f'{k}/{n}',ha='center',va='bottom',color='white',weight='bold',fontsize=11)
    ax.set_xticks(range(3),['DP/KD','N1.7\nES','N1.7\nCR']);ax.set_ylim(0,1.04);ax.set_title(task,weight='bold',fontsize=12)
    ax.set_yticks(np.arange(0,1.01,.2),[f'{i}%' for i in range(0,101,20)]);ax.tick_params(labelsize=11);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Reported closed-loop success',fontsize=12)
fig.tight_layout()
save(fig,'results')

filmstrip(['hardware_trial1', 'hardware_trial2'],
          ['Hardware trial 1', 'Hardware trial 2'], (10, 9.0), 'hardware')

# Appearance examples from nearby early playback times in the slide 9 reels.
randomization = json.loads((ROOT/'randomization_manifest.json').read_text())
fig, axes = plt.subplots(2, 4, figsize=(12, 4.2))
for row, clip in enumerate(randomization['clips']):
    for col, frame in enumerate(clip['frames']):
        ax = axes[row, col]
        ax.imshow(source_image(frame['path']))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"Variant {col + 1}  |  t = {frame['time_seconds']:.2f} s",
                     fontsize=11, color=DARK, pad=6)
        for spine in ax.spines.values():
            spine.set_edgecolor('#d6dde3'); spine.set_linewidth(.7)
        if col == 0:
            ax.set_ylabel(clip['title'], fontsize=12, weight='bold', color=DARK, labelpad=12)
fig.subplots_adjust(left=.085, right=.995, bottom=.025, top=.94, wspace=.045, hspace=.25)
save(fig, 'visual_randomization')

provenance={
 'visual_randomization':'Eight unmodified frames from slide9 pick-and-place and drawer GIFs in the supplied PPTX. Four appearance examples per task from nearby early playback times. Exact members, frame indices, timestamps, and hashes in randomization_manifest.json. Not same-state counterfactual renders or camera-calibration evidence.',
 'pipeline':'Original vector schematic of inspected project control/data interfaces; not experimental imagery.',
 'tasks':'Four chronological key frames for each of three slide9 animations. Pick uses matched 1280x720 frames recovered from the original video (high_resolution_sources.json); other rows retain native 640x360 presentation frames. Timestamps follow the presentation playback clock; native-video alignment is documented. Original aspect ratios preserved. Randomized replays, not identified visual-student evaluation episodes. See keyframe_manifest.json.',
 'references':'Supplied VLA class presentation, slide 6, two unaltered embedded images.',
 'physical_teacher':'Existing RL6999 evaluation, episode00, third_person frames0000/0350/0700; no new rollout.',
 'results':'Pick/drawer: supplied VLA class presentation slide11. Pick and place: author-supplied counts KD10/20, ES13/20, CR9/20. Wilson95 marginal intervals computed from reported counts.',
 'hardware':'Four chronological key frames from each of two real-robot animations embedded in slide13 of the supplied PPTX. Original portrait frames and GIF timestamps preserved. No numerical hardware success claim. See keyframe_manifest.json.'}
(ROOT/'figure_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('Generated seven figure sets and source-backed result CSV.')
