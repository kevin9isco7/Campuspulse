document.querySelectorAll('.nav-link').forEach((link) => {
  if (link.href === window.location.href) {
    link.classList.add('active');
  }
});

const dashboardToolSearch = document.querySelector('[data-dashboard-nav-search]');
const dashboardToolSearchStatus = document.querySelector('[data-dashboard-nav-search-status]');
const dashboardToolNoResults = document.querySelector('[data-dashboard-nav-no-results]');
const dashboardToolNav = document.querySelector('.dashboard-nav');

if (dashboardToolSearch && dashboardToolNav) {
  const dashboardToolLinks = Array.from(dashboardToolNav.querySelectorAll('a'));
  const dashboardToolGroups = Array.from(dashboardToolNav.querySelectorAll('.dashboard-nav-group'));

  function filterDashboardTools() {
    const query = dashboardToolSearch.value.trim().toLocaleLowerCase();
    let visibleCount = 0;

    dashboardToolLinks.forEach((link) => {
      const searchableText = `${link.textContent} ${link.dataset.search || ''}`.toLocaleLowerCase();
      const matches = !query || searchableText.includes(query);
      link.hidden = !matches;
      if (matches) visibleCount += 1;
    });

    dashboardToolGroups.forEach((group) => {
      const hasMatch = Array.from(group.querySelectorAll('.dashboard-nav-group-links a')).some((link) => !link.hidden);
      group.hidden = Boolean(query) && !hasMatch;
      group.open = query ? hasMatch : group.dataset.openByDefault === 'true';
    });

    const hasQuery = Boolean(query);
    dashboardToolNav.querySelectorAll('.dashboard-nav-label').forEach((label) => {
      label.hidden = hasQuery;
    });
    if (dashboardToolSearchStatus) {
      dashboardToolSearchStatus.hidden = !hasQuery;
      dashboardToolSearchStatus.textContent = `${visibleCount} ${visibleCount === 1 ? 'tool' : 'tools'} found`;
    }
    if (dashboardToolNoResults) dashboardToolNoResults.hidden = !hasQuery || visibleCount > 0;
  }

  dashboardToolSearch.addEventListener('input', filterDashboardTools);
  document.addEventListener('keydown', (event) => {
    const target = event.target;
    const isTyping = target instanceof HTMLElement && (
      target.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].includes(target.tagName)
    );

    if (event.key === '/' && !isTyping && !event.altKey && !event.ctrlKey && !event.metaKey) {
      event.preventDefault();
      dashboardToolSearch.focus();
    } else if (event.key === 'Escape' && document.activeElement === dashboardToolSearch) {
      dashboardToolSearch.value = '';
      filterDashboardTools();
      dashboardToolSearch.blur();
    }
  });
}

document.querySelectorAll('[data-save-devotion]').forEach((button) => {
  button.addEventListener('click', () => {
    try {
      localStorage.setItem('campusPulseSavedDevotion', window.location.href);
      button.innerHTML = 'Saved <i class="bi bi-check2"></i>';
    } catch (error) {
      button.innerHTML = 'Bookmarked for this visit <i class="bi bi-check2"></i>';
    }
  });
});

const galleryButtons = document.querySelectorAll('[data-gallery-filter]');
const galleryTiles = document.querySelectorAll('[data-gallery-category]');
const galleryEmptyMessage = document.querySelector('[data-gallery-empty]');
const galleryLoadMore = document.querySelector('[data-gallery-load-more]');
let galleryActiveFilter = 'all';
let galleryVisibleLimit = 6;
const galleryBatchSize = 6;

function renderGallery() {
  const matchingTiles = Array.from(galleryTiles).filter((tile) => {
    const categories = (tile.dataset.galleryCategory || '').split(' ');
    return galleryActiveFilter === 'all' || categories.includes(galleryActiveFilter);
  });

  galleryTiles.forEach((tile) => {
    const matchIndex = matchingTiles.indexOf(tile);
    const isVisible = matchIndex !== -1 && matchIndex < galleryVisibleLimit;
    tile.hidden = !isVisible;
    tile.classList.toggle('is-hidden', !isVisible);
  });

  if (galleryEmptyMessage) {
    galleryEmptyMessage.hidden = matchingTiles.length > 0;
  }

  if (galleryLoadMore) {
    galleryLoadMore.hidden = matchingTiles.length <= galleryVisibleLimit;
  }
}

