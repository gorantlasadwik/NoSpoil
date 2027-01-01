use nospoil::*;
const SOURCE: &str = "1\r\n00:00:12,000 --> 00:00:17,200\r\nThe only witness was my sister.\r\n";
fn marked(t: &Track) -> Project {
    let mut p = t.project();
    p.marks.push(Mark {
        id: 1,
        word: 4,
        at: 15_100_000,
    });
    p
}
#[test]
fn t01_exact() {
    let t = parse(SOURCE.as_bytes()).unwrap();
    let mut p = marked(&t);
    p.marks.push(p.marks[0].clone());
    let spans = t.schedule(&p).unwrap();
    assert_eq!(spans.len(), 2);
    assert_eq!(
        (spans[0].start, spans[0].end, spans[1].start, spans[1].end),
        (12000000, 15100000, 15100000, 17200000)
    );
    assert_eq!(spans[0].text.clone() + &spans[1].text, t.cues[0].text);
    assert_eq!(t.export(&p).unwrap(),"1\r\n00:00:12,000 --> 00:00:15,100\r\nThe only witness was \r\n\r\n2\r\n00:00:15,100 --> 00:00:17,200\r\nmy sister.\r\n");
}
#[test]
fn t02_late_missing_speed() {
    let t = parse(SOURCE.as_bytes()).unwrap();
    let mut p = marked(&t);
    p.marks[0].at = 16_800_000;
    assert_eq!(t.export(&p).unwrap_err(), "minimum_duration:1");
    p.marks.clear();
    assert_eq!(t.export(&p).unwrap(), SOURCE);
    let mut p = marked(&t);
    p.profile.rate = 3000;
    assert!(t.export(&p).is_err());
}
#[test]
fn t04_access() {
    for x in [
        "[MAYA]",
        "[music]",
        "<i>voice</i>",
        "OFFSCREEN:",
        "- You",
        "♪",
    ] {
        let t = parse(SOURCE.replace("The", x).as_bytes()).unwrap();
        assert!(t.export(&marked(&t)).is_err());
        assert_eq!(t.export(&t.project()).unwrap(), SOURCE.replace("The", x))
    }
    let t = parse(format!("{SOURCE}\r\n{SOURCE}").as_bytes()).unwrap();
    assert!(t.cues.iter().all(|c| c.protected == Some("overlap")));
}
#[test]
fn vtt_round_trip() {
    let s="\u{feff}WEBVTT\n\nNOTE private\ntext\n\nw\n00:12.000 --> 00:17.200\nThe only witness was my sister.\n\nnext\n00:18.000 --> 00:20.000 align:start\n<v A>hi <00:19.000>ok";
    let t = parse(s.as_bytes()).unwrap();
    assert_eq!(t.export(&t.project()).unwrap(), s);
    let o = t.export(&marked(&t)).unwrap();
    assert!(o.starts_with("\u{feff}WEBVTT\n\nNOTE private\ntext\n\nw\n"));
    assert!(o.ends_with(&s[s.find("next").unwrap()..]));
}
#[test]
fn t06_seek() {
    let mut clock = Clock::default();
    let t = parse(SOURCE.as_bytes()).unwrap();
    let s = t.schedule(&marked(&t)).unwrap();
    for (time, n) in [(15100000, 1), (17200000, 0), (14500000, 1)] {
        assert_eq!(current(&s, time).count(), n)
    }
    clock.reset();
    assert!(!clock.observe(0, 0));
    assert!(clock.observe(1, 251000));
    assert!(!clock.observe(1, 251000));
    assert!(!clock.observe(1, 0));
}
#[test]
fn t09_input() {
    for x in [
        b"\xff".as_slice(),
        b"bad",
        b"1\n00:00:99,000 --> 00:01:55,000\nx",
        b"1\n00:00:01,000 --> 00:00:01,000\nx",
    ] {
        assert!(parse(x).is_err())
    }
    let t = parse(SOURCE.as_bytes()).unwrap();
    let mut p = marked(&t);
    p.version = 2;
    assert!(t.export(&p).is_err());
    p.version = 1;
    p.digest.clear();
    assert!(t.export(&p).is_err());
}
#[test]
fn t05_script() {
    for word in ["అక్క", "క్ష", "తెలుగు"] {
        let s = SOURCE.replace("sister", word);
        let t = parse(s.as_bytes()).unwrap();
        assert!(t.export(&marked(&t)).is_err());
        assert_eq!(t.export(&t.project()).unwrap(), s)
    }
}

#[test]
fn preview_preserves_only_failing_cue() {
    let s = format!("{SOURCE}\r\n2\r\n00:00:20,000 --> 00:00:28,000\r\nIt was my sister.\r\n");
    let t = parse(s.as_bytes()).unwrap();
    let mut p = marked(&t);
    p.marks.push(Mark {
        id: 2,
        word: 2,
        at: 24_000_000,
    });
    p.locks.push(2);
    let report = t.audit(&p).unwrap();
    assert_eq!(report["changes"][1]["locked"], true);
    assert_eq!(report["output_count"], 4);
    assert!(!report.to_string().contains("sister"));
    p.profile.minimum_ms = 2500;
    let (spans, skipped) = t.preview(&p).unwrap();
    assert_eq!(skipped, 1);
    assert_eq!(spans.len(), 3);
    assert_eq!(spans[0].text, t.cues[0].text);
    assert_eq!(spans[2].start, 24_000_000);
    assert!(t.export(&p).is_err());
    p.marks[0].word = 0;
    assert!(t.preview(&p).is_err());
}
