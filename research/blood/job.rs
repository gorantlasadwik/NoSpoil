use std::{env,fs,process::Command};
fn main(){
 let raw=fs::read("input.srt").unwrap();
 let track=nospoil::parse(&raw).unwrap();
 let method=env::args().nth(1).unwrap();
 if method!="direct"{
  let times=std::str::from_utf8(&raw).unwrap().lines().filter(|s|s.contains(" --> ")).collect::<Vec<_>>().join("\n");
  fs::write("timing.txt",times).unwrap();
  let process=Command::new(method).output().unwrap();
  assert!(process.status.success());
  assert_eq!(String::from_utf8(process.stdout).unwrap().trim(),"12500000")
 }
 let project=track.project();
 for i in 0..track.cues.len(){std::hint::black_box(nospoil::review::contextual(&track.cues,i,2));}
 let out=track.export(&project).unwrap();
 let s=track.schedule(&project).unwrap();
 nospoil::verify(&out,&s).unwrap();assert_eq!(out.as_bytes(),raw);
 fs::write("output.srt",out).unwrap();
}
