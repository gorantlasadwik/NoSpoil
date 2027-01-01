"""Twelve source and output files in a test-only, offline server. No host ports, account or user library.
Build the disposable test client using tools/Player.Dockerfile first. Run from the Windows checkout.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,subprocess as sp,uuid,sys,shutil
import imageio_ffmpeg as ff

SERVER="jellyfin/jellyfin@sha256:fea863d0cd9ec445985d9c75fc6ed64e38a1d2766cf0c250a33d553f4fc1b771"
CLIENT="nospoil-test-players:0.7"
def run(*args):
    return sp.run(args,check=True,capture_output=True).stdout
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    exe=Path('target/release/nospoil.exe').resolve(strict=True)
    test=Path('tools/jellyfin_observer.py').resolve(strict=True)
    name='ns-test-'+uuid.uuid4().hex
    with TemporaryDirectory(dir=Path('build').resolve()) as d:
        work=Path(d)
        media=work/'media'
        folder=media/'NoSpoil Example (2026)'
        folder.mkdir(parents=True)
        paths=[]
        protected={}
        for version,width in [('Short',320),('Long',480)]:
            video=folder/(folder.name+' - '+version+'.mp4')
            run(ff.get_ffmpeg_exe(),'-v','error','-f','lavfi','-i',f'color=c=navy:s={width}x240:r=5:d={width//10}',
                '-f','lavfi','-i','anullsrc','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',video)
            protected[video]=digest(video)
            for lang in ['en','te']:
                track=video.with_suffix('.'+lang+'.srt')
                bits=Path('fixtures/witness.srt').read_bytes()
                if lang=='te':bits=bits.replace(b'The only witness was my sister.','ఒక్కరే సాక్షి నా సోదరి.'.encode())
                track.write_bytes(bits)
                project=work/(version+'-'+lang+'.json')
                run(exe,'project',track,project,video.stem,lang,*(['1:4:15100000'] if lang=='en' else []))
                protected[track]=digest(track);protected[project]=digest(project)
                paths.append((video,lang,track,project,video.with_suffix('.NoSpoil.'+lang+'.srt')))
        print('Server',run('docker','image','inspect',SERVER,'--format','{{index .RepoDigests 0}}').decode().strip(),flush=True)
        run('docker','run','-d','--rm','--network','none','--name',name,'--security-opt=no-new-privileges','--cap-drop','ALL',
            '--tmpfs','/config:rw,size=3g','--tmpfs','/cache:rw,size=3g','--cpus','2','--memory','2g',
            '--mount',f'type=bind,source={media},target=/media,readonly',SERVER)
        try:
            client=sp.Popen(['docker','run','--rm','-i','--network','container:'+name,'--security-opt=no-new-privileges','--cap-drop','ALL',
                '--mount',f'type=bind,source={test},target=/observer.py,readonly',CLIENT,'python3','-B','/observer.py'],
                stdin=sp.PIPE,stdout=sp.PIPE,text=True,encoding='utf-8')
            for line in client.stdout:
                print(line,end='',flush=True)
                if line.startswith('PASS original'):
                    for video,lang,track,project,dest in paths:
                        assert not dest.exists()
                        run(sys.executable,'adapters/library.py','jellyfin',video,lang,track,project,'--write')
                        assert dest.read_bytes()==(Path('fixtures/expected.srt') if lang=='en' else track).read_bytes()
                    print('installed',file=client.stdin,flush=True)
                if line.startswith('PASS installed'):
                    for video,lang,track,project,dest in paths:
                        assert dest.parent==folder
                        dest.unlink()
                    print('removed',file=client.stdin,flush=True)
            assert client.wait(timeout=20)==0
            assert all(digest(p)==value for p,value in protected.items())
            print('PASS original media, projects and tracks unchanged after refresh and sidecar removal')
        finally:
            sp.run(['docker','stop','-t','5',name],capture_output=True)
if __name__=='__main__':main()
