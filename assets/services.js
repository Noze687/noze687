(function(){
'use strict';

const I = {
  home:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12H3l9-9 9 9h-2"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/><path d="M9 21v-6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v6"/></svg>',
  bag:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.33 8h11.34a2 2 0 0 1 1.98 2.3l-1.26 8.16A3 3 0 0 1 15.43 21h-6.86a3 3 0 0 1-2.96-2.54L4.34 10.3A2 2 0 0 1 6.33 8z"/><path d="M9 11V6a3 3 0 0 1 6 0v5"/></svg>',
  refresh:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11A8.1 8.1 0 0 0 4.5 9M4 5v4h4"/><path d="M4 13a8.1 8.1 0 0 0 15.5 2m.5 4v-4h-4"/></svg>',
  search:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m21 21-6-6"/></svg>',
  shield:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11.46 20.85a12 12 0 0 1-7.96-14.85a12 12 0 0 0 8.5-3a12 12 0 0 0 8.5 3a12 12 0 0 1-.09 7.06"/><path d="m15 19 2 2 4-4"/></svg>',
  palette:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21a9 9 0 0 1 0-18c4.97 0 9 3.58 9 8c0 1.06-.47 2.08-1.32 2.83C18.84 14.58 17.7 15 16.5 15H14a2 2 0 0 0-1 3.75A1.3 1.3 0 0 1 12 21Z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor"/><circle cx="12.5" cy="7.5" r="1" fill="currentColor"/><circle cx="16.5" cy="10.5" r="1" fill="currentColor"/></svg>'
};

const M = {
vitrine:`<div class="mk mk-vitrine"><div class="mk-photo" role="img" aria-label="Intérieur de boulangerie artisanale"></div><div class="mk-overlay"></div><span class="mk-pill mk-pill-tl"><span class="mk-pulse mk-pulse-g"></span>Site en ligne</span><div class="mk-safari"><div class="mk-sf-bar"><div class="mk-sf-dots"><span></span><span></span><span></span></div><div class="mk-sf-url">boulangerie-riviere.nc</div></div><div class="mk-sf-body"><div class="mk-vrow"><div class="mk-vbrand">Rivière.</div><div class="mk-vnav"><span>Accueil</span><span>Pains</span><span>Pâtisseries</span><span>Contact</span></div></div><div class="mk-vhero">L'art du pain depuis 1987</div><div class="mk-vbtn">Découvrir →</div></div></div></div>`,

ecom:`<div class="mk mk-ecom"><span class="mk-pill mk-pill-tr mk-pill-rich"><span class="mk-check">✓</span><span class="mk-pill-c"><b>+12 400 F</b><em>Paiement reçu</em></span></span><span class="mk-pill mk-pill-bl"><span class="mk-up">↗</span>+42% ventes</span><div class="mk-phone"><div class="mk-ph-notch"></div><div class="mk-ph-screen"><div class="mk-ph-head"><span class="mk-ph-brand">Atelier K</span><span class="mk-ph-cart"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6.33 8h11.34a2 2 0 0 1 1.98 2.3l-1.26 8.16A3 3 0 0 1 15.43 21h-6.86a3 3 0 0 1-2.96-2.54L4.34 10.3A2 2 0 0 1 6.33 8z"/><path d="M9 11V6a3 3 0 0 1 6 0v5"/></svg><b class="mk-ph-bdg">2</b></span></div><div class="mk-ph-grid"><div class="mk-pp"><div class="mk-pp-img mk-pp-1"></div><b>Collier perle</b><span>4 500 F</span></div><div class="mk-pp"><div class="mk-pp-img mk-pp-2"></div><b>Bracelet or</b><span>6 200 F</span></div><div class="mk-pp"><div class="mk-pp-img mk-pp-3"></div><b>Bague jade</b><span>8 900 F</span></div><div class="mk-pp"><div class="mk-pp-img mk-pp-4"></div><b>Boucles nacre</b><span>3 800 F</span></div></div><div class="mk-ph-btn">Voir le panier</div></div></div></div>`,

refonte:`<div class="mk mk-refonte"><div class="mk-rfn-pair"><div class="mk-rfn-side"><div class="mk-rfn-frame mk-rfn-old"><div class="mk-rfn-l1"></div><div class="mk-rfn-l2"></div><div class="mk-rfn-block"></div><div class="mk-rfn-l2"></div></div><span class="mk-rfn-label">AVANT</span></div><div class="mk-rfn-arrow">→</div><div class="mk-rfn-side"><div class="mk-rfn-frame mk-rfn-new"><div class="mk-rfn-brand">N<span class="mk-rfn-dot"></span></div><h6 class="mk-rfn-title">Repensé.</h6><p class="mk-rfn-sub">Plus rapide. Plus beau.</p><div class="mk-rfn-hero"></div><div class="mk-rfn-stats"><div><b>98</b><span>Score</span></div><div><b>0.8s</b><span>Speed</span></div></div></div><span class="mk-rfn-label mk-rfn-label-v">APRÈS</span></div></div></div>`,

seo:`<div class="mk mk-seo"><span class="mk-pill mk-pill-tr">Position #1</span><div class="mk-seo-bar"><span class="mk-seo-icon"></span><span class="mk-seo-q">boulangerie nouméa</span></div><div class="mk-seo-rs"><div class="mk-seo-r mk-seo-r1"><div class="mk-seo-r-c"><span class="mk-seo-r-u">boulangerie-riviere.nc</span><h6 class="mk-seo-r-t">Boulangerie Rivière — pain frais artisanal</h6><span class="mk-seo-r-s">★ ★ ★ ★ ★</span></div><span class="mk-seo-r-tag">1er résultat</span></div><div class="mk-seo-r mk-seo-r-g"><div class="mk-seo-r-c"><span class="mk-seo-r-u">snack-du-port.nc</span><div class="mk-seo-r-line"></div></div></div><div class="mk-seo-r mk-seo-r-g"><div class="mk-seo-r-c"><span class="mk-seo-r-u">le-fournil-nc.com</span><div class="mk-seo-r-line"></div></div></div></div></div>`,

maintenance:`<div class="mk mk-mt"><div class="mk-mt-top"><span class="mk-mt-title">Dashboard</span><span class="mk-mt-active"><span class="mk-pulse mk-pulse-g"></span>Actif</span></div><div class="mk-mt-tl"><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div><div class="mk-mt-tl-l">Sauvegardes — 7 derniers jours</div><div class="mk-mt-stats"><div class="mk-mt-stat"><b>99.9%</b><span>Uptime</span></div><div class="mk-mt-stat"><b>1.2s</b><span>Vitesse</span></div><div class="mk-mt-stat"><b>A+</b><span>Sécurité</span></div></div></div>`,

identity:`<div class="mk mk-id"><div class="mk-id-logos"><div class="mk-id-l mk-id-l1">N</div><div class="mk-id-l mk-id-l2">N</div><div class="mk-id-l mk-id-l3">N</div></div><div class="mk-id-pal"><span></span><span></span><span></span><span></span></div><div class="mk-id-typo">Aa</div></div>`
};

const S = [
  {c:'#0F6E56', i:'home',    t:'Site vitrine',          d:"Une identité web moderne qui marque les esprits.",       g:'Restaurants · Artisans · Cabinets',       m:'vitrine'},
  {c:'#854F0B', i:'bag',     t:'Site e-commerce',       d:'Une boutique fluide, rapide, qui convertit.',            g:'Boutiques · Producteurs · Créateurs',     m:'ecom'},
  {c:'#534AB7', i:'refresh', t:'Refonte web',           d:"D'un site vieillissant à une expérience qui performe.",  g:'Site obsolète · Pas mobile · Lent',       m:'refonte'},
  {c:'#993556', i:'search',  t:'Référencement SEO',     d:'Soyez trouvé sur Google par vos clients locaux.',        g:'Visibilité locale · Mots-clés · Trafic',  m:'seo'},
  {c:'#185FA5', i:'shield',  t:'Maintenance & sécurité',d:'Votre site reste toujours à jour et performant.',        g:'Mises à jour · Sauvegardes · Monitoring', m:'maintenance'},
  {c:'#D85A30', i:'palette', t:'Identité visuelle',     d:'Logo, charte et branding alignés avec vos valeurs.',     g:'Logo · Couleurs · Typographies · Templates', m:'identity'}
];

function render(){
  const grid = document.getElementById('services-grid');
  if(!grid) return;
  grid.innerHTML = S.map(s => `<article class="svc-card" style="--c:${s.c}"><div class="svc-mockup">${M[s.m]}</div><div class="svc-meta"><span class="svc-icon" aria-hidden="true">${I[s.i]}</span><h3 class="svc-title">${s.t}</h3><p class="svc-desc">${s.d}</p><p class="svc-tags">${s.g}</p></div></article>`).join('');
}

if(document.readyState !== 'loading') render();
else document.addEventListener('DOMContentLoaded', render);
})();
