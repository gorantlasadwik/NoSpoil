//! NoSpoil v1. Pure, fail-closed subtitle transforms shared by native and Wasm.
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use unicode_segmentation::UnicodeSegmentation;

pub type Result<T> = std::result::Result<T, String>;
pub const LIMIT: usize = 8 * 1024 * 1024;
#[derive(Serialize, Debug, Clone)]
pub struct Cue {
    pub id: usize,
    pub start: i64,
    pub end: i64,
    pub text: String,
    pub ranges: Vec<(usize, usize)>,
    pub protected: Option<&'static str>,
    pub position: usize,
    pub identifier: String,
    pub settings: String,
    #[serde(skip)]
    stop: usize,
    #[serde(skip)]
    nl: String,
}
#[derive(Serialize)]
pub struct Track {
    pub version: u8,
    pub digest: String,
    pub vtt: bool,
    pub cues: Vec<Cue>,
    #[serde(skip)]
    raw: String,
}
#[derive(Deserialize, Serialize, Clone, Debug, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Mark {
    pub id: usize,
    pub word: usize,
    pub at: i64,
}
#[derive(Deserialize, Serialize, Clone, Debug)]
#[serde(default)]
pub struct Profile {
    pub cps: u32,
    pub minimum_ms: u32,
    pub rate: u32,
}
impl Default for Profile {
    fn default() -> Self {
        Self {
            cps: 17,
            minimum_ms: 1000,
            rate: 1000,
        }
    }
}
#[derive(Deserialize, Serialize, Debug)]
pub struct Project {
    pub version: u8,
    pub digest: String,
    pub edition: String,
    pub language: String,
    pub marks: Vec<Mark>,
    #[serde(default)]
    pub profile: Profile,
    #[serde(default)]
    pub locks: Vec<usize>,
    #[serde(default)]
    pub forced: bool,
    #[serde(default = "english")]
    pub spoken: String,
    #[serde(default)]
    pub media_id: Option<String>,
}
#[derive(Serialize, Debug, PartialEq, Eq, Clone)]
pub struct Span {
    pub id: usize,
    pub start: i64,
    pub end: i64,
    pub text: String,
}
pub fn digest(data: &[u8]) -> String {
    format!("{:x}", Sha256::digest(data))
}
fn english() -> String {
    "en".into()
}
fn clock(s: &str, vtt: bool) -> Option<i64> {
    let (whole, frac) = s.split_once(if vtt { '.' } else { ',' })?;
    let mut parts: Vec<_> = whole.split(':').collect();
    if parts.len() == 2 && vtt {
        parts.insert(0, "00")
    }
    if parts.len() != 3
        || parts[0].len() < 2
        || parts[0].len() > 5
        || parts[1].len() != 2
        || parts[2].len() != 2
        || frac.len() != 3
        || !parts
            .iter()
            .copied()
            .chain([frac])
            .all(|p| p.bytes().all(|x| x.is_ascii_digit()))
    {
        return None;
    }
    let h = parts[0].parse::<i64>().ok()?;
    let m = parts[1].parse::<i64>().ok()?;
    let sec = parts[2].parse::<i64>().ok()?;
    if m > 59 || sec > 59 {
        return None;
    }
    Some(((h * 3600 + m * 60 + sec) * 1000 + frac.parse::<i64>().ok()?) * 1000)
}
fn stamp(t: i64, vtt: bool) -> String {
    let ms = t / 1000;
    format!(
        "{:02}:{:02}:{:02}{}{:03}",
        ms / 3600000,
        ms / 60000 % 60,
        ms / 1000 % 60,
        if vtt { '.' } else { ',' },
        ms % 1000
    )
}
fn ranges(s: &str) -> Vec<(usize, usize)> {
    let mut pos = 0;
    s.split_whitespace()
        .map(|w| {
            pos += s[pos..].find(w).unwrap();
            let a = pos;
            pos += w.len();
            (a, pos)
        })
        .collect()
}
fn protect(text: &str, settings: &str) -> Option<&'static str> {
    if !settings.is_empty() || text.contains(['<', '>', '{', '}', '&', '\\']) {
        Some("layout_or_markup")
    } else if text.contains(['[', ']', '(', ')', ':', '♪', '♫', '\n', '\r'])
        || text.trim_start().starts_with(['-', '–', '—'])
    {
        Some("access_or_multiline")
    } else if !text.is_ascii() {
        Some("script_review")
    } else {
        None
    }
}
pub fn parse(data: &[u8]) -> Result<Track> {
    if data.len() > LIMIT {
        return Err("input_limit".into());
    }
    let raw = std::str::from_utf8(data).map_err(|_| "encoding_review")?;
    if raw
        .chars()
        .any(|c| c.is_control() && !matches!(c, '\r' | '\n' | '\t'))
    {
        return Err("control_character".into());
    }
    let s = raw.strip_prefix('\u{feff}').unwrap_or(raw);
    let vtt = s.starts_with("WEBVTT") && s[6..].starts_with(char::is_whitespace);
    let mut offset = raw.len() - s.len();
    let mut block = Vec::new();
    let mut cues: Vec<Cue> = vec![];
    let mut total_tokens = 0;
    let mut header = vtt;
    let mut layout = false;
    for line in s.split_inclusive('\n').chain([""]) {
        let body = line.trim_end_matches('\n').trim_end_matches('\r');
        if body.contains('\r') || body.len() > 65536 {
            return Err(format!("bad_line:{}", cues.len() + 1));
        }
        let start = offset;
        offset += line.len();
        if !body.trim().is_empty() {
            if block.len() >= 256 {
                return Err("block_limit".into());
            }
            block.push((start, body));
            continue;
        }
        if block.is_empty() {
            continue;
        }
        let b = std::mem::take(&mut block);
        let first = b[0].1;
        if header {
            if b.iter().any(|(_, l)| l.contains("-->")) {
                return Err("bad_header".into());
            }
            layout = b.len() > 1;
            header = false;
            continue;
        }
        if vtt
            && (matches!(first, "STYLE" | "REGION" | "NOTE")
                || first.starts_with("NOTE ")
                || first.starts_with("NOTE\t"))
        {
            layout |= matches!(first, "STYLE" | "REGION");
            continue;
        }
        let id = cues.len() + 1;
        if id > 50000 {
            return Err("cue_limit".into());
        }
        let bad = || format!("bad_input:{id}");
        let idx = usize::from(!first.contains("-->"));
        if !vtt && idx == 1 && !first.trim().bytes().all(|b| b.is_ascii_digit()) {
            return Err(bad());
        }
        let time = b.get(idx).ok_or_else(bad)?.1;
        let mut it = time.split_whitespace();
        let from = clock(it.next().ok_or_else(bad)?, vtt).ok_or_else(bad)?;
        if it.next() != Some("-->") {
            return Err(bad());
        }
        let to = clock(it.next().ok_or_else(bad)?, vtt).ok_or_else(bad)?;
        if from >= to || cues.last().is_some_and(|c| from < c.start) {
            return Err(format!("timing_conflict:{id}"));
        }
        let settings = it.collect::<Vec<_>>().join(" ");
        let text_start = b.get(idx + 1).ok_or_else(bad)?.0;
        let last = b.last().unwrap();
        let stop = last.0 + last.1.len();
        let text = &raw[text_start..stop];
        if text.len() > 16384 || text.contains("-->") {
            return Err(bad());
        }
        let nl = if raw[b[idx].0..text_start].ends_with("\r\n") {
            "\r\n"
        } else {
            "\n"
        };
        let tokens = ranges(text);
        total_tokens += tokens.len();
        if total_tokens > 300_000 {
            return Err("token_limit".into());
        }
        cues.push(Cue {
            id,
            start: from,
            end: to,
            text: text.into(),
            ranges: tokens,
            protected: protect(text, &settings),
            position: b[0].0,
            stop,
            nl: nl.into(),
            identifier: if idx == 1 {
                first.into()
            } else {
                String::new()
            },
            settings,
        });
    }
    if cues.is_empty() {
        return Err("empty_or_unsupported".into());
    }
    let mut longest = 0;
    for i in 0..cues.len() {
        if layout {
            cues[i].protected = Some("global_layout")
        }
        if i > 0 && cues[i].start < cues[longest].end {
            cues[i].protected = Some("overlap");
            cues[longest].protected = Some("overlap");
        }
        if cues[i].end > cues[longest].end {
            longest = i
        }
    }
    Ok(Track {
        version: 1,
        digest: digest(data),
        vtt,
        cues,
        raw: raw.into(),
    })
}
impl Cue {
    fn span(&self) -> Span {
        Span {
            id: self.id,
            start: self.start,
            end: self.end,
            text: self.text.clone(),
        }
    }
    pub fn split(&self, m: &Mark, p: &Profile) -> Result<[Span; 2]> {
        if let Some(reason) = self.protected {
            return Err(reason.into());
        }
        if m.id != self.id || m.word == 0 || m.word >= self.ranges.len() {
            return Err("bad_boundary".into());
        }
        let t = m.at.checked_add(500).ok_or("timing_conflict")? / 1000 * 1000;
        if t <= self.start || t >= self.end {
            return Err("timing_conflict".into());
        }
        let cut = self.ranges[m.word].0;
        let (left, right) = self.text.split_at(cut);
        let before = left.split_whitespace().last().unwrap();
        let after = right.split_whitespace().next().unwrap();
        if matches!(
            before.to_ascii_lowercase().as_str(),
            "not"
                | "no"
                | "never"
                | "mr."
                | "mrs."
                | "dr."
                | "my"
                | "our"
                | "your"
                | "his"
                | "her"
                | "their"
        ) || before.ends_with("n't")
            || before.ends_with('-')
            || (before.starts_with(char::is_uppercase) && after.starts_with(char::is_uppercase))
        {
            return Err("phrase_review".into());
        }
        if !(1..=17).contains(&p.cps)
            || !(1000..=60000).contains(&p.minimum_ms)
            || !(250..=4000).contains(&p.rate)
        {
            return Err("invalid_profile".into());
        }
        for (text, us) in [(left, t - self.start), (right, self.end - t)] {
            let count = text.graphemes(true).count() as i64;
            let rate = p.rate as i64;
            if us < (p.minimum_ms as i64) * rate {
                return Err("minimum_duration".into());
            }
            if count > 42 {
                return Err("line_width".into());
            }
            if count * 1_000 * rate > us * p.cps as i64 {
                return Err("reading_rate".into());
            }
        }
        Ok([
            Span {
                end: t,
                text: left.into(),
                ..self.span()
            },
            Span {
                start: t,
                text: right.into(),
                ..self.span()
            },
        ])
    }
}
impl Track {
    /// Explicit change report. Never include source dialogue, user paths, or media IDs.
    pub fn audit(&self, p: &Project) -> Result<serde_json::Value> {
        let spans = self.schedule(p)?;
        let mut changes = Vec::new();
        for pair in spans.windows(2) {
            if pair[0].id == pair[1].id {
                let c = &self.cues[pair[0].id - 1];
                changes.push(serde_json::json!({
                    "cue":c.id,"start_us":c.start,"end_us":c.end,
                    "at_us":pair[1].start,"cut_byte":pair[0].text.len(),
                    "authorisation":"manual","locked":p.locks.contains(&c.id)
                }));
            }
        }
        Ok(
            serde_json::json!({"version":1,"engine":env!("CARGO_PKG_VERSION"),
            "profile":p.profile,"source_count":self.cues.len(),"output_count":spans.len(),
            "protected_count":self.cues.iter().filter(|c|p.forced||c.protected.is_some()).count(),
            "automatic":false,"changes":changes}),
        )
    }
    pub fn project(&self) -> Project {
        Project {
            version: 1,
            digest: self.digest.clone(),
            edition: "local".into(),
            language: "en".into(),
            marks: vec![],
            profile: Profile::default(),
            locks: vec![],
            forced: false,
            spoken: english(),
            media_id: None,
        }
    }
    pub fn schedule(&self, project: &Project) -> Result<Vec<Span>> {
        self.checked_schedule(project, false)
            .map(|(spans, _)| spans)
    }
    /// Playback alone may preserve individual cues that exceed the current reading limits.
    /// Invalid approval records and all structural errors still reject the whole schedule.
    pub fn preview(&self, project: &Project) -> Result<(Vec<Span>, usize)> {
        self.checked_schedule(project, true)
    }
    fn checked_schedule(
        &self,
        project: &Project,
        allow_reading_fallback: bool,
    ) -> Result<(Vec<Span>, usize)> {
        if project.version != 1 {
            return Err("unsupported_version".into());
        }
        if project.digest != self.digest || project.edition.trim().is_empty() {
            return Err("stale_source".into());
        }
        if !(1..=17).contains(&project.profile.cps)
            || !(1000..=60000).contains(&project.profile.minimum_ms)
            || !(250..=4000).contains(&project.profile.rate)
        {
            return Err("invalid_profile".into());
        }
        if project
            .locks
            .iter()
            .any(|&id| id == 0 || id > self.cues.len())
        {
            return Err("bad_lock".into());
        }
        if project.forced && !project.marks.is_empty() {
            return Err("forced_track".into());
        }
        if !project.marks.is_empty() && (project.language != "en" || project.spoken != "en") {
            return Err("language_review".into());
        }
        let mut marks = BTreeMap::new();
        for m in &project.marks {
            if m.id == 0 || m.id > self.cues.len() || marks.insert(m.id, m).is_some_and(|a| a != m)
            {
                return Err("conflicting_marks".into());
            }
        }
        let mut spans = vec![];
        let mut skipped = 0;
        for c in &self.cues {
            if let Some(m) = marks.get(&c.id) {
                match c.split(m, &project.profile) {
                    Ok(parts) => spans.extend(parts),
                    Err(e)
                        if allow_reading_fallback
                            && matches!(
                                e.as_str(),
                                "minimum_duration" | "reading_rate" | "line_width"
                            ) =>
                    {
                        spans.push(c.span());
                        skipped += 1;
                    }
                    Err(e) => return Err(format!("{e}:{}", c.id)),
                }
            } else {
                spans.push(c.span())
            }
        }
        Ok((spans, skipped))
    }
    pub fn export(&self, p: &Project) -> Result<String> {
        let spans = self.schedule(p)?;
        if p.marks.is_empty() {
            return Ok(self.raw.clone());
        }
        if !self.vtt && self.cues.iter().any(|c| c.identifier != c.id.to_string()) {
            return Err("numbering_review".into());
        }
        let mut out = String::new();
        let mut prev = 0;
        let mut index = 0;
        for c in &self.cues {
            out.push_str(&self.raw[prev..c.position]);
            prev = c.stop;
            let first = index;
            while index < spans.len() && spans[index].id == c.id {
                index += 1
            }
            let nl = &c.nl;
            if index == first + 1 {
                if self.vtt || first + 1 == c.id || c.identifier.is_empty() {
                    out.push_str(&self.raw[c.position..c.stop])
                } else {
                    out.push_str(&(first + 1).to_string());
                    out.push_str(&self.raw[c.position + c.identifier.len()..c.stop])
                }
                continue;
            }
            for i in first..index {
                let part = &spans[i];
                if i > first {
                    out.push_str(nl);
                    out.push_str(nl)
                }
                if !self.vtt {
                    out.push_str(&format!("{}{nl}", i + 1))
                } else if i == first && !c.identifier.is_empty() {
                    out.push_str(&c.identifier);
                    out.push_str(nl)
                }
                out.push_str(&format!(
                    "{} --> {}{nl}{}",
                    stamp(part.start, self.vtt),
                    stamp(part.end, self.vtt),
                    part.text
                ))
            }
        }
        out.push_str(&self.raw[prev..]);
        verify(&out, &spans)?;
        Ok(out)
    }
}
pub fn verify(out: &str, expected: &[Span]) -> Result<()> {
    let t = parse(out.as_bytes())?;
    if t.cues.len() != expected.len()
        || t.cues
            .iter()
            .zip(expected)
            .any(|(a, b)| a.start != b.start || a.end != b.end || a.text != b.text)
    {
        return Err("integrity".into());
    }
    Ok(())
}

