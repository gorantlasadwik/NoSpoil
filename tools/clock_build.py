"""Compile the Windows media clock without installing or registering it."""
from pathlib import Path
import os, subprocess, sys, zipfile
fx=Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319"
sdk=Path(os.environ["ProgramFiles(x86)"])/"Windows Kits/10/UnionMetadata"
meta=max(sdk.glob("10.*/Windows.winmd"),key=lambda p:tuple(map(int,p.parent.name.split("."))))
out=Path("build/NoSpoilClock.exe")
out.parent.mkdir(exist_ok=True)
compiler=[str(fx/"csc.exe"),"/nologo","/optimize+","/platform:x64","/target:exe",
    "/reference:"+str(meta),
    *["/reference:"+str(fx/(name+".dll")) for name in ("System.Runtime","System.Runtime.WindowsRuntime",
        "System.Runtime.InteropServices.WindowsRuntime","System.Web.Extensions","System.Collections","System.Threading.Tasks")],
    ]
compiler.extend("/reference:"+str(fx/"WPF"/(lib+".dll")) for lib in ("UIAutomationClient","UIAutomationTypes","WindowsBase"))
def compile_host(source,exe):
    subprocess.run(compiler+["/out:"+str(exe),str(Path(source).resolve())]+([str(Path("tools/ControlClock.cs").resolve()),str(Path("tools/OfflineSpeech.cs").resolve()),str(Path("tools/TeluguSpeech.cs").resolve())] if source=="tools/NoSpoilClock.cs" else []),check=True)
compile_host("tools/NoSpoilClock.cs",out)
if "--fixture" in sys.argv:
    compile_host("tools/clock_fixture.cs",Path("build/ClockFixture.exe"))
with zipfile.ZipFile("build/NoSpoil-clock-local.zip","w",zipfile.ZIP_DEFLATED) as archive:
    for source in (out,Path("docs/clock.md"),Path("LICENSE"),Path("tools/NoSpoilClock.cs"),Path("tools/ControlClock.cs"),Path("tools/OfflineSpeech.cs"),Path("tools/TeluguSpeech.cs")):
        archive.write(source,source.name)
