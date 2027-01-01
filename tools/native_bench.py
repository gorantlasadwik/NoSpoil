"""Thirty same-process Rust release repetitions and five process launches via check.py."""
from pathlib import Path
import json,subprocess,statistics,hashlib,platform,os
exe=Path("target/release/examples/profile.exe")
if os.name!='nt':exe=exe.with_suffix('')
r=subprocess.run([str(exe)],capture_output=True,check=True)
samples=list(map(json.loads,r.stdout.splitlines()))
summary={}
for k in samples[0]:
    s=sorted(x[k] for x in samples)
    summary[k]=dict(median=statistics.median(s),p95=s[28],variance=statistics.variance(s))
print(summary)
Path("evidence/profile-08.json").write_text(json.dumps(dict(units="microseconds",warm=samples,summary=summary,host=platform.platform(),exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest()),indent=2))
