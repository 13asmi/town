"""Run once, in the folder with index.html:  python update_town.py"""
import os, shutil, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open("index.html", encoding="utf-8").read()
if "/api/sync" in s: sys.exit("Already updated.")
def R(a,b):
    global s
    if s.count(a)!=1: sys.exit('Nothing changed. Could not match: '+a[:80])
    s=s.replace(a,b)
a=s.index('// ---------- storage'); z=s.index('function bump(n=1)')
R(s[a:z],r'''// ---------- storage: every change is merged into server.py's file, so neither of you overwrites the other ----------
const LISTS=["ramen","movies","cats","snacks","letters","songs","photos","books","trips","news","memories","log","archive"];
const uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,8),clone=o=>JSON.parse(JSON.stringify(o));
function stamp(o,p){LISTS.forEach(k=>(o[k]||[]).forEach((x,i)=>{if(!x.id){x.id=p?`${p}-${k}-${i}`:uid();if(!p&&!x.date)x.date=today()}}));return o}
let base=null,busy=false;
async function sync(){timer=0;if(busy)return save();busy=true;stamp(S);const sent=JSON.stringify(S);
  try{const r=await fetch("/api/sync",{method:"POST",body:JSON.stringify({base,state:JSON.parse(sent)})});if(!r.ok)throw 0;const m={...fresh(),...await r.json()};
    if(JSON.stringify(S)===sent){S=m;base=clone(m)}else{base=JSON.parse(sent);save()}
    try{localStorage.removeItem("town")}catch(e){}}
  catch(e){try{localStorage.town=JSON.stringify({state:S,base})}catch(_){}}
  busy=false}
async function pull(){S=fresh();base=fresh();
  try{const j=JSON.parse(localStorage.town);S={...S,...(j.state||j)};base={...base,...j.base}}catch(e){}
  await sync();loaded=true}
function save(){clearTimeout(timer);timer=setTimeout(sync,250)}
function archive(key,i){const[item]=S[key].splice(i,1);S.archive.push({key,item});save()}
function log(type,text){S.log.push({type,text,by:NAMES[me],date:today()});save()}
''')
R('const fresh=()=>({friend','const base0=()=>({log:[],archive:[],friend')
R('const QP=new','const fresh=()=>stamp(base0(),"d");\nconst QP=new')
R('if(!timer&&$("modal").style.display!=="flex"&&HW<0)await pull()','if(!timer&&$("modal").style.display!=="flex"&&hdrag==null)await sync()')
# lists: newest first, dated, nothing permanently deleted
R('let sel=-1;const L=$("lst");','let sel=null;const L=$("lst"),at=()=>S[key].findIndex(x=>x.id===sel);')
R('''S[key].map((x,i)=>`<div class="row${i==sel?" sel":""}" data-i="${i}">${esc(show(x))}</div>`).join("")''','''S[key].map(x=>`<div class="row${x.id===sel?" sel":""}" data-i="${x.id}">${esc(show(x))}${x.date?` <span class="small">· ${x.date}</span>`:""}</div>`).reverse().join("")''')
R('sel=+r.dataset.i;ref()}};\n  $("add")','sel=r.dataset.i;ref()}};\n  $("add")')
R('S[key].push(v);fields','S[key].push(v);stamp(S);fields')
R('if(sel>=0){S[key].splice(sel,1);sel=-1;save();ref()}','const i=at();if(i>=0){archive(key,i);sel=null;ref()}')
R('fn(sel>=0?sel:null);save();ref()','const i=at();fn(i>=0?i:null);stamp(S);save();ref()')
R('S.photos.splice(i,1);save();booth()','archive("photos",i);booth()')
R('S.memories.splice(i,1);save();roof()','archive("memories",i);roof()')
R('S.movies[i].watched=!S.movies[i].watched','{const m=S.movies[i];m.watched=!m.watched;m.watchedOn=m.watched?today():""}')
R("S.notes[HW]=$('nt').value;bump();hPanel('note')","leaveNote()")
R('S.bravery[me]+=confirm("Be honest: did you scream?")?1:3;','const y=confirm("Be honest: did you scream?");S.bravery[me]+=y?1:3;log("haunt",y?"screamed 😱":"stayed brave 💪");')
R('// ---------- start ----------',r'''// ---------- memory book: everything you've both added ----------
function leaveNote(){const t=$("nt").value.trim();if(!t)return;S.notes[HW]=t;log("note",`${S.apt[HW]}: ${t}`);bump();hPanel("note")}
const BOOK={ramen:["🍜 Feelings & recipes",x=>`${x.name}\n“${x.feeling}”`],photos:["📸 Photos",x=>x.caption||"photo strip"],
  movies:["🎬 Horror watchlist",x=>`${x.watched?"✅":"⬜"} ${x.title} (${x.scare||"?"}/10)${x.watchedOn?" watched "+x.watchedOn:""}`],
  news:["📰 Noticeboard",x=>x.headline],log:["📝 Door notes & haunted nights",x=>x.text],memories:["⭐ Memories",x=>x.t+(x.d?" ("+x.d+")":"")],
  letters:["💌 Letters",x=>x.unlock>today()&&!TEST_MODE?"🔒 opens "+x.unlock:x.letter],songs:["🎤 Songs",x=>`${x.song} – ${x.artist||""}`],
  books:["📚 Books",x=>`${x.title} ${x.rating||"?"}/5 ${x.note||""}`],cats:["🐱 Cats",x=>`${x.name} (${x.breed})`],
  snacks:["🏪 Snacks",x=>x.name+(x.ing?" – "+x.ing.join(", "):"")+(x.slogan?` “${x.slogan}”`:"")],trips:["🚌 Trips",x=>`${x.place} ${x.date||""}`],
  water:["🌱 Plant diary"],archive:["🗑 Removed (restore)",x=>(BOOK[x.item&&x.key]||[,()=>""])[1](x.item)]};
function book(k){const tabs=`<div class="chips">${Object.entries(BOOK).map(([key,[t]])=>`<button class="chip" style="font-size:13px" onclick="book('${key}')">${t}</button>`).join("")}</div>`;
  let h="<p>Pick a page.</p>";
  if(k==="water")h=Object.keys(S.water).sort().reverse().map(d=>`<div class="row">${d}: ${S.water[d].map(i=>NAMES[i]).join(" & ")}</div>`).join("");
  else if(k)h=S[k].slice().reverse().map(x=>`<div class="row" style="white-space:pre-wrap">${k==="photos"&&phSrc(x)?`<img src="${phSrc(x)}" style="width:110px;display:block">`:""}${esc(BOOK[k][1](x))}<div class="small">${esc(x.by||x.item?.by||"")} ${x.date||""}</div>${k==="archive"?`<button onclick="restore('${x.id}')">↩ Restore</button>`:""}</div>`).join("");
  openBox(`<h2>📖 Our Memory Book</h2>${tabs}${h||"<i>nothing yet</i>"}`)}
function restore(id){const i=S.archive.findIndex(a=>a.id===id);if(i<0)return;const[a]=S.archive.splice(i,1);S[a.key].push(a.item);save();book("archive")}

// ---------- start ----------''')
R('<button onclick="quests()">📋 Quests</button>','<button onclick="quests()">📋 Quests</button><button onclick="book()">📖 Memory Book</button>')
shutil.copy("index.html", "index.backup.html")
open("index.html", "w", encoding="utf-8").write(s)
print("Updated! Your old page is saved as index.backup.html")