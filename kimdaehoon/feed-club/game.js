const el=id=>document.getElementById(id);
const creators=[
 {handle:'yuna.cafe',name:'유나',topic:'카페에서 발견한 메뉴',words:['카페','케이크','커피','맛집','디저트','라떼','딸기'],text:'딸기라떼 섞어 마시는 사람 있어? 난 꼭 맨 밑에 딸기 몇 개 남겨놓고 숟가락으로 먹음 🍓'},
 {handle:'jun.arcade',name:'준',topic:'기억에 남는 게임 한 판',words:['게임','플레이','랭크','배그','보스','승리','피파'],text:'한 판만 하고 자자던 애가 방금 또 초대 보냄. 근데 나도 수락함'},
 {handle:'min.wears',name:'민',topic:'나만의 외출 코디',words:['패션','코디','옷','재킷','셔츠','운동화','룩'],text:'갈색 운동화 처음 샀는데 옷장에 청바지밖에 없네. 일단 일주일 내내 이 조합으로 가볼게요.'}
];
const covers=creators.map((_,i)=>studioCover(i)), key='feedclub-v1';
let posts=[],mine=false,picture='',storyIndex=0,photoVersion=0,timer;
try{const data=JSON.parse(localStorage.getItem(key)||'[]');if(Array.isArray(data))posts=data}catch{}
const sampleComments = [
 ['@bam.spoon  나 그래서 빨대 말고 긴 티스푼 달라고 함ㅋㅋ', '@dani.zip  난 받자마자 섞는데… 딸기 남겨 먹는 건 좀 솔깃하다'],
 ['@zero.ping  초대 보낸 애도 지금 너 탓하고 있을 듯', '@dani.zip  그래서 몇 시에 잤는데ㅋㅋ'],
 ['@closet.j  연청에 갈색 진짜 좋아요. 전 양말까지 크림색으로 신어요', '@bam.spoon  일주일 뒤에 제일 맘에 든 조합 하나만 올려줘']
];
// Entries in each row use a fixed speaker order so their tone stays consistent.
const voices = [
 [/힘들|지쳤|지친|우울|속상|망했|떨어졌|졌어|맛없|별로였/, ['오늘은 좀 쉬어도 되지', '아이고… 오늘 고생했어요', '그런 날은 집 가는 길도 유독 길더라', '말하고 싶으면 더 얘기해도 돼']],
 [/디저트.*(뭐|추천|최애)|(?:최애|좋아하는).*디저트/, ['난 티라미수. 숟가락으로 바닥까지 긁어먹음', '저는 바스크 치즈케이크요. 가장자리 탄 부분이 제일 좋아요', '푸딩 한 표. 딱 한 입만 먹으려고 사는데 늘 다 먹어', '난 붕어빵도 디저트로 쳐주면 팥붕']],
 [/(뭐|추천).*(먹|마시)|(?:점심|저녁|메뉴).*(추천|뭐)/, ['난 김치볶음밥에 계란 하나', '요즘 날씨엔 우동 생각나요', '오늘 내 픽은 제육', '나였으면 만두까지 시킴']],
 [/딸기/, ['딸기는 마지막에 먹어야지. 제일 큰 거 하나 남겨둠', '딸기 든 건 계절 지나면 꼭 생각나더라고요', '나 딸기 두 글자 보고 들어옴', '오늘 집 갈 때 딸기 사야겠다']],
 [/커피|라떼|카페|디저트|케이크/, ['나 방금 커피 마셨는데 또 카페 가고 싶어짐', '거기 혼자 앉아 있기에도 괜찮아요?', '여기 저장. 다음에 약속 잡히면 가봐야지', '근처 사는 사람들 부럽다']],
 [/보스|클리어/, ['막판에 손에 힘 엄청 들어갔겠다ㅋㅋ', '어느 구간이 제일 까다로웠어요?', '난 보스방 앞에서 괜히 장비 두 번 확인함', '이런 얘기 들으면 접었던 게임 다시 깔게 됨']],
 [/게임|랭크|배그|피파|한 판/, ['나도 한 판만 한다는 말 이제 안 믿음', '솔플이었어요? 친구랑 하면 진짜 시간 빨리 가던데', '겜 켜고 싶어졌잖아ㅋㅋ', '다음에 자리 하나 비면 나 불러']],
 [/코디|셔츠|운동화|청바지|패션|재킷/, ['나 옷장 열고 비슷한 거 있나 보는 중', '혹시 색 조합은 어떻게 골랐어요?', '요런 코디 저장해 놓고 맨날 나갈 때 찾아봄', '내일 뭐 입을지 계속 고민했는데 참고할래']],
 [/시험.*끝|종강|합격|붙었|해냈/, ['오늘 알람부터 꺼ㅋㅋ', '그동안 고생했어요. 오늘 뭐 맛있는 거 먹어요', '이제 좀 실감 나?', '내가 다 속이 시원하다']],
 [/시험|과제|공부/, ['나도 책상엔 앉았는데 아직 필통만 열어봄', '요즘 진짜 할 일이 한꺼번에 오죠', '같이 해치우자… 나도 아직 남았다', '끝나면 뭐 할지부터 생각하게 됨']],
 [/비가|비 오는|비 온|비온/, ['하필 오늘 흰 운동화 신고 나옴', '여기도 지금 창문 두드리는 소리 나요', '가방에 넣어둔 우산 드디어 쓸 때가 왔나', '비 오는 날 집 안에 있으면 그 소리가 좋더라']],
 [/산책|걷기|걸었/, ['나도 이어폰 챙겨서 한 바퀴 돌까', '그 길 저녁에도 걷기 괜찮아요?', '걷다가 편의점 들르는 것까지가 내 산책 코스', '이런 날은 한 정거장 먼저 내려서 걸어야지']]
];
const handles=['bam.spoon','closet.j','dani.zip','soda.log'];
function fanComments(text, history) {
 const match=voices.find(([pattern])=>pattern.test(text));
 const fallback=/[?？]|어때|어떻게 생각/.test(text)
   ? ['오 이거 사람마다 답 다를 듯', '저도 다른 분들 답 궁금해서 댓글 열었어요', '잠깐 이거 은근 고민된다', '넌 어느 쪽이야?']
   : ['오랜만에 피드에서 보니까 반갑다', '요새 어떻게 지내나 했는데 여기서 보네요', '나 오늘 눈팅만 하다가 댓글 남기고 감', '방금 올라왔네. 타이밍 뭐야ㅋㅋ'];
 const lines=match?match[1]:fallback;
 const recent=history.slice(0,2).flatMap(p=>p.comments);
 return lines.map((line,i)=>({line:'@'+handles[i]+'  '+line, order:Math.random()}))
   .sort((a,b)=>Number(recent.includes(a.line))-Number(recent.includes(b.line))||a.order-b.order)
   .slice(0,2).map(item=>item.line);
}

