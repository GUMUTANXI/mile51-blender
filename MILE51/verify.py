"""Run from an extracted project using a local Python 3.9+ installation."""
from pathlib import Path
import csv, json, struct, hashlib, shutil, subprocess
base=Path(__file__).resolve().parent

def demand(condition,description):
    if not condition:
        raise ValueError(description)

def sha(p):
    digest=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            digest.update(block)
    return digest.hexdigest()

def verify():
    m=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
    n=0
    for row in (base/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        checksum,path=row.split('  ',1)
        file=(base/path).resolve()
        demand(base in file.parents and file.is_file(),path)
        demand(sha(file)==checksum,'Checksum mismatch in '+path)
        n+=1
    print('File checksums match:',n)
    source=base/m['source']
    demand(source.read_bytes()[:7]==b'BLENDER','Source header')
    seq=base/'04_render'/'SH01'
    frames=sorted(seq.glob('*.png'))
    ix=m['included_png_frames']
    demand(len(frames)==len(ix),'Unexpected number of files')
    for p,num in zip(frames,ix):
        demand(p.name==('SH01_%04d.png'%num),'Unexpected frame '+p.name)
        with p.open('rb')as f: start=f.read(26)
        demand(start[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',start[16:26])==(1280,720,16,2),'PNG header '+p.name)
    full=m['edition']=='production'
    demand(ix==(list(range(1,241)) if full else [1,120,240]),'Edition definition')
    src=(base/'08_preview'/'SH01_Compare.json')
    q=json.loads(src.read_text(encoding='utf-8'))
    demand(q['frame']==120 and q['source_blend_sha256']==sha(source),'Different original source')
    data=json.loads((base/'03_cache'/'SH01'/'Comparison.json').read_text(encoding='utf-8'))
    demand(data['frames']==240 and data['baked_copy_reopened'] and data['max_abs_matrix_error']<0.00006,'Motion data')
    print('Verified original source identity, action replay and PNG headers:',len(frames))
    print('Edition:',m['edition'])
    if m.get('audio'):
        import wave
        wav=base/m['audio']['file']
        with wave.open(str(wav),'rb')as w:
            demand(w.getparams()[:4]==(2,2,48000,480000),'Stereo WAV')
        with (base/m['audio']['events']).open(encoding='utf-8')as f:
            peaks=list(csv.DictReader(f))
        demand(len(peaks)==16 and all(abs((float(p['frame_float_1_based'])-1)*2000-int(p['sample_0_based']))<0.51 for p in peaks),'Motion cue sheet')
        print('Verified 16 cues against the 48 kHz time base.')
    if not full:print('Compact review edition contains three representative PNGs and the entire movie.')
    if shutil.which('ffprobe'):
        for what in ('movie','draft'):
            v=base/m[what]
            r=subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,codec_name,width,height,nb_read_frames,avg_frame_rate,duration,sample_rate,channels,start_time','-of','json',str(v)])
            streams=json.loads(r)['streams']
            (s,)=[i for i in streams if i['codec_type']=='video']
            demand(len(streams)==(2 if m.get('audio') else 1),'Stream count')
            if m.get('audio'):
                (a,)=[i for i in streams if i['codec_type']=='audio']
                demand(a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000 and abs(float(a['start_time']))<.00001 and abs(float(a['duration'])-10)<.001,'Audio format')
            dims=(1280,720)if what=='movie' else (768,432)
            demand((s['width'],s['height'])==dims and s['codec_name']=='h264' and s['avg_frame_rate']=='24/1' and int(s['nb_read_frames'])==240 and abs(float(s['duration'])-10)<0.001,what)
        print('Verified both H.264 streams: 240 frames at 24 fps, 10 seconds.')
    else:print('Optional video probe skipped. See 08_preview/SH01_Video.json.')
if __name__=='__main__':verify()
