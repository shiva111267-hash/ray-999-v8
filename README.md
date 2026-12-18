
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RAY-999 V9</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#070b14;color:white;font-family:Arial,sans-serif}
header{text-align:center;padding:24px;background:#111c2e;border-bottom:1px solid #263b55}
h1,h2{color:#38bdf8}
h1{margin:0}
.container{max-width:850px;margin:auto;padding:15px}
.card{background:#111c2e;padding:18px;border-radius:14px;margin:14px 0;border:1px solid #263b55}
h2{font-size:19px}
button{width:100%;padding:14px;background:#0284c7;color:white;border:0;border-radius:8px;margin-top:12px;font-weight:bold}
button:disabled{opacity:.5}
input,select{width:100%;padding:12px;margin-top:10px;background:#080f1d;color:white;border:1px solid #334155;border-radius:8px}
video{width:100%;margin-top:12px;border-radius:10px}
.stat{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.stat div{background:#080f1d;padding:14px;border-radius:8px}
small{color:#94a3b8}
#report{line-height:1.7;overflow-wrap:anywhere}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
.success{color:#4ade80}
.error{color:#f87171}
</style>
</head>
<body>

<header>
<h1>RAY-999 V9</h1>
<p>CONNECTED AI VIDEO DIRECTOR</p>
<small>Advanced Video Analysis System</small>
</header>

<div class="container">

<div class="card">
<h2>01. Upload Video</h2>
<input type="file" id="file" accept="video/*">
<video id="preview" controls hidden></video>
<button id="loadBtn">LOAD VIDEO</button>
</div>

<div class="card">
<h2>02. Director Configuration</h2>
<select id="platform">
<option>YouTube Shorts</option>
<option>YouTube Long Video</option>
<option>Instagram Reels</option>
</select>
<select id="editor">
<option>VN Editor</option>
<option>Alight Motion</option>
<option>KineMaster</option>
</select>
<select id="mode">
<option>Complete Director Scan</option>
<option>Hook Analysis</option>
<option>Scene Analysis</option>
<option>Visual Quality</option>
</select>
</div>

<div class="card">
<h2>03. Backend Connection</h2>
<input id="api" type="url" value="https://ray-999-v8.onrender.com">
<button id="connectBtn">CHECK API CONNECTION</button>
<p id="status">Status: Not checked</p>
</div>

<div class="card">
<h2>04. Video Information</h2>
<div class="stat">
<div>Duration<br><b id="duration">--</b></div>
<div>Resolution<br><b id="resolution">--</b></div>
<div>Size<br><b id="size">--</b></div>
<div>Frame Rate<br><b>Not measured</b></div>
</div>
</div>

<div class="card">
<h2>05. Start AI Analysis</h2>
<button id="analyzeBtn">START V9 ANALYSIS</button>
<p id="progress"></p>
<div id="report">Waiting for analysis...</div>
</div>

<div class="card">
<h2>06. Features</h2>
<p>✓ Video upload and preview</p>
<p>✓ Backend connection check</p>
<p>✓ Analysis request</p>
<p>✓ Server response display</p>
<p>✓ Error reporting</p>
</div>

</div>

<script>
"use strict";

const $ = id => document.getElementById(id);
let selectedFile = null;
let apiConnected = false;

function getBase(){
 return $("api").value.trim().replace(/\/+$/,"");
}

function setStatus(message,type=""){
 $("status").textContent="Status: "+message;
 $("status").className=type;
}

$("loadBtn").addEventListener("click",()=>{
 const file=$("file").files[0];

 if(!file){
  alert("Select a video first");
  return;
 }

 if(!file.type.startsWith("video/")){
  alert("Please select a valid video");
  return;
 }

 selectedFile=file;

 const video=$("preview");

 if(video.dataset.url){
  URL.revokeObjectURL(video.dataset.url);
 }

 const url=URL.createObjectURL(file);
 video.dataset.url=url;
 video.src=url;
 video.hidden=false;

 $("report").textContent="Video loaded successfully.";

 video.onloadedmetadata=()=>{
  $("duration").textContent=video.duration.toFixed(2)+" sec";
  $("resolution").textContent=video.videoWidth+" x "+video.videoHeight;
  $("size").textContent=(file.size/1048576).toFixed(2)+" MB";
 };

 video.onerror=()=>{
  $("report").textContent="Video preview could not load.";
 };
});

$("connectBtn").addEventListener("click",async()=>{
 const base=getBase();

 if(!base){
  setStatus("Enter backend URL","error");
  return;
 }

 const button=$("connectBtn");
 button.disabled=true;
 apiConnected=false;
 setStatus("Checking backend...");

 try{
  // Check the backend root URL, not /health.
  const response=await fetch(base+"/",{method:"GET"});
  const text=await response.text();

  if(!response.ok){
   throw new Error("HTTP "+response.status);
  }

  let data;
  try{
   data=JSON.parse(text);
  }catch{
   data=text;
  }

  apiConnected=true;
  setStatus("Connected | "+JSON.stringify(data),"success");

 }catch(error){
  apiConnected=false;
  setStatus("Failed: "+error.message,"error");
 }finally{
  button.disabled=false;
 }
});

$("analyzeBtn").addEventListener("click",async()=>{
 if(!selectedFile){
  alert("Upload a video first");
  return;
 }

 if(!apiConnected){
  alert("Check backend connection first");
  return;
 }

 const button=$("analyzeBtn");
 button.disabled=true;
 $("report").textContent="Preparing analysis...";
 $("progress").textContent="Sending video to backend...";

 const form=new FormData();
 form.append("video",selectedFile);
 form.append("platform",$("platform").value);
 form.append("editor",$("editor").value);
 form.append("mode",$("mode").value);

 try{
  const response=await fetch(getBase()+"/analyze",{
   method:"POST",
   body:form
  });

  const text=await response.text();

  let data;
  try{
   data=JSON.parse(text);
  }catch{
   throw new Error("Server response is not JSON: "+text.slice(0,250));
  }

  if(!response.ok){
   throw new Error(data.error||"HTTP "+response.status);
  }

  const pre=document.createElement("pre");
  pre.textContent=JSON.stringify(data,null,2);
  $("report").replaceChildren(pre);
  $("progress").textContent="Response received.";

 }catch(error){
  $("report").textContent="Analysis error: "+error.message;
  $("progress").textContent="Analysis unsuccessful. Check backend route and CORS settings.";
 }finally{
  button.disabled=false;
 }
});
</script>

</body>
</html>

