"""Materialize pinned whisper.cpp CPU assets only for Windows Sync builds."""
from pathlib import Path
import hashlib,zipfile,shutil

def payload(build):
    def obtain(name,url,digest):
        path=build/name
        local=Path("../../research/lab")/name
        if not path.exists():
            if local.exists():
                shutil.copyfile(local,path)
            else:
                raise FileNotFoundError("Place "+url+" in "+str(path))
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError("Check pinned asset "+name)
        return path
    archive=obtain("whisper-bin-x64.zip","https://github.com/ggml-org/whisper.cpp/releases/download/v1.8.2/whisper-bin-x64.zip",
                   "b1514ebc099765e39fa37eb780b92a140a94c86bb0b3b3d98226b38825979732")
    with zipfile.ZipFile(archive) as z:
        for name in ("whisper-cli.exe","whisper.dll","ggml.dll","ggml-base.dll","ggml-cpu.dll"):
            yield name,z.read("Release/"+name)
    for name,url,digest in [
        ("ggml-tiny.bin","https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-tiny.bin",
         "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21"),
        ("whisper-cpp-LICENSE.txt","https://raw.githubusercontent.com/ggml-org/whisper.cpp/v1.8.2/LICENSE",
         "e562a2ddfaf8280537795ac5ecd34e3012b6582a147ef69ba6a6a5c08c84757d"),
        ("openai-license.txt","https://raw.githubusercontent.com/openai/whisper/v20250625/LICENSE",
         "b5d65a59060e68c4ff940e1eddfa6f94b2d68fdf58ed7f4dd57721c997e35e9d")]:
        yield name,obtain(name,url,digest).read_bytes()
