use nospoil::{review::*, *};
#[test]
fn t03_same_line() {
    for (prior, want) in [
        ("Who was the witness?", Some(2)),
        ("My sister was the witness.", None),
    ] {
        let s=format!("1\n00:00:08,000 --> 00:00:11,000\n{prior}\n\n2\n00:00:12,000 --> 00:00:17,200\nIt was my sister.\n");
        let t = parse(s.as_bytes()).unwrap();
        assert_eq!(contextual(&t.cues, 1, 2).word, want);
        assert_eq!(contextual(&t.cues, 1, 0).word, None);
        assert_eq!(t.export(&t.project()).unwrap(), s);
    }
}
#[test]
fn alignment_bounds() {
    let t = parse(include_bytes!("../fixtures/witness.srt")).unwrap();
    let c = &t.cues[0];
    let mut w: Vec<_> = c
        .text
        .split_whitespace()
        .zip([12000, 12400, 12800, 13500, 15100, 15500])
        .map(|(s, x)| Word {
            token: s.into(),
            start: x * 1000,
            end: x * 1000 + 100000,
            uncertainty: 10000,
            provider: "fixture".into(),
            confidence: Some(1.),
        })
        .collect();
    let p = Profile::default();
    assert_eq!(align(c, &w, 4, &p).unwrap(), (15090000, 15110000));
    w[4].uncertainty = 200000;
    assert!(align(c, &w, 4, &p).is_err());
    w[4].uncertainty = 0;
    w[4].confidence = None;
    assert!(align(c, &w, 4, &p).is_err());
    assert!(offset(&[(0, 10), (100, 110), (200, 600000)]).is_err());
}

#[test]
fn cut_gap_and_reanchor() {
    let r = regions(&[
        (0, 1),
        (100, 102),
        (200, 203),
        (300, 400300),
        (400, 400400),
        (500, 400500),
        (60000000, 61000000),
    ])
    .unwrap();
    assert_eq!(r.len(), 3);
    assert_eq!(r[0].median_offset, Some(2));
    assert_eq!(r[1].reason, "cut_reanchor");
    assert_eq!(r[1].median_offset, Some(400000));
    assert_eq!(r[2].reason, "missing_stretch");
    assert_eq!(r[2].median_offset, None);
    assert!(regions(&[(1, 2), (2, 1)]).is_err());
    assert!(regions(&[(1, 2), (1, 2)]).is_err());
}
#[test]
fn review_evidence_not_authority() {
    let e: Evidence =
        serde_json::from_slice(include_bytes!("../fixtures/witness.words.json")).unwrap();
    let t = parse(include_bytes!("../fixtures/witness.srt")).unwrap();
    let result = e.inspect(&t, "fixture-v1").unwrap();
    assert_eq!(result["matches"]["1"][3]["low"], 15090000);
    assert_eq!(result["review_only"], true);
    assert!(!result.to_string().contains("sister"));
    assert!(e.inspect(&t, "cut-b").is_err());
    assert!(t.project().marks.is_empty());
}
