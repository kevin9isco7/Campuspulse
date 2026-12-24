const bibleBooks = [
  ['Genesis', 50], ['Exodus', 40], ['Leviticus', 27], ['Numbers', 36], ['Deuteronomy', 34],
  ['Joshua', 24], ['Judges', 21], ['Ruth', 4], ['1 Samuel', 31], ['2 Samuel', 24],
  ['1 Kings', 22], ['2 Kings', 25], ['1 Chronicles', 29], ['2 Chronicles', 36], ['Ezra', 10],
  ['Nehemiah', 13], ['Esther', 10], ['Job', 42], ['Psalm', 150], ['Proverbs', 31],
  ['Ecclesiastes', 12], ['Song of Solomon', 8], ['Isaiah', 66], ['Jeremiah', 52], ['Lamentations', 5],
  ['Ezekiel', 48], ['Daniel', 12], ['Hosea', 14], ['Joel', 3], ['Amos', 9],
  ['Obadiah', 1], ['Jonah', 4], ['Micah', 7], ['Nahum', 3], ['Habakkuk', 3],
  ['Zephaniah', 3], ['Haggai', 2], ['Zechariah', 14], ['Malachi', 4], ['Matthew', 28],
  ['Mark', 16], ['Luke', 24], ['John', 21], ['Acts', 28], ['Romans', 16],
  ['1 Corinthians', 16], ['2 Corinthians', 13], ['Galatians', 6], ['Ephesians', 6], ['Philippians', 4],
  ['Colossians', 4], ['1 Thessalonians', 5], ['2 Thessalonians', 3], ['1 Timothy', 6], ['2 Timothy', 4],
  ['Titus', 3], ['Philemon', 1], ['Hebrews', 13], ['James', 5], ['1 Peter', 5],
  ['2 Peter', 3], ['1 John', 5], ['2 John', 1], ['3 John', 1], ['Jude', 1],
  ['Revelation', 22],
];

const reader = document.querySelector('[data-bible-reader]');

if (reader) {
  const form = reader.querySelector('[data-bible-form]');
  const referenceInput = reader.querySelector('#bible-reference');
  const bookSelect = reader.querySelector('[data-bible-book]');
  const chapterSelect = reader.querySelector('[data-bible-chapter]');
  const translationSelect = reader.querySelector('[data-bible-translation]');
  const statusEl = reader.querySelector('[data-bible-status]');
  const titleEl = reader.querySelector('[data-bible-title]');
  const versionEl = reader.querySelector('[data-bible-version]');
  const versesEl = reader.querySelector('[data-bible-verses]');
  const prevButton = reader.querySelector('[data-bible-prev]');
  const nextButton = reader.querySelector('[data-bible-next]');

  const setStatus = (message, tone = '') => {
    statusEl.textContent = message;
    statusEl.dataset.tone = tone;
  };

  const activeBookIndex = () => bibleBooks.findIndex(([book]) => book === bookSelect.value);

  const rebuildChapterOptions = () => {
    const chapterCount = bibleBooks[activeBookIndex()][1];
    const current = Number(chapterSelect.value) || 1;
    chapterSelect.innerHTML = '';
    for (let chapter = 1; chapter <= chapterCount; chapter += 1) {
      const option = document.createElement('option');
      option.value = String(chapter);
      option.textContent = String(chapter);
      chapterSelect.append(option);
    }
    chapterSelect.value = String(Math.min(current, chapterCount));
  };

  const syncPickerFromReference = (reference) => {
    const normalized = reference.trim().toLowerCase();
    const match = bibleBooks.find(([book]) => normalized.startsWith(book.toLowerCase()));
    if (!match) return;

    bookSelect.value = match[0];
    rebuildChapterOptions();

    const chapterMatch = normalized.slice(match[0].length).match(/\d+/);
    if (chapterMatch) {
      chapterSelect.value = String(Math.min(Number(chapterMatch[0]), match[1]));
    }
  };

  const renderPassage = (data) => {
    titleEl.textContent = data.reference || referenceInput.value;
    versionEl.textContent = translationSelect.value.toUpperCase();
    versesEl.innerHTML = '';

    const verses = Array.isArray(data.verses) ? data.verses : [];
    verses.forEach((verse) => {
      const paragraph = document.createElement('p');
      const marker = document.createElement('sup');
      marker.textContent = verse.verse;
      paragraph.append(marker, document.createTextNode(` ${verse.text.trim()}`));
      versesEl.append(paragraph);
    });

    setStatus(`${verses.length || 1} verse${verses.length === 1 ? '' : 's'} loaded`, 'success');
    syncPickerFromReference(data.reference || referenceInput.value);
  };

  const loadPassage = async (reference) => {
    const cleanReference = reference.trim();
    if (!cleanReference) {
      setStatus('Enter a Bible reference to read.', 'error');
      return;
    }

    referenceInput.value = cleanReference;
    setStatus('Loading passage...');
    versesEl.innerHTML = '';

    const url = new URL('/bible/passage/', window.location.origin);
    url.searchParams.set('reference', cleanReference);
    url.searchParams.set('translation', translationSelect.value);

    try {
      const response = await fetch(url);
      const data = await response.json();
      if (!response.ok || data.error) {
        throw new Error(data.error || 'Passage not found.');
      }
      renderPassage(data);
    } catch (error) {
      titleEl.textContent = cleanReference;
      versionEl.textContent = translationSelect.value.toUpperCase();
      versesEl.innerHTML = '<p>We could not load that passage right now. Check the reference or try again when your connection is steady.</p>';
      setStatus(error.message || 'Passage unavailable.', 'error');
    }
  };

  const loadSelectedChapter = () => {
    loadPassage(`${bookSelect.value} ${chapterSelect.value}`);
  };

  bibleBooks.forEach(([book]) => {
    const option = document.createElement('option');
    option.value = book;
    option.textContent = book;
    bookSelect.append(option);
  });

  bookSelect.value = 'John';
  rebuildChapterOptions();
  chapterSelect.value = '3';

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    loadPassage(referenceInput.value);
  });

  bookSelect.addEventListener('change', () => {
    rebuildChapterOptions();
    loadSelectedChapter();
  });

  chapterSelect.addEventListener('change', loadSelectedChapter);
  translationSelect.addEventListener('change', () => loadPassage(referenceInput.value));

  prevButton.addEventListener('click', () => {
    const index = activeBookIndex();
    const chapter = Number(chapterSelect.value);
    if (chapter > 1) {
      chapterSelect.value = String(chapter - 1);
    } else if (index > 0) {
      const [book, chapters] = bibleBooks[index - 1];
      bookSelect.value = book;
      rebuildChapterOptions();
      chapterSelect.value = String(chapters);
    }
    loadSelectedChapter();
  });

  nextButton.addEventListener('click', () => {
    const index = activeBookIndex();
    const chapter = Number(chapterSelect.value);
    const maxChapter = bibleBooks[index][1];
    if (chapter < maxChapter) {
      chapterSelect.value = String(chapter + 1);
    } else if (index < bibleBooks.length - 1) {
      bookSelect.value = bibleBooks[index + 1][0];
      rebuildChapterOptions();
      chapterSelect.value = '1';
    }
    loadSelectedChapter();
  });

  reader.querySelectorAll('[data-reference]').forEach((button) => {
    button.addEventListener('click', () => loadPassage(button.dataset.reference));
  });

  loadPassage(referenceInput.value);
}
