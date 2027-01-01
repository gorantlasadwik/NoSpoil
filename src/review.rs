//! Uncalibrated, review-only features. No function here grants render authority.
use crate::{Cue, Mark, Profile, Result};
use serde::{Deserialize, Serialize};
#[derive(Serialize, Deserialize, Debug)]
pub struct Word {
    pub token: String,
    pub start: i64,
    pub end: i64,
    pub uncertainty: i64,
    pub confidence: Option<f32>,
    pub provider: String,
}
fn key(s: &str) -> String {
    s.trim_matches(|x: char| !x.is_alphanumeric())
        .to_lowercase()
}
#[derive(Serialize, Debug, PartialEq)]
pub struct Hint {
    pub word: Option<usize>,
    pub reason: &'static str,
}
pub fn contextual(cues: &[Cue], i: usize, history: usize) -> Hint {
    let no = |reason| Hint { word: None, reason };
    let Some(c) = cues.get(i) else {
        return no("unknown_cue");
    };
    if let Some(r) = c.protected {
        return no(r);
    }
    if i == 0 || history == 0 {
        return no("unknown_context");
    }
    let prior = &cues[i.saturating_sub(history.min(8))..i];
    if c.start - prior.last().unwrap().end > 10_000_000 {
        return no("scene_gap");
    }
    let tokens: Vec<_> = c.text.split_whitespace().map(key).collect();
    let Some(at) = tokens
        .iter()
        .position(|w| matches!(w.as_str(), "was" | "is" | "were" | "are"))
        .map(|i| i + 1)
    else {
        return no("manual_mark_required");
    };
    if at >= tokens.len() {
        return no("no_phrase");
    }
    let answer = &tokens[at..];
    if prior.iter().any(|p| {
        p.text
            .split_whitespace()
            .map(key)
            .collect::<Vec<_>>()
            .windows(answer.len())
            .any(|w| w == answer)
    }) {
        return no("prior_disclosure");
    }
    if !prior.last().unwrap().text.trim_end().ends_with('?') {
        return no("uncertain_context");
    }
    Hint {
        word: Some(at),
        reason: "possible_answer_review",
    }
}
pub fn align(c: &Cue, words: &[Word], at: usize, p: &Profile) -> Result<(i64, i64)> {
    if words.len() != c.ranges.len() || at >= words.len() || at == 0 {
        return Err("omission_or_insertion".into());
    }
    let mut prev = c.start;
    for (w, (a, b)) in words.iter().zip(&c.ranges) {
        if w.start < prev
            || w.end <= w.start
            || w.end > c.end
            || w.uncertainty < 0
            || w.uncertainty > 150000
        {
            return Err("weak_alignment".into());
        }
        if key(&w.token) != key(&c.text[*a..*b]) {
            return Err("substitution".into());
        }
        if !matches!(w.confidence,Some(x) if (0.9..=1.0).contains(&x)) {
            return Err("uncalibrated".into());
        }
        prev = w.end;
    }
    if words
        .iter()
        .filter(|w| key(&w.token) == key(&words[at].token))
        .count()
        != 1
    {
        return Err("repeated_word".into());
    }
    let w = &words[at];
    let (lo, hi) = (w.start - w.uncertainty, w.start + w.uncertainty);
    for t in [lo, hi] {
        c.split(
            &Mark {
                id: c.id,
                word: at,
                at: t,
            },
            p,
        )?;
    }
    Ok((lo, hi))
}
pub fn offset(anchors: &[(i64, i64)]) -> Result<i64> {
    if anchors.len() < 3 {
        return Err("missing_anchors".into());
    }
    let mut delta: Vec<_> = anchors.iter().map(|(a, b)| b.saturating_sub(*a)).collect();
    delta.sort_unstable();
    if delta.last().unwrap().abs_diff(delta[0]) > 250000 {
        return Err("cut_reanchor".into());
    }
    Ok(delta[delta.len() / 2])
}

/// Anchors must be reviewed pairs of corresponding instants, in source order.
/// A region describes evidence only. Its offset never moves a caption.
#[derive(Serialize, Debug)]
pub struct Region {
    pub first: i64,
    pub last: i64,
    pub count: usize,
    pub median_offset: Option<i64>,
    pub reason: &'static str,
}
pub fn regions(points: &[(i64, i64)]) -> Result<Vec<Region>> {
    if points.is_empty() || points.len() > 50000 {
        return Err("missing_anchors".into());
    }
    let mut result = Vec::new();
    let mut start = 0;
    let mut reason = "initial";
    let mut min = 0;
    let mut max = 0;
    let describe = |part: &[(i64, i64)], reason| Region {
        first: part[0].0,
        last: part[part.len() - 1].0,
        count: part.len(),
        median_offset: offset(part).ok(),
        reason,
    };
    for (i, &(a, b)) in points.iter().enumerate() {
        if a < 0 || b < 0 || (i > 0 && (a <= points[i - 1].0 || b <= points[i - 1].1)) {
            return Err("nonmonotonic_anchors".into());
        }
        let d = b - a;
        if i > 0 {
            let gap = a - points[i - 1].0 > 30_000_000 || b - points[i - 1].1 > 30_000_000;
            if gap || d.abs_diff(min) > 250_000 || d.abs_diff(max) > 250_000 {
                result.push(describe(&points[start..i], reason));
                start = i;
                reason = if gap {
                    "missing_stretch"
                } else {
                    "cut_reanchor"
                };
            }
        }
        if start == i {
            min = d;
            max = d
        } else {
            min = min.min(d);
            max = max.max(d)
        }
    }
    result.push(describe(&points[start..], reason));
    Ok(result)
}

#[derive(Deserialize)]
pub struct Evidence {
    pub version: u8,
    pub digest: String,
    pub edition: String,
    pub anchors: Vec<(i64, i64)>,
    pub cues: Vec<(usize, Vec<Word>)>,
}
impl Evidence {
    pub fn inspect(&self, t: &crate::Track, edition: &str) -> Result<serde_json::Value> {
        if self.version != 1
            || self.digest != t.digest
            || edition.trim().is_empty()
            || self.edition != edition
        {
            return Err("stale_source".into());
        }
        let regions = if self.anchors.is_empty() {
            vec![]
        } else {
            regions(&self.anchors)?
        };
        let mut rows = std::collections::BTreeMap::new();
        for (id, words) in &self.cues {
            if *id == 0 || *id > t.cues.len() || rows.contains_key(id) || words.len() > 512 {
                return Err("bad_evidence".into());
            }
            let c = &t.cues[id - 1];
            let mut ranges = vec![];
            for i in 1..c.ranges.len().min(513) {
                let check = align(c, words, i, &Profile::default());
                ranges.push(match check {
                    Ok((low, high)) => serde_json::json!({"low":low,"high":high}),
                    Err(reason) => serde_json::json!({"reason":reason}),
                });
            }
            rows.insert(*id, ranges);
        }
        Ok(serde_json::json!({"regions":regions,"matches":rows,"review_only":true}))
    }
}
