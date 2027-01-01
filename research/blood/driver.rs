use std::{process::Command,fs,time::Instant};
fn stamp(ms:usize)->String{format!("{:02}:{:02}:{:02},{:03}",ms/3600000,ms/60000%60,ms/1000%60,ms%1000)}
fn run(bin:&str)->(u128,u64,u64){
 let start=Instant::now();
 let out=Command::new("/usr/bin/time").args(["-f","%M","-o","rss",bin]).output().unwrap();
 let elapsed=start.elapsed().as_nanos();
 assert!(out.status.success());
 let value=String::from_utf8(out.stdout).unwrap().trim().parse().unwrap();
 let rss=fs::read_to_string("rss").unwrap().trim().parse().unwrap();
 (elapsed,rss,value)
}
fn main(){
 let input=(0..5000).map(|n|format!("{} --> {}\n",stamp(n*3000),stamp(n*3000+2500))).collect::<String>();
 fs::write("timing.txt",&input).unwrap();
 println!("phase,iteration,engine,elapsed_ns,peak_kib,result,exe_size");
 for i in 0..35{
   for j in 0..2{
     let bin=["./rust-test","./blood-test"][(i+j)%2];
     let (elapsed,rss,out)=run(bin);
     assert_eq!(out,12500000);
     println!("{},{},{},{},{},{},{}",if i<5{"launch"}else{"warm-cache"},i,bin,elapsed,rss,out,fs::metadata(bin).unwrap().len());
   }
 }
 for (i,data) in ["","00:65:00,000 --> 00:66:00,000\n","00:00:04,000 --> 00:00:02,000\n","00:00:04.000 --> 00:00:05.000\n","00:00:00,000 >>> 00:00:07,000\n","bad input\n"].iter().enumerate(){
   fs::write("timing.txt",data).unwrap();
   for bin in ["./rust-test","./blood-test"]{
    let (elapsed,rss,out)=run(bin);assert_eq!(out,0);
    println!("invalid,{},{},{},{},{},{}",i,bin,elapsed,rss,out,fs::metadata(bin).unwrap().len())
   }
 }
}
