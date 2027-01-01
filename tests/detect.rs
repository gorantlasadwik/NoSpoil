use nospoil::{detect::*, *};
fn lines(parts: &[&str]) -> Track {
    let input = parts
        .iter()
        .enumerate()
        .map(|(i, text)| {
            format!(
                "{}\n00:00:{:02},000 --> 00:00:{:02},000\n{text}\n\n",
                i + 1,
                i * 6,
                i * 6 + 6
            )
        })
        .collect::<String>();
    parse(input.as_bytes()).unwrap()
}
#[test]
fn dialogue_roles_and_agreement() {
    for (prompt, reply, want) in [
        (
            "Where did she hide it?",
            "She hid it beneath the stairs.",
            Some(3),
        ),
        (
            "What did they bring?",
            "They brought a dictionary.",
            Some(2),
        ),
        (
            "What did you photograph?",
            "I photographed the other moon.",
            Some(2),
        ),
        ("Who did it?", "It was the only pilot, Jo.", Some(2)),
        ("What did she break?", "It was not the glass.", None),
        ("Are you sure?", "He is the captain.", None),
        ("Who else?", "It was my sister or my cousin.", None),
        ("Who did it?", "It was my sister?", None),
        ("What did you order?", "He built a table.", None),
        ("Who did it?", "Yeah, right. It was me.", None),
        ("Who did it?", "ALEX: It was the chef.", None),
        ("Who was the singer?", "It was my sister.", Some(2)),
        ("Who did it?", "It was.", None),
        ("Who was driving?", "It was the middle of winter.", None),
        ("What is the key?", "The weather is fine.", None),
        ("Why did he leave?", "It was late.", None),
        ("Who took it?", "It was the night guard.", Some(2)),
        ("Where did they stay?", "We stayed by the river.", Some(2)),
    ] {
        let t = lines(&[prompt, reply]);
        assert_eq!(contextual(&t.cues, 1, 8).word, want, "{reply}");
    }
}
#[test]
fn past_only_and_protected_history() {
    let t = lines(&[
        "The pilot hid it.",
        "Wait.",
        "Who took it?",
        "It was our pilot.",
        "Then who left?",
    ]);
    assert_eq!(contextual(&t.cues, 3, 2).word, Some(2));
    assert_eq!(contextual(&t.cues, 3, 8).reason, "prior_disclosure");
    assert_eq!(contextual(&t.cues, 3, 2), contextual(&t.cues[..4], 3, 2));
    assert!(contextual(&t.cues, 3, 0).word.is_none());
    let mut t = lines(&["Who did it?", "It was the lawyer."]);
    t.cues[1].start += 15_000_000;
    assert_eq!(contextual(&t.cues, 1, 8).reason, "scene_gap");
    assert!(scan(&t, 7, None, &Profile::default()).is_err());
}
#[test]
fn pause_review_abstains_on_conflicts() {
    let t = lines(&["Who won?", "The winner was our cat."]);
    let mut energy = Energy {
        version: 1,
        digest: t.digest.clone(),
        rms: vec![0; 600],
        transcript: None,
    };
    energy.rms[300..355].fill(2000);
    energy.rms[450..490].fill(1000);
    let check = |e: &Energy, p: &Profile| scan(&t, 8, Some(e), p).unwrap().pop().unwrap();
    let p = Profile::default();
    assert_eq!(check(&energy, &p).estimated_us, Some(9_000_000));
    let faster = Profile {
        rate: 3000,
        ..p.clone()
    };
    assert_eq!(check(&energy, &faster).timing, "minimum_duration");
    assert!(t.project().marks.is_empty());
    energy.rms[510..530].fill(1300);
    assert_eq!(check(&energy, &p).timing, "ambiguous_audio");
    energy.rms.fill(0);
    assert_eq!(check(&energy, &p).timing, "weak_audio");
    energy.digest.clear();
    assert!(scan(&t, 8, Some(&energy), &p).is_err());
}

#[test]
fn corroboration_requires_matching_words_and_order() {
    let t = lines(&["Who won?", "The winner was our cat."]);
    let mut e = Energy {
        version: 1,
        digest: t.digest.clone(),
        rms: vec![0; 600],
        transcript: Some(
            ["The", "winner", "was", "our", "cat"]
                .into_iter()
                .zip([6100, 6300, 6500, 9020, 9300])
                .map(|(token, t)| Heard {
                    token: token.into(),
                    start: t * 1000,
                    end: t * 1000 + 100000,
                })
                .collect(),
        ),
    };
    e.rms[300..355].fill(2000);
    e.rms[450..490].fill(1000);
    let check = |e: &Energy| {
        scan(&t, 8, Some(e), &Profile::default())
            .unwrap()
            .pop()
            .unwrap()
    };
    assert_eq!(check(&e).timing, "speech_and_pause_review");
    let gapped = lines(&["Who won?", "The winner was our cat."]);
    let mut gapped = gapped;
    gapped.cues[0].end = 5600000;
    e.transcript.as_mut().unwrap()[0].start = 5880000;
    e.transcript.as_mut().unwrap()[0].end = 5960000;
    assert_eq!(check(&e).timing, "speech_count_mismatch");
    assert_eq!(
        scan(&gapped, 8, Some(&e), &Profile::default()).unwrap()[1].timing,
        "speech_and_pause_review"
    );
    e.transcript.as_mut().unwrap()[0].start = 5800000;
    assert_eq!(
        scan(&gapped, 8, Some(&e), &Profile::default()).unwrap()[1].timing,
        "speech_count_mismatch"
    );
    e.transcript.as_mut().unwrap()[0].start = 6100000;
    e.transcript.as_mut().unwrap()[0].end = 6200000;
    e.transcript.as_mut().unwrap()[3].start = 8500000;
    assert_eq!(check(&e).timing, "speech_onset_mismatch");
    e.transcript.as_mut().unwrap()[4].token = "dog".into();
    assert_eq!(check(&e).timing, "speech_text_mismatch");
    e.transcript.as_mut().unwrap().pop();
    assert_eq!(check(&e).timing, "speech_count_mismatch");
    e.transcript.as_mut().unwrap().swap(0, 1);
    assert!(scan(&t, 8, Some(&e), &Profile::default()).is_err());
}
