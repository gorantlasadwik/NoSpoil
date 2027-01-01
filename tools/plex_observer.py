"""Plex single-use offline test. Stop if server setup requires an account."""
from pathlib import Path
import urllib.request as ur,urllib.error as ue,urllib.parse as up
import xml.etree.ElementTree as ET
import time,sys,json
BASE='http://127.0.0.1:32400'
def call(route,method='GET',**options):
    url=BASE+route+('?' +up.urlencode(options) if options else '')
    req=ur.Request(url,method=method,headers={'X-Plex-Client-Identifier':'NoSpoilOfflineTest','X-Plex-Product':'NoSpoil tests','X-Plex-Version':'0.7.0','X-Plex-Platform':'Linux'})
    try:
        with ur.urlopen(req,timeout=65) as r:data=r.read(1024*1024)
    except ue.HTTPError as e:
        if e.code!=503:print('HTTP',e.code,route,flush=True)
        if e.code in (401,403):sys.exit('Local setup requires permission. Stop without account access.')
        raise
    if data.strip().startswith(b'<'):return ET.fromstring(data)
def main():
    for attempt in range(45):
        try:
            info=call('/identity')
            if info is not None:break
        except ue.URLError:pass
        time.sleep(1)
    else:sys.exit('Server did not start')
    print('Plex',info.get('version'),'claimed',info.get('claimed'),flush=True)
    assert info.get('claimed')=='0'
    assert len(call('/library/sections'))==0
    call('/library/sections','POST',name='Fixtures',type='movie',agent='tv.plex.agents.movie',scanner='Plex Movie',language='en-US',location='/media')
    sections=call('/library/sections')
    assert len(sections)==1
    folder='/library/sections/'+sections[0].get('key')
    for phase in ('installed','removed','restored'):
        if phase!='installed':assert input().strip()==phase
        if '--scan-only' in sys.argv:
            time.sleep(5)
            call(folder+'/refresh')
        else:
            call(folder+'/refresh',force=1)
        if phase!='installed' and '--scan-only' not in sys.argv:
            for video in call(folder+'/all').findall('Video'):
                call(video.get('key')+'/refresh','PUT',force=1)
        for attempt in range(100):
            time.sleep(2)
            summary=[]
            for video in call(folder+'/all').findall('Video'):
                item=call(video.get('key'),includeExternalMedia=0,includeRelated=0,includeExtras=0)
                for part in item.findall('.//Part'):
                    tracks=[dict(code=s.get('languageCode'),forced=s.get('forced','0'),external=bool(s.get('key')))
                            for s in part.findall('Stream') if s.get('streamType')=='3']
                    summary.append(dict(cut=Path(part.get('file')).stem,tracks=tracks))
            if attempt in (2,10,40,80):print('pending',phase,attempt,[len(e['tracks']) for e in summary],flush=True)
            if len(summary)==2 and all(len(e['tracks'])==(4 if phase!='removed' else 2) for e in summary):break
        print(json.dumps(dict(phase=phase,observed=summary)),flush=True)
        assert len({e['cut'] for e in summary})==2
        for e in summary:
            assert sorted(t['code'] for t in e['tracks'])==sorted(['eng','tel']*(2 if phase!='removed' else 1))
            assert all(t['external'] and t['forced']=='0' for t in e['tracks'])
        print('PASS',phase,'language and edition checks',flush=True)
if __name__=='__main__':main()