const samples=creators.map((c,i)=>({text:c.text,likes:[128,84,96][i],comments:sampleComments[i],theme:i}));
let favorites={};try{favorites=JSON.parse(localStorage.getItem('feedclub-hearts')||'{}')||{}}catch{}
function notify(text){el('notice').textContent=text;clearTimeout(timer);timer=setTimeout(()=>el('notice').textContent='',3300)}
function store(){try{localStorage.setItem(key,JSON.stringify(posts));return true}catch{return false}}
function node(tag,text,cls){const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n}
function image(src,alt,cls){const n=node('img','',cls);n.src=src;n.alt=alt;return n}
function hits(text,i){return creators[i].words.filter(w=>text.includes(w)).length}
function themeOf(text){return creators.map((_,i)=>i).sort((a,b)=>hits(text,b)-hits(text,a))[0]}
function compose(){el('composer').showModal();el('draft').focus()}
function showStory(i){storyIndex=i;el('storyName').textContent=creators[i].handle;el('storyCover').src=covers[i];el('storyText').textContent=creators[i].text;el('story').showModal()}
creators.forEach((c,i)=>{const btn=node('button'),ring=node('span','','ring');ring.append(image(covers[i],''));btn.append(ring,node('span',c.name));btn.onclick=()=>showStory(i);el('stories').append(btn)});
function card(p,idx,own){
 const i=p.theme??themeOf(p.text),author=own?'my.studio':creators[i].handle;
 const article=node('article'),head=node('div','','posthead'),by=node('div');by.append(node('b',author),node('small',own?'내 게시물':'크리에이터 · '+creators[i].name));
 head.append(own?node('span','나','avatar me'):image(covers[i],'','thumb'),by);
 const body=node('div','','details'),actions=node('div','','actions'),heart=node('button'),comment=node('button','♧'),likes=node('b');
 const id=own?'post-'+(posts.length-idx):'creator-'+idx;
 function heartState(){heart.textContent=favorites[id]?'♥':'♡';heart.setAttribute('aria-pressed',!!favorites[id]);likes.textContent='좋아요 '+(p.likes+Number(!!favorites[id]))+'개'}
 heart.setAttribute('aria-label','좋아요');heart.onclick=()=>{favorites[id]=!favorites[id];heartState();try{localStorage.setItem('feedclub-hearts',JSON.stringify(favorites))}catch{notify('좋아요는 이번 세션에만 저장돼.')}};heartState();
 const comments=node('details'),list=node('ul');comments.append(node('summary','댓글 '+p.comments.length+'개 보기'),list);p.comments.forEach(c=>list.append(node('li',c)));
 comment.textContent='💬';comment.setAttribute('aria-label','댓글 열기 또는 닫기');comment.onclick=()=>comments.open=!comments.open;
 actions.append(heart,comment);body.append(actions,likes,node('p',p.text),comments);
 if(p.duel)body.append(node('small',p.duel.label));article.append(head,image(p.photo||covers[i],own?'내 게시물 이미지':creators[i].topic+' 포스터','cover'),body);return article;
}
function render(){
 const wins=posts.filter(p=>p.duel?.win).length,duels=posts.filter(p=>p.duel).length;
 el('count').textContent=posts.length;el('fans').textContent=posts.reduce((s,p)=>s+p.gain+(p.duel?.win?10:0),0);el('record').textContent=wins+'승 '+(duels-wins)+'패';
 el('heading').textContent=mine?'내 게시물':'홈 피드';el('filter').textContent=mine?'홈 피드 보기':'내 게시물 보기';
 const feed=el('feed');feed.replaceChildren(...posts.map((p,i)=>card(p,i,true)));if(!mine)feed.append(...samples.map((p,i)=>card(p,i,false)));else if(!posts.length)feed.append(node('p','아직 게시물이 없어. 첫 게시물을 만들어 봐.'));
 el('mission').textContent='주제 · '+creators[el('rival').selectedIndex].topic;el('battle').disabled=!!posts[0]?.duel;el('battle').textContent=!posts.length?'첫 게시물로 도전':posts[0].duel?'대결 완료':'최신 게시물로 대결';el('result').textContent=posts[0]?.duel?.label||'';
}
el('photo').onchange=async()=>{const version=++photoVersion,file=el('photo').files[0];picture='';el('preview').hidden=true;el('photoStatus').textContent='';el('submit').disabled=!!file;if(!file)return;
 try{const bmp=await createImageBitmap(file);if(version!==photoVersion){bmp.close();return}const scale=Math.min(1,800/Math.max(bmp.width,bmp.height));const c=document.createElement('canvas');c.width=Math.max(1,Math.round(bmp.width*scale));c.height=Math.max(1,Math.round(bmp.height*scale));c.getContext('2d').drawImage(bmp,0,0,c.width,c.height);bmp.close();picture=c.toDataURL('image/jpeg',.76);el('preview').src=picture;el('preview').hidden=false}catch{if(version===photoVersion)el('photoStatus').textContent='사진을 읽을 수 없어. 다른 사진을 선택하거나 기본 포스터로 공유해 줘.'}finally{if(version===photoVersion)el('submit').disabled=false}};
