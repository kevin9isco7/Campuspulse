(function () {
  if (window.location.pathname === '/app/login/') return;
  var standalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  if (!standalone) return;

  var savedName = '';
  try {
    if (window.sessionStorage.getItem('campusPulseWelcomedThisSession') === 'yes') return;
    window.sessionStorage.setItem('campusPulseWelcomedThisSession', 'yes');
    savedName = (window.localStorage.getItem('campusPulseAppName') || '').trim();
  } catch (error) {
    return;
  }

  var screen = document.createElement('section');
  screen.className = 'app-welcome-screen';
  screen.setAttribute('role', 'dialog');
  screen.setAttribute('aria-modal', 'true');
  screen.setAttribute('aria-labelledby', 'appWelcomeTitle');
  var card = document.createElement('div');
  card.className = 'app-welcome-card';
  var logo = document.createElement('img');
  logo.className = 'app-welcome-logo';
  logo.src = '/static/img/campus-pulse-logo-transparent-512.png';
  logo.alt = 'Campus Pulse';
  var title = document.createElement('h1');
  title.id = 'appWelcomeTitle';
  var copy = document.createElement('p');
  card.append(logo, title, copy);

  function closeScreen() {
    screen.remove();
  }

  function showWelcome(name, returning) {
    title.textContent = (returning ? 'Welcome back, ' : 'Welcome, ') + name;
    copy.textContent = 'We’re glad you’re here with the Campus Pulse family.';
    window.setTimeout(closeScreen, 1800);
  }

  if (savedName) {
    showWelcome(savedName, true);
  } else {
    title.textContent = 'Welcome to Campus Pulse';
    copy.textContent = 'What should we call you?';
    var form = document.createElement('form');
    var input = document.createElement('input');
    input.type = 'text';
    input.name = 'name';
    input.autocomplete = 'name';
    input.maxLength = 80;
    input.placeholder = 'Your name';
    input.setAttribute('aria-label', 'Your name');
    input.required = true;
    var button = document.createElement('button');
    button.type = 'submit';
    button.textContent = 'Continue';
    form.append(input, button);
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var name = input.value.trim();
      if (!name) return;
      try {
        window.localStorage.setItem('campusPulseAppName', name);
      } catch (error) {
        // The welcome still works for this visit if storage is unavailable.
      }
      form.remove();
      showWelcome(name, false);
    });
    card.append(form);
  }

  screen.append(card);
  document.body.append(screen);
}());
