// 오프라인 피드에 사용할 크리에이터별 포스터를 그린다.
function studioCover(index) {
 const canvas=document.createElement('canvas'); canvas.width=850;canvas.height=600;
 const c=canvas.getContext('2d'),palette=[['#edb0ad','#763c42','#fff1cf'],['#9187bf','#35324f','#e8ffac'],['#d69b72','#603831','#fff1ce']][index];
 const [bg,ink,cream]=palette;
 const ellipse=(x,y,rx,ry,color)=>{c.fillStyle=color;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill()};
 const shape=(coords,color)=>{c.fillStyle=color;c.beginPath();coords.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill()};
 const line=(x,y,u,v,w,color)=>{c.lineWidth=w;c.strokeStyle=color;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()};
 const type=(s,x,y,font,color)=>{c.fillStyle=color;c.font=font;c.fillText(s,x,y)};
 const g=c.createLinearGradient(0,0,850,600);g.addColorStop(0,cream);g.addColorStop(.55,bg);g.addColorStop(1,bg);c.fillStyle=g;c.fillRect(0,0,850,600);
 type('FEEDCLUB   /   STUDIO ARCHIVE',32,39,'bold 15px Arial',ink);
 type(['Strawberry','After Hours','Off Duty'][index],25,153,'italic 112px Georgia',ink);
 if(index===0){
 c.fillStyle='#e8a397';c.fillRect(0,400,850,200);
 for(let y=408;y<600;y+=36)line(0,y,850,y,14,'#f2c5af');
 for(let x=-50;x<1000;x+=64)line(x,399,x-100,600,14,'#f2c5af');
 ellipse(447,487,211,48,'#b97a72');ellipse(427,474,214,48,cream);ellipse(427,471,168,28,'#ebc7b0');
 shape([[307,211],[553,211],[518,459],[347,459]],'#fef0d7');ellipse(432,454,86,23,'#d57681');
 shape([[319,280],[542,280],[518,457],[347,457]],'#df8994');ellipse(430,280,111,20,'#f4c1ba');
 for(let i=0;i<64;i++){const y=307+(i*59)%127;ellipse(350+(i*43)%160,y,2.5,1.4,'#c87381')}
 line(478,220,523,115,15,'#9c5352');line(481,214,524,117,5,cream);ellipse(430,211,124,26,'#b75e6c');ellipse(430,207,121,23,cream);
 for(const [x,y] of [[369,199],[415,188],[459,205]]){ellipse(x,y,23,14,'#c24e62');shape([[x-22,y],[x+22,y],[x+2,y+29]],'#c24e62');shape([[x-16,y-9],[x,y-20],[x+17,y-11],[x,y-5]],'#536f53');for(let j=0;j<4;j++)ellipse(x-10+j*5,y+j%2*6,1.3,2,cream)}
 type('Club',371,384,'italic bold 54px Georgia',cream);
 }else if(index===1){
 for(let x=-800;x<1800;x+=160)line(425,287,x,600,2,'#aca2cc');
 for(const y of [340,375,420,475,551])line(0,y,850,y,2,'#aca2cc');
 c.fillStyle=ink;c.beginPath();c.roundRect(224,228,408,222,78);c.fill();c.fillStyle='#b1acd4';c.beginPath();c.roundRect(229,214,400,210,73);c.fill();line(272,311,365,311,23,ink);line(318,266,318,355,23,ink);ellipse(519,322,23,23,cream);ellipse(563,286,23,23,cream);
 }else{
 for(let i=-600;i<850;i+=80)line(i,600,i+460,185,15,'#dfae87');
 shape([[170,419],[235,286],[337,328],[409,243],[498,336],[637,381],[694,426],[641,465],[211,481]],ink);
 shape([[168,421],[312,439],[694,414],[698,449],[640,480],[209,497],[162,466]],cream);
 for(let i=0;i<5;i++)line(398+i*21,307+i*9,370+i*21,333+i*9,7,cream);
 }
 type(['YUNA  /  CAFE JOURNAL','JUN  /  GAME DIARY','MIN  /  STYLE NOTES'][index],31,566,'bold 15px Arial',ink);
 type('VOL. 0'+(index+1),748,566,'15px Arial',ink);
 return canvas.toDataURL('image/jpeg',.88);
}
