"""Stream 2D frames into the local encoder; no intermediate frame dump."""
from historyforge.runtime import media_tool
import math
from pathlib import Path
import subprocess
import sys
from .animation import AnimatedScene, FPS
from .storage import guarded, load


def main():
    from PIL import Image
    root, output = map(Path,sys.argv[1:])
    script, timing = (load(output/name) for name in ('script.json','timing.json'))
    puppet = timing.get('visual_mode') == 'puppet-2d'
    visuals = load(output/('storyboard.json' if puppet else 'visuals.json'))
    entries = {s['id']:s for s in visuals['scenes']}
    argv = [str(media_tool(root, 'ffmpeg.exe')),'-v','error','-nostdin','-y',
            '-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','pipe:0',
            '-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','silent-video.mp4']
    with (output/'animation-encode.log').open('w') as log:
        process = subprocess.Popen(argv,cwd=output,stdin=subprocess.PIPE,stderr=log,
                                   creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
        try:
            frame_number = 0
            for index,(scene,audio) in enumerate(zip(script['scenes'],timing['audio'],strict=True),1):
                entry = entries[scene['id']]
                if puppet:
                    from .puppet import PuppetScene
                    renderer = PuppetScene(scene,entry,audio['beats'],audio['duration'],index,len(script['scenes']))
                else:
                    with Image.open(guarded(output,entry['image'])) as image:
                        if timing.get('visual_mode')=='motion-comic':
                            from .comic import ComicScene
                            renderer = ComicScene(image,scene,entry,audio['beats'],audio['duration'],index,len(script['scenes']))
                        else:
                            renderer = AnimatedScene(image,scene,entry,audio['beats'],audio['duration'],index)
                end_frame = math.ceil((audio['start']+audio['duration'])*FPS)
                while frame_number < end_frame:
                    frame = renderer.frame(max(0,frame_number/FPS-audio['start']))
                    process.stdin.write(frame.tobytes())
                    frame_number += 1
                renderer.frame(audio['duration']/2).save(output/f'scene-{index:02}.png')
                print(f'Animated scene {index} ready.',flush=True)
            with Image.open(output/'credits.png') as image:
                credit = image.convert('RGB').tobytes()
            while frame_number < math.ceil(timing['duration']*FPS):
                process.stdin.write(credit)
                frame_number += 1
            process.stdin.close()
            if process.wait(timeout=90):
                raise RuntimeError('Animation encoder failed; inspect animation-encode.log.')
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)


if __name__=='__main__':
    main()
