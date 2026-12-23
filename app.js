(function () {
  var root = document.documentElement;

  // 1) 主题切换：只换 data-theme，颜色由 tokens.css 里的 4 个变量接管
  var themeBtn = document.getElementById('theme');
  function syncTheme() {
    themeBtn.setAttribute('aria-pressed', root.dataset.theme === 'dark' ? 'true' : 'false');
  }
  syncTheme();
  themeBtn.addEventListener('click', function () {
    var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    localStorage.setItem('theme', next);
    syncTheme();
  });

  // 2) 手风琴：aria-expanded 与 hidden 成对翻转
  document.querySelectorAll('.acc-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') === 'true';
      b.setAttribute('aria-expanded', String(!open));
      document.getElementById(b.getAttribute('aria-controls')).hidden = open;
    });
  });

  // 3) 移动菜单：Escape 关闭并把焦点还给按钮
  var menuBtn = document.getElementById('menuBtn');
  var nav = document.getElementById('nav');
  function closeMenu(refocus) {
    if (menuBtn.getAttribute('aria-expanded') !== 'true') return;
    menuBtn.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
    if (refocus) menuBtn.focus();
  }
  menuBtn.addEventListener('click', function () {
    var open = menuBtn.getAttribute('aria-expanded') === 'true';
    menuBtn.setAttribute('aria-expanded', String(!open));
    nav.classList.toggle('open', !open);
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a')) closeMenu(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeMenu(true);
  });

  // 4) toast + 复制引用
  var toast = document.getElementById('toast');
  var timer;
  function say(msg) {
    toast.textContent = msg;
    toast.classList.add('show');
    clearTimeout(timer);
    timer = setTimeout(function () { toast.classList.remove('show'); }, 2400);
  }
  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = document.getElementById('cite').textContent.trim();
      var p = navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject();
      p.then(function () { say('引用已复制'); }, function () { say('复制失败，请手动选择文本'); });
    });
  });

  // 5) 滚动叙事：只有不用减弱动效、且 GSAP 加载成功时才启用钉住
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  function initStory() {
    if (reduce.matches || !window.gsap || !window.ScrollTrigger) return;
    root.classList.add('motion');
    gsap.registerPlugin(ScrollTrigger);
    var states = gsap.utils.toArray('#story .state');
    var bar = document.getElementById('bar');
    var label = document.getElementById('stepLabel');
    var step = -1;
    var tl = gsap.timeline({
      scrollTrigger: {
        trigger: '#story',
        start: 'top top',
        end: 'bottom bottom',
        scrub: true,
        onUpdate: function (self) {
          bar.style.transform = 'scaleX(' + self.progress + ')';
          var s = Math.min(2, Math.floor(self.progress * 3));
          if (s !== step) { step = s; label.textContent = (s + 1) + ' / 3'; }
        }
      }
    });
    gsap.set(states[0], { autoAlpha: 1 });
    tl.to(states[0], { autoAlpha: 0, y: -24, duration: 0.5 }, 0.5)
      .fromTo(states[1], { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.5 }, 0.5)
      .to(states[1], { autoAlpha: 0, y: -24, duration: 0.5 }, 1.5)
      .fromTo(states[2], { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.5 }, 1.5);
  }
  initStory();
  if (reduce.addEventListener) {
    reduce.addEventListener('change', function () { location.reload(); });
  }
})();
