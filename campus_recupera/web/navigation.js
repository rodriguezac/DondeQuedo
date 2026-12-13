'use strict';
// Shared by the landing, access, account and authenticated application pages.
(()=>{
  const header=document.querySelector('[data-scroll-header]');
  const returnLink=document.querySelector('.back-to-top');
  if(!header||!returnLink)return;
  let idleTimer;
  const showHeader=()=>header.classList.remove('is-scroll-hidden');
  const syncPosition=()=>{
    const belowStart=window.scrollY>80;
    returnLink.hidden=!belowStart;
    header.classList.toggle('is-scrolled',belowStart);
    return belowStart;
  };
  const measureHeader=()=>document.documentElement.style.setProperty('--navigation-header-height',header.offsetHeight+'px');
  const onScroll=()=>{
    clearTimeout(idleTimer);
    const belowStart=syncPosition();
    const focusedControl=header.contains(document.activeElement)&&document.activeElement!==header;
    if(!belowStart||focusedControl){showHeader();return;}
    header.classList.add('is-scroll-hidden');
    idleTimer=setTimeout(showHeader,400);
  };
  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('pageshow',()=>{clearTimeout(idleTimer);syncPosition();showHeader();measureHeader();});
  window.addEventListener('resize',()=>{syncPosition();measureHeader();},{passive:true});
  header.addEventListener('focusin',()=>{clearTimeout(idleTimer);showHeader();});
  if('ResizeObserver' in window)new ResizeObserver(measureHeader).observe(header);
  measureHeader();syncPosition();
})();
