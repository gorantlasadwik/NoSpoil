use nospoil::*;
use serde_json::json;
use std::{
    env,
    fs::{self, File, OpenOptions},
    io::{Read, Write},
    path::{Path, PathBuf},
    time::Instant,
};

fn read(path: &Path) -> Result<Vec<u8>> {
    let mut b = Vec::new();
    File::open(path)
        .map_err(|_| "permission_denied")?
        .take((LIMIT + 1) as u64)
        .read_to_end(&mut b)
        .map_err(|_| "bad_input")?;
    if b.len() > LIMIT {
        return Err("input_limit".into());
    }
    Ok(b)
}
// A hard link publishes the fully synced inode without replacing a racing writer.
fn publish(path: &Path, data: &[u8], subtitle: bool) -> Result<()> {
    publish_with(path, data, subtitle, |file, data| {
        file.write_all(data)?;
        file.sync_all()
    })
}
fn publish_with(
    path: &Path,
    data: &[u8],
    subtitle: bool,
    write: impl FnOnce(&mut File, &[u8]) -> std::io::Result<()>,
) -> Result<()> {
    let tmp = path.with_file_name(format!(
        ".nospoil-{}-{}.part",
        std::process::id(),
        &digest(data)[..12]
    ));
    let mut opts = OpenOptions::new();
    opts.create_new(true).read(true).write(true);
    // NTFS removes this staging name even if the writer is forcibly terminated.
    // The destination is a distinct link, created only after sync and validation.
    #[cfg(windows)]
    {
        use std::os::windows::fs::OpenOptionsExt;
        const FILE_FLAG_DELETE_ON_CLOSE: u32 = 0x04000000;
        opts.custom_flags(FILE_FLAG_DELETE_ON_CLOSE);
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.mode(0o600);
    }
    let mut file = opts.open(&tmp).map_err(|_| "storage")?;
    let res = (|| {
        write(&mut file, data).map_err(|_| "storage")?;
        let saved = read(&tmp)?;
        if saved != data {
            return Err("integrity".into());
        }
        if subtitle {
            parse(&saved)?;
        }
        fs::hard_link(&tmp, path).map_err(|e| {
            if e.kind() == std::io::ErrorKind::AlreadyExists {
                "collision"
            } else {
                "storage"
            }
        })?;
        Ok(())
    })();
    drop(file);
    #[cfg(not(windows))]
    fs::remove_file(tmp).map_err(|_| "cleanup")?;
    res
}
fn require_format(t: &Track, path: &Path) -> Result<()> {
    if !path
        .extension()
        .unwrap_or_default()
        .eq_ignore_ascii_case(if t.vtt { "vtt" } else { "srt" })
    {
        return Err("conversion_review".into());
    }
    Ok(())
}
fn arg(a: &[String], i: usize) -> Result<&str> {
    a.get(i).map(String::as_str).ok_or("usage".into())
}
fn batch(dir: &Path, action: &str) -> Result<i32> {
    if !matches!(action, "plan" | "run" | "resume") {
        return Err("usage".into());
    }
    let mut files: Vec<_> = fs::read_dir(dir)
        .map_err(|_| "permission_denied")?
        .filter_map(|e| e.ok())
        .filter(|e| e.file_type().is_ok_and(|f| f.is_file()))
        .map(|e| e.path())
        .filter(|p| {
            let s = p.file_name().unwrap().to_string_lossy().to_lowercase();
            (s.ends_with(".srt") || s.ends_with(".vtt")) && !s.contains(".nospoil.")
        })
        .collect();
    files.sort();
    let mut errors = 0;
    let mut done = 0;
    let mut skipped = 0;
    let mut seen = std::collections::HashMap::new();
    let mut duplicates = 0;
    for (i, path) in files.iter().enumerate() {
        if dir.join(".nospoil-cancel").exists() {
            return Err("cancelled".into());
        }
        let ext = path.extension().unwrap().to_string_lossy();
        let output = path.with_extension(format!("nospoil.{ext}"));
        let mut duplicate_of = None;
        let result = (|| -> Result<&str> {
            let bytes = read(path)?;
            let t = parse(&bytes)?;
            require_format(&t, path)?;
            let first = *seen.entry(t.digest.clone()).or_insert(i + 1);
            if first != i + 1 {
                duplicates += 1;
                duplicate_of = Some(first);
            }
            let config = path.with_extension(format!("{ext}.nospoil.json"));
            let snapshot = if config.try_exists().map_err(|_| "permission_denied")? {
                if config.is_symlink() {
                    return Err("linked_project".into());
                }
                Some(read(&config)?)
            } else {
                None
            };
            let p = if let Some(data) = &snapshot {
                serde_json::from_slice(data).map_err(|_| "bad_project")?
            } else {
                t.project()
            };
            let text = t.export(&p)?;
            if output.is_symlink() {
                return Err("collision".into());
            }
            if output.try_exists().map_err(|_| "permission_denied")? {
                if action == "resume" && read(&output)? == text.as_bytes() {
                    skipped += 1;
                    return Ok("identical");
                }
                return Err("collision".into());
            }
            if dir.join(".nospoil-cancel").exists() {
                return Err("cancelled".into());
            }
            if action == "plan" {
                return Ok("available");
            }
            if read(path)? != bytes {
                return Err("stale_source".into());
            }
            if config.is_symlink()
                || match snapshot {
                    Some(data) => data != read(&config)?,
                    None => config.try_exists().map_err(|_| "permission_denied")?,
                }
            {
                return Err("stale_project".into());
            }
            publish(&output, text.as_bytes(), true)?;
            done += 1;
            Ok("saved")
        })();
        if matches!(&result,Err(e) if e=="cancelled") {
            return Err("cancelled".into());
        }
        let status = result.map(str::to_owned).unwrap_or_else(|e| {
            errors += 1;
            e
        });
        println!(
            "{}",
            json!({"item":i+1,"status":status,"same_source_as":duplicate_of})
        );
    }
    println!(
        "{}",
        json!({"count":files.len(),"saved":done,"errors":errors,"skipped":skipped,"repeated_sources":duplicates})
    );
    Ok(if errors > 0 { 2 } else { 0 })
}
fn run(a: &[String]) -> Result<i32> {
    let command = arg(a, 1)?;
    if command == "--help" {
        println!("audit FILE PROJECT REPORT_JSON");
        println!("detect FILE [2|8] [AUDIO_LEVELS_JSON]");
        println!("inspect|analyse FILE\nevidence FILE WORDS_JSON EDITION\nproject FILE PROJECT EDITION LANG [ID:WORD:MICROSECONDS ...]\nvalidate FILE PROJECT\nexport FILE PROJECT OUTPUT\noriginal FILE OUTPUT\nbatch DIR plan|run|resume\ntranscribe FILE");
        return Ok(0);
    }
    if command == "transcribe" {
        return Err("missing_model".into());
    }
    let file = PathBuf::from(arg(a, 2)?);
    if command == "batch" {
        return batch(&file, arg(a, 3)?);
    }
    let start = Instant::now();
    let bytes = read(&file)?;
    let io = start.elapsed();
    if matches!(
        file.extension()
            .and_then(|x| x.to_str())
            .unwrap_or_default()
            .to_ascii_lowercase()
            .as_str(),
        "ass" | "ssa"
    ) {
        let script = nospoil::legacy::inspect(&bytes)?;
        if command == "original" {
            let dest = Path::new(arg(a, 3)?);
            if dest.extension() != file.extension() {
                return Err("conversion_review".into());
            }
            publish(dest, &bytes, false)?;
        } else if command != "inspect" {
            return Err("unsupported_feature".into());
        }
        println!(
            "{}",
            json!({"events":script.events.len(),"styles":script.styles.len(),"plain":script.events.iter().filter(|x|x.preview().is_some()).count(),"read_only":true})
        );
        return Ok(0);
    }
    let t = parse(&bytes)?;
    let parsed = start.elapsed();
    let mut p = t.project();
    match command {
        "detect" => {
            if a.len() > 5 {
                return Err("usage".into());
            }
            let history = a
                .get(3)
                .map_or("8", String::as_str)
                .parse::<usize>()
                .map_err(|_| "bad_context")?;
            let energy = if let Some(path) = a.get(4) {
                let data = if path == "-" {
                    use std::io::Read;
                    let mut buf = Vec::new();
                    std::io::stdin()
                        .take(262145)
                        .read_to_end(&mut buf)
                        .map_err(|_| "input_error")?;
                    buf
                } else {
                    read(Path::new(path))?
                };
                if data.len() > 262144 {
                    return Err("input_limit".into());
                }
                Some(serde_json::from_slice::<detect::Energy>(&data).map_err(|_| "bad_audio")?)
            } else {
                None
            };
            for row in detect::scan(&t, history, energy.as_ref(), &p.profile)? {
                println!("{}", serde_json::to_string(&row).unwrap());
            }
            return Ok(0);
        }
        "evidence" => {
            let input: review::Evidence = serde_json::from_slice(&read(Path::new(arg(a, 3)?))?)
                .map_err(|_| "bad_evidence")?;
            println!("{}", input.inspect(&t, arg(a, 4)?)?);
            return Ok(0);
        }
        "project" => {
            p.edition = arg(a, 4)?.into();
            p.language = arg(a, 5)?.into();
            for mark in &a[6..] {
                let v: Vec<usize> = mark
                    .split(':')
                    .map(str::parse)
                    .collect::<std::result::Result<_, _>>()
                    .map_err(|_| "bad_mark")?;
                if v.len() != 3 {
                    return Err("bad_mark".into());
                }
                p.marks.push(Mark {
                    id: v[0],
                    word: v[1],
                    at: v[2] as i64,
                })
            }
            t.schedule(&p)?;
            publish(
                Path::new(arg(a, 3)?),
                &serde_json::to_vec_pretty(&p).unwrap(),
                false,
            )?;
        }
        "export" | "validate" | "audit" => {
            p = serde_json::from_slice(&read(Path::new(arg(a, 3)?))?).map_err(|_| "bad_project")?;
            let data = t.export(&p)?;
            if command == "audit" {
                let dest = Path::new(arg(a, 4)?);
                if dest.extension().and_then(|x| x.to_str()) != Some("json") {
                    return Err("report_suffix".into());
                }
                publish(
                    dest,
                    &serde_json::to_vec_pretty(&t.audit(&p)?).unwrap(),
                    false,
                )?;
            }
            if command == "export" {
                let dest = Path::new(arg(a, 4)?);
                require_format(&t, dest)?;
                if digest(&read(&file)?) != t.digest {
                    return Err("stale_source".into());
                }
                publish(dest, data.as_bytes(), true)?
            }
        }
        "original" => {
            let dest = Path::new(arg(a, 3)?);
            require_format(&t, dest)?;
            publish(dest, &bytes, true)?
        }
        "inspect" | "analyse" => {
            for c in &t.cues {
                println!(
                    "{}",
                    json!({"cue":c.id,"start":c.start,"end":c.end,"words":c.ranges.len(),"review":nospoil::review::contextual(&t.cues,c.id-1,2),"reason":c.protected.unwrap_or("manual_mark_required")})
                )
            }
        }
        "bench" => {
            let s = t.schedule(&p)?;
            let v = start.elapsed();
            let copy = t.export(&p)?;
            let e = start.elapsed();
            verify(&copy, &s)?;
            println!(
                "{}",
                json!({"io_us":io.as_micros(),"parse_us":(parsed-io).as_micros(),"schedule_us":(v-parsed).as_micros(),"serialize_us":(e-v).as_micros(),"total_us":start.elapsed().as_micros()})
            );
            return Ok(0);
        }
        _ => return Err("usage".into()),
    }
    println!(
        "{}",
        json!({"version":1,"cues":t.cues.len(),"marks":p.marks.len(),"vtt":t.vtt,"elapsed_us":start.elapsed().as_micros()})
    );
    Ok(0)
}
fn main() {
    let code = run(&env::args().collect::<Vec<_>>()).unwrap_or_else(|e| {
        let action = match e.split(':').next().unwrap() {
            "collision" | "storage" | "cleanup" => {
                "Choose a new name on a writable local volume with hard-link support"
            }
            "missing_model" => "No qualified backend. Select an existing caption file",
            "stale_source" | "unsupported_version" => {
                "Reopen the matching source and project version"
            }
            "permission_denied" => "Check access to the local file",
            "cancelled" => "Remove the cancellation flag and resume",
            "usage" => "Run nospoil --help",
            _ => "Inspect the cue or keep Original",
        };
        eprintln!("{}", json!({"error":e,"action":action}));
        if e == "cancelled" {
            3
        } else {
            1
        }
    });
    std::process::exit(code)
}

