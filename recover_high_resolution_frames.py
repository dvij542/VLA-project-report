from pathlib import Path
import hashlib,json,subprocess,io
import numpy as np
from PIL import Image
import argparse
parser=argparse.ArgumentParser(description='Recover native-resolution pick key frames from the original showcase video.')
parser.add_argument('video',type=Path)
args=parser.parse_args()
root=Path(__file__).resolve().parent
video=args.video.resolve()
out=root/'source_assets/high_resolution';out.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(video)]))['streams'][0]
frames=next(x for x in json.loads((root/'keyframe_manifest.json').read_text())['clips'] if x['name']=='pick')['frames']
result={'source_video':str(video),'source_sha256':sha(video),'source_metadata':meta,'method':'Recover native 1280x720 frames from the original pick showcase underlying slide 9. Match each existing GIF key frame within two original-video frames of its timestamp by RGB mean absolute error after downsampling for comparison only. Saved images are untouched native decoded frames. No generated detail, new simulation, or changed outcome selection.','overrides':{}}
for frame in frames:
 target=np.asarray(Image.open(root/frame['path']).convert('RGB'),dtype=np.float32)
 center=round(frame['time_seconds']*25)
 candidates=[]
 for idx in range(max(0,center-2),min(500,center+3)):
  data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(idx/25),'-i',str(video),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
  im=Image.open(io.BytesIO(data)).convert('RGB')
  err=float(np.abs(np.asarray(im.resize((640,360),Image.Resampling.LANCZOS),dtype=np.float32)-target).mean())
  candidates.append((err,idx,im))
 err,idx,im=min(candidates,key=lambda x:x[0]); assert err<8,(err,idx)
 dest=out/Path(frame['path']).name;im.save(dest)
 result['overrides'][frame['path']]={'path':str(dest.relative_to(root)),'sha256':sha(dest),'dimensions':list(im.size),'original_video_frame_index':idx,'original_video_time_seconds':idx/25,'presentation_time_seconds':frame['time_seconds'],'comparison_rgb_mae_0_255':err}
 print(Path(frame['path']).name,idx,err)
(root/'high_resolution_sources.json').write_text(json.dumps(result,indent=2)+'\n')
