fn clock(d:&[u8])->u64 {
 if d.len()!=12||d[2]!=b':'||d[5]!=b':'||d[8]!=b','{return 0}
 let mut v=0u64;
 for (i,&x) in d.iter().enumerate(){
   if matches!(i,2|5|8){continue}
   if !x.is_ascii_digit()||((i==3||i==6)&&x>b'5'){return 0}
   v=v*10+(x-b'0')as u64;
 }
 1+v/10000000*3600000+v/100000%100*60000+v/1000%100*1000+v%1000
}
fn check(s:&str)->u64{
 let mut total=0;
 for l in s.lines(){
  let d=l.as_bytes();
  if d.len()!=29||&d[12..17]!=b" --> "{return 0}
  let a=clock(&d[..12]);let b=clock(&d[17..]);
  if a==0||b<=a{return 0}
  total+=b-a;
 }
 total
}
fn main(){println!("{}",check(&std::fs::read_to_string("timing.txt").unwrap()))}
