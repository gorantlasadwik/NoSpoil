"""Read-only format experiments. Only local generated fixtures are opened."""
import hashlib,json,re,subprocess,tempfile
from fractions import Fraction
from pathlib import Path
from defusedxml.ElementTree import fromstring
import imageio_ffmpeg as ff
import av
TT='{http://www.w3.org/ns/ttml}'
P='{http://www.w3.org/ns/ttml#parameter}'
def inspect_ttml(blob):
    if len(blob)>1024**2:raise ValueError('size')
    root=fromstring(blob,forbid_dtd=True)
    if root.tag!=TT+'tt' or root.get(P+'timeBase','media')!='media':
        raise ValueError('time_base')
    nominal=int(root.get(P+'frameRate','30'))
    mul,div=map(int,root.get(P+'frameRateMultiplier','1 1').split())
    if min(mul,div,nominal)<=0 or max(mul,div)>100000 or nominal>240:raise ValueError('frame_rate')
    fps=Fraction(nominal*mul,div)
    def clock(value):
        frame=re.fullmatch(r'(\d{2}):([0-5]\d):([0-5]\d):(\d{2})',value)
        if frame:
            h,m,s,f=map(int,frame.groups())
            if f>=nominal:raise ValueError('frame_number')
            return (h*60+m)*60+s+f/fps
        offset=re.fullmatch(r'(\d{1,8}(?:\.\d{1,9})?)(ms|s|f)',value)
        if not offset:raise ValueError('clock')
        return Fraction(offset[1])/{'s':1,'ms':1000,'f':fps}[offset[2]]
    result=[]
    for node in root.iter():
        if 'timeContainer' in node.attrib or 'dur' in node.attrib:raise ValueError('relative_clock')
        if node.tag!=TT+'p':
            if 'begin' in node.attrib or 'end' in node.attrib:raise ValueError('nested_clock')
            continue
        a,b=[clock(node.get(k,'')) for k in ('begin','end')]
        if a>=b:raise ValueError('interval')
        result.append([str(a),str(b)])
    return dict(rate=str(fps),seconds=result,read_only=True)
def run():
    blob=Path('fixtures/frame.ttml').read_bytes()
    report=inspect_ttml(blob)
    assert report['seconds']==[['3003/250','7551/500'],['7551/500','17']]
    for bad in [blob.replace(b'00:00:17:00',b'00:00:17:30'),blob.replace(b'<body>',b'<body begin="1s">')]:
        assert bad!=blob
        try:inspect_ttml(bad)
        except ValueError:continue
        raise AssertionError('unsafe clock')
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'fixture.mkv'
        subprocess.run([ff.get_ffmpeg_exe(),'-nostdin','-v','error','-i','research/lab/demo.mp4','-i','fixtures/witness.srt','-i','fixtures/expected.srt','-map','0:v','-map','1:s','-map','2:s','-c','copy','-metadata:s:s:0','language=eng','-metadata:s:s:1','language=eng',str(dest)],check=True)
        sha=lambda:hashlib.sha256(dest.read_bytes()).hexdigest()
        before=sha()
        found=[]
        for choice in (0,1):
            with dest.open('rb') as f,av.open(f,format='matroska',options={'protocol_whitelist':'pipe'}) as c:
                s=c.streams.subtitles[choice]
                if s.codec_context.name not in ['srt','subrip']:raise ValueError('unsupported_track')
                spans=[[int(pkt.pts*s.time_base*1000000),int((pkt.pts+pkt.duration)*s.time_base*1000000)] for pkt in c.demux(s) if pkt.pts is not None]
                found.append(dict(index=s.index,codec=s.codec_context.name,language=s.metadata.get('language'),base=str(s.time_base),intervals_us=spans))
        assert before==sha()
        assert found[0]['intervals_us']==[[12000000,17200000]]
        assert found[1]['intervals_us']==[[12000000,15100000],[15100000,17200000]]
        print(json.dumps(dict(ttml=report,mkv=found,unchanged=True,pyav=av.__version__,ffmpeg=ff.get_ffmpeg_version()),indent=2))
if __name__=='__main__':run()
