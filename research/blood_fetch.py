"""Lab only, verified Linux compiler. Extract in disposable offline container."""
import requests,hashlib
from pathlib import Path
p=Path("research/lab/blood.tar.gz")
url="https://github.com/anomalyco/blood/releases/download/v0.0.28/blood-0.0.28-linux-x86_64.tar.gz"
r=requests.get(url,timeout=300)
if r.status_code!=200:raise RuntimeError(r.status_code)
if hashlib.sha256(r.content).hexdigest()!="6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b":raise ValueError('integrity')
p.write_bytes(r.content)
print("0.0.28 verified",len(r.content))
