// ── PAGE LOADER ──
(function(){
  var bar = document.getElementById('loaderBarFill');
  var pct = document.getElementById('loaderPercent');
  var loader = document.getElementById('pageLoader');
  var p = 0;
  var interval = setInterval(function(){
    var inc = p < 60 ? Math.random()*4+1.5 : p < 85 ? Math.random()*2+0.8 : Math.random()*0.4+0.1;
    p = Math.min(p + inc, 99);
    bar.style.width = p + '%';
    pct.textContent = Math.floor(p) + '%';
  }, 80);
  window.addEventListener('load', function(){
    clearInterval(interval);
    bar.style.transition = 'width 0.3s ease';
    bar.style.width = '100%';
    pct.textContent = '100%';
    setTimeout(function(){
      loader.classList.add('loader-hide');
      setTimeout(function(){ loader.style.display='none'; }, 900);
    }, 1200);
  });
})();
// ── WATER CANVAS ──
const canvas = document.getElementById('waterCanvas');
const ctx = canvas.getContext('2d');
function resize() { canvas.width = window.innerWidth; canvas.height = window.innerHeight; }
resize();
window.addEventListener('resize', resize);
const waves = [
  { y:0.75, amp:40, freq:0.008, speed:0.015, phase:0, opacity:0.07 },
  { y:0.82, amp:30, freq:0.012, speed:0.020, phase:2, opacity:0.05 },
  { y:0.90, amp:20, freq:0.018, speed:0.025, phase:4, opacity:0.04 },
];
function drawWaves(t) {
  ctx.clearRect(0,0,canvas.width,canvas.height);
  const grad = ctx.createLinearGradient(0,0,0,canvas.height);
  grad.addColorStop(0,'#0a2540'); grad.addColorStop(0.6,'#0d3558'); grad.addColorStop(1,'#0a2540');
  ctx.fillStyle = grad; ctx.fillRect(0,0,canvas.width,canvas.height);
  const glow = ctx.createRadialGradient(canvas.width*0.8,canvas.height*0.3,0,canvas.width*0.8,canvas.height*0.3,canvas.width*0.5);
  glow.addColorStop(0,'rgba(26,143,209,0.08)'); glow.addColorStop(1,'transparent');
  ctx.fillStyle = glow; ctx.fillRect(0,0,canvas.width,canvas.height);
  waves.forEach(w => {
    ctx.beginPath(); ctx.moveTo(0,canvas.height);
    for(let x=0;x<=canvas.width;x+=3){
      const y = canvas.height*w.y + Math.sin(x*w.freq+w.phase+t*w.speed)*w.amp + Math.sin(x*w.freq*1.7+w.phase*1.3+t*w.speed*0.7)*(w.amp*0.4);
      ctx.lineTo(x,y);
    }
    ctx.lineTo(canvas.width,canvas.height); ctx.closePath();
    const wg = ctx.createLinearGradient(0,canvas.height*w.y-w.amp,0,canvas.height);
    wg.addColorStop(0,`rgba(26,143,209,${w.opacity})`); wg.addColorStop(1,'rgba(10,37,64,0.2)');
    ctx.fillStyle=wg; ctx.fill();
  });
}
let t=0; function animate(){ t++; drawWaves(t); requestAnimationFrame(animate); } animate();

// ── FLOATING DROPS ──
const container = document.getElementById('dropContainer');
const colors = ['rgba(26,143,209,0.6)','rgba(0,200,150,0.5)','rgba(126,206,244,0.55)','rgba(245,197,24,0.4)'];
function createDrop(){
  const el=document.createElement('div'); el.className='drop';
  const size=8+Math.random()*30;
  el.style.cssText=`width:${size}px;height:${size*1.3}px;left:${Math.random()*100}%;background:${colors[Math.floor(Math.random()*colors.length)]};box-shadow:inset 0 0 ${size/2}px rgba(255,255,255,0.2);animation-duration:${8+Math.random()*14}s;animation-delay:${Math.random()*-20}s;`;
  container.appendChild(el);
}
for(let i=0;i<18;i++) createDrop();

// ── SCROLL REVEAL ──
const observer = new IntersectionObserver(entries=>{
  entries.forEach(e=>{ if(e.isIntersecting) e.target.classList.add('visible'); });
},{ threshold:0.1 });
document.querySelectorAll('.reveal').forEach(el=>observer.observe(el));

// ── COUNTER ANIMATION ──
function animateCount(el, target, prefix='', suffix='') {
  let startTs;
  const step = ts => {
    if(!startTs) startTs=ts;
    const prog = Math.min((ts-startTs)/1800,1);
    const ease = 1-Math.pow(1-prog,3);
    el.textContent = prefix+Math.floor(ease*target)+suffix;
    if(prog<1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
const statsObs = new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(e.isIntersecting){
      const nums=e.target.querySelectorAll('.stat-number');
      animateCount(nums[0],400,'','+'  );
      animateCount(nums[1],60, '≥','%' );
      animateCount(nums[2],6,  '','');
      animateCount(nums[3],100,'','%'  );
      statsObs.unobserve(e.target);
    }
  });
},{ threshold:0.5 });
const strip=document.querySelector('.stats-strip');
if(strip) statsObs.observe(strip);



