//! Offline reveal review. No approval, project mutation or access to future cues.
use crate::{Cue, Mark, Profile, Result, Track};
use serde::{Deserialize, Serialize};
#[derive(Serialize, Debug, PartialEq)]
pub struct Hint {
    pub word: Option<usize>,
    pub reason: &'static str,
    pub label: &'static str,
    pub identity: bool,
    pub sarcasm: bool,
    pub multiple: bool,
    pub uncertain: bool,
    pub context: usize,
    pub probability: Option<f32>,
}
fn words(text: &str) -> Vec<String> {
    text.split_whitespace()
        .map(|s| {
            s.trim_matches(|x: char| !x.is_alphanumeric())
                .to_lowercase()
        })
        .collect()
}
fn content(w: &str) -> bool {
    !matches!(
        w,
        "" | "the"
            | "a"
            | "an"
            | "his"
            | "their"
            | "her"
            | "your"
            | "my"
            | "our"
            | "its"
            | "inside"
            | "at"
            | "of"
            | "to"
            | "in"
            | "on"
            | "under"
            | "with"
            | "for"
            | "from"
            | "very"
            | "by"
            | "that"
            | "this"
            | "it"
            | "is"
            | "was"
            | "and"
            | "are"
            | "were"
            | "not"
            | "no"
            | "i"
            | "you"
            | "me"
            | "he"
            | "she"
            | "they"
            | "we"
    )
}
fn disclosed(prior: &[Cue], answer: &[String]) -> bool {
    let meaningful: Vec<_> = answer.iter().filter(|w| content(w)).collect();
    if meaningful.is_empty() {
        return true;
    }
    prior.iter().any(|p| {
        let seen = words(&p.text);
        seen.windows(answer.len()).any(|w| w == answer)
            || meaningful.iter().all(|w| seen.contains(w))
            || meaningful.iter().any(|w| {
                matches!(
                    w.as_str(),
                    "sister"
                        | "brother"
                        | "father"
                        | "mother"
                        | "son"
                        | "daughter"
                        | "wife"
                        | "husband"
                ) && seen.contains(w)
            })
    })
}
fn locate(tokens: &[String], q: &[String]) -> Option<usize> {
    let kind = q.first()?.as_str();
    if !matches!(
        kind,
        "who" | "whose" | "what" | "where" | "which" | "why" | "how"
    ) {
        return None;
    }
    for (i, w) in tokens.iter().enumerate().skip(1) {
        if matches!(
            w.as_str(),
            "was" | "is" | "are" | "were" | "became" | "means" | "meant" | "equals"
        ) {
            // Keep an identifying role and a following proper name in one phrase.
            return Some(i + 1);
        }
        if kind == "where"
            && matches!(
                w.as_str(),
                "in" | "inside"
                    | "under"
                    | "on"
                    | "at"
                    | "behind"
                    | "beneath"
                    | "near"
                    | "outside"
                    | "by"
                    | "beside"
                    | "between"
            )
        {
            return Some(i);
        }
        if kind == "why" && w == "because" {
            return Some(i);
        }
        // Recover the object of a question about an action. Require verb agreement.
        if kind == "what"
            && q.get(1)
                .is_some_and(|x| matches!(x.as_str(), "did" | "do" | "does"))
            && q.iter().skip(2).any(|v| {
                v.len() >= 3
                    && (w == v
                        || w.strip_suffix("ed") == Some(v)
                        || w.strip_suffix('d') == Some(v)
                        || w.strip_suffix('s') == Some(v)
                        || matches!(
                            (v.as_str(), w.as_str()),
                            ("forget", "forgot")
                                | ("find", "found")
                                | ("buy", "bought")
                                | ("take", "took")
                                | ("bring", "brought")
                                | ("say", "said")
                                | ("choose", "chose")
                                | ("eat", "ate")
                                | ("see", "saw")
                                | ("get", "got")
                        ))
            })
        {
            return Some(i + 1);
        }
    }
    None
}
// A plausible syntactic boundary is insufficient when the answer describes
// weather, time, a feeling or the conversation itself. Abstain rather than
// guessing identity from the presence of a determiner.
fn response_scope(q: &[String], setup: &[String], answer: &[String]) -> Option<&'static str> {
    let kind = q.first()?.as_str();
    let first = answer.first()?.as_str();
    let last = answer.last()?.as_str();
    let predicate = setup.last()?.as_str();
    let copula = matches!(predicate, "was" | "were" | "is" | "are");
    let subject = &setup[..setup.len() - 1];
    let demonstrative =
        matches!(subject,[s] if matches!(s.as_str(),"it"|"that"|"this"|"these"|"those"));
    if matches!(kind, "whose" | "how") || (kind == "why" && first != "because") {
        return Some("unsupported_question_form");
    }
    if !copula || !matches!(kind, "what" | "which" | "who") {
        return None;
    }
    let conversational = matches!(
        first,
        "too"
            | "very"
            | "pretty"
            | "so"
            | "almost"
            | "really"
            | "hard"
            | "difficult"
            | "easy"
            | "impossible"
            | "unclear"
            | "unknown"
            | "uncertain"
            | "complicated"
            | "fun"
            | "fine"
            | "lovely"
            | "good"
            | "bad"
            | "great"
            | "interesting"
            | "different"
            | "late"
            | "early"
            | "probably"
            | "none"
            | "nothing"
            | "something"
            | "anyone"
            | "someone"
    );
    let generic = matches!(
        last,
        "morning"
            | "evening"
            | "time"
            | "day"
            | "days"
            | "week"
            | "month"
            | "year"
            | "birthday"
            | "turn"
            | "thing"
            | "idea"
            | "problem"
            | "mistake"
            | "weather"
            | "night"
            | "winter"
            | "summer"
            | "spring"
            | "autumn"
            | "question"
            | "point"
            | "story"
            | "matter"
            | "fault"
            | "issue"
            | "situation"
            | "case"
            | "truth"
            | "way"
            | "reason"
            | "feeling"
            | "number"
            | "noise"
    );
    if conversational || (kind == "who" && generic) {
        return Some("non_answer");
    }
    if answer.iter().skip(1).any(|w| {
        matches!(
            w.as_str(),
            "time" | "ever" | "ago" | "wrong" | "chance" | "moment"
        )
    }) {
        return Some("descriptive_response");
    }
    if kind == "who" {
        let role = subject.iter().any(|s| {
            s.ends_with("er")
                || s.ends_with("or")
                || s.ends_with("ist")
                || s.ends_with("ant")
                || matches!(
                    s.as_str(),
                    "he" | "she"
                        | "they"
                        | "voice"
                        | "witness"
                        | "suspect"
                        | "culprit"
                        | "thief"
                        | "guest"
                        | "friend"
                        | "person"
                        | "victim"
                        | "man"
                        | "woman"
                        | "owner"
                        | "judge"
                        | "boss"
                        | "chief"
                        | "host"
                        | "driver"
                        | "stranger"
                        | "contact"
                )
        });
        if !demonstrative && !role && !subject.iter().any(|w| content(w) && q.contains(w)) {
            return Some("unrelated_subject");
        }
    } else {
        let locative = matches!(subject,[s] if matches!(s.as_str(),"inside"|"outside"|"there"|"here"|"within"));
        if !demonstrative && !locative && !subject.iter().any(|w| content(w) && q.contains(w)) {
            return Some("unrelated_subject");
        }
        if demonstrative && generic && !q.iter().any(|w| w == last) {
            return Some("descriptive_response");
        }
    }
    None
}
pub fn contextual(cues: &[Cue], i: usize, history: usize) -> Hint {
    let mut h = Hint {
        word: None,
        reason: "unknown_cue",
        label: "unknown",
        identity: false,
        sarcasm: false,
        multiple: false,
        uncertain: true,
        context: 0,
        probability: None,
    };
    let Some(c) = cues.get(i) else { return h };
    let lowered = c.text.to_ascii_lowercase();
    h.multiple = c.protected == Some("overlap")
        || c.text
            .lines()
            .filter(|s| s.trim_start().starts_with('-'))
            .count()
            > 1;
    h.sarcasm = ["yeah, right", "as if", "sure, sure", "/s", "sarcas"]
        .iter()
        .any(|s| lowered.contains(s));
    h.identity = c.text.contains(':') || lowered.contains("witness") || lowered.contains("suspect");
    macro_rules! decline {
        ($reason:expr) => {{
            h.reason = $reason;
            return h;
        }};
    }
    if let Some(p) = c.protected {
        decline!(p)
    }
    if i == 0 || history == 0 {
        decline!("unknown_context")
    }
    if h.sarcasm {
        decline!("sarcasm_review")
    }
    let mut first = i;
    while first > i.saturating_sub(history.min(8)) {
        let before = &cues[first - 1];
        if cues[first].start - before.end > 10_000_000 {
            break;
        }
        if before.protected.is_some() {
            break;
        }
        first -= 1;
    }
    h.context = i - first;
    if first == i {
        decline!(if cues[i - 1].protected.is_some() {
            "protected_context"
        } else {
            "scene_gap"
        })
    }
    let prior = &cues[first..i];
    let tokens = words(&c.text);
    let question = prior.last().unwrap().text.trim_end();
    if !question.ends_with('?') {
        if let Some(idx) = tokens
            .iter()
            .position(|w| matches!(w.as_str(), "is" | "are" | "was" | "were"))
        {
            if idx + 1 < tokens.len() && disclosed(prior, &tokens[idx + 1..]) {
                h.label = "ordinary";
                decline!("prior_disclosure")
            }
        }
        decline!("uncertain_context")
    }
    let q = words(question);
    h.identity |= q.first().is_some_and(|w| w == "who" || w == "whose");
    // Multiple clauses can reveal the answer before the nominal predicate.
    if c.text.trim_end().ends_with('?')
        || c.text
            .split_whitespace()
            .take(tokens.len().saturating_sub(1))
            .any(|w| {
                w.ends_with(['.', '!', '?'])
                    && !matches!(w, "Mr." | "Ms." | "Dr." | "Mrs." | "Prof.")
            })
    {
        decline!("ambiguous_turn")
    }
    if tokens.iter().any(|w| {
        matches!(
            w.as_str(),
            "perhaps"
                | "maybe"
                | "probably"
                | "might"
                | "if"
                | "unless"
                | "but"
                | "or"
                | "not"
                | "never"
                | "no"
        ) || w.ends_with("n't")
    }) {
        decline!("uncertain_scope")
    }
    let Some(at) = locate(&tokens, &q) else {
        decline!("manual_mark_required")
    };
    if at >= tokens.len() {
        decline!("no_phrase")
    }
    let answer = &tokens[at..];
    if answer.len() > 10 || !answer.iter().any(|w| content(w)) {
        decline!("ambiguous_phrase")
    }
    // A copula alone does not establish that this is a reply. Location and
    // object questions require a matching complement, not an unrelated state.
    if let Some(reason) = response_scope(&q, &tokens[..at], answer) {
        decline!(reason)
    }
    let predicate = tokens[at - 1].as_str();
    let copula = matches!(predicate, "was" | "were" | "is" | "are");
    if q[0] == "where"
        && !matches!(
            answer[0].as_str(),
            "inside"
                | "at"
                | "in"
                | "under"
                | "on"
                | "beneath"
                | "near"
                | "behind"
                | "outside"
                | "by"
                | "beside"
                | "between"
        )
    {
        decline!("missing_location")
    }
    if q[0] == "what"
        && q.get(1)
            .is_some_and(|w| matches!(w.as_str(), "did" | "do" | "does"))
        && copula
        && !matches!(
            tokens[0].as_str(),
            "it" | "this" | "that" | "inside" | "outside" | "there" | "here" | "within"
        )
    {
        decline!("missing_object")
    }
    if q[0] == "who" {
        let proper_name = c
            .text
            .split_whitespace()
            .nth(at)
            .is_some_and(|s| s.starts_with(char::is_uppercase));
        let definite = matches!(
            answer[0].as_str(),
            "the" | "his" | "her" | "my" | "our" | "their" | "your"
        );
        let role = matches!(answer[0].as_str(), "a" | "an")
            && (2..=4).contains(&answer.len())
            && answer.last().is_some_and(|w| {
                w.ends_with("er")
                    || w.ends_with("ist")
                    || w.ends_with("or")
                    || matches!(
                        w.as_str(),
                        "doctor"
                            | "guard"
                            | "pilot"
                            | "cop"
                            | "friend"
                            | "man"
                            | "woman"
                            | "child"
                            | "owl"
                            | "dog"
                            | "cat"
                            | "bird"
                    )
            });
        if q.len() < 2
            || (q.len() == 2 && matches!(q[1].as_str(), "knows" | "cares" | "else" | "ever"))
            || !(proper_name || definite || role)
            || answer
                .get(1)
                .is_some_and(|w| matches!(w.as_str(), "same" | "usual" | "other" | "last"))
        {
            decline!("unclear_identity")
        }
        // A unique title in the lead-in may already disclose the person.
        if tokens[..at]
            .iter()
            .any(|w| matches!(w.as_str(), "only" | "sole" | "unique" | "one" | "single"))
        {
            decline!("earlier_clue")
        }
    }
    if disclosed(prior, answer) {
        h.label = "ordinary";
        decline!("prior_disclosure")
    }
    if answer
        .iter()
        .filter(|w| content(w))
        .all(|w| tokens[..at].contains(w))
    {
        decline!("setup_disclosure")
    }
    if matches!(
        tokens.first().map(String::as_str),
        Some("it" | "this" | "that" | "he" | "she" | "they" | "we" | "i")
    ) && at > 2
        && tokens[1..at - 1].iter().any(|w| content(w))
        && !matches!(q[0].as_str(), "where" | "why")
    {
        decline!("earlier_clue")
    }
    h.reason = if h.identity {
        "possible_identity_review"
    } else {
        "possible_answer_review"
    };
    h.label = if q
        .iter()
        .any(|w| matches!(w.as_str(), "joke" | "punchline" | "riddle"))
    {
        "comic"
    } else if h.identity
        || q.iter()
            .any(|w| matches!(w.as_str(), "secret" | "stole" | "missing" | "murder"))
    {
        "dramatic"
    } else {
        "unknown"
    };
    h.word = Some(at);
    h
}

