"""Print an explicit naming plan, write only through the validating CLI."""
from pathlib import Path
import subprocess,sys,json
def plan(movie,language,host):
    if host not in ('jellyfin','plex') or language not in ('en','te'):raise ValueError('unsupported')
    if movie.suffix.lower() not in ('.mp4','.mkv','.webm','.mov'):raise ValueError('unsupported_media')
    stem=movie.stem
    if any(x.lower() in ('forced','default','foreign') for x in stem.split('.')):raise ValueError('reserved_flag')
    # Plex has no guaranteed alternate-title suffix. Refuse collisions.
    label='.NoSpoil' if host=='jellyfin' else ''
    return movie.with_name(stem+label+'.'+language+'.srt')
if __name__=='__main__':
    host,movie,lang,source,project,*options=sys.argv[1:]
    dest=plan(Path(movie),lang,host)
    info=json.loads(Path(project).read_text('utf8'))
    if info['language']!=lang or info['edition']!=Path(movie).stem or not Path(movie).is_file():sys.exit('Check edition and language')
    if dest.exists():sys.exit('Collision. Use separate file handoff.')
    print('Local plan only',dest.name)
    if options==['--write']:
        subprocess.run([str(Path('target/release/nospoil.exe').absolute()),'export',source,project,dest],check=True)