galleryButtons.forEach((button) => {
  button.addEventListener('click', () => {
    galleryActiveFilter = button.dataset.galleryFilter;
    galleryVisibleLimit = galleryBatchSize;
    galleryButtons.forEach((item) => item.classList.toggle('active', item === button));
    renderGallery();
  });
});

if (galleryLoadMore) {
  galleryLoadMore.addEventListener('click', () => {
    galleryVisibleLimit += galleryBatchSize;
    renderGallery();
  });
}

if (galleryButtons.length && galleryTiles.length) {
  renderGallery();
}

const countdownBlocks = document.querySelectorAll('[data-countdown-target]');

function updateCountdownBlock(block) {
  const target = new Date(block.dataset.countdownTarget);
  if (Number.isNaN(target.getTime())) return;

  const remainingMs = target.getTime() - Date.now();
  const daysEl = block.querySelector('[data-countdown-days]');
  const hoursEl = block.querySelector('[data-countdown-hours]');
  const minutesEl = block.querySelector('[data-countdown-minutes]');
  const secondsEl = block.querySelector('[data-countdown-seconds]');

  if (remainingMs <= 0) {
    if (daysEl) daysEl.textContent = '0';
    if (hoursEl) hoursEl.textContent = '0';
    if (minutesEl) minutesEl.textContent = '0';
    if (secondsEl) secondsEl.textContent = '0';
    block.classList.add('is-due');
    block.setAttribute('aria-label', 'This event is due now');
    return;
  }

  const totalSeconds = Math.floor(remainingMs / 1000);
  const days = Math.floor(totalSeconds / 86400);
  const hours = Math.floor((totalSeconds % 86400) / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;

  if (daysEl) daysEl.textContent = String(days);
  if (hoursEl) hoursEl.textContent = String(hours).padStart(2, '0');
  if (minutesEl) minutesEl.textContent = String(minutes).padStart(2, '0');
  if (secondsEl) secondsEl.textContent = String(seconds).padStart(2, '0');
}

if (countdownBlocks.length) {
  countdownBlocks.forEach(updateCountdownBlock);
  window.setInterval(() => countdownBlocks.forEach(updateCountdownBlock), 1000);
}

const alumniYearButtons = document.querySelectorAll('[data-alumni-year-filter]');
const alumniYearCards = document.querySelectorAll('[data-alumni-year]');

alumniYearButtons.forEach((button) => {
  button.addEventListener('click', () => {
    const selectedYear = button.dataset.alumniYearFilter;
    alumniYearButtons.forEach((item) => item.classList.toggle('active', item === button));
    alumniYearCards.forEach((card) => {
      const cardYear = card.dataset.alumniYear;
      const isEarlier = selectedYear === 'earlier' && Number(cardYear) < 2023;
      card.hidden = selectedYear !== 'all' && cardYear !== selectedYear && !isEarlier;
    });
  });
});

const noteTitle = document.querySelector('[data-note-title]');
const noteBody = document.querySelector('[data-note-body]');
const noteList = document.querySelector('[data-notes-list]');
const noteSave = document.querySelector('[data-note-save]');
const noteNew = document.querySelector('[data-note-new]');
const noteDelete = document.querySelector('[data-note-delete]');
const noteStatus = document.querySelector('[data-note-status]');
let activeNoteId = null;

function readNotes() {
  try {
    return JSON.parse(localStorage.getItem('campusPulsePersonalNotes') || '[]');
  } catch (error) {
    return [];
  }
}

function writeNotes(notes) {
  localStorage.setItem('campusPulsePersonalNotes', JSON.stringify(notes));
}

function notePreview(note) {
  return note.body ? note.body.replace(/\s+/g, ' ').trim().slice(0, 80) : 'No note body yet';
}

function setNoteStatus(message) {
  if (noteStatus) noteStatus.textContent = message;
}

function loadNote(note) {
  activeNoteId = note ? note.id : null;
  if (noteTitle) noteTitle.value = note ? note.title : '';
  if (noteBody) noteBody.value = note ? note.body : '';
  renderNotes();
}

function renderNotes() {
  if (!noteList) return;
  const notes = readNotes();
  noteList.innerHTML = '';

  if (!notes.length) {
    noteList.innerHTML = '<p class="muted-copy">No notes saved yet.</p>';
    return;
  }

  notes.forEach((note) => {
    const button = document.createElement('button');
    const title = document.createElement('strong');
    const preview = document.createElement('span');
    button.type = 'button';
    button.className = `note-list-item${note.id === activeNoteId ? ' active' : ''}`;
    title.textContent = note.title || 'Untitled note';
    preview.textContent = notePreview(note);
    button.append(title, preview);
    button.addEventListener('click', () => loadNote(note));
    noteList.appendChild(button);
  });
}

if (noteTitle && noteBody && noteList) {
  const existingNotes = readNotes();
  loadNote(existingNotes[0] || null);

  if (noteNew) {
    noteNew.addEventListener('click', () => {
      loadNote(null);
      setNoteStatus('New note started.');
      noteTitle.focus();
    });
  }

  if (noteSave) {
    noteSave.addEventListener('click', () => {
      const notes = readNotes();
      const now = new Date().toISOString();
      const note = {
        id: activeNoteId || `note-${Date.now()}`,
        title: noteTitle.value.trim() || 'Untitled note',
        body: noteBody.value,
        updatedAt: now,
      };
      const nextNotes = [note, ...notes.filter((item) => item.id !== note.id)];
      writeNotes(nextNotes);
      activeNoteId = note.id;
      renderNotes();
      setNoteStatus('Saved on this device.');
    });
  }

  if (noteDelete) {
    noteDelete.addEventListener('click', () => {
      if (!activeNoteId) {
        loadNote(null);
        return;
      }
      writeNotes(readNotes().filter((note) => note.id !== activeNoteId));
      loadNote(readNotes()[0] || null);
      setNoteStatus('Note deleted from this device.');
    });
  }
}

document.querySelectorAll('.site-alert').forEach((alert, index) => {
  window.setTimeout(() => {
    alert.classList.add('is-hiding');
    window.setTimeout(() => alert.remove(), 320);
  }, 4800 + index * 500);
});

const approvalEmailForm = document.querySelector('[data-approval-email-form]');

if (approvalEmailForm) {
  approvalEmailForm.addEventListener('submit', () => {
    const recipient = approvalEmailForm.querySelector('[data-email-recipient]')?.value.trim();
    if (!recipient || recipient.toLowerCase().includes('no email')) return;

    const subject = approvalEmailForm.querySelector('[data-email-subject]')?.value.trim() || 'Welcome to Campus Pulse';
    const bodyField = approvalEmailForm.querySelector('[data-email-body]');
    const officialEmail = approvalEmailForm.dataset.officialEmail || 'campuspulseug@gmail.com';
    const body = `${bodyField?.value.trim() || ''}\n\n--\nCampus Pulse\n${officialEmail}`;
    const params = new URLSearchParams({
      view: 'cm',
      fs: '1',
      to: recipient,
      cc: officialEmail,
      su: subject,
      body,
    });

    window.open(`https://mail.google.com/mail/?${params.toString()}`, '_blank', 'noopener');
  });
}

function birthdayMessageFromForm(button) {
  const panel = button.closest('[data-birthday-direct-actions]');
  const form = panel?.closest('form');
  const celebrantName = button.dataset.birthdayName || 'you';
  const giver = form?.querySelector('[name="giver_name"]')?.value.trim();
  const phone = form?.querySelector('[name="giver_phone"]')?.value.trim();
  const giftTypeSelect = form?.querySelector('[name="gift_type"]');
  const giftType = giftTypeSelect?.selectedOptions?.[0]?.textContent?.trim();
  const note = form?.querySelector('[name="message"]')?.value.trim();
  const lines = [
    `Happy birthday ${celebrantName}!`,
    'Campus Pulse celebrates you today.',
  ];

  if (giftType) lines.push(`Gift / message type: ${giftType}`);
  if (note) lines.push(`Message: ${note}`);
  if (giver) lines.push(`From: ${giver}`);
  if (phone) lines.push(`Contact: ${phone}`);
  return lines.join('\n\n');
}

document.querySelectorAll('[data-birthday-whatsapp]').forEach((button) => {
  button.addEventListener('click', () => {
    const digits = button.dataset.birthdayWhatsapp;
    if (!digits) return;
    button.href = `https://wa.me/${digits}?text=${encodeURIComponent(birthdayMessageFromForm(button))}`;
  });
});

document.querySelectorAll('[data-birthday-email]').forEach((button) => {
  button.addEventListener('click', () => {
    const recipient = button.dataset.birthdayEmail;
    const celebrantName = button.dataset.birthdayName || 'Campus Pulse family';
    if (!recipient) return;
    const params = new URLSearchParams({
      subject: `Happy Birthday ${celebrantName}`,
      body: birthdayMessageFromForm(button),
    });
    button.href = `mailto:${recipient}?${params.toString()}`;
  });
});
