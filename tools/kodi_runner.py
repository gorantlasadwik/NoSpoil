"""Executed by a real Kodi process via kodi-send in the offline test container."""
from pathlib import Path
import xbmc,json,time,traceback
out=Path('/tmp/kodi-state.json')
def call(method,**params):
    data=xbmc.executeJSONRPC(json.dumps(dict(jsonrpc='2.0',id=1,method=method,params=params)))
    r=json.loads(data)
    return r.get('result',r.get('error'))
addon='service.subtitles.nospoil'
def state():
    return call('Addons.GetAddonDetails',addonid=addon,properties=['enabled','version'])
phase=Path('/tmp/phase').read_text().strip()
report=dict(phase=phase,initial=state())
try:
    if phase!='removed':
        report['enable']=call('Addons.SetAddonEnabled',addonid=addon,enabled=True)
        report['enabled']=state()
    player=xbmc.Player()
    player.play('/tmp/episode.mp4')
    for i in range(200):
        if player.isPlayingVideo():break
        xbmc.sleep(100)
    assert player.isPlayingVideo(),'video unavailable'
    player.setSubtitles('/tmp/source.srt')
    player.showSubtitles(True)
    xbmc.sleep(600)
    player.seekTime(13.0)
    xbmc.sleep(400)
    def original():
        info=call('Player.GetProperties',playerid=1,properties=['subtitleenabled','currentsubtitle','subtitles'])
        assert info['subtitleenabled'] and len(info['subtitles'])==1,info
        return info['currentsubtitle']['index']
    report['source']=original()
    if phase!='removed':
        assert report['enabled']['addon']['enabled']
        import runpy
        service=runpy.run_path(str(Path.home()/'.kodi/addons'/addon/'service.py'))
        path=player.getPlayingFile()
        kind,key=service['resolve'](path,{'action':['search']})
        kind,side=service['resolve'](path,{'action':['download'],'id':[key]})
        assert kind=='file' and side=='/tmp/episode.nospoil.en.srt'
        report['resolved']=True
        report['disable']=call('Addons.SetAddonEnabled',addonid=addon,enabled=False)
        report['disabled']=state()
        assert not report['disabled']['addon']['enabled']
    else:assert 'addon' not in report['initial']
    report['restored']=original()
    assert report['restored']==report['source']
    assert not xbmc.getCondVisibility('System.HasAddon('+addon+')')
    player.stop()
    report['pass']=True
except Exception:
    report['failure']=traceback.format_exc()[-650:]
out.write_text(json.dumps(report))
xbmc.executebuiltin('Quit')
