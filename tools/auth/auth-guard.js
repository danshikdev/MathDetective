/* Курс беттерін тек кірген қолданушыға көрсетеді. Әр беттің <head> ішінде жүктеледі. */
(function () {
  var root = document.currentScript.src.replace(/auth-guard\.js(\?.*)?$/, '');
  var st = document.createElement('style');
  st.id = 'md-lock';
  st.textContent = 'html.md-locked body{visibility:hidden}' +
    '.md-user{position:fixed;top:10px;right:12px;z-index:9999;display:flex;align-items:center;gap:8px;' +
    'background:#fff;border:1px solid #e4e1f5;border-radius:999px;padding:5px 6px 5px 14px;' +
    'box-shadow:0 4px 16px rgba(49,46,129,.12);font:600 14px/1.2 system-ui,-apple-system,sans-serif;color:#1e1b4b}' +
    '.md-user span{max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
    '.md-user a,.md-user button{text-decoration:none!important;border:0;background:#ede9fe;color:#6d28d9;font:700 13px system-ui,sans-serif;border-radius:999px;padding:6px 12px;cursor:pointer}' +
    '.md-user a:hover,.md-user button:hover{background:#ddd6fe}' +
    '@media (max-width:600px){.md-user{top:auto;bottom:12px;right:12px}.md-user span{max-width:120px}}';
  document.head.appendChild(st);
  document.documentElement.classList.add('md-locked');
  var failTimer = setTimeout(function () {
    document.documentElement.classList.remove('md-locked');
    document.body.innerHTML = '<p style="font:18px system-ui;padding:40px;text-align:center">' +
      'Жүйеге қосылу мүмкін болмады. Интернетті тексеріп, бетті жаңартыңыз.</p>';
  }, 12000);
  var leaving = false;
  import(root + 'auth-session.js').then(function (m) {
    return m.watch(function (access, reason) {
      clearTimeout(failTimer);
      if (leaving) return;
      if (!access) {
        leaving = true;
        var q = reason === 'denied' || reason === 'error' ? '&reason=' + reason : '';
        location.replace(root + 'login.html?next=' + encodeURIComponent(location.pathname + location.search + location.hash) + q);
        return;
      }
      document.documentElement.classList.remove('md-locked');
      var grade = String(access.member.grade || '');
      if (window.mdGrade) window.mdGrade(grade);
      var box = document.createElement('div');
      box.className = 'md-user';
      box.innerHTML = '<span></span>' +
        (access.member.role === 'teacher' ? '<a href="' + root + 'teacher.html">Мұғалім панелі</a>' : '') +
        '<button type="button">Шығу</button>';
      box.querySelector('span').textContent = '👤 ' + (access.member.name || access.user.displayName || '') + (grade ? ' · ' + grade + '-сынып' : '');
      box.querySelector('button').onclick = function () {
        leaving = true;
        m.logout().then(function () { location.replace(root + 'login.html'); });
      };
      document.body.appendChild(box);
    });
  }).catch(function () { /* failTimer хабарлама көрсетеді */ });
})();
