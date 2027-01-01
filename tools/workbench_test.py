"""Use actual Tk widgets, actual worker and private temporary folders off screen."""
from pathlib import Path
import sys,tkinter as tk,time,tempfile,shutil
import zipfile
def exercise(ui):
    def wait(label):
        deadline=time.monotonic()+45
        while ui.busy and time.monotonic()<deadline:
            ui.win.update()
            time.sleep(.02)
        text=ui.status['text']
        assert not ui.busy and label in text,text
        print('PASS',text,flush=True)
    ui.manage('install',Path('research/lab'))
    wait('verified locally')
    ui.verify()
    wait('verified locally')
    dest=ui.root.parent/'check.draft.srt'
    ui.draft(Path('research/lab/new.wav'),dest)
    wait('Draft ready')
    assert dest.read_bytes()==Path('research/lab/new.draft.srt').read_bytes()
    ui.draft(Path('research/lab/new.wav'),dest)
    wait('collision')
    ui.manage('remove')
    wait('removed')
    tracks=ui.root.parent/'tracks'
    tracks.mkdir()
    for name in ['one','two']:
        shutil.copyfile('fixtures/witness.srt',tracks/(name+'.srt'))
    shutil.copyfile('fixtures/golden.json',tracks/'one.srt.nospoil.json')
    ui.folder(tracks,'plan');wait('Plan ready')
    assert '1 repeated sources' in ui.plan_label['text']
    assert not list(tracks.glob('*.nospoil.srt'))
    ui.folder(tracks,'run');wait('Folder job complete')
    assert (tracks/'one.nospoil.srt').read_bytes()==Path('fixtures/expected.srt').read_bytes()
    assert (tracks/'two.nospoil.srt').read_bytes()==Path('fixtures/witness.srt').read_bytes()
    ui.folder(tracks,'resume');wait('Folder job complete')
    assert '2 identical' in ui.plan_label['text']
    print('PASS repeated source with separate decisions and content-checked resume')
with tempfile.TemporaryDirectory() as d:
    folder=Path(d)/'jobs'
    with zipfile.ZipFile('build/NoSpoil-jobs-0.3.0-dev.1.zip') as bundle:
        bundle.extractall(folder)
    sys.path.insert(0,str(folder))
    from workbench import Workbench
    win=tk.Tk()
    win.withdraw()
    try:exercise(Workbench(win,folder/'nospoil.exe',Path(d)/'packs'))
    finally:win.destroy()
