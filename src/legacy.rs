//! ASS/SSA inspection and exact pass-through. Never convert drawings or effects.
use crate::{Result, LIMIT};
use serde::Serialize;
use std::collections::BTreeMap;
#[derive(Serialize, Debug)]
pub struct Event {
    pub start: i64,
    pub end: i64,
    pub layer: i32,
    pub style: String,
    pub speaker: String,
    pub effect: bool,
    pub positioning: bool,
    pub karaoke: bool,
    pub drawing: bool,
    pub overrides: bool,
    pub overlap: bool,
    pub source_line: usize,
    #[serde(skip)]
    pub text: String,
}
#[derive(Debug)]
pub struct Script<'a> {
    pub raw: &'a [u8],
    pub styles: BTreeMap<String, String>,
    pub events: Vec<Event>,
}
fn timestamp(s: &str) -> Option<i64> {
    let (s, frac) = s.trim().split_once('.')?;
    if frac.len() != 2 || !frac.bytes().all(|x| x.is_ascii_digit()) {
        return None;
    }
    let (h, rest) = s.split_once(':')?;
    if h.len() > 4 || !h.bytes().all(|x| x.is_ascii_digit()) {
        return None;
    }
    super::clock(&format!("{h:0>2}:{rest},{frac}0"), false)
}
pub fn inspect(data: &[u8]) -> Result<Script<'_>> {
    if data.len() > LIMIT {
        return Err("input_limit".into());
    }
    let src = std::str::from_utf8(data)
        .map_err(|_| "encoding_review")?
        .trim_start_matches('\u{feff}');
    let mut script = Script {
        raw: data,
        styles: BTreeMap::new(),
        events: vec![],
    };
    let mut section = String::new();
    let mut fields: Vec<String> = vec![];
    for (i, line) in src.lines().enumerate() {
        let line = line.trim();
        if line.len() > 16384 || line.contains('\0') {
            return Err(format!("bad_line:{}", i + 1));
        }
        if line.starts_with('[') {
            section = line.to_ascii_lowercase();
            fields.clear();
            continue;
        }
        let Some((kind, value)) = line.split_once(':') else {
            continue;
        };
        if (section == "[v4 styles]" || section == "[v4+ styles]")
            && kind.eq_ignore_ascii_case("style")
        {
            let (name, _) = value.split_once(',').ok_or("bad_style")?;
            script.styles.insert(name.trim().into(), value.into());
        }
        if section != "[events]" {
            continue;
        }
        if kind.eq_ignore_ascii_case("format") {
            fields = value
                .split(',')
                .map(|x| x.trim().to_ascii_lowercase())
                .collect();
            if fields.len() > 64 || fields.last().map(String::as_str) != Some("text") {
                return Err("unsupported_columns".into());
            }
        }
        if !kind.eq_ignore_ascii_case("dialogue") {
            continue;
        }
        let row: Vec<_> = value.splitn(fields.len(), ',').collect();
        if fields.is_empty() || row.len() != fields.len() || script.events.len() >= 50000 {
            return Err(format!("bad_event:{}", i + 1));
        }
        let get = |field: &str| {
            fields
                .iter()
                .position(|s| s == field)
                .map(|k| row[k].trim())
                .unwrap_or("")
        };
        let start = timestamp(get("start")).ok_or("bad_start")?;
        let end = timestamp(get("end")).ok_or("bad_end")?;
        if start >= end {
            return Err("timing_conflict".into());
        }
        let text = row.last().unwrap().to_string();
        let low = text.to_ascii_lowercase();
        let tags = |keys: &[&str]| keys.iter().any(|x| low.contains(x));
        let layer = match get("layer") {
            "" => 0,
            v => v.parse().map_err(|_| "bad_layer")?,
        };
        script.events.push(Event {
            start,
            end,
            layer,
            style: get("style").into(),
            speaker: get("name").into(),
            effect: !get("effect").is_empty(),
            positioning: tags(&["\\pos(", "\\move(", "\\org(", "\\an"]),
            karaoke: tags(&["\\k"]),
            drawing: tags(&["\\p1", "\\p2", "\\p3", "\\p4"]),
            overrides: tags(&["{", "}", "\\"]),
            overlap: false,
            source_line: i + 1,
            text,
        })
    }
    if script.events.is_empty() {
        return Err("unsupported_stream".into());
    }
    script.events.sort_by_key(|e| e.start);
    let mut last = 0;
    for i in 1..script.events.len() {
        if script.events[i].start < script.events[last].end {
            script.events[last].overlap = true;
            script.events[i].overlap = true;
        }
        if script.events[i].end > script.events[last].end {
            last = i
        }
    }
    Ok(script)
}
impl Event {
    pub fn preview(&self) -> Option<&str> {
        (!self.overrides && !self.effect && !self.overlap && self.layer == 0)
            .then_some(self.text.as_str())
    }
}
