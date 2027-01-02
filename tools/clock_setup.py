"""Build the self-contained per-user Windows installer after sync_bundle.py."""
import hashlib, subprocess, os
from pathlib import Path
build = Path("build")
compiler = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
out = build/"NoSpoilSetup.exe"
subprocess.run([str(compiler),"/target:winexe","/nologo","/optimize+","/platform:x64",
                "/reference:System.IO.Compression.dll","/reference:System.Windows.Forms.dll",
                "/reference:System.Drawing.dll","/out:"+str(out),
                "/resource:"+str(build/"NoSpoil-sync-local.zip")+",payload",
                str(Path("tools/ClockSetup.cs").resolve())],check=True)
print(out.name, hashlib.sha256(out.read_bytes()).hexdigest())
