use std::{process::Command,fs,time::Instant};
fn stamp(ms:usize)->String{format!("{:02}:{:02}:{:02},{:03}",ms/3600000,ms/60000%60,ms/1000%60,ms%1000)}
fn main(){
 let input=(0..5000).map(|n|format!("{}\n{} --> {}\nThe only witness was my sister.\n\n",n+1,stamp(n*3000),stamp(n*3000+2500))).collect::<String>();
 fs::write("input.srt",&input).unwrap();
 println!("phase,iteration,engine,elapsed_ns,peak_kib");
 for i in 0..35{
   for j in 0..3{
     let bin=["direct","./rust-test","./blood-test"][(i+j)%3];
     let start=Instant::now();
     let result=Command::new("/usr/bin/time").args(["-f","%M","-o","rss","/tmp/target/release/examples/job",bin]).status().unwrap();
     let elapsed=start.elapsed().as_nanos();
     assert!(result.success());
     let rss=fs::read_to_string("rss").unwrap();
     assert_eq!(fs::read_to_string("output.srt").unwrap(),input);
     println!("{},{},{},{},{}",if i<5{"launch"}else{"warm-cache"},i,bin,elapsed,rss.trim());
   }
 }
}
