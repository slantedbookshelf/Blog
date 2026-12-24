"""Mix, conform and encode the eight local shots. No remote API calls."""
from pathlib import Path
import shutil
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import cv2 as cv
from render import ROOT,F,room,mix,s

A=ROOT/'audio'
OUT=ROOT/'final'
WEB=ROOT.parents[1]/'public'/'brand-film'
RAW=ROOT/'raw'
OUT.mkdir(exist_ok=True)
WEB.mkdir(exist_ok=True,parents=True)

def run(*args):
    sp.run([F,'-y','-v','error',*map(str,args)],check=True)

def master():
    timeline=RAW/'timeline.txt'
    timeline.write_text(''.join(f"file '{i:02}.mp4'\n" for i in range(1,9)), encoding='ascii')
    run('-i',A/'voiceover.wav','-i',A/'score.wav','-i',A/'foley.wav',
        '-filter_complex',
        '[0:a]pan=stereo|c0=c0|c1=c0,highpass=f=65,volume=2.4dB[v];'
        '[1:a]volume=-2dB[m];[2:a]volume=1dB[f];'
        '[v][m][f]amix=inputs=3:normalize=0,alimiter=limit=0.78:attack=5:release=90:level=false:latency=1,'
        'apad=whole_dur=60,atrim=duration=60[a]',
        '-map','[a]','-ar','48000','-c:a','pcm_s24le',A/'mix.wav')
    run('-f','concat','-safe','1','-i',timeline,'-i',A/'mix.wav','-map','0:v','-map','1:a',
        '-filter:v','eq=contrast=1.008:saturation=0.98','-r','24','-g','48',
        '-c:v','libx264','-profile:v','high','-level:v','4.1','-threads',6,'-crf',19,'-preset','medium',
        '-pix_fmt','yuv420p','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-c:a','aac','-b:a','192k','-ar',48000,'-movflags','+faststart',
        '-metadata','title=A World Between Pages','-metadata','artist=SlantedBookshelf',
        '-t',60,RAW/'master.mp4')
    # Include a selectable track in the standalone movie. Browsers get a separate WebVTT.
    run('-i',RAW/'master.mp4','-i',A/'zh-CN.vtt','-map','0','-map','1:s:0','-c','copy','-c:s','mov_text',
        '-metadata:s:s:0','language=zho','-disposition:s:0','default','-movflags','+faststart',OUT/'film.mp4')
    # The web cut keeps the 1080p raster but trades micro-grain for smaller downloads.
    run('-f','concat','-safe','1','-i',timeline,'-i',A/'mix.wav','-map','0:v','-map','1:a',
        '-vf','eq=contrast=1.008:saturation=0.98','-g',48,'-c:v','libx264','-preset','slow',
        '-threads',8,'-crf',23,'-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p',
        '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-c:a','aac','-b:a','160k',
        '-metadata','title=A World Between Pages','-metadata','artist=SlantedBookshelf',
        '-movflags','+faststart','-t',60,WEB/'film.mp4')
    shutil.copyfile(A/'zh-CN.vtt',OUT/'zh-CN.vtt')

def teaser():
    still=room(.5,False)
    cv.imwrite(str(OUT/'poster.webp'),still,[cv.IMWRITE_WEBP_QUALITY,86])
    # A title-free 360-frame loop, including a 19-frame dissolve back to the room.
    size=(960,540)
    def small(a): return cv.resize(a,size,interpolation=cv.INTER_AREA)
    cmd=[F,'-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','960x540','-r','24','-i','-',
         '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:v','libx264','-threads','4','-crf','14','-preset','veryfast',str(RAW/'loop.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for j in range(84):
            p.stdin.write(small(room(.5+j/24,False)).tobytes())
        for n,start,count in [(2,42,48),(3,114,54),(4,0,48),(6,66,72),(7,124,54)]:
            cap=cv.VideoCapture(str(RAW/f'{n:02}.mp4'))
            cap.set(cv.CAP_PROP_POS_FRAMES,start)
            for j in range(count):
                ok,a=cap.read()
                if not ok: raise ValueError((n,j))
                if n==7 and j>=35:
                    a=mix(a,room(.5*(j-35)/19,False),s(j,35,53))
                p.stdin.write(small(a).tobytes())
            cap.release()
    if p.returncode: raise RuntimeError('teaser failed')
    run('-i',RAW/'loop.mp4','-an','-c:v','libx264','-preset','slow','-threads','4','-crf',24,
        '-pix_fmt','yuv420p','-movflags','+faststart',OUT/'teaser.mp4')
    run('-i',RAW/'loop.mp4','-an','-c:v','libvpx-vp9','-crf',33,'-b:v',0,'-threads',4,
        '-row-mt',1,'-cpu-used',4,'-deadline','good','-pix_fmt','yuv420p',OUT/'teaser.webm')
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs=[pool.submit(job) for job in (master,teaser)]
        for job in jobs: job.result()
    for name in ('poster.webp','teaser.mp4','teaser.webm','zh-CN.vtt'):
        shutil.copyfile(OUT/name,WEB/name)
    for f in WEB.iterdir(): print(f.name,f.stat().st_size,flush=True)
