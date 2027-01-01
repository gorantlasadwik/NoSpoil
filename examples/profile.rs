use nospoil::{parse, review::contextual, verify};
use std::{hint::black_box, time::Instant};
fn stamp(ms: usize) -> String {
    format!(
        "{:02}:{:02}:{:02},{:03}",
        ms / 3600000,
        ms / 60000 % 60,
        ms / 1000 % 60,
        ms % 1000
    )
}
fn main() {
    let mut data = String::new();
    for i in 0..5000 {
        data.push_str(&format!(
            "{}\n{} --> {}\nThe only witness was my sister.\n\n",
            i + 1,
            stamp(i * 3000),
            stamp(i * 3000 + 2500)
        ))
    }
    for n in 0..31 {
        let start = Instant::now();
        let t = parse(black_box(data.as_bytes())).unwrap();
        let a = Instant::now();
        for i in 0..t.cues.len() {
            black_box(contextual(&t.cues, i, 2));
        }
        let b = Instant::now();
        let p = t.project();
        let s = t.schedule(&p).unwrap();
        let c = Instant::now();
        let output = t.export(&p).unwrap();
        let d = Instant::now();
        verify(&output, &s).unwrap();
        let e = Instant::now();
        assert_eq!(output, data);
        if n > 0 {
            println!(
                "{}",
                serde_json::json!({"parse":(a-start).as_micros(),"review":(b-a).as_micros(),"schedule":(c-b).as_micros(),"serialize":(d-c).as_micros(),"validation":(e-d).as_micros(),"total":(e-start).as_micros()})
            )
        }
    }
}
