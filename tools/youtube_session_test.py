"""Intercepted, owned watch and Shorts players. No requests leave the fixture."""
from clock_public import activate,setup,root,run,clean,sync_playwright
import clock_public as public
import hashlib,subprocess,sys,base64,io,wave
def telugu_clip(english=None):
    from pathlib import Path
    data=Path("../../research/lab/slr66")
    for line in (data/"female.tsv").read_text("utf8").splitlines():
        name,ref=line.split("\t")[:2]
        path=data/(name+".wav")
        if not path.exists():continue
        with wave.open(str(path)) as src:
            if src.getframerate()!=48000 or src.getnframes()>48000*3.84:continue
            assert src.getnchannels()==1 and src.getsampwidth()==2
            speech=src.readframes(src.getnframes())
        result=io.BytesIO()
        with wave.open(result,"wb") as dst:
            dst.setparams((1,2,48000,0,"NONE",""))
            data=bytes(96000)+speech+bytes(48000)+speech
            if english:
                with wave.open(io.BytesIO(base64.b64decode(english))) as track:
                    pcm=track.readframes(16000*7)
                data=data.ljust(9*48000*2,b'\0')+b''.join(pcm[i:i+2]*3 for i in range(0,len(pcm),2))
            dst.writeframes(data.ljust(1920000,b'\0'))
        return base64.b64encode(result.getvalue()).decode(),ref.split()
    raise RuntimeError("Missing OpenSLR 66 test audio")

def voice():
    script="""Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$f=New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000,[System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,[System.Speech.AudioFormat.AudioChannel]::Mono)
$m=New-Object System.IO.MemoryStream
$s.SetOutputToAudioStream($m,$f)
$s.Speak('Who is the killer? It was my father.')
$s.Dispose()
[Convert]::ToBase64String($m.ToArray())"""
    data=base64.b64decode(subprocess.check_output(['powershell.exe','-NoProfile','-Command',script]))
    speech=data
    result=io.BytesIO()
    with wave.open(result,"wb") as dst:
        dst.setparams((1,2,16000,0,"NONE",""))
        dst.writeframes((bytes(16000)+speech+bytes(18000)+speech).ljust(640000,b'\0'))
    return base64.b64encode(result.getvalue()).decode()

from playwright.sync_api import expect

