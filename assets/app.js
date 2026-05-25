/* ═══════════════════════════════════════════════════
   NYLOR — Optimized JavaScript
   - prefers-reduced-motion aware
   - requestIdleCallback for non-critical work
   - Passive scroll listeners
   - rAF-throttled mouse handlers
═══════════════════════════════════════════════════ */

(function(){
'use strict';

const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const isTouch = 'ontouchstart' in window || navigator.maxTouchPoints > 0;
const idle = window.requestIdleCallback || function(cb){ return setTimeout(cb, 1); };

/* ── LOADER (critical) ──────────────────────── */
const loader = document.getElementById('loader');
if(loader){
  const done = ()=>{ loader.classList.add('gone'); setTimeout(()=>loader.remove(), 600); };
  if(sessionStorage.getItem('nylor-seen') || prefersReduced){
    done();
  } else {
    setTimeout(()=>{ done(); sessionStorage.setItem('nylor-seen','1'); }, 1500);
  }
}

/* ── PAGE TRANSITION (critical) ─────────────── */
const ptrans = document.getElementById('ptrans');
if(ptrans){
  ptrans.classList.add('hide');
  document.addEventListener('click', e=>{
    const a = e.target.closest('a');
    if(!a) return;
    const href = a.getAttribute('href');
    if(!href || href.startsWith('#') || href.startsWith('mailto:') || href.startsWith('tel:') || href.startsWith('http') || a.target === '_blank') return;
    e.preventDefault();
    ptrans.classList.remove('hide');
    ptrans.classList.add('show');
    setTimeout(()=>{ window.location.href = href; }, 520);
  });
}

/* ── SCROLL PROGRESS (critical, throttled) ──── */
const prog = document.getElementById('prog');
if(prog){
  let ticking = false;
  window.addEventListener('scroll', ()=>{
    if(ticking) return;
    ticking = true;
    requestAnimationFrame(()=>{
      const h = document.documentElement;
      const pc = (h.scrollTop / (h.scrollHeight - h.clientHeight)) * 100;
      prog.style.transform = 'scaleX(' + (pc/100) + ')';
      prog.style.width = '100%';
      ticking = false;
    });
  }, {passive:true});
}

/* ── NAV SCROLL (critical, throttled) ───────── */
const nav = document.getElementById('nav');
if(nav){
  let ly = 0, ticking2 = false;
  window.addEventListener('scroll', ()=>{
    if(ticking2) return;
    ticking2 = true;
    requestAnimationFrame(()=>{
      const y = scrollY;
      if(y > 40) nav.classList.add('sc'); else nav.classList.remove('sc');
      if(y > ly && y > 120) nav.classList.add('up');
      else nav.classList.remove('up');
      ly = y;
      ticking2 = false;
    });
  }, {passive:true});

  const path = window.location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nl').forEach(l=>{
    if(l.getAttribute('href') === path) l.classList.add('active');
  });
}

/* ── MOBILE MENU (critical) ─────────────────── */
const mm = document.getElementById('mm'), mo = document.getElementById('mo'), ham = document.getElementById('ham'), mmc = document.getElementById('mmc');
if(mm && mo && ham){
  const open = ()=>{ mm.classList.add('o'); mo.classList.add('o'); document.body.style.overflow='hidden'; ham.setAttribute('aria-expanded','true'); };
  const close = ()=>{ mm.classList.remove('o'); mo.classList.remove('o'); document.body.style.overflow=''; ham.setAttribute('aria-expanded','false'); };
  ham.addEventListener('click', open);
  if(mmc) mmc.addEventListener('click', close);
  mo.addEventListener('click', close);
  document.querySelectorAll('.ml').forEach(l=>l.addEventListener('click', close));
  document.addEventListener('keydown', e=>{ if(e.key === 'Escape' && mm.classList.contains('o')) close(); });
}

/* ── FAQ ACCORDION (critical) ───────────────── */
document.querySelectorAll('.fb').forEach(btn=>{
  btn.addEventListener('click', ()=>{
    const it = btn.parentElement;
    const bd = it.querySelector('.fa-body');
    const ar = btn.querySelector('.fa-arr');
    const wasOpen = bd.classList.contains('o');
    document.querySelectorAll('.fa-body').forEach(b=>b.classList.remove('o'));
    document.querySelectorAll('.fa-arr').forEach(a=>a.classList.remove('o'));
    document.querySelectorAll('.faq-i').forEach(i=>i.classList.remove('o'));
    document.querySelectorAll('.fb').forEach(b=>b.setAttribute('aria-expanded','false'));
    if(!wasOpen){ bd.classList.add('o'); ar.classList.add('o'); it.classList.add('o'); btn.setAttribute('aria-expanded','true'); }
  });
});

