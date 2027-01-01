"""Kodi 19+ local subtitle service. Host never supplies a sidecar path."""
from pathlib import Path
import hashlib,sys
from urllib.parse import parse_qs

def candidate(path):
    if not path or '://' in path or path.startswith(('\\\\','//')):return None
    movie=Path(path)
    try:
        if not movie.is_absolute() or movie.is_symlink() or not movie.is_file():return None
        sidecar=movie.with_suffix('.nospoil.en.srt')
        if not sidecar.is_file() or sidecar.is_symlink():return None
        m=movie.stat()
        if m.st_size==0 or not 0<sidecar.stat().st_size<=8388608:return None
        with sidecar.open('rb') as src:data=src.read(8388609)
        if len(data)>8388608 or b'-->' not in data or b'\0' in data:return None
        data.decode('utf-8-sig')
        # Recheck the movie across a search and a download. A same-size replacement
        # must not inherit a stale selection just because its filename matches.
        identity=(str(movie),m.st_size,m.st_mtime_ns,m.st_dev,m.st_ino)
        h=hashlib.sha256(repr(identity).encode())
        with movie.open('rb') as src:
            for offset in sorted({0,max(0,m.st_size//2-32768),max(0,m.st_size-65536)}):
                src.seek(offset)
                h.update(src.read(65536))
        h.update(data)
        return sidecar,h.hexdigest()
    except (ValueError,OSError):return None

def resolve(path,params):
    item=candidate(path)
    if not item:return None
    sidecar,key=item
    if params.get('action') in (['search'],['manualsearch']):return 'list',key
    if params.get('action')==['download'] and params.get('id')==[key]:return 'file',str(sidecar)
    return None

def run(handle,params):
    import xbmc,xbmcgui,xbmcplugin
    try:path=xbmc.Player().getPlayingFile()
    except RuntimeError:return
    result=resolve(path,params)
    if not result:return
    kind,value=result
    if kind=='list':
        item=xbmcgui.ListItem(label='English',label2='NoSpoil (local)')
        item.setProperty('sync','false')
        item.setProperty('hearing_imp','false')
        xbmcplugin.addDirectoryItem(handle,sys.argv[0]+'?action=download&id='+value,item,False)
    else:xbmcplugin.addDirectoryItem(handle,value,xbmcgui.ListItem(label='NoSpoil'),False)
if __name__=='__main__':
    import xbmcplugin
    h=int(sys.argv[1])
    try:run(h,parse_qs(sys.argv[2].lstrip('?')))
    finally:xbmcplugin.endOfDirectory(h)
