"""Twelve source and output files in a test-only, offline server. No host ports, account or user library.
Build the disposable test client using tools/Player.Dockerfile first. Run from the Windows checkout.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,subprocess as sp,uuid,sys,shutil
import imageio_ffmpeg as ff

SERVER="plexinc/pms-docker@sha256:78be67b5a53da4ca21c9c78614486b9e54a39715f2c4eb558b451c7ff49e02ff"
CLIENT="nospoil-test-players:0.7"
def run(*args):
    return sp.run(args,check=True,capture_output=True).stdout
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    exe=Path('target/release/nospoil.exe').resolve(strict=True)
    test=Path('tools/plex_observer.py').resolve(strict=True)
    name='ns-test-'+uuid.uuid4().hex
    with TemporaryDirectory(dir=Path('build').resolve()) as d:
        work=Path(d)
        media=work/'media'
        folder=media
        folder.mkdir(parents=True)
        paths=[]
        protected={}
        for version,width in [('Short',320),('Long',480)]:
            cut='Example '+version+' (2026)'
            (folder/cut).mkdir()
            video=folder/cut/(cut+'.mp4')
            run(ff.get_ffmpeg_exe(),'-v','error','-f','lavfi','-i',f'color=c=navy:s={width}x240:r=5:d={width//10}',
                '-f','lavfi','-i','anullsrc','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',video)
            protected[video]=digest(video)
            for lang in ['en','te']:
                track=video.with_suffix('.'+{'en':'eng','te':'tel'}[lang]+'.srt')
                bits=Path('fixtures/witness.srt').read_bytes()
                if lang=='te':bits=bits.replace(b'The only witness was my sister.','ఒక్కరే సాక్షి నా సోదరి.'.encode())
                track.write_bytes(bits)
                if lang=='te' and '--identical' not in sys.argv:
                    # A second user-authored translation, preserved without timing edits.
                    protected[track]=digest(track)
                    track=work/(version+'-alternate.srt')
                    track.write_bytes(bits.replace('సోదరి'.encode(),'చెల్లి'.encode()))
                project=work/(version+'-'+lang+'.json')
                run(exe,'project',track,project,video.stem,lang,*(['1:4:15100000'] if lang=='en' else []))
                protected[track]=digest(track);protected[project]=digest(project)
                paths.append((video,lang,track,project,video.with_suffix('.'+lang+'.srt')))
        for video,lang,track,project,dest in paths:
            assert not dest.exists()
            run(sys.executable,'adapters/library.py','plex',video,lang,track,project,'--write')
            assert dest.read_bytes()==(Path('fixtures/expected.srt') if lang=='en' else track).read_bytes()
        print('Refresh method', 'library scan' if '--scan-only' in sys.argv else 'forced metadata',flush=True)
        print('Server',run('docker','image','inspect',SERVER,'--format','{{index .RepoDigests 0}}').decode().strip(),flush=True)
        run('docker','run','-d','--rm','--network','none','--name',name,'--security-opt=no-new-privileges',
            '--tmpfs','/config:rw,size=3g','--tmpfs','/transcode:rw,size=3g','--cpus','2','--memory','2g',
            '--mount',f'type=bind,source={media},target=/media,readonly',SERVER)
        try:
            client=sp.Popen(['docker','run','--rm','-i','--network','container:'+name,'--security-opt=no-new-privileges','--cap-drop','ALL',
                '--mount',f'type=bind,source={test},target=/observer.py,readonly',CLIENT,'python3','-B','/observer.py',*(['--scan-only'] if '--scan-only' in sys.argv else [])],
                stdin=sp.PIPE,stdout=sp.PIPE,text=True,encoding='utf-8')
            for line in client.stdout:
                print(line,end='',flush=True)
                if line.startswith('PASS installed'):
                    for video,lang,track,project,dest in paths:
                        assert dest.parent.parent==folder
                        dest.unlink()
                    print('removed',file=client.stdin,flush=True)
                if line.startswith('PASS removed'):
                    for video,lang,track,project,dest in paths:
                        run(sys.executable,'adapters/library.py','plex',video,lang,track,project,'--write')
                    print('restored',file=client.stdin,flush=True)
            assert client.wait(timeout=20)==0
            assert all(digest(p)==value for p,value in protected.items())
            print('PASS original media, projects and tracks unchanged after refresh and sidecar removal')
        finally:
            sp.run(['docker','stop','-t','5',name],capture_output=True)
if __name__=='__main__':main()