/* ── REVEAL ON SCROLL (critical) ────────────── */
if(!prefersReduced){
  const revealObs = new IntersectionObserver(entries=>{
    entries.forEach(e=>{
      if(!e.isIntersecting) return;
      const delay = +(e.target.dataset.d || 0);
      if(delay > 0){
        setTimeout(()=>{
          e.target.classList.add('on');
          if(e.target.hasAttribute('data-split')) e.target.classList.add('split-on');
        }, delay);
      } else {
        e.target.classList.add('on');
        if(e.target.hasAttribute('data-split')) e.target.classList.add('split-on');
      }
      revealObs.unobserve(e.target);
    });
  }, {threshold:.1, rootMargin:'0px 0px -50px 0px'});
  document.querySelectorAll('.rv, .rv-l, .rv-r, .rv-z, [data-split]').forEach(el=>revealObs.observe(el));
} else {
  // No motion: just show everything immediately
  document.querySelectorAll('.rv, .rv-l, .rv-r, .rv-z').forEach(el=>el.classList.add('on'));
  document.querySelectorAll('[data-split]').forEach(el=>el.classList.add('split-on'));
}

/* ── COUNT-UP (critical) ────────────────────── */
const countObs = new IntersectionObserver(entries=>{
  entries.forEach(e=>{
    if(!e.isIntersecting) return;
    const target = +e.target.dataset.t;
    if(prefersReduced){ e.target.textContent = target; countObs.unobserve(e.target); return; }
    const dur = +(e.target.dataset.dur || 1800);
    const start = performance.now();
    function step(now){
      const t = Math.min((now-start)/dur, 1);
      const eased = 1 - Math.pow(1-t, 3);
      e.target.textContent = Math.floor(eased * target);
      if(t < 1) requestAnimationFrame(step);
      else e.target.textContent = target;
    }
    requestAnimationFrame(step);
    countObs.unobserve(e.target);
  });
}, {threshold:.5});
document.querySelectorAll('.cu').forEach(el=>countObs.observe(el));

/* ── CONTACT FORM (critical) ────────────────── */
const form = document.getElementById('cform');
if(form){
  const suc = document.getElementById('fsuc');
  const bt = document.getElementById('btext');
  form.addEventListener('submit', e=>{
    e.preventDefault();
    if(bt) bt.textContent = 'Envoi en cours…';
    const sb = form.querySelector('button[type="submit"]');
    if(sb) sb.disabled = true;
    setTimeout(()=>{
      form.style.display = 'none';
      if(suc) suc.classList.remove('hidden');
      idle(confetti);
    }, 1200);
  });
}

/* ── FILTER TABS (critical) ─────────────────── */
document.querySelectorAll('.f-tab').forEach(tab=>{
  tab.addEventListener('click', ()=>{
    const filter = tab.dataset.filter;
    document.querySelectorAll('.f-tab').forEach(t=>{ t.classList.remove('active'); t.setAttribute('aria-selected','false'); });
    tab.classList.add('active');
    tab.setAttribute('aria-selected','true');
    document.querySelectorAll('[data-cat]').forEach(card=>{
      const show = filter === 'all' || card.dataset.cat === filter;
      card.style.transition = 'opacity .35s, transform .35s';
      if(show){
        card.style.display = '';
        requestAnimationFrame(()=>{ card.style.opacity='1'; card.style.transform='scale(1)'; });
      } else {
        card.style.opacity = '0'; card.style.transform = 'scale(.95)';
        setTimeout(()=>{ card.style.display='none'; }, 300);
      }
    });
  });
});

/* ═══════════════════════════════════════════════
   NON-CRITICAL — deferred to idle time
═══════════════════════════════════════════════ */

idle(()=>{
  /* ── TYPEWRITER ───────────────────────────── */
  const tw = document.getElementById('tw');
  if(tw && !prefersReduced){
    const phrases = (tw.dataset.words || 'votre vitrine.,votre force.,votre avenir.').split(',');
    let pi=0, ci=0, del=false;
    (function t(){
      const p = phrases[pi];
      tw.textContent = del ? p.slice(0, --ci) : p.slice(0, ++ci);
      let w = del ? 55 : 95;
      if(!del && ci === p.length){ w = 2200; del = true; }
      else if(del && ci === 0){ del = false; pi = (pi+1) % phrases.length; w = 380; }
      setTimeout(t, w);
    })();
  }

  /* ── SPLIT TEXT ───────────────────────────── */
  document.querySelectorAll('[data-split]').forEach(el=>{
    const text = el.textContent;
    const frag = document.createDocumentFragment();
    text.split(' ').forEach((word, wi, arr)=>{
      const wSpan = document.createElement('span');
      wSpan.className = 'split-w';
      word.split('').forEach((char, ci)=>{
        const lSpan = document.createElement('span');
        lSpan.className = 'split-l';
        lSpan.style.transitionDelay = ((wi*0.05) + (ci*0.03)) + 's';
        lSpan.textContent = char;
        wSpan.appendChild(lSpan);
      });
      frag.appendChild(wSpan);
      if(wi < arr.length - 1) frag.appendChild(document.createTextNode(' '));
    });
    el.innerHTML = '';
    el.appendChild(frag);
  });
});

