const fs=require('fs'),{chromium}=require('playwright-core'),cp=require('child_process');
fs.writeFileSync('V16.html',fs.readFileSync('view.txt','utf8').replace('LIBRARY',()=>fs.readFileSync(require('path').join(require('path').dirname(require.resolve('three')),'three.min.js'),'utf8')).replace('DATASET',()=>fs.readFileSync('data.json','utf8')));
if(process.argv[2]==="html")process.exit(0);
(async()=>{let b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']})
try{
let p=await b.newPage({viewport:{width:1152,height:720}});p.on('pageerror',console.log);await p.goto(require('url').pathToFileURL(process.cwd()+'/V16.html').href)
await p.evaluate(()=>{seek(0);document.body.className='movie'})
for(let [i,t] of [[1,0],[2,3],[3,7.8],[4,5.8],[5,12],[6,16],[7,9.9]]){await p.evaluate(t=>seek(t),t);await p.screenshot({path:'view'+i+'.png'})}
await p.evaluate(()=>{mode=6;seek(5)});await p.screenshot({path:'assembly.png'});await p.evaluate(()=>{mode=0;seek(0)})
await p.evaluate(()=>{mode=2;seek(7.8);az=-.35;el=.1;zoom=1.04});await p.screenshot({path:'inside.png'})
await p.evaluate(()=>{mode=2;seek(0);az=.389;el=.79;zoom=1.07});await p.screenshot({path:'top.png'})
await p.evaluate(()=>{mode=0;az=el=0;zoom=1;seek(0)})
for(let [t,n] of [[0,'front'],[7.8,'rear']]){await p.evaluate(v=>{mode=8;seek(v)},t);await p.screenshot({path:n+'.png'})}
await p.evaluate(()=>{mode=0;seek(0)})
for(let [i,t,n] of [[9,3,'motor'],[10,7.8,'contact'],[10,8.8,'park'],[11,0,'end']]){await p.evaluate(([i,t])=>{mode=i;seek(t)},[i,t]);await p.screenshot({path:n+'.png'})}
await p.evaluate(()=>limit());await p.screenshot({path:'hard.png'});await p.evaluate(()=>{mode=0;seek(0)})
if(process.argv[2]){
let bin=cp.execFileSync('python',['-c','import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())']).toString().trim()
let enc=cp.spawn(bin,['-loglevel','error','-y','-framerate','15','-f','image2pipe','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-crf','17','-movflags','+faststart','V16.mp4'],{stdio:['pipe','inherit','inherit']})
for(let i=0;i<420;i++){
await p.evaluate(t=>seek(t),i/15);let buf=await p.screenshot({type:'jpeg',quality:94});enc.stdin.write(buf);if(i%30==0)console.log(i)}
enc.stdin.end()
}
}finally{await b.close()}})()

