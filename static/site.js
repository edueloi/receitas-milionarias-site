(() => {
  'use strict';

  // helpers
  const $  = (sel, root=document) => root.querySelector(sel);
  const $$ = (sel, root=document) => Array.from(root.querySelectorAll(sel));

  // ===== Drawer (menu mobile) =================================================
  const drawer   = $('#drawer');
  const backdrop = $('#backdrop');
  const openBtn  = $('#open-drawer');
  const closeBtn = $('#close-drawer');
  const body     = document.body;

  const openDrawer = () => {
    if(!drawer) return;
    drawer.classList.add('open');
    drawer.setAttribute('aria-hidden','false');
    backdrop?.classList.add('show');
    body.classList.add('no-scroll');
    $('#drawer a, #drawer button')?.focus?.({preventScroll:true});
  };
  const closeDrawer = () => {
    if(!drawer) return;
    drawer.classList.remove('open');
    drawer.setAttribute('aria-hidden','true');
    backdrop?.classList.remove('show');
    body.classList.remove('no-scroll');
    openBtn?.focus?.({preventScroll:true});
  };

  openBtn?.addEventListener('click', openDrawer);
  closeBtn?.addEventListener('click', closeDrawer);
  backdrop?.addEventListener('click', closeDrawer);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });
  window.addEventListener('resize', () => { if (window.innerWidth > 1024) closeDrawer(); });

  // ===== Smooth anchors (com offset do header) ================================
  const header = $('.main-header');
  const scrollToId = (id) => {
    const el = $(id);
    if (!el) return;
    const headerH = header ? header.offsetHeight : 0;
    const top = el.getBoundingClientRect().top + window.scrollY - (headerH + 8);
    window.scrollTo({ top, behavior: 'smooth' });
  };
  $$('a[href^="#"]').forEach(a=>{
    a.addEventListener('click', e=>{
      const id = a.getAttribute('href');
      if(!id || id==='#') return;
      if($(id)){ e.preventDefault(); closeDrawer(); scrollToId(id); }
    });
  });

  // ===== Reveal on view =======================================================
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(!prefersReduced){
    const ro = new IntersectionObserver((entries, obs)=>{
      entries.forEach(entry=>{
        if(entry.isIntersecting){
          entry.target.classList.add('visible');
          obs.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -15% 0px', threshold: 0.12 });
    $$('.reveal').forEach(el=>ro.observe(el));
  } else {
    $$('.reveal').forEach(el=>el.classList.add('visible'));
  }

  // ===== Contadores animados ==================================================
  const fmt = (n, dec=0, prefix='', suffix='') =>
    prefix + Number(n).toLocaleString('pt-BR', { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suffix;

  const animateCounter = (el) => {
    const target   = parseFloat(el.dataset.target || '0');
    const decimals = parseInt(el.dataset.decimals || '0', 10);
    const prefix   = el.dataset.prefix || '';
    const suffix   = el.dataset.suffix || '';
    const duration = 1200;
    const start    = performance.now();
    const ease     = t => t * (2 - t); // easeOutQuad

    const step = (now) => {
      const t = Math.min(1, (now - start) / duration);
      el.textContent = fmt(target * ease(t), decimals, prefix, suffix);
      if (t < 1) requestAnimationFrame(step);
      else el.textContent = fmt(target, decimals, prefix, suffix);
    };
    requestAnimationFrame(step);
  };

  const counterObserver = new IntersectionObserver((entries, obs)=>{
    entries.forEach(e=>{ if(e.isIntersecting){ animateCounter(e.target); obs.unobserve(e.target); } });
  }, { threshold:.6 });
  $$('.counter').forEach(el=>counterObserver.observe(el));

  // ===== FAQ / Accordion (acessível) =========================================
  $$('.acc-item').forEach(item=>{
    const btn   = item.querySelector('.acc-q');
    const panel = item.querySelector('.acc-a');
    if(!btn || !panel) return;
    btn.setAttribute('aria-expanded','false');
    panel.setAttribute('role','region');
    panel.hidden = true;

    btn.addEventListener('click', ()=>{
      const open = btn.getAttribute('aria-expanded') === 'true';
      const active = $('.acc-item.active');
      if(active && active !== item){
        active.classList.remove('active');
        active.querySelector('.acc-q')?.setAttribute('aria-expanded','false');
        const ap = active.querySelector('.acc-a'); if(ap) ap.hidden = true;
      }
      item.classList.toggle('active');
      btn.setAttribute('aria-expanded', String(!open));
      panel.hidden = open;
    });
  });

  // ===== Sticky CTA (some ao ver o rodapé) ===================================
  const sticky = $('#sticky-cta');
  const toggleSticky = () => {
    if (!sticky) return;
    if (window.scrollY > 520) sticky.classList.add('show');
    else sticky.classList.remove('show');
  };
  toggleSticky();
  window.addEventListener('scroll', toggleSticky, { passive:true });

  const footer = $('footer.site-footer');
  if (sticky && footer){
    const so = new IntersectionObserver((entries)=>{
      entries.forEach(entry=>{
        if (entry.isIntersecting) sticky.classList.remove('show');
        else toggleSticky();
      });
    });
    so.observe(footer);
  }

  // ===== Ano do rodapé ========================================================
  const yearEl = $('#year'); if (yearEl) yearEl.textContent = new Date().getFullYear();

  // ===== Calculadora de afiliados (única versão, sem duplicação) =============
  (function(){
    const box = $('#affiliate-calc');
    if(!box) return;

    const commission = parseFloat(box.dataset.commission || '9.9'); // R$ por indicado/mês
    const inputN  = $('#aff-qtd');
    const rangeN  = $('#aff-range');
    const outM    = $('#aff-month');
    const outY    = $('#aff-year');
    const outPer  = $('#aff-peruser');
    if(!inputN || !rangeN || !outM || !outY || !outPer) return;

    const money = n => n.toLocaleString('pt-BR', { style:'currency', currency:'BRL' });
    const sync  = (v)=>{
      const q = Math.max(0, parseInt(v || '0', 10));
      inputN.value = q; rangeN.value = q;
      outPer.textContent = `${money(commission)}/mês`;
      outM.textContent   = money(q * commission);
      outY.textContent   = money(q * commission * 12);
    };

    inputN.addEventListener('input', ()=> sync(inputN.value));
    rangeN.addEventListener('input', ()=> sync(rangeN.value));
    sync(inputN.value || rangeN.value || 0);
  })();

  // ===== Copiar para a área de transferência (opcional) ======================
  // Use data-copy="texto a copiar" em qualquer botão/link.
  document.addEventListener('click', e=>{
    const el = e.target.closest('[data-copy]');
    if(!el) return;
    const text = el.getAttribute('data-copy');
    if(!text) return;
    navigator.clipboard?.writeText(text).then(()=>{
      const old = el.textContent;
      el.textContent = 'Copiado!';
      setTimeout(()=> el.textContent = old, 1200);
    });
  });

})();
