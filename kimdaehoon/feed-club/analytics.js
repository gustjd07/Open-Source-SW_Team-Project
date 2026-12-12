const insights = document.getElementById('insights');
const plots = [];

function plot(id, type, labels, values, color, label) {
  const ring = type === 'doughnut';
  const canvas = document.getElementById(id);
  canvas.setAttribute('aria-label', labels.map((name,i) => name+' '+values[i]).join(', '));
  plots.push(new Chart(canvas, {
    type,
    data: {labels, datasets: [{label, data:values, backgroundColor:color,
      borderColor:color, borderWidth:ring ? 0 : 2, tension:0.2, maxBarThickness:32}]},
    options: {
      animation:false, maintainAspectRatio:false,
      plugins:{legend:{display:ring,position:'bottom'}},
      scales:ring ? {} : {y:{beginAtZero:true,ticks:{precision:0}},x:{grid:{display:false}}}
    }
  }));
}

function showInsights(history) {
  while (plots.length) plots.pop().destroy();
  insights.showModal();
  document.getElementById('noData').hidden = history.length > 0;
  document.getElementById('graphs').hidden = !history.length;
  if (!history.length) return;

  const labels = [], followers = [], likes = [];
  let total = 0, wins = 0, losses = 0;
  for (const post of history.slice().reverse()) {
    total += post.gain;
    if (post.duel?.win) {
      wins++;
      total += 10;
    } else if (post.duel) {
      losses++;
    }
    labels.push((labels.length + 1)+'번');
    followers.push(total);
    likes.push(post.likes);
  }
  plot('growth','line',['시작',...labels],[0,...followers],'#b73559','누적 팔로워');
  plot('reactions','bar',labels,likes,'#625081','팬 좋아요');
  const matches = wins + losses;
  document.getElementById('winRate').textContent = matches
    ? '승률 '+Math.round(100*wins/matches)+'% · '+wins+'승 '+losses+'패'
    : '첫 대결을 마치면 승률이 표시돼요.';
  document.getElementById('ringBox').hidden = !matches;
  if (matches) plot('winRing','doughnut',['승','패'],[wins,losses],['#b73559','#d2c7df'],'대결');
}
document.getElementById('analytics').onclick = () => showInsights(posts);
