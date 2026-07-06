import os, glob
root = os.getcwd()
outputs = os.path.join(root, 'outputs')
print('outputs_folder=' + outputs)
if not os.path.isdir(outputs):
    print('outputs missing')
else:
    vids = sorted(glob.glob(os.path.join(outputs, 'video_*.mp4')), key=os.path.getmtime)
    auds = sorted(glob.glob(os.path.join(outputs, 'voice_*.wav')), key=os.path.getmtime)
    print('video_count', len(vids))
    print('audio_count', len(auds))
    if vids:
        print('latest_video', vids[-1])
        print('latest_video_size', os.path.getsize(vids[-1]))
    if auds:
        print('latest_audio', auds[-1])
        print('latest_audio_size', os.path.getsize(auds[-1]))
