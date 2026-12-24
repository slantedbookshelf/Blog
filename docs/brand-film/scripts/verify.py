"""Decode the exports, verify the edit, and generate an inventory of deliverables."""
from pathlib import Path
import subprocess as sp
import hashlib, re, json, wave
from datetime import timedelta
import cv2 as cv
import numpy as np
from render import ROOT,F,TIMES
from finish import WEB,OUT

def result(*opts):
    p=sp.run([F,'-hide_banner',*map(str,opts)],stderr=sp.PIPE,check=True)
    return p.stderr.decode('utf8','replace').replace('\r','\n')
def inspect(path):
    movie=path.name=='film.mp4'
    info=result('-xerror','-i',path,'-f','null','-')
    streams=info.split('Stream mapping:')[0]
    res=(1920,1080) if movie else (960,540)
    frames=1440 if movie else 360
    assert int(re.findall(r'frame=\s*(\d+)',info)[-1])==frames, path
    assert ('Audio: aac' in streams)==movie
    assert ('Subtitle: mov_text' in streams)==(movie and path.parent==OUT)
    codec='vp9' if path.suffix=='.webm' else 'h264'
    assert 'Video: '+codec in streams and 'yuv420p' in streams
    if path.suffix=='.mp4':
        data=path.read_bytes()
        assert 0<data.index(b'moov')<data.index(b'mdat')
    assert ('00:01:00.00' if movie else '00:00:15.00') in streams
    assert f'{res[0]}x{res[1]}' in streams and '24 fps' in streams
    return dict(codec=codec,pixels=list(res),seconds=frames/24,frames=frames,fps=24,
                audio='AAC stereo 48 kHz' if movie else None,bytes=path.stat().st_size,
                hash=hashlib.sha256(path.read_bytes()).hexdigest())

def check_cut():
    src=cv.VideoCapture(str(WEB/'film.mp4'))
    samples=[3.5,8.9,11.8,13.87,17.6,20.7,26.,27.53,30.5,35.,38.7,41.6,46.1,48.7,51.5,56.8]
    picks,delta=[],[]
    previous=None
    for i in range(1440):
        ok,a=src.read()
        assert ok,i
        if i in [round(t*24) for t in samples]:
            picks.append(cv.resize(a,(512,288),interpolation=cv.INTER_AREA))
        b=cv.resize(cv.cvtColor(a,cv.COLOR_BGR2GRAY),(192,108),interpolation=cv.INTER_AREA)
        if i: delta.append((round(float(np.abs(b.astype(float)-previous).mean()),2),round(i/24,3)))
        previous=b
    src.release()
    cv.imwrite(str(ROOT/'contact-sheet.jpg'),np.vstack([np.hstack(picks[k:k+4]) for k in range(0,16,4)]),
               [cv.IMWRITE_JPEG_QUALITY,93])
    return sorted(delta,reverse=True)[:16]

def subtitles():
    text=(WEB/'zh-CN.vtt').read_text('utf8')
    pattern=r'(\d\d):(\d\d):(\d\d\.\d\d\d)'
    points=re.findall(pattern,text)
    times=[3600*int(h)+60*int(m)+float(sec) for h,m,sec in points]
    assert len(times)==20 and times==sorted(times) and max(times)<=60
    assert [line for line in text.splitlines() if line and '-->' not in line and line!='WEBVTT']==[
        line for line in (ROOT/'voiceover.zh-CN.txt').read_text('utf8').splitlines() if line]
    return len(times)//2

def main():
    exports={str(f.relative_to(ROOT) if f.is_relative_to(ROOT) else f.relative_to(WEB.parents[1])).replace('\\','/'):inspect(f)
             for f in [OUT/'film.mp4',WEB/'film.mp4',WEB/'teaser.mp4',WEB/'teaser.webm']}
    stems=[]
    for f in sorted((ROOT/'audio').glob('*.wav')):
        with wave.open(str(f),'rb') as track:
            assert track.getframerate()==48000 and track.getnframes()==2880000
            stems.append(dict(file='audio/'+f.name,channels=track.getnchannels(),bits=track.getsampwidth()*8))
    assembly=[]
    for i,start in enumerate(TIMES[:-1]):
        n=f'{i+1:02}'
        key=ROOT/'keyframes'/f'{n}.png'
        clean=key.with_name(n+'-clean.png')
        part=ROOT/'raw'/f'{n}.mp4'
        shot=cv.VideoCapture(str(part))
        end=TIMES[i+1]
        assert int(shot.get(cv.CAP_PROP_FRAME_COUNT))==(end-start)*24
        shot.release()
        assembly.append(dict(id=n,start=start,end=end,keyframe='keyframes/'+key.name,
                             cleanPlate='keyframes/'+clean.name if clean.exists() else None,
                             renderedShot='raw/'+part.name))
    manifest=dict(title='A WORLD BETWEEN PAGES',author='SlantedBookshelf',fps=24,format='16:9',
                  method='ImageGen stills, layered compositing and projected paper geometry. No generative video API.',
                  reference=['reference/bible.png','reference/windows.png'],shots=assembly,audio=stems,
                  subtitles='audio/zh-CN.vtt',cues=subtitles(),poster='final/poster.webp',
                  homepage='public/brand-film/',exports=exports,review='contact-sheet.jpg',
                  largestFrameDifferencesMAEAndTime=check_cut())
    for f in ['poster.webp','zh-CN.vtt','teaser.mp4','teaser.webm']:
        assert (WEB/f).read_bytes()==(OUT/f).read_bytes()
    (ROOT/'asset-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf8')
    print('PASS',exports,manifest['largestFrameDifferencesMAEAndTime'])
if __name__=='__main__': main()