html="""<!doctype html><title>Original test film - YouTube</title>
<style>video{display:block;width:420px;height:220px}button{width:60px;height:44px}</style>
<ytd-reel-video-renderer is-active><div id="movie_player" class="html5-video-player">
<video></video><div class="ytp-caption-window-container"></div>
<div class="ytp-right-controls"><button class="ytp-settings-button">Gear</button></div>
</div></ytd-reel-video-renderer>
<script>
const v=document.querySelector("video"), root=document.querySelector("#movie_player");
const wave=new Uint8Array(44+20*16000),h=new DataView(wave.buffer);
function put(i,s){wave.set(new TextEncoder().encode(s),i)}
put(0,"RIFF");put(8,"WAVEfmt ");put(36,"data");
for(const [i,x] of [[4,wave.length-8],[16,16],[24,8000],[28,16000],[40,wave.length-44]])h.setUint32(i,x,true);
for(const [i,x] of [[20,1],[22,1],[32,2],[34,16]])h.setUint16(i,x,true);
for(let i=9*8000;i<10*8000;i++)h.setInt16(44+2*i,Math.sin(i*.35)*6000,true);
v.src=URL.createObjectURL(new Blob([wave],{type:"audio/wav"}));
if(location.pathname==="/watch"){
 const cc=v.addTextTrack("captions","English","en");cc.mode="hidden";
 cc.addCue(new VTTCue(0,1,"Who is the killer?"));cc.addCue(new VTTCue(1,8,"It was my father."));
 cc.addCue(new VTTCue(8,19,"After seek"));
}else{
 document.querySelector(".ytp-caption-window-container").innerHTML='<span class="ytp-caption-segment">Original live text</span>';
}
document.querySelector("button").onclick=()=>v.play()
</script>"""
def case(ctx,cdp,name,unused):
    short="zoo" in name
    if short and "--regular" in sys.argv:return "skipped"
    if "demo" in name:return "fixture"
    page=ctx.new_page()
    page.set_default_timeout(5500)
    url="https://www.youtube.com/"+("shorts/" if short else "watch?v=")+"abcdefghijk"
    page.route("**/*",lambda r:r.fulfill(content_type="text/html",body=html) if r.request.url==url else r.abort())
    page.goto(url)
    page.click("button")
    page.wait_for_function("()=>v.currentTime>0")
    panel=activate(ctx,cdp,page)
    panel.on("pageerror",lambda e:print("panel",str(e)[:100]))
    btn=page.locator("button[aria-label='NoSpoil captions']")
    try:
        assert btn.count()==0
        panel.click("#ytTools summary")
        expect(panel.locator("#ytStart")).to_be_disabled()
        panel.check("#ytGrant")
        if not short:panel.check("#ytAudio")
        panel.click("#ytStart")
        expect(btn).to_be_visible()
        assert page.evaluate('document.querySelector(".ytp-settings-button").previousElementSibling.textContent==="NS"')
        page.evaluate('document.querySelector(".ytp-settings-button").previousElementSibling.remove()')
        expect(btn).to_be_visible()
        if not short:
            panel.wait_for_function("()=>cues.length===3&&reviewFlags?.length")
            btn.click()
            panel.wait_for_function("()=>visible")
            page.evaluate("v.currentTime=1.1")
            panel.wait_for_function("()=>document.querySelector('#ytFinding').textContent.includes('quiet audio')")
            print("PASS track import, local reveal flag and quiet audio onset")
        else:
            expect(panel.locator("#caption")).to_have_text("Original live text")
            btn.click()
            expect(panel.locator("#caption")).to_have_text("")
            btn.click()
            expect(panel.locator("#caption")).to_have_text("Original live text")
        page.evaluate("""()=>{
          const extra=document.createElement('video');
          extra.id='second-player';extra.style.cssText='width:100px;height:80px;display:block';
          root.append(extra);root.classList.add('ad-showing')
        }""")
        expect(btn).to_have_count(0)
        print("PASS controlled ad break removes button")
        expect(panel.locator("#state")).to_have_text("Ad break")
        expect(panel.locator("#caption")).to_have_text("")
        panel.evaluate("""()=>ytUpdate(remote,{kind:'speech',line:'Who is the killer? It was my father.'})""")
        assert panel.evaluate("!remote.speech.length&&!$('ytFinding').textContent")
        page.evaluate("root.classList.replace('ad-showing','ad-interrupting');document.getElementById('second-player').remove()")
        page.wait_for_timeout(500)
        expect(btn).to_have_count(0)
        assert panel.evaluate("!remote.sample&&!remote.local&&!$('caption').textContent")
        page.evaluate("root.classList.remove('ad-interrupting');v.pause();v.currentTime=9")
        expect(btn).to_have_count(1)
        panel.wait_for_function("()=>clock===9&&remote.sample.state==='paused'")
        if not short:
            page.evaluate("""()=>{
              const box=document.createElement('div');box.className='ytp-error';
              box.textContent='Playback failed';root.append(box)
            }""")
            expect(panel.locator("#state")).to_contain_text("YouTube playback error")
            expect(btn).to_have_count(0)
            assert panel.evaluate("!remote.sample&&!remote.local&&!$('caption').textContent")
            page.evaluate("root.querySelector('.ytp-error').remove()")
            expect(btn).to_have_count(1)
            panel.wait_for_function("()=>remote?.sample?.state==='paused'&&clock===9")
            print("PASS player failure clears captions and speech, recovers on same page")
        page.evaluate('v.dispatchEvent(new Event("waiting"))')
        expect(panel.locator("#state")).to_have_text("Buffering")
        if not short:
            # Exercise the native media element across the isolated extension world.
            page.evaluate("window.originalSrc=v.src;v.removeAttribute('src');v.load()")
            expect(panel.locator("#state")).to_contain_text("Waiting for YouTube",timeout=12000)
            assert panel.evaluate("!remote.sample&&!remote.local&&!$('caption').textContent")
            page.evaluate("""async()=>{v.src=window.originalSrc;
              await new Promise(resolve=>v.addEventListener('loadedmetadata',resolve,{once:true}));
              v.currentTime=9}""")
            panel.wait_for_function("()=>remote?.sample?.state==='paused'&&clock===9")
            print("PASS extended buffering hold with no speech or caption leakage")
            expect(panel.locator("#caption")).to_have_text("After seek")
        else:
            expect(panel.locator("#caption")).to_have_text("")
        page.evaluate('v.playbackRate=1.5;v.play()')
        panel.wait_for_function("()=>clock>9.3&&remote.sample.rate===1.5")
        if not short:expect(panel.locator("#caption")).to_have_text("After seek")
        if not short and "--voice" in sys.argv:
            speech=voice()
            panel.evaluate("""()=>{const review=ytReview;window.voiceFlag=false;
              ytReview=(r,line,source)=>{
               review(r,line,source);
               if(source==='speech'&&$('ytFinding').textContent.includes('spoken reveal'))window.voiceFlag=true
              }
            }""")
            page.evaluate("""async s=>{v.pause();v.playbackRate=1;
              const bytes=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
              v.src=URL.createObjectURL(new Blob([bytes],{type:"audio/wav"}));await v.play()}""",speech)
            panel.wait_for_function("()=>remote?.speech?.length>0",timeout=17000)
            panel.wait_for_function("()=>remote?.speech?.some(row=>/killer|father/i.test(row.text))",timeout=12000)
            panel.wait_for_function("()=>window.voiceFlag",timeout=11000)
            print("PASS synthetic speech recognized and flagged as spoken reveal through video, local helper and companion")
        if short:page.evaluate('history.pushState({},"","/shorts/lmnopqrstuv")')
        else:
            panel.select_option("#language","te")
            panel.wait_for_function("()=>!remote&&!$('ytGrant').checked&&!$('ytAudio').checked")
            print("PASS changing speech language closes the old session")
            if "--telugu" in sys.argv:
                audio,reference=telugu_clip(speech if "--voice" in sys.argv else None)
                expect(btn).to_have_count(0)
                panel.check("#ytGrant")
                panel.check("#ytAudio")
                panel.click("#ytStart")
                expect(btn).to_have_count(1)
                page.evaluate("""async s=>{v.pause();v.playbackRate=1;
                  const data=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
                  v.src=URL.createObjectURL(new Blob([data],{type:"audio/wav"}));await v.play()}""",audio)
                panel.wait_for_function("""words=>remote?.speech?.some(row=>
                    words.filter(w=>row.text.includes(w)).length>=2)""",arg=reference,timeout=18000)
                hits=panel.evaluate(r"""words=>Math.max(...remote.speech.map(row=>
                    words.filter(w=>row.text.split(/\s+/).includes(w)).length))""",reference)
                print("PASS browser captured Telugu, best exact word overlap",hits,"of",len(reference))
                if "--voice" in sys.argv:
                    panel.evaluate("window.voiceFlag=false")
                    panel.wait_for_function("()=>remote?.speech?.some(row=>/killer|father/i.test(row.text))",timeout=16000)
                    panel.wait_for_function("()=>window.voiceFlag",timeout=10000)
                    print("PASS English spoken reveal after Telugu audio without changing language")
            panel.click("#stop")
        expect(btn).to_have_count(0)
        panel.wait_for_function("()=>typeof remote!=='undefined'&&typeof raw!=='undefined'&&!remote&&!raw")
        return "PASS "+("Short and live CC" if short else "watch")+": opt-in, gear adjacency, remount, toggle, ad, pause, seek, waiting, rate, cleanup"
    except Exception:
        print(panel.evaluate("[$('notice').textContent,$('ytStatus').textContent,$('ytTrack').textContent,$('ytFinding').textContent,$('state').textContent,reviewFlags]"))
        raise
    finally:
        panel.close();page.close()

if __name__=="__main__":
    clean()
    print("Setup",hashlib.sha256(setup.read_bytes()).hexdigest())
    subprocess.run([str(setup),"--install"],check=True)
    try:
        public.inspect=case
        with sync_playwright() as pw:
            for browser in ("chromium","edge"):run(pw,browser)
    finally:
        subprocess.run([str(setup),"--remove"],check=True)
        clean()