#[test]
fn storage_failure_after_partial_write() {
    let root = env::temp_dir().join(format!("ns-low-storage-{}", std::process::id()));
    fs::create_dir(&root).unwrap();
    let dest = root.join("export.srt");
    let source = root.join("original.srt");
    let bytes = include_bytes!("../fixtures/witness.srt");
    fs::write(&source, bytes).unwrap();
    let result = publish_with(&dest, bytes, true, |f, data| {
        f.write_all(&data[..8])?;
        Err(std::io::ErrorKind::StorageFull.into())
    });
    assert_eq!(result.unwrap_err(), "storage");
    assert!(!dest.exists());
    assert_eq!(fs::read(&source).unwrap(), bytes);
    assert_eq!(fs::read_dir(&root).unwrap().count(), 1);
    fs::remove_file(source).unwrap();
    fs::remove_dir(root).unwrap();
}

#[cfg(all(windows, test))]
#[test]
fn abrupt_termination_during_write() {
    const FLAG: &str = "NOSPOIL_UNIT_TEST_ABRUPT";
    if let Some(root) = env::var_os(FLAG) {
        let path = PathBuf::from(root).join("new.srt");
        let _ = publish_with(&path, b"staged", false, |f, _| {
            f.write_all(b"incomplete")?;
            f.sync_all()?;
            std::process::exit(79)
        });
        panic!("child failed to stage")
    }
    let dir = env::temp_dir().join(format!("ns-abrupt-{}", std::process::id()));
    fs::create_dir(&dir).unwrap();
    let rc = std::process::Command::new(env::current_exe().unwrap())
        .args(["--exact", "abrupt_termination_during_write"])
        .env(FLAG, &dir)
        .status()
        .unwrap();
    assert_eq!(rc.code(), Some(79));
    assert_eq!(fs::read_dir(&dir).unwrap().count(), 0);
    fs::remove_dir(&dir).unwrap();
}
