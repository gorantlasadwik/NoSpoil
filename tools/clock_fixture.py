"""Offline inputs for the clock tests. No service requests or subscription accounts."""
import io, random, wave
from playwright.sync_api import expect
from platform_cases import CASES

def example(length=45,delay=1.2,slope=0):
    rng=random.Random(102)
    spans=[]
    i=10
    while i<length*10-42:
        j=i+rng.randint(6,21)
        spans.append((i,j))
        i=j+rng.randint(6,24)
    def stamp(t):
        return f"00:{t//600:02}:{t//10%60:02},{t%10}00"
    srt="\n\n".join(f"{k}\n{stamp(a)} --> {stamp(b)}\nLine {k}" for k,(a,b) in enumerate(spans,1))
    buf=io.BytesIO()
    with wave.open(buf,"wb") as out:
        out.setparams((1,2,8000,0,"NONE",""))
        for t in range(length*10):
            on=any(a<=t*(1-slope)-delay*10<b for a,b in spans)
            out.writeframesraw(rng.randbytes(1600) if on else bytes(1600))
    return (dict(name="test.srt",mimeType="text/plain",buffer=srt.encode()),
            dict(name="test.wav",mimeType="audio/wav",buffer=buf.getvalue()))

def youtube(p,frame,channel):
    sub,ref=example()
    p.set_input_files("#file",sub)
    expect(p.locator("#toggle")).to_be_enabled()
    p.set_input_files("#reference",ref)
    expect(p.locator("#alignmentNote")).to_contain_text("1200 ms")
    p.click("#toggle")
    frame.evaluate("state=1;t=1.3")
    expect(p.locator("#caption")).to_be_empty()
    frame.evaluate("state=2;t=2.35")
    expect(p.locator("#caption")).to_have_text("Line 1")
    frame.evaluate("state=2;t=1")
    print("PASS",channel,"YouTube controlled embed applies WAV delay and follows seek",flush=True)

def services(page,ctx,cdp,ext,kind,activate):
    import html
    sub,ref=example()
    for index,(host,path,brand,label) in enumerate(CASES):
        url="https://"+host+path
        page.route(url,lambda r:r.fulfill(content_type="text/html",body="<title>"+html.escape(label)+"</title>"))
        page.goto(url+"#private-canary")
        with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
        panel=opened.value
        panel.set_default_timeout(5500)
        expect(panel.locator("#systemClock")).to_be_visible()
        panel.route("https://**/*",lambda r:r.abort())
        panel.evaluate("""()=>{
          chrome.permissions.request=async()=>true;
          chrome.runtime.connectNative=name=>{
           if(name!=="org.nospoil.clock")throw Error("unexpected host");
           return {onMessage:{addListener:f=>window.sampleClock=f},onDisconnect:{addListener:f=>window.quit=f},
            postMessage:req=>window.requestData=req,disconnect:()=>window.dropped=true}
          };
          chrome.scripting.executeScript=()=>{throw Error('unexpected page access')}
        }""")
        panel.set_input_files("#file",sub)
        expect(panel.locator("#show")).to_be_enabled()
        panel.set_input_files("#reference",ref)
        expect(panel.locator("#alignmentNote")).to_contain_text("1200 ms")
        panel.click("#systemClock")
        panel.wait_for_function("()=>!!window.requestData")
        assert panel.evaluate("requestData.service") == brand
        assert panel.evaluate("Object.keys(requestData).length===3&&!JSON.stringify(requestData).includes('private-canary')")
        panel.click("#show")
        def send(t,state="paused",rate=1):
            panel.evaluate("m=>sampleClock(m)",dict(at=t,state=state,duration=45,rate=rate))
        send(2.35)
        expect(panel.locator("#caption")).to_have_text("Line 1")
        send(.2)
        expect(panel.locator("#caption")).to_be_empty()
        send(2.35,"playing",1.5)
        panel.wait_for_function("()=>clock>2.4")
        send(2.35)
        assert panel.evaluate("clock===2.35&&remote.sample.state==='paused'")
        send(2.35,"waiting")
        expect(panel.locator("#caption")).to_be_empty()
        send(2.35)
        expect(panel.locator("#caption")).to_have_text("Line 1")
        if index==0:
            panel.wait_for_function("()=>!remote",timeout=3000)
        elif index==1:
            page.evaluate("document.title='Another episode'")
            expect(panel.locator("#clockStatus")).to_have_text("")
        else:
            panel.evaluate("sampleClock({state:'ambiguous'})")
        expect(panel.locator("#caption")).to_be_empty()
        assert panel.evaluate("dropped&&!remote&&!linked")
        if index==0:
            long_sub,long_ref=example(360,1.0,.002)
            panel.set_input_files("#file",long_sub)
            expect(panel.locator("#show")).to_be_enabled()
            panel.set_input_files("#reference",long_ref)
            expect(panel.locator("#alignmentNote")).to_contain_text("Audio matched")
            times=panel.evaluate("[correction.subtitle(1),correction.subtitle(351.7)]")
            assert abs(times[0])<.21 and abs(times[1]-350)<.21,times
            print("PASS",kind,"six-minute drift",times,flush=True)
            panel.evaluate("$('resetSync').click()")
            assert panel.evaluate("correction.subtitle(350)===350")
        panel.close()
        page.unroute(url)
        print("PASS",kind,brand,host,"mock Windows clock + real local WAV, seek, rate, pause and loss",flush=True)
