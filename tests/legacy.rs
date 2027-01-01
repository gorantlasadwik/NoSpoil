use nospoil::legacy::*;
#[test]
fn styles_and_layers() {
    let bytes=b"[V4+ Styles]\r\nStyle: Default,Arial,19\r\n[Events]\r\nFormat: Layer, Start, End, Style, Name, Effect, Text\r\nDialogue: 0,0:00:00.00,0:00:03.00,Default,A,,First, line\r\nDialogue: 1,0:00:04.00,0:00:06.00,Default,B,,{\\pos(1,2)\\k19}voice\r\nDialogue: 1,0:00:05.00,0:00:07.00,Default,C,,{\\p1}m 0 0";
    let s = inspect(bytes).unwrap();
    assert_eq!(s.raw, bytes);
    assert_eq!(s.styles.len(), 1);
    assert_eq!(s.events[0].preview(), Some("First, line"));
    assert!(s.events[1].positioning && s.events[1].karaoke && s.events[1].overlap);
    assert!(s.events[2].drawing && s.events[2].preview().is_none());
}
#[test]
fn forced_and_reordered() {
    let t = nospoil::parse(include_bytes!("../fixtures/witness.srt")).unwrap();
    let mut p = t.project();
    p.forced = true;
    p.marks.push(nospoil::Mark {
        id: 1,
        word: 4,
        at: 15100000,
    });
    assert_eq!(t.export(&p).unwrap_err(), "forced_track");
    p.forced = false;
    p.spoken = "te".into();
    assert_eq!(t.export(&p).unwrap_err(), "language_review");
}
