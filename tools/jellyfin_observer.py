"""Private test client for a disposable, offline Jellyfin namespace created by jellyfin_test.py."""
from pathlib import Path
import urllib.request as ur,urllib.error as ue,urllib.parse as up
import time,sys,secrets,json

BASE='http://127.0.0.1:8096'
HEADERS={'Authorization':'MediaBrowser Client="NoSpoil test",Device="Temporary lab",DeviceId="offline-lab",Version="0.7.0"','Content-Type':'application/json'}
def call(path,data=None,method=None):
    req=ur.Request(BASE+path,data=None if data is None else json.dumps(data).encode(),method=method,headers=HEADERS)
    try:response=ur.urlopen(req,timeout=20)
    except ue.HTTPError as e:
        if e.code==503:raise
        print('unexpected HTTP status',e.code,path,flush=True)
        raise
    with response:
        body=response.read(2**20)
        if body:return json.loads(body,object_hook=lambda obj:{k[:1].upper()+k[1:]:v for k,v in obj.items()})

def wait_for(fn):
    for attempt in range(90):
        try:
            result=fn()
            if result:return result
        except (ue.URLError,ConnectionResetError,TimeoutError):pass
        time.sleep(1)
    raise TimeoutError('Jellyfin did not reach expected state')

def main():
    info=wait_for(lambda:call('/System/Info/Public'))
    assert info.get('StartupWizardCompleted',info.get('IsStartupWizardCompleted')) is False,list(info)
    print('Jellyfin',info['Version'],'fresh server',flush=True)
    wait_for(lambda:call('/Startup/Configuration') is not None)
    call('/Startup/Configuration',dict(UICulture='en-US',MetadataCountryCode='US',PreferredMetadataLanguage='en'))
    secret=secrets.token_hex(24)
    call('/Startup/User')
    call('/Startup/User',dict(Name='LocalTest',Password=secret))
    call('/Startup/RemoteAccess',dict(EnableRemoteAccess=False,EnableAutomaticPortMapping=False))
    call('/Startup/Complete',{})
    local=call('/Users/AuthenticateByName',dict(Username='LocalTest',Pw=secret))
    HEADERS['Authorization']+=',Token="'+local['AccessToken']+'"'
    call('/Library/VirtualFolders?name=Fixtures&collectionType=movies&refreshLibrary=true',
       dict(LibraryOptions=dict(PathInfos=[dict(Path='/media')],EnableRealtimeMonitor=False,
        EnableInternetProviders=False,EnableChapterImageExtraction=False,EnableTrickplayImageExtraction=False,
        SaveLocalMetadata=False,AutomaticRefreshIntervalDays=0,EnableEmbeddedTitles=False)))
    def observe(phase):
        latest=[]
        def check():
            rows=call('/Items?Recursive=true&IncludeItemTypes=Movie&Fields=MediaSources,Path,MediaStreams')['Items']
            latest.clear()
            if not rows:return
            for movie in rows:
                for src in movie.get('MediaSources',[]):
                    subs=[s for s in src.get('MediaStreams',[]) if s.get('Type')=='Subtitle']
                    latest.append(dict(cut=Path(src['Path']).stem,subs=[
                        dict(file=Path(t.get('Path','')).name,language=t.get('Language'),label=t.get('Title'),
                             forced=t.get('IsForced'),external=t.get('IsExternal')) for t in subs]))
            if len(latest)!=2:return
            total=4 if phase=='installed' else 2
            if any(len(e['subs'])!=total for e in latest):return
            return True
        try:wait_for(check)
        finally:print(json.dumps(dict(phase=phase,observed=latest)),flush=True)
        assert len(set(e['cut'] for e in latest))==2
        for item in latest:
            cut=item['cut']
            flags=['','.NoSpoil'] if phase=='installed' else ['']
            expected={cut+flag+'.'+lang+'.srt':code for flag in flags for lang,code in [('en','eng'),('te','tel')]}
            assert {t['file']:t['language'] for t in item['subs']}==expected
            assert all(t['forced'] is False and t['external'] is True for t in item['subs'])
        print('PASS',phase,'editions and language suffixes, original tracks present, none forced',flush=True)
    observe('original')
    for phase in ['installed','removed']:
        assert input().strip()==phase
        rows=call('/Items?Recursive=true&IncludeItemTypes=Movie&Fields=MediaSources')['Items']
        for film in rows:
            for src in film.get('MediaSources',[]):
                call('/Items/'+src['Id']+'/Refresh?Recursive=true&MetadataRefreshMode=FullRefresh&ImageRefreshMode=None&ReplaceAllMetadata=false',{},'POST')
        call('/Library/Refresh',{})
        observe(phase)
    call('/Sessions/Logout',{})
if __name__=='__main__':main()
