"""Use actual Tk widgets, actual worker and private temporary folders off screen."""
from pathlib import Path
import sys,tkinter as tk,time,tempfile,shutil
import zipfile,json,subprocess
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
    ui.language.set('mixed')
    ui.refresh()
    ui.manage('install',Path('research/lab'));wait('verified locally')
    for mode,source in [('mixed',Path('research/lab/switch/1.wav')),('te',next(Path('research/lab/slr66').glob('tef_*.wav')))]:
        ui.language.set(mode)
        ui.refresh()
        out=ui.root.parent/(mode+'.draft.srt')
        ui.draft(source,out);wait('Draft ready')
        meta=json.loads(out.with_suffix('.words.json').read_bytes())
        assert meta['language']==mode and meta['recognition']['review_required']
        scripts={w['script'] for w in meta['words']}
        assert 'te' in scripts and (mode=='te' or 'latin' in scripts)
        plan=ui.root.parent/'review.json'
        plan.write_text(json.dumps(dict(version=1,digest=meta['original_digest'],prior='',spoken_phrase='Unused fictional name',caption='A fictional name',written_phrase='fictional name')))
        response=json.loads(subprocess.check_output([sys.executable,folder/'multilingual.py',out,plan]))
        assert response['reason']=='missing_or_repeated_phrase' and not response['automatic'] and response['runs']
        plan.write_text('{}')
        failed=subprocess.run([sys.executable,folder/'multilingual.py',out,plan],capture_output=True)
        assert failed.returncode==1 and json.loads(failed.stderr)['decision']=='keep_source'
        print('PASS',mode,'phrase refusal and stale plan')
        print('PASS',mode,meta['recognition']['method'],'script and review metadata',flush=True)
    ui.language.set('mixed')
    ui.draft(Path('research/lab/silence.wav'),ui.root.parent/'quiet.draft.srt');wait('language_unconfirmed')
    assert not list(ui.root.parent.glob('quiet.*'))
    ui.manage('remove');wait('removed')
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
    with zipfile.ZipFile('build/NoSpoil-jobs-0.8.0.zip') as bundle:
        bundle.extractall(folder)
    sys.path.insert(0,str(folder))
    from workbench import Workbench
    win=tk.Tk()
    win.withdraw()
    try:exercise(Workbench(win,folder/'nospoil.exe',Path(d)/'packs'))
    finally:win.destroy()
