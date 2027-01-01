"""Local detector stress. Uses the packaged browser workers, offline, with no timing edits."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile
from playwright.sync_api import sync_playwright

sys.path.insert(0, 'research')
from challenge import pairs, controls

# Same authored development controls as research/availability.py, with
# earlier-disclosure repeats and a future-text invariance check.
def build_cases():
    cases = []
    for i, (earlier, q, reply, _) in enumerate(pairs):
        cases.append(("novel", i, [q, reply]))
        cases.append(("repeated", i, [earlier, "Wait a moment.", "Tell me again.", q, reply]))
    for i, (q, reply) in enumerate(controls):
        cases.append(("ordinary", i, [q, reply]))
    return cases


def evaluate(browser, url):
    page = browser.new_page(offline=True)
    problems = []
    page.on("pageerror", lambda e: problems.append(str(e)))
    page.on("request", lambda r: problems.append("request") if r.url.startswith(("http", "ws")) else None)
    page.goto(url)
    cases = build_cases()
    results = page.evaluate(r"""async cases=>{
      const run=lines=>{
        const cues=lines.map((text,i)=>({id:i+1,text,start:i*3000000,end:i*3000000+2000000}));
        const stamp=n=>"00:00:"+String(n).padStart(2,"0")+",000";
        const source=cues.map((c,i)=>c.id+"\n"+stamp(i*3)+" --> "+stamp(i*3+2)+"\n"+c.text+"\n").join("\n");
        return new Promise((resolve,reject)=>{
          dialogueReview.scan([cues,"","en"],source,flags=>{
            if(flags.some(f=>!f.review_only||"time" in f||"text" in f))reject(Error("unsafe record"));
            else resolve(flags)
          },()=>reject(Error("worker failed")))
        })
      };
      const answers=[];
      for(const [group,id,lines] of cases){
        const flags=await run(lines);
        const next=await run([...lines,"The killer is my sister."]);
        if(JSON.stringify(flags)!==JSON.stringify(next.filter(f=>f.cue<=lines.length)))throw Error("future dependency");
        const highlights=flags.map(f=>dialogueReview.excerpt(lines[f.cue-1],f)?.[1]);
        answers.push({group,id,flags,highlights})
      }
      return answers
    }""", cases)
    assert not problems, problems
    assert len(results) == len(cases)
    return results


if __name__ == '__main__':
    package = Path('build/NoSpoil-desktop-local.zip')
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    previous = None
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        with zipfile.ZipFile(package) as z:
            z.extractall(td)
        for channel in ['chrome', 'msedge']:
            browser = pw.chromium.launch(channel=channel, headless=True)
            results = evaluate(browser, (Path(td)/'index.html').as_uri())
            if previous is not None:
                assert results == previous
            previous = results
            hits = [row['id'] for row in results if row['group']=='novel' and any(f['cue']==2 for f in row['flags'])]
            alerts = [(row['group'],row['id']) for row in results if row['group']!='novel' and row['flags']]
            print(channel, browser.version, digest, "detected of 12", hits, "false alerts of 36", alerts, flush=True)
            browser.close()
        for row in results:
            spans = row.pop('highlights')
            if row['group']=='novel' and row['id'] in (3, 4, 6, 9, 11):
                _, _, reply, start = pairs[row['id']]
                assert spans == [' '.join(reply.split()[start:])], (row['id'], spans)
        print("PASS exact five recovered spans against the original scripted boundaries")
        Path('build/dialogue-stress.json').write_text(json.dumps(results,indent=2), encoding='utf8')
        assert not alerts, alerts
        assert hits == list(range(len(pairs)))
        print("PASS agreement, prefix invariance, no control flags and no network. Development only.")