idle(()=>{
  /* Clean any legacy cursor nodes from cached HTML */
  ['cd','cr','mglow'].forEach(id=>{ const el=document.getElementById(id); if(el) el.remove(); });
  document.documentElement.classList.remove('cc-active');

  /* ── CUSTOM CURSOR (Partie 2) ──────────────
     Black dot + black ring outline. Desktop only.
     Disabled on touch + respects prefers-reduced-motion. */
  if(!isTouch){
    const dot = document.createElement('div');
    dot.id = 'cursor-dot';
    dot.setAttribute('aria-hidden','true');
    const ring = document.createElement('div');
    ring.id = 'cursor-ring';
    ring.setAttribute('aria-hidden','true');
    document.body.appendChild(dot);
    document.body.appendChild(ring);
    document.body.classList.add('has-cursor');

    let mx=0, my=0, rx=0, ry=0;
    document.addEventListener('mousemove', e=>{
      mx=e.clientX; my=e.clientY;
      dot.style.transform = 'translate3d(' + mx + 'px,' + my + 'px,0)';
    }, {passive:true});

    (function lr(){
      if(prefersReduced){ rx=mx; ry=my; }
      else { rx += (mx-rx)*.18; ry += (my-ry)*.18; }
      ring.style.transform = 'translate3d(' + rx + 'px,' + ry + 'px,0)';
      requestAnimationFrame(lr);
    })();

    const hoverSel = 'a, button, [role="button"], input, textarea, select, .svc-card, .pcard, .pcard-feat, .fb, .testi, .f-tab, .show-card';
    function attach(el){
      el.addEventListener('mouseenter', ()=> ring.classList.add('hov'));
      el.addEventListener('mouseleave', ()=> ring.classList.remove('hov'));
    }
    document.querySelectorAll(hoverSel).forEach(attach);
    // Re-attach for nodes added later (e.g. services.js injection)
    new MutationObserver(muts=>{
      muts.forEach(m=>m.addedNodes.forEach(n=>{
        if(n.nodeType !== 1) return;
        if(n.matches && n.matches(hoverSel)) attach(n);
        if(n.querySelectorAll) n.querySelectorAll(hoverSel).forEach(attach);
      }));
    }).observe(document.body, {childList:true, subtree:true});
  }

  if(prefersReduced || isTouch) return;

  /* ── MAGNETIC BUTTONS ─────────────────────── */
  document.querySelectorAll('.mag').forEach(btn=>{
    btn.addEventListener('mousemove', e=>{
      const r = btn.getBoundingClientRect();
      const x = (e.clientX - r.left - r.width/2) * .22;
      const y = (e.clientY - r.top - r.height/2) * .22;
      btn.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0)';
    });
    btn.addEventListener('mouseleave', ()=>{ btn.style.transform = ''; });
  });
});

/* ── CONFETTI (only fires on form submit) ────── */
function confetti(){
  if(prefersReduced) return;
  const colors = ['#FF6B6B','#FF8E53','#FCD34D','#14B8A6','#A78BFA','#F472B6'];
  const frag = document.createDocumentFragment();
  for(let i=0;i<60;i++){
    const c = document.createElement('div');
    c.className = 'confetti';
    const size = Math.random()*8 + 6;
    c.style.cssText = 'width:' + size + 'px;height:' + size + 'px;background:' + colors[i%colors.length] + ';left:' + (Math.random()*100) + 'vw;top:-20px;border-radius:' + (Math.random()>.5?'50%':'2px') + ';transform:rotate(' + (Math.random()*360) + 'deg);';
    frag.appendChild(c);
    const dx = (Math.random()-0.5) * 600;
    const dy = window.innerHeight + 100;
    const rot = Math.random() * 720;
    const dur = 1800 + Math.random()*1500;
    requestAnimationFrame(()=>{
      c.animate([
        {transform:'translate3d(0,0,0) rotate(0deg)', opacity:1},
        {transform:'translate3d(' + dx + 'px,' + dy + 'px,0) rotate(' + rot + 'deg)', opacity:0}
      ], {duration:dur, easing:'cubic-bezier(.2,.6,.4,1)'});
    });
    setTimeout(()=>c.remove(), dur);
  }
  document.body.appendChild(frag);
}

/* ── HERO REVEAL ON PAGE LOAD ───────────────── */
window.addEventListener('load', ()=>{
  document.querySelectorAll('.page-hero .rv, .page-hero [data-split]').forEach((el,i)=>{
    setTimeout(()=>{
      el.classList.add('on');
      if(el.hasAttribute('data-split')) el.classList.add('split-on');
    }, 180 + i*120);
  });
});

})();
