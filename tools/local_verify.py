"""Fail if a local package, source or verified checkpoint log has drifted.
Run from the Git root after collecting the unpacked test matrix. No network.
"""
import hashlib
import json
import re
import zipfile
from pathlib import Path
from owner_local import collect
from platform_cases import CASES

build = Path("build")


def require(condition, context):
    if not condition:
        raise ValueError(context)


def log(kind, name):
    data = (build / f"{kind}-checks/{name}.txt").read_text("utf8")
    require("Traceback" not in data and "FAIL" not in data and "PASS" in data, name)
    return data


def verify():
    facts = {}
    for kind in ("companion", "extension", "desktop"):
        path = build / f"NoSpoil-{kind}-local.zip"
        digest = facts[kind] = hashlib.sha256(path.read_bytes()).hexdigest()
        for doc in ("STATUS.md", "research/toolbar-local.md"):
            require(f"| {path.name} | `{digest}` |" in Path(doc).read_text("utf8"), doc)
        with zipfile.ZipFile(path) as z:
            require(z.testzip() is None, path)
            names = z.namelist()
            require(len(names) == len(set(names)) and all(Path(n).name == n for n in names), path)
            folder = build/f"{kind}-local"
            require(set(names) == {p.name for p in folder.iterdir()}, folder)
            for n in names:
                require(z.read(n) == (folder/n).read_bytes(), n)
            for n in ("languages.js", "local.js", "companion.js", "companion.css", "companion.html"):
                source = (Path("web/companion") if n.startswith("companion") else Path("web"))/n
                require(z.read(n) == source.read_bytes(), source)
            require(z.read("platforms.js")==Path("web/companion/platforms.js").read_bytes(),"service routes")
            require(z.read("align.js")==Path("web/companion/align.js").read_bytes(),"audio sync")
            if kind == "desktop":
                require(z.read("catalog.py")==Path("tools/catalog.py").read_bytes(),"desktop catalog")
            if kind == "companion":
                require(z.read("open.js") == Path("web/companion/open.js").read_bytes(), "open.js")
                manifest = json.loads(z.read("manifest.json"))
                require(not manifest.get("host_permissions") and not manifest.get("content_scripts"), "site access")
            if kind == "desktop":
                embedded = z.read("worker-source.js").split(b"const dialogueWorkerCode=")[-1].rstrip(b";")
                require(json.loads(embedded) == Path("web/languages.js").read_text("utf8"), "worker source")
        for job in ("finder", "finder-live"):
            require(log("local", job).count(digest) == 2, job)
        print(kind, digest)

    for job in ("libraries", "layouts", "hosts", "mini", "review", "pipeline", "headed", "access", "removal"):
        require(log("action", job).count(facts["companion"]) == 2, job)
    libraries=log("action","libraries")
    layouts=log("action","layouts")
    for browser in ("chromium","edge"):
        for name in ("artplayer","dplayer","plyr"):
            require(f"PASS native settings menu {browser} {name}" in
                    (log("action","hosts") if name=="plyr" else libraries), name+" menu")
        require(f"PASS native fullscreen control {browser} xgplayer" in libraries,"xgplayer")
        for name in ("artplayer","dplayer"):
            for mode in ("Native","Fullscreen"):
                require(f"{mode} pixel gaps {browser} {name} [0, 0]" in libraries, name+" bounds")
    for direction in ("top","side","bottom","rtl"):
        require(layouts.count(f"PASS pixel restoration {direction}")==2,direction+" clean frame")
        for wrap in ("bare","menu","tooltip"):
            require(layouts.count(f"PASS geometry {direction} {wrap} gap 3 px")==2,direction+" "+wrap)
    require(layouts.count("PASS wrong toolbar")==2,"unrelated controls")
    for suffix in ("","-confirm"):
        hostlog=log("action","hosts"+suffix)
        layoutlog=log("action","layouts"+suffix)
        require(hostlog.count(facts["companion"])==layoutlog.count(facts["companion"])==2,"repeat package")
        require(layoutlog.count("PASS geometry")==24 and layoutlog.count("PASS pixel restoration")==8,"repeat layouts")
        for name in ("mediachrome","vidstack","plyr","shaka","videojs"):
            require(hostlog.count("PASS "+name+" one adjacent button")==2,"repeat "+name)
        require(hostlog.count("PASS live public catalog")==2,"repeat catalog")
    menus = log("action", "menus")
    mini = log("action", "mini")
    require(len({brand for _,_,brand,_ in CASES})==12 and len(CASES)==18,"service fixtures")
    for host,_,brand,_ in CASES:
        for engine in ("chromium","edge"):
            require(menus.count(f"PASS {engine} {host} {brand} native context menu")==1,host)
        require(mini.count("PASS mini "+host+" label")==2,host)
        require(log("local","rights").count(host+" intercepted origin, blocked attach")==2,host)
        require(log("local","dock-live").count("PASS intercepted title only "+host+" ")==2,host)
    for job in ("extended","titles"):
        observations=log("local",job)
        require(observations.count(facts["companion"])==2 and "UNEXPECTED" not in observations,job)
        require(observations.count("Verified public pages")==2,job)
        for brand in {row[2] for row in CASES}:
            prefix="PASS public title " if job=="titles" else "PASS "
            require(observations.count(prefix+brand+" ")+observations.count("UNAVAILABLE "+brand+" ")==2,brand)
    require(log("local","extended").count("Verified public pages 12 of 12")==2,"public activations")
    titles=log("local","titles")
    for brand in ("YouTube","JioHotstar","Netflix","Prime Video","aha","SonyLIV","Sun NXT","Airtel Xstream Play"):
        require(titles.count("PASS public title "+brand+" query '")==2,brand+" public movie")
    for brand in ("JioCinema","MX Player"):
        require(titles.count("PASS public title "+brand+" query withheld")==2,brand+" generic")
    film=log("local","open-film")
    require(film.count(facts["companion"])==film.count("automatic public SRT and local scan")==2,"public film")
    require("PASS 12 services, 85 menu patterns" in log("local","dialogue"),"route table")
    dock = log("local", "dock-live")
    require(dock.count(facts["companion"]) == dock.count("PASS owner slot") == 2, "owner slots")
    require(dock.count("PASS live gear reassignment")==2,"live placement")
    require(log("action","review").count("PASS full track multilingual continuity")==2,"continuity")
    require(log("local", "offline-review").count("PASS seven native") == 2, "local review")
    journey = log("local", "journey")
    require(facts["desktop"] in journey and "match_paused=True" in journey and "match_resumed=True" in journey, "VLC")
    require(log("local", "stress").count(facts["desktop"]) == 2, "stress")
    lines = log("local", "dialogue").splitlines()
    for name, sizes in [("continuity", (62,50)), ("confession", (50,283)), ("reverse", (24,147)), ("family", (64,212)), ("clues", (34,76)), ("declarations", (20,52))]:
        row = json.loads(lines[lines.index(name+".mjs")+1])
        require((row["positive"], row["ordinary"]) == sizes and not row["missed"] and not row["falseAlerts"], name)
    require(log("action","review").count("PASS final role highlights")==2,"final roles")
    require(dock.count("PASS replacement Settings buttons in 22")==2,"localized placement")
    translations = json.loads((build/"local-checks/translations.json").read_bytes())
    require(translations["package"]==facts["companion"],"translation digest")
    records=translations["imports"]
    require(len(records)>=22 and len({e["digest"] for e in records})>=21,"translation inputs")
    require(all(e["ok"] and e["count"]+e["gaps"]==e["expected"] for e in records),"translation gaps")
    require(sum(e["count"] for e in records)>=1690,"translation count")
    unique={e["digest"]:e for e in records if e["work"]=="tos"}
    require(len(unique)==21,"distinct translation probes")
    languages=set("en te mixed hi ta kn ml bn fr de es pt it ru ar zh ja ko".split())
    for e in unique.values():
        rows=e["context"]
        require(len(rows)==18 and {r["lang"] for r in rows}==languages,"context probes")
        require(all((r["hits"],r["controls"],r["badSpan"])==(3,0,0) for r in rows),"context outcomes")
    passes=log("local","translations")
    require(facts["companion"] in passes and passes.count("zero HTTP")==2,"translation replay")
    for job in ("chromium", "edge", "annotation", "study", "prefix"):
        log("local", job)
    for job in ("public", "public-confirm"):
        pages = log("local", job)
        require(pages.count(facts["companion"]) == 2 and pages.count("Verified public pages 6 of 6") == 2, job)
        for brand in ("YouTube", "JioHotstar", "Netflix", "Prime Video", "aha", "ZEE5"):
            require(pages.count("PASS "+brand+" 200 public page") == 2, brand)
    require(log("action","review").count("PASS five fresh English") == 2, "Companion action answers")
    stress = json.loads((build/"dialogue-stress.json").read_bytes())
    require(len(stress) == 48, "stress sample")
    for group, size in (("novel", 12), ("repeated", 12), ("ordinary", 24)):
        rows = [r for r in stress if r["group"]==group]
        require(sorted(r["id"] for r in rows)==list(range(size)), group)
        for row in rows:
            require([f["cue"] for f in row["flags"]]==([2] if group=="novel" else []), (group,row["id"]))
    require("PASS exact five" in log("local","stress"), "boundary matching")
    action = json.loads(lines[lines.index("action_answers.mjs")+1])
    require(action==dict(positive=20,ordinary=43,misses=[],alerts=[]),"English and Telugu action arguments")
    app = build / "NoSpoil-embed-local.pyz"
    digest = hashlib.sha256(app.read_bytes()).hexdigest()
    for doc in ("STATUS.md","research/toolbar-local.md"):
        require(digest in Path(doc).read_text("utf8"), doc)
    live = log("local","embed")
    require(digest in live and live.count("live documented player clock, SRT transition")==2, "embed playback")
    require(live.count("isolated automatic scan")==2 and live.count("controlled API")==2, "embed local")
    with zipfile.ZipFile(app) as bundle, zipfile.ZipFile(build/"NoSpoil-companion-local.zip") as base:
        require(bundle.testzip() is None, app)
        require(bundle.read("__main__.py")==Path("tools/embed_local.py").read_bytes(), "launcher")
        for name in ("languages.js","engine.js","LICENSE","NOTICE.md"):
            require(bundle.read(name)==base.read(name), name)
        for path in Path("web/embed").iterdir():
            if path.is_file():
                require(bundle.read(path.name)==path.read_bytes(), path)
    access = log("local","embed-access")
    require(digest in access and access.count("keyboard disclosure")==2 and access.count("'violations': []")==6, "embed accessibility")
    mobile = log("local","mobile")
    require(mobile.count(facts["desktop"])==2 and mobile.count("frozen page")==2, "desktop emulation")
    print("embed",digest)
    require(log("action","mini").count("PASS temporary grant loss")==2,"temporary grant recovery")
    require(log("action","review").count("PASS multilingual admissions")==2,"admissions")
    path=build/"NoSpoil-player-local.zip"
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    for doc in ("STATUS.md","research/toolbar-local.md"):
        require(digest in Path(doc).read_text("utf8"),doc)
    with zipfile.ZipFile(path) as z:
        expected=collect()
        require(z.testzip() is None and z.namelist()==list(expected),"player files")
        for name,source in expected.items():
            require(z.read(name)==source,name)
    owner=log("local","owner")
    require(owner.count(digest)==2 and owner.count("PASS adjacent Settings")==2 and
            owner.count("PASS grant withdrawal")==2 and owner.count("'violations': []")==6,"native player")
    require("later_matches=True" in journey and "delivered_frames=" in journey,"VLC frame checks")
    repeat=log("local","journey-confirm")
    for result in [journey,repeat]:
        require("PASS desktop missing service table rejected" in result, "incomplete desktop")
        require(all(field in result for field in (facts["desktop"],"match_paused=True","match_resumed=True","later_matches=True","rollback and removal")), "repeated installation and playback")
        m=re.search(r"resume_position=(\d+) delivered_frames=(\d+) pixels=(\d+) later_position=(\d+)",result)
        require(m is not None and int(m[1])>12500 and int(m[2])>0 and int(m[3])>0 and int(m[4])>int(m[1]), "advancing resume")
    print("player",digest)
    quality = (build/"local-checks/quality.txt").read_text("utf8")
    require("Ran 19 tests" in quality and quality.strip().endswith("OK"), "quality checks")
    rust = (build/"local-checks/rust.txt").read_text("utf8")
    require(sum(map(int, re.findall(r"(\d+) passed", rust))) == 20 and "FAILED" not in rust, "Rust checks")
    data = json.loads((build/"prefix-diagnostic.json").read_bytes())
    require(data["qualified"] is False and data["human_examples"] == 0, "research scope")
    for model in data["models"].values():
        require(len(model["records"]) == 30 and len(model["stress"]) == 180, "model evaluation")
    print("PASS local ZIP contents, source and matrix records. No promotion.")


if __name__ == "__main__":
    verify()