/// One root-mean-square level per 20 ms of audio, starting at media zero.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Energy {
    pub version: u8,
    pub digest: String,
    pub rms: Vec<u16>,
    #[serde(default)]
    pub transcript: Option<Vec<Heard>>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Heard {
    pub token: String,
    pub start: i64,
    pub end: i64,
}
fn corroborate(c: &Cue, previous_end: i64, word: usize, at: i64, heard: &[Heard]) -> Result<i64> {
    let start = heard.partition_point(|w| w.end <= c.start);
    let end = heard.partition_point(|w| w.start < c.end);
    let tokens = words(&c.text);
    // Decoder boundaries can place the first, unstressed word just before the
    // subtitle's start. Admit at most one immediately adjacent word in a gap.
    // The previous cue, all lexical matches and the trigger tolerance stay fixed.
    let start = if start > 0
        && end - start + 1 == tokens.len()
        && heard[start - 1].start >= previous_end.max(c.start - 150_000)
    {
        start - 1
    } else {
        start
    };
    let items = &heard[start..end];
    if items.len() != tokens.len() {
        return Err("speech_count_mismatch".into());
    }
    if tokens
        .iter()
        .zip(items)
        .any(|(expected, actual)| words(&actual.token).as_slice() != std::slice::from_ref(expected))
    {
        return Err("speech_text_mismatch".into());
    }
    if tokens
        .windows(tokens.len() - word)
        .filter(|slice| *slice == &tokens[word..])
        .count()
        != 1
    {
        return Err("repeated_phrase".into());
    }
    if items[word].start.abs_diff(at) > 150000 || items[word - 1].end > at + 50000 {
        return Err("speech_onset_mismatch".into());
    }
    Ok(at)
}
#[derive(Serialize)]
pub struct Finding {
    pub cue: usize,
    pub review: Hint,
    pub estimated_us: Option<i64>,
    pub timing: String,
}
fn onset(c: &Cue, word: usize, levels: &[u16], p: &Profile) -> Result<i64> {
    let from = (c.start / 20000) as usize;
    let to = (c.end / 20000) as usize;
    if to > levels.len() || to - from < 100 || to - from > 1500 {
        return Err("audio_window".into());
    }
    let slice = &levels[from..to];
    let mut sorted = slice.to_vec();
    sorted.sort_unstable();
    let floor = sorted[sorted.len() / 5] as u32;
    let peak = sorted[sorted.len() * 98 / 100] as u32;
    if peak < 20 || peak < floor * 3 {
        return Err("weak_audio".into());
    }
    let threshold = (floor + (peak - floor) * 6 / 100).max(5);
    let active: Vec<_> = slice.iter().map(|&x| x as u32 > threshold).collect();
    let mut events = (10..active.len() - 5).filter(|&i| {
        active[i]
            && !active[i - 10..i].iter().any(|&v| v)
            && active[i..i + 5].iter().filter(|&&v| v).count() >= 3
            && active[..i - 10].iter().filter(|&&v| v).count() >= 8
    });
    let index = events.next().ok_or("no_distinct_pause")?;
    if events.next().is_some() {
        return Err("ambiguous_audio".into());
    }
    let at = ((from + index) * 20000) as i64;
    // A guard band, not an accuracy or confidence estimate.
    for t in [at - 150000, at, at + 150000] {
        c.split(
            &Mark {
                id: c.id,
                word,
                at: t,
            },
            p,
        )?;
    }
    Ok(at)
}
pub fn scan(
    track: &Track,
    history: usize,
    audio: Option<&Energy>,
    profile: &Profile,
) -> Result<Vec<Finding>> {
    if !matches!(history, 2 | 8) {
        return Err("bad_context".into());
    }
    if let Some(a) = audio {
        if a.version != 1 || a.digest != track.digest || a.rms.len() > 9000 || a.rms.is_empty() {
            return Err("stale_audio".into());
        }
        if let Some(items) = &a.transcript {
            let mut last = 0;
            if items.len() > 3000 {
                return Err("input_limit".into());
            }
            for w in items {
                if w.start < last || w.end <= w.start || w.end > 180_000_000 || w.token.len() > 256
                {
                    return Err("invalid_speech".into());
                }
                last = w.end;
            }
        }
    }
    Ok(track
        .cues
        .iter()
        .enumerate()
        .map(|(i, c)| {
            let review = contextual(&track.cues, i, history);
            let attempt = match (review.word, audio) {
                (None, _) => Err("keep_source".into()),
                (Some(_), None) => Err("manual_mark_required".into()),
                (Some(word), Some(a)) => onset(c, word, &a.rms, profile).and_then(|at| {
                    if let Some(heard) = &a.transcript {
                        corroborate(
                            c,
                            i.checked_sub(1).map_or(0, |n| track.cues[n].end),
                            word,
                            at,
                            heard,
                        )
                    } else {
                        Ok(at)
                    }
                }),
            };
            let (estimated_us, timing) = match attempt {
                Ok(t) => (
                    Some(t),
                    if audio.is_some_and(|a| a.transcript.is_some()) {
                        "speech_and_pause_review"
                    } else {
                        "pause_estimate_review"
                    }
                    .into(),
                ),
                Err(reason) => (None, reason),
            };
            Finding {
                cue: c.id,
                review,
                estimated_us,
                timing,
            }
        })
        .collect())
}
