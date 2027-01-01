"""Kodi 19+ laboratory service. No arbitrary input paths or repository requests."""
from pathlib import Path
import hashlib,sys
from urllib.parse import parse_qs
import xbmc,xbmcgui,xbmcplugin

def run(handle,params):
    path=xbmc.Player().getPlayingFile()
    if not path or '://' in path or path.startswith(('\\\\','//')):return
    movie=Path(path)
    if not movie.is_absolute() or not movie.is_file():return
    sidecar=movie.with_suffix('.nospoil.en.srt')
    if not sidecar.is_file() or sidecar.is_symlink() or sidecar.stat().st_size>8388608:return
    fingerprint=hashlib.sha256((str(movie)+str(movie.stat().st_size)).encode()+sidecar.read_bytes()).hexdigest()
    if params.get('action') in (['search'],['manualsearch']):
        item=xbmcgui.ListItem(label='English',label2='NoSpoil (local)')
        item.setProperty('sync','false')
        item.setProperty('hearing_imp','false')
        xbmcplugin.addDirectoryItem(handle,sys.argv[0]+'?action=download&id='+fingerprint,item,False)
    elif params.get('action')==['download'] and params.get('id')==[fingerprint]:
        xbmcplugin.addDirectoryItem(handle,str(sidecar),xbmcgui.ListItem(label='NoSpoil'),False)
if __name__=='__main__':
    h=int(sys.argv[1])
    try:run(h,parse_qs(sys.argv[2].lstrip('?')))
    finally:xbmcplugin.endOfDirectory(h)
