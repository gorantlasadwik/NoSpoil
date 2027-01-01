"""Local DOM-to-presented-media sampling. Does not observe physical display scanout."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import time,json,statistics,os
def stamp(ms):return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
f=Path('research/lab/clock.srt')
f.write_bytes(''.join(f'{i+1}\n{stamp(i*100)} --> {stamp(i*100+100)}\n{i}\n\n' for i in range(1100)).encode())
channel=os.getenv("NOSPOIL_TEST_BROWSER","chrome")
assert channel in ("chrome","msedge")
runs=[]
with sync_playwright() as p:
    for i in range(5):
        start=time.perf_counter()
        b=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
        page=b.new_page(offline=True)
        page.goto(Path('build/desktop/index.html').absolute().as_uri())
        page.click('#choose',trial=True)
        runs.append(1000*(time.perf_counter()-start))
        if i<4:b.close()
    page.set_input_files('#media','research/lab/demo.mp4')
    expect(page.locator('#status')).to_have_text('Ready')
    page.set_input_files('#track',str(f))
    expect(page.locator('#trackState')).to_contain_text('1100 cues')
    samples,gaps,changes=page.evaluate("""async()=>{
        const v=document.querySelector("video"),box=document.getElementById("captions");
        let samples=[],prev=-1,gaps=[],last=null;
        const changes=[];
        const observer=new MutationObserver(()=>{
          if(box.textContent!=="")changes.push([Number(box.textContent),v.currentTime])
        });
        observer.observe(box,{childList:true,characterData:true,subtree:true});
        await v.play();
        return new Promise(resolve=>{
          function frame(now,m){
            if(last && (now-last.now>100||m.mediaTime-last.t>.10)){
              gaps.push({from:last.t,to:m.mediaTime,callback_ms:now-last.now,
                presented:m.presentedFrames-last.n,dropped:v.getVideoPlaybackQuality().droppedVideoFrames})
            }
            last={t:m.mediaTime,now,n:m.presentedFrames};
            const text=box.textContent;
            if(text!=="" && Number(text)!==prev){
              prev=Number(text);samples.push([prev,m.mediaTime,Math.round(m.mediaTime*1000-prev*100)]);
            }
            if(m.mediaTime>=110){v.pause();observer.disconnect();resolve([samples,gaps,changes])}
            else v.requestVideoFrameCallback(frame)
          }
          v.requestVideoFrameCallback(frame)
        })
    }""")
    seeks=[]
    for target in [5.02,88.02,32.02,2.02,97.02,68.02,5.02,1.02,87.02,3.02]:
        elapsed=page.evaluate("""t=>{const start=performance.now(),v=document.querySelector("video");v.currentTime=t;return new Promise(resolve=>{function watch(){if(!v.seeking&&document.getElementById("captions").textContent===String(Math.floor(t*10)))resolve(performance.now()-start);else if(performance.now()-start>2000)resolve(null);else requestAnimationFrame(watch)}watch()})}""",target)
        seeks.append(elapsed)
    times=sorted(abs(x[2]) for x in samples)
    missing=sorted(set(range(1100))-{s[0] for s in samples})
    report=dict(channel=channel,version=b.version,process_start_to_picker_ms=runs,missed=len(missing),missing_ids=missing,dom_changes=changes,missing_dom_ids=sorted(set(missing)-{r[0] for r in changes}),gaps=gaps,p95_abs_ms=times[int(.95*len(times))],p99_abs_ms=times[int(.99*len(times))],seek_ms=seeks,observations=samples)
    Path('evidence/playback-edge-081.json' if channel=='msedge' else 'evidence/playback-loaded-081.json' if os.getenv('NOSPOIL_TIMING_RUN')=='loaded' else 'evidence/playback-081.json').write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k not in ('observations','dom_changes')})
    b.close()
    assert not missing and len(samples)==1100 and times[int(.95*len(times))]<=80 and times[int(.99*len(times))]<=150 and all(t is not None and t<=250 for t in seeks)