#[derive(Default)]
pub struct Clock {
    pub generation: u64,
    misses: u8,
    pub suspended: bool,
}
impl Clock {
    pub fn reset(&mut self) {
        self.generation += 1;
        self.misses = 0;
        self.suspended = false
    }
    pub fn observe(&mut self, g: u64, delta: i64) -> bool {
        if g != self.generation || self.suspended {
            return false;
        }
        self.misses = if delta.unsigned_abs() > 250000 {
            self.misses + 1
        } else {
            0
        };
        self.suspended = self.misses >= 2;
        !self.suspended
    }
}
pub fn current(spans: &[Span], time: i64) -> impl Iterator<Item = &Span> {
    spans[..spans.partition_point(|s| s.start <= time)]
        .iter()
        .filter(move |s| s.end > time)
}

#[cfg(target_arch = "wasm32")]
mod wasm {
    use super::*;
    use std::cell::RefCell;
    thread_local! {
        static INPUT:RefCell<Vec<u8>>=RefCell::new(Vec::new());
        static OUTPUT:RefCell<Vec<u8>>=RefCell::new(Vec::new());
    }
    #[derive(Deserialize)]
    struct Request {
        source: String,
        project: Option<Project>,
        export: bool,
        evidence: Option<review::Evidence>,
        context: Option<usize>,
        audio: Option<detect::Energy>,
        limits: Option<Profile>,
        edition: Option<String>,
        #[serde(default)]
        audit: bool,
        #[serde(default)]
        preview: bool,
    }
    fn run(data: &[u8]) -> Result<serde_json::Value> {
        let r: Request = serde_json::from_slice(data).map_err(|_| "bad_request")?;
        let t = parse(r.source.as_bytes())?;
        if let Some(n) = r.context {
            let rows = detect::scan(&t, n, r.audio.as_ref(), &r.limits.unwrap_or_default())?;
            return Ok(serde_json::json!({"version":2,"review_only":true,"findings":rows}));
        }
        if let Some(e) = r.evidence {
            return e.inspect(&t, r.edition.as_deref().unwrap_or_default());
        }
        if let Some(p) = r.project {
            if r.audit {
                t.export(&p)?;
                Ok(serde_json::json!({"report":t.audit(&p)?}))
            } else if r.export {
                Ok(serde_json::json!({"file":t.export(&p)?}))
            } else if r.preview {
                let (spans, skipped) = t.preview(&p)?;
                Ok(serde_json::json!({"spans":spans,"skipped":skipped}))
            } else {
                Ok(serde_json::json!({"spans":t.schedule(&p)?}))
            }
        } else {
            let hints: Vec<_> = (0..t.cues.len())
                .map(|i| review::contextual(&t.cues, i, 2))
                .collect();
            Ok(serde_json::json!({"track":t,"project":t.project(),"hints":hints}))
        }
    }
    #[no_mangle]
    pub extern "C" fn reserve(n: usize) -> *mut u8 {
        if n > LIMIT * 3 {
            return std::ptr::null_mut();
        }
        INPUT.with_borrow_mut(|b| {
            b.resize(n, 0);
            b.as_mut_ptr()
        })
    }
    #[no_mangle]
    pub extern "C" fn process() -> usize {
        let value = INPUT
            .with_borrow(|b| run(b))
            .unwrap_or_else(|e| serde_json::json!({"error":e}));
        OUTPUT.with_borrow_mut(|b| {
            *b = serde_json::to_vec(&value).unwrap();
            b.len()
        })
    }
    #[no_mangle]
    pub extern "C" fn output() -> *const u8 {
        OUTPUT.with_borrow(|b| b.as_ptr())
    }
}
pub mod detect;
pub mod legacy;
pub mod review;
