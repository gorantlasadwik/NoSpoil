"""Optional desktop helper. A user starts this locally, never through a page."""
from pathlib import Path
import os,sys,queue,threading
import tkinter as tk
from tkinter import ttk,filedialog,messagebox
import jobs,pack_manager as packs

class Workbench:
    def __init__(self,win,exe,root):
        self.win=win
        self.engine=jobs.LocalEngine(exe,draft_python=sys.executable)
        self.root=root
        self.queue=queue.Queue(64)
        self.stop=threading.Event()
        self.busy=False
        self.pending=None
        win.title('NoSpoil · Local jobs')
        win.minsize(560,450)
        win.protocol('WM_DELETE_WINDOW',self.close)
        panel=ttk.Frame(win,padding=22)
        panel.pack(fill='both',expand=True)
        ttk.Label(panel,text='Local jobs',font=('Segoe UI',18,'bold')).pack(anchor='w')
        ttk.Label(panel,text='Use authorised local files. No network access or automatic edits.').pack(anchor='w',pady=(0,12))
        self.tabs=ttk.Notebook(panel)
        self.tabs.pack(fill='both',expand=True)
        def tab(title):
            body=ttk.Frame(self.tabs,padding=12)
            self.tabs.add(body,text=title)
            return body
        def note(parent,text):
            ttk.Label(parent,text=text,wraplength=475,justify='left').pack(anchor='w',pady=6)
        self.actions=[]
        def buttons(parent,items):
            line=ttk.Frame(parent)
            line.pack(anchor='w',pady=5)
            for text,cb in items:
                button=ttk.Button(line,text=text,command=cb)
                button.pack(side='left',padx=(0,8))
                self.actions.append(button)
        speech=tab('Draft captions')
        note(speech,'Prefer an existing transcript. TinyASR drafts may contain errors. Telugu and mixed drafts share an experimental pack. Check both languages and all timings.')
        self.language=tk.StringVar(value='en')
        line=ttk.Frame(speech)
        line.pack(anchor='w',pady=6)
        self.codes=['en','te','mixed','te-review','mixed-review']+sorted(set(packs.LANGUAGES)-{'en','te','mixed'},key=packs.LANGUAGES.get)
        self.choice=ttk.Combobox(line,state='readonly',width=34,values=[{'te-review':'Telugu + IndicConformer','mixed-review':'Mixed + IndicConformer'}.get(c,packs.LANGUAGES.get(c))+' · '+c for c in self.codes])
        self.choice.pack(side='left',padx=6)
        self.choice.bind('<<ComboboxSelected>>',self.change_language)
        self.details=ttk.Label(speech,wraplength=480)
        self.details.pack(anchor='w')
        buttons(speech,[('Install local pack',self.install),('Check integrity',self.verify),('Remove pack',self.remove)])
        note(speech,'CPU trial · up to three minutes and 256 MiB. Use a fresh output name. Open the .draft.srt file in the timing editor to correct it.')
        buttons(speech,[('Select media and create draft',self.choose_media)])
        files=tab('Folder export')
        note(files,'Plan a folder of SRT and WebVTT tracks first. The CLI checks each adjacent project. Tracks without an approved project are copied unchanged. Outputs use a separate .nospoil suffix. Existing files are never replaced.')
        buttons(files,[('Choose folder and plan',self.plan),('Run',lambda:self.export('run')),('Resume',lambda:self.export('resume'))])
        self.plan_label=ttk.Label(files,text='Choose a folder to begin.',wraplength=470)
        self.plan_label.pack(anchor='w',pady=8)
        self.status=ttk.Label(panel,text='Ready',wraplength=480)
        self.status.pack(anchor='w',pady=(14,5))
        self.cancel=ttk.Button(panel,text='Cancel job',command=self.stop.set,state='disabled')
        self.cancel.pack(anchor='e')
        self.refresh()
        self.win.after(25,self.poll)

    def change_language(self,event):
        self.language.set(self.codes[self.choice.current()])
        self.refresh()
    def refresh(self):
        self.choice.current(self.codes.index(self.language.get()))
        mode=self.language.get()
        lang='te' if mode=='mixed' else mode
        if mode in ('te-review','mixed-review'):
            self.details.configure(text=f'AI4Bharat Telugu CTC · {packs.indic.REV[:12]} · MIT export · 137,566,683 bytes\nManage the second pack here. Add Telugu and, for mixed, English. Requires sherpa-onnx 2.0.4.')
            return
        name,_=packs.PACKS[lang]
        size=packs.CATALOG['files'][name][0]
        self.details.configure(text=f'TelegramMessenger/TinyASR · {packs.REVISION[:12]} · Apache 2.0 weights\n{name} · {size:,} bytes + 1,936,861 bytes for VAD')

    def close(self):
        if self.busy:
            self.stop.set()
            self.status.configure(text='Stopping work. Close after the job ends.')
        else:self.win.destroy()

    def dispatch(self,fn,cancellable=True):
        if self.busy:return
        self.stop.clear()
        self.busy=True
        self.status.configure(text='Preparing…')
        self.cancel.configure(state='normal' if cancellable else 'disabled')
        for b in self.actions:b.configure(state='disabled')
        def worker():
            try:
                result=fn()
            except (OSError,ValueError,RuntimeError) as e:
                known={'missing_model','invalid_pack','unmanaged_files','linked_folder','conflict'}
                result=(str(e) if str(e) in known else 'Job failed')+' · check local files and permissions'
            except Exception:result='Worker unavailable · keep the source and verify dependencies'
            self.queue.put(('done',result))
        threading.Thread(target=worker,daemon=False).start()

    def poll(self):
        for _ in range(64):
            try:kind,data=self.queue.get_nowait()
            except queue.Empty:break
            if kind=='done':
                self.busy=False
                self.cancel.configure(state='disabled')
                for b in self.actions:b.configure(state='normal')
            if kind=='plan':
                self.pending=data[0]
                self.plan_label.configure(text=data[1])
            else:self.status.configure(text=data)
        self.win.after(25,self.poll)

    def manage(self,operation,src=None):
        mode=self.language.get()
        lang='te' if mode=='mixed' else mode
        if mode in ('te-review','mixed-review'):lang='te-ctc'
        def work():
            if operation=='install':packs.install(self.root,lang,src)
            if operation=='remove':return lang+' · '+packs.remove(self.root,lang)
            info=packs.inspect(self.root,lang)
            return lang+(' · verified locally' if info['installed'] else ' · no installed pack')
        self.dispatch(work,False)

    def install(self):
        src=filedialog.askdirectory(title='Choose a folder containing model.int8.onnx and tokens.txt' if self.language.get() in ('te-review','mixed-review') else 'Choose a folder containing verified weights and vad.gz')
        if src:self.manage('install',Path(src))
    def remove(self):
        if messagebox.askyesno('Remove this local pack?','Remove the IndicConformer second pack only.' if self.language.get() in ('te-review','mixed-review') else 'Remove the managed pack and VAD. Telugu and mixed speech share one pack.'):
            self.manage('remove')
    def verify(self):self.manage('verify')

    def report(self,record):
        row=record.get('result',{})
        if 'item' in row:
            if row['item']%20==1:self.queue.put(('state','Checking item '+str(row['item'])))
        elif record['state']!='progress':self.queue.put(('state',record['state'].capitalize()))

    def choose_media(self):
        media=filedialog.askopenfilename(title='Choose an authorised local recording')
        if not media:return
        out=filedialog.asksaveasfilename(title='Save a new file ending in .draft.srt',initialfile=Path(media).stem+'.draft.srt',defaultextension='.draft.srt')
        if out:self.draft(Path(media),Path(out))
    def draft(self,media,out):
        mode=self.language.get()
        lang='te' if mode=='mixed' else mode
        extra=None
        if mode in ('te-review','mixed-review'):
            lang='te'
            mode='mixed' if mode=='mixed-review' else 'te'
            extra=packs.destination(self.root,'te-ctc')
        def work():
            if extra and mode=='mixed' and not packs.inspect(self.root,'en')['installed']:return 'Install English for the mixed second pass'
            if extra and not packs.inspect(self.root,'te-ctc')['installed']:return 'Install the Telugu IndicConformer pack first'
            if not packs.inspect(self.root,lang)['installed']:return 'Install a verified local pack first'
            result=self.engine.run('transcribe',media,out,indic_packs=extra,english_packs=packs.destination(self.root,'en') if mode=='mixed' else None,packs=packs.destination(self.root,lang),language=mode,cancel=self.stop,progress=self.report)
            if result.exit_code:return (result.error or 'Worker failed')+' · check the pack, runtime and draft destination'
            return 'Draft ready · open it in the editor and check each cue'
        self.dispatch(work)

    def plan(self):
        folder=filedialog.askdirectory(title='Choose a local subtitle folder')
        if folder:self.folder(Path(folder),'plan')
    def export(self,action):
        if not self.pending:
            self.status.configure(text='Plan a folder first');return
        if messagebox.askyesno('Write separate tracks?',f'Use this folder?\n{self.pending}\nProjects and sources are checked again.'):
            self.folder(self.pending,action)
    def folder(self,folder,action):
        if action=='plan':self.pending=None
        def work():
            summary={}
            def report(record):
                row=record.get('result',{})
                if 'count' in row:summary.update(row)
                self.report(record)
            result=self.engine.run('batch',folder,action,cancel=self.stop,progress=report)
            if result.exit_code not in (0,2) or not summary:return result.error or 'No result · plan again'
            line='{count} tracks · {saved} saved · {skipped} identical · {errors} errors · {repeated_sources} repeated sources'.format(**summary)
            self.queue.put(('plan',(folder,line)))
            return 'Review conflicts before proceeding' if result.exit_code else 'Plan ready' if action=='plan' else 'Folder job complete'
        self.dispatch(work)

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    exe=here/'nospoil.exe'
    if not exe.is_file():exe=here.parent/'target/release/nospoil.exe'
    root=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'NoSpoil'/'models'
    win=tk.Tk()
    Workbench(win,exe,root)
    win.mainloop()