el('editor').onsubmit=e=>{e.preventDefault();const text=el('draft').value.trim();if(!text){el('draft').focus();return}const i=themeOf(text),likes=6+Math.min(22,Math.floor(text.length/3))+Math.min(hits(text,i),3)*6+Math.floor(Math.random()*13);
 posts.unshift({text,theme:i,photo:picture,likes,gain:Math.ceil(likes/4),comments:fanComments(text,posts)});
 const saved=store();el('editor').reset();picture='';el('preview').hidden=true;el('photoStatus').textContent='';el('composer').close();render();window.scrollTo(0,0);notify(saved?'게시 완료 · 팬 댓글이 도착했어.':'게시 완료 · 저장 공간이 부족해 이번 세션에만 보여.')};
el('battle').onclick=()=>{if(!posts.length){compose();return}const p=posts[0];if(p.duel)return;const i=el('rival').selectedIndex,bonus=Math.min(hits(p.text,i),2)*14,luck=Math.floor(Math.random()*12),score=p.likes+bonus+luck,other=[36,50,64][i]+Math.floor(Math.random()*15),win=score>other;p.duel={win,label:'나 '+score+' : '+other+' '+creators[i].name+' · '+(win?'승리! 팔로워 +10':score===other?'동점으로 라이벌 방어 성공':'라이벌 승리')+' · 팬 반응 '+p.likes+' + 주제 보너스 '+bonus+' + 행운 '+luck+' = '+score+'점'};if(!store())notify('대결 기록은 이번 세션에만 저장돼.');render()};
el('compose').onclick=el('newpost').onclick=compose;el('home').onclick=()=>{mine=false;render();window.scrollTo(0,0)};el('filter').onclick=()=>{mine=!mine;render();window.scrollTo(0,0)};
el('rival').onchange=render;el('match').onclick=()=>el('arena').scrollIntoView();el('mypage').onclick=()=>el('profile').scrollIntoView();el('challenge').onclick=()=>{el('rival').selectedIndex=storyIndex;el('story').close();render();el('arena').scrollIntoView()};
document.querySelectorAll('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());render();
