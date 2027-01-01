"""Run both offline jobs paths with installed models and refusal controls."""
from pathlib import Path
import tempfile,tkinter as tk,time,sys,subprocess,zipfile,json,hashlib
lab=Path('research/lab')
with tempfile.TemporaryDirectory() as td:
    root=Path(td);app=root/'worker'
    with zipfile.ZipFile('build/NoSpoil-jobs-0.6.0.zip') as z:z.extractall(app)
    sys.path.insert(0,str(app))
    from workbench import Workbench
    import pack_manager as pm
    speech=lab/'slr66/tef_01033_00007107192.wav'
    win=tk.Tk();win.withdraw()
    ui=Workbench(win,app/'nospoil.exe',root/'packs')
    def wait(label):
        end=time.monotonic()+90
        while ui.busy and time.monotonic()<end:win.update();time.sleep(.03)
        assert not ui.busy and label in ui.status['text'],ui.status['text']
    def mode(code):
        ui.choice.current(ui.codes.index(code))
        ui.change_language(None)
        assert ui.language.get()==code
    try:
        mode('te-review')
        ui.draft(speech,root/'missing.draft.srt');wait('Install')
        ui.manage('install',lab/'indic06');wait('verified locally')
        ui.verify();wait('verified locally')
        mode('te')
        ui.manage('install',lab);wait('verified locally')
        mode('te-review')
        dest=root/'checks.draft.srt'
        ui.draft(speech,dest);wait('Draft ready')
        meta=json.loads(dest.with_suffix('.words.json').read_bytes())
        assert meta['recognition']['indic_revision']==pm.indic.REV and meta['recognition']['review_required']
        assert meta['original_digest']==hashlib.sha256(dest.read_bytes()).hexdigest()
        print('PASS extracted Tk, dependency refusal, two real packs, review-only draft and integrity')
        weights=pm.destination(ui.root,'te-ctc')
        for option,key in [('te','valid'),('en','invalid'),('mixed','dual')]:
            out=root/(key+'.draft.srt')
            cmd=[sys.executable,app/'film_draft.py',lab/'switch/1.wav' if option=='mixed' else speech,out,'--packs',lab,'--lang',option,'--indic-packs',weights]
            check=subprocess.run(cmd,capture_output=True)
            if option=='en':
                assert check.returncode==1 and not out.exists();continue
            assert check.returncode==0 and json.loads(out.with_suffix('.words.json').read_bytes())['indic_revision']==pm.indic.REV
            assert subprocess.run([app/'nospoil.exe','inspect',out],capture_output=True).returncode==0
        print('PASS long-file worker accepts Telugu, refuses unsupported combination, native parse')
        mode('mixed-review')
        ui.draft(lab/'switch/1.wav',root/'both.draft.srt');wait('Install English')
        mode('en')
        ui.manage('install',lab);wait('verified locally')
        mode('mixed-review')
        ui.draft(lab/'switch/1.wav',root/'both.draft.srt');wait('Draft ready')
        audit=json.loads((root/'both.draft.words.json').read_bytes())
        assert audit['recognition']['indic_revision']==pm.indic.REV and audit['recognition']['english_pack']
        assert {'te','latin'}<={w['script'] for w in audit['words']}
        print('PASS mixed dual language regions, verified English and CTC, unsupported language refused')
        ui.manage('remove');wait('removed')
        assert pm.inspect(ui.root,'te')['installed'] and not pm.inspect(ui.root,'te-ctc')['installed']
        bad=root/'bad';bad.mkdir()
        (bad/'model.int8.onnx').write_bytes(b'bad')
        ui.manage('install',bad);wait('missing_model')
        assert not weights.exists()
        print('PASS separate removal, failed install leaves the primary usable')
    finally:win.destroy()
