const gameRoot = document.querySelector('[data-game-root]');

if (gameRoot) {
  const DEVICE_COOLDOWN_MS = 2 * 60 * 60 * 1000;
  const submitUrl = gameRoot.dataset.scoreSubmitUrl;
  const gameCards = [...document.querySelectorAll('[data-game-select]')];
  const scoreEl = gameRoot.querySelector('[data-game-score]');
  const streakEl = gameRoot.querySelector('[data-game-streak]');
  const timeEl = gameRoot.querySelector('[data-game-time]');
  const indexEl = gameRoot.querySelector('[data-game-index]');
  const totalEl = gameRoot.querySelector('[data-game-total]');
  const labelEl = gameRoot.querySelector('[data-game-label]');
  const titleEl = gameRoot.querySelector('[data-game-title]');
  const descriptionEl = gameRoot.querySelector('[data-game-description]');
  const ruleEl = gameRoot.querySelector('[data-game-rule]');
  const categoryEl = gameRoot.querySelector('[data-game-category]');
  const questionEl = gameRoot.querySelector('[data-game-question]');
  const answersEl = gameRoot.querySelector('[data-game-answers]');
  const feedbackEl = gameRoot.querySelector('[data-game-feedback]');
  const startButton = gameRoot.querySelector('[data-game-start]');
  const submitButton = gameRoot.querySelector('[data-game-submit]');
  const playerName = gameRoot.querySelector('[data-player-name]');
  const leaderboardEl = gameRoot.querySelector('[data-game-leaderboard]');

  const games = {
    verse_rush: {
      label: 'Game 01',
      title: 'Verse Rush',
      description: 'Answer hard Bible and Campus Pulse questions before time runs out. Speed and streaks matter.',
      rule: '70 seconds. Wrong answers break your streak. Scores auto-save when the round ends.',
      total: 12,
      time: 70,
      type: 'quiz',
      items: [
        ['Scripture', 'Who was told, "Let no one despise your youth"?', ['Timothy', 'Titus', 'Silas', 'Mark'], 0],
        ['Scripture', 'Which book says, "The Lord is my portion"?', ['Lamentations', 'Romans', 'Nehemiah', 'Hebrews'], 0],
        ['Scripture', 'Matthew 6:21 connects treasure to what?', ['The heart', 'The tongue', 'The harvest', 'The altar'], 0],
        ['Discernment', 'What does "Potter\'s Time" most strongly point to?', ['Formation and surrender', 'Speed and fame', 'Noise and pressure', 'Competition only'], 0],
        ['Mission', 'Mission Week should produce what first?', ['Gospel witness with practical love', 'Only posters', 'Only entertainment', 'Private popularity'], 0],
        ['Leadership', 'The strongest Campus Pulse leader posture is...', ['Servant leadership', 'Control', 'Visibility only', 'Competition'], 0],
        ['Prayer', 'A stronghold and refuge points students toward...', ['Hope in the Lord', 'Self-confidence only', 'Crowd approval', 'Avoiding fellowship'], 0],
        ['Ministry', 'Hospitality protects the movement by creating...', ['A warm family atmosphere', 'A silent audience', 'A private club', 'A closed gate'], 0],
        ['Bible', 'Which phrase best summarizes 1 Timothy 4:12?', ['Example in speech, conduct, love, faith, purity', 'Build bigger barns', 'Hide your light', 'Do not gather'], 0],
        ['Culture', 'A healthy ministry culture rewards...', ['Faithfulness and growth', 'Confusion', 'Isolation', 'Unclear service'], 0],
        ['Outreach', 'Evangelism without love becomes...', ['Noise without witness', 'True discipleship', 'Hospitality', 'Prayer'], 0],
        ['Wisdom', 'If a round is competitive, integrity means...', ['Stay on the page and finish honestly', 'Open answers elsewhere', 'Refresh until lucky', 'Use another player'], 0],
      ],
    },
    memory_chain: {
      label: 'Game 02',
      title: 'Memory Chain',
      description: 'Watch the growing pattern, then repeat it. Each correct round adds a new step.',
      rule: '60 seconds. The sequence grows every round. Scores auto-save when the chain ends.',
      total: 10,
      time: 60,
      type: 'memory',
      pads: ['Prayer', 'Word', 'Worship', 'Mission'],
    },
    scripture_cipher: {
      label: 'Game 03',
      title: 'Scripture Cipher',
      description: 'Unscramble the pressure. Choose the phrase that correctly completes the verse or thought.',
      rule: '75 seconds. Every decoded phrase is worth more when answered quickly. Scores auto-save.',
      total: 10,
      time: 75,
      type: 'cipher',
      items: [
        ['HOPE LORD THE IN', 'Therefore I have hope...', ['in the Lord', 'in the crowd', 'in the storm', 'in myself'], 0],
        ['HEART TREASURE YOUR', 'Where your treasure is...', ['there your heart will be also', 'there your title begins', 'there your fear remains', 'there your noise grows'], 0],
        ['YOUTH EXAMPLE BELIEVERS', 'Let no one despise your youth, but be...', ['an example to the believers', 'hidden from the believers', 'silent among believers', 'above all believers'], 0],
        ['FAITH LOVE PURITY', 'The young believer leads in speech, conduct...', ['love, faith, and purity', 'fame, noise, and pressure', 'money, status, and pride', 'fear, doubt, and shame'], 0],
        ['SERVE CAMPUS CHRIST', 'Campus Pulse exists to help students...', ['serve Christ on campus', 'avoid every responsibility', 'compete for attention', 'disconnect from fellowship'], 0],
        ['PRAYER WORD FAMILY', 'A healthy gathering needs...', ['prayer, Word, and family', 'pressure, hurry, and noise', 'status, control, and fear', 'silence, distance, and pride'], 0],
        ['MISSION LOVE BOLDNESS', 'Mission Week carries...', ['love and boldness', 'confusion and ego', 'distance and silence', 'comfort only'], 0],
        ['POTTER FORMATION SURRENDER', 'The Potter image reminds us of...', ['formation through surrender', 'control without change', 'noise without growth', 'talent without character'], 0],
        ['LIGHT CAMPUS GENERATION', 'A set-apart generation should...', ['carry light on campus', 'hide in fear', 'serve only itself', 'follow every trend'], 0],
        ['GIFT RHYTHM MINISTRY', 'Where your gift finds rhythm means...', ['serve where God shaped you', 'perform without accountability', 'avoid teamwork', 'wait forever'], 0],
      ],
    },
    mission_logic: {
      label: 'Game 04',
      title: 'Mission Logic',
      description: 'Solve ministry strategy puzzles. Read the clues and choose the best next move.',
      rule: '80 seconds. These are judgment puzzles, not memory questions. Scores auto-save.',
      total: 8,
      time: 80,
      type: 'logic',
      items: [
        ['Mission Week starts tomorrow. The poster is ready, but no follow-up team is assigned. What should happen first?', ['Assign follow-up stewards before posting wider', 'Post and hope people remember', 'Cancel the outreach', 'Only tell close friends'], 0],
        ['A new student wants prayer but is shy. Which response protects care best?', ['Ask consent, connect them privately to prayer stewards', 'Announce their issue publicly', 'Ignore until they ask again', 'Send them only to the gallery page'], 0],
        ['Bonfire Night registration is full, but students still want to come. What is the wise next step?', ['Create a waitlist and communicate capacity clearly', 'Delete registrations', 'Open unlimited attendance silently', 'Stop replying'], 0],
        ['A ministry has many interests but no coordinator contact. What should the dashboard show first?', ['Needs coordinator details', 'Everything is complete', 'Hide all ministries forever', 'Mark everyone approved'], 0],
        ['A worship clip is getting attention, but no context is added. What makes it useful?', ['Add date, event, and invitation to the next gathering', 'Leave it unexplained', 'Remove all captions', 'Post only the logo'], 0],
        ['Treasury receives merch money and event money on the same day. What keeps accountability clean?', ['Record separate ledgers by source', 'Combine without notes', 'Wait until semester ends', 'Ask no questions'], 0],
        ['A player leaves during a competitive game. What should the system do?', ['Submit the current attempt and lock it', 'Give a perfect score', 'Let them restart unseen', 'Delete the leaderboard'], 0],
        ['An alumni leader wants to mentor students. What is the best first action?', ['Record contact details and match them to a ministry need', 'Keep it verbal only', 'Put them in gallery only', 'Ignore until next year'], 0],
      ],
    },
    pulse_grid: {
      label: 'Game 05',
      title: 'Pulse Grid',
      description: 'Arrange ministry moves in the right order. It is part puzzle, part leadership instinct.',
      rule: '75 seconds. Click the tiles in the correct order. Scores auto-save.',
      total: 8,
      time: 75,
      type: 'sequence',
      items: [
        ['New member care flow', ['Welcome', 'Collect contact', 'Assign steward', 'Follow up']],
        ['Event registration flow', ['Poster', 'Registration', 'Confirmation', 'Attendance']],
        ['Devotion preparation flow', ['Read scripture', 'Reflect', 'Write takeaway', 'Pray']],
        ['Mission Week outreach flow', ['Pray', 'Go', 'Serve', 'Follow up']],
        ['Store order flow', ['Book item', 'Confirm order', 'Record payment', 'Deliver']],
        ['Meeting record flow', ['Agenda', 'Minutes', 'Action points', 'Archive']],
        ['Gallery publishing flow', ['Capture', 'Select', 'Caption', 'Publish']],
        ['Leadership response flow', ['Listen', 'Discern', 'Decide', 'Serve']],
      ],
    },
    word_lock: {
      label: 'Game 06',
      title: 'Word Lock',
      description: 'Use scrambled letters to unlock the hidden Bible or ministry word before the clock wins.',
      rule: '65 seconds. Build each answer from the letter bank. Scores auto-save.',
      total: 10,
      time: 65,
      type: 'wordlock',
      items: [
        ['Lamentations 3:24 says our expectation rests here.', 'HOPE'],
        ['1 Timothy 4:12 calls young believers to be this.', 'EXAMPLE'],
        ['Campus Pulse is not only a meeting; it is this.', 'FAMILY'],
        ['The ministry carries the gospel through this.', 'MISSION'],
        ['A secret weapon of every gathering.', 'PRAYER'],
        ['Where students grow beyond Sunday excitement.', 'DISCIPLESHIP'],
        ['The heart of serving without chasing titles.', 'HUMILITY'],
        ['The department that makes people feel seen.', 'HOSPITALITY'],
        ['A faithful response when things are hard.', 'TRUST'],
        ['The place where gifts find rhythm.', 'MINISTRY'],
      ],
    },
  };

  games.verse_rush.items.push(
    ['Scripture', 'Which book opens with "In the beginning God created"?', ['Genesis', 'Exodus', 'John', 'Psalms'], 0],
    ['Scripture', 'Who interpreted dreams in Egypt before becoming a ruler?', ['Joseph', 'Joshua', 'Jonah', 'Job'], 0],
    ['Scripture', 'Which fruit of the Spirit speaks directly to patience under pressure?', ['Longsuffering', 'Status', 'Speed', 'Noise'], 0],
    ['Scripture', 'Who said, "Here am I. Send me"?', ['Isaiah', 'Jeremiah', 'Moses', 'Samuel'], 0],
    ['Scripture', 'Which disciple walked on water toward Jesus?', ['Peter', 'John', 'Thomas', 'Andrew'], 0],
    ['Scripture', 'What did Jesus call His followers in Matthew 5?', ['Salt and light', 'Hidden lamps', 'Closed doors', 'Silent stones'], 0],
    ['Campus Pulse', 'What should a new student receive after joining?', ['Care and follow-up', 'Silence', 'Only a poster', 'No contact'], 0],
    ['Campus Pulse', 'What makes a ministry team stronger?', ['Clear roles and prayer', 'No meetings', 'Confusion', 'Competing agendas'], 0],
    ['Leadership', 'Accountability helps leaders protect...', ['Trust', 'Popularity only', 'Private control', 'Delay'], 0],
    ['Prayer', 'Prayer before planning keeps the team...', ['Dependent on God', 'Disconnected', 'Proud', 'Unprepared'], 0],
    ['Wisdom', 'A good testimony should point people to...', ['God at work', 'Personal hype only', 'Competition', 'Confusion'], 0],
    ['Mission', 'A strong outreach plan includes...', ['Invitation, service, and follow-up', 'Only noise', 'No records', 'No team'], 0],
    ['Discipleship', 'Spiritual growth is best supported by...', ['Consistency', 'Isolation', 'Guesswork', 'Pressure only'], 0],
    ['Integrity', 'A fair game score should come from...', ['One honest live attempt', 'Opening answer tabs', 'Refreshing repeatedly', 'Borrowing another name'], 0],
    ['Service', 'The best reason to serve is...', ['Love for God and people', 'Being seen', 'Winning arguments', 'Avoiding growth'], 0],
    ['Community', 'Campus Pulse should feel like...', ['A Christ-centered family', 'A closed club', 'A stage only', 'A private list'], 0]
  );

  games.scripture_cipher.items.push(
    ['LIGHT WORLD OF THE', 'Jesus called His followers...', ['the light of the world', 'the crowd of the world', 'the noise of the world', 'the fear of the world'], 0],
    ['SALT EARTH OF THE', 'Jesus said His disciples are...', ['the salt of the earth', 'the rulers of crowds', 'the hidden few', 'the loudest group'], 0],
    ['TRUST LORD YOUR', 'Proverbs points us to...', ['trust in the Lord', 'trust in pressure', 'trust in status', 'trust in fear'], 0],
    ['WORD LAMP FEET', 'Psalm 119 describes God\'s Word as...', ['a lamp to my feet', 'a prize for my name', 'a burden to avoid', 'a hidden rumor'], 0],
    ['NEW CREATION CHRIST', 'In Christ, a believer is...', ['a new creation', 'a finished problem', 'a public brand', 'a silent witness'], 0],
    ['LOVE NEVER FAILS', 'The love described in 1 Corinthians...', ['never fails', 'only performs', 'quickly ends', 'needs a crowd'], 0],
    ['FAITH WORKS DEAD', 'James teaches that faith without works is...', ['dead', 'famous', 'loud', 'complete'], 0],
    ['PEACE GUARD HEARTS', 'God\'s peace can guard...', ['hearts and minds', 'screens and posters', 'titles and rooms', 'noise and hurry'], 0],
    ['ARMOR GOD FULL', 'Believers are told to put on...', ['the full armor of God', 'the loudest image', 'the easiest plan', 'the hidden badge'], 0],
    ['RUN RACE ENDURANCE', 'Hebrews encourages believers to...', ['run with endurance', 'hide from purpose', 'avoid discipline', 'compete for applause'], 0]
  );

  games.mission_logic.items.push(
    ['A prayer meeting has few people, but the same faithful students attend. What is the best leadership response?', ['Strengthen consistency and invite personally', 'Shut it down immediately', 'Mock the absent people', 'Stop recording attendance'], 0],
    ['A student joins three ministries and starts missing commitments. What should happen?', ['Help them choose a sustainable serving rhythm', 'Add more duties', 'Ignore the pattern', 'Remove them without care'], 0],
    ['A gallery image is beautiful but has no permission from the person shown. What is best?', ['Ask permission before publishing', 'Post quickly', 'Crop randomly', 'Use it as a poster'], 0],
    ['A ministry leader is overloaded before a big event. What is the mature next step?', ['Delegate clear tasks to trusted helpers', 'Carry everything alone', 'Cancel without telling anyone', 'Blame the team publicly'], 0],
    ['A member asks for Bible study notes from last semester. What solves this long-term?', ['Archive notes in the secretary system', 'Keep notes on one phone', 'Send screenshots only', 'Start again from memory'], 0],
    ['Two events compete for the same evening. What protects the movement?', ['Coordinate calendars and communicate early', 'Let both collide', 'Hide one event', 'Announce late'], 0],
    ['Store orders are confirmed but payment status is unclear. What keeps treasury clean?', ['Track paid and unpaid orders separately', 'Count all as paid', 'Delete pending orders', 'Stop taking bookings'], 0],
    ['A game winner has a very high score but ended by leaving the page. What should leaders do?', ['Review before awarding', 'Award immediately without checking', 'Delete all scores', 'Block the games page'], 0],
    ['A leader receives a pastoral concern by WhatsApp. What is wise?', ['Protect privacy and follow up carefully', 'Forward it to everyone', 'Make it a public announcement', 'Ignore it'], 0],
    ['New visitors attend Bonfire Night. What should happen within 48 hours?', ['Send welcome follow-up and ministry options', 'Wait until next semester', 'Only post photos', 'Ask them to register again'], 0]
  );

  games.pulse_grid.items.push(
    ['Prayer request care flow', ['Receive request', 'Protect privacy', 'Assign prayer leader', 'Follow up']],
    ['Alumni mentorship flow', ['Capture profile', 'Confirm consent', 'Match need', 'Schedule session']],
    ['Treasury budget flow', ['Request budget', 'Review amount', 'Approve spend', 'Record balance']],
    ['Worship night flow', ['Theme', 'Setlist', 'Rehearsal', 'Minister']],
    ['Secretary document flow', ['Create note', 'Attach file', 'Tag meeting', 'Archive']],
    ['New leader onboarding flow', ['Confirm role', 'Share expectations', 'Add contacts', 'Introduce publicly']],
    ['Testimony publishing flow', ['Receive story', 'Review consent', 'Edit clearly', 'Publish']],
    ['Bible study flow', ['Read passage', 'Observe context', 'Apply truth', 'Pray response']]
  );

  games.word_lock.items.push(
    ['A believer follows Jesus as a learner.', 'DISCIPLE'],
    ['God-shaped courage for public witness.', 'BOLDNESS'],
    ['A ministry value that protects money and trust.', 'ACCOUNTABILITY'],
    ['The steady practice of showing up.', 'CONSISTENCY'],
    ['The work of telling the good news.', 'EVANGELISM'],
    ['The place where the team stores meeting records.', 'ARCHIVE'],
    ['A public sign of care after approval.', 'WELCOME'],
    ['The act of serving without chasing praise.', 'SERVICE'],
    ['A group moving together with purpose.', 'MOVEMENT'],
    ['The grace to keep going when it is hard.', 'ENDURANCE']
  );

  games.memory_chain.padSets = [
    ['Prayer', 'Word', 'Worship', 'Mission'],
    ['Hope', 'Faith', 'Love', 'Purity'],
    ['Serve', 'Lead', 'Give', 'Follow'],
    ['Bible', 'Notes', 'Pulse', 'Family'],
    ['Call', 'Care', 'Visit', 'Pray'],
  ];

  const roundModes = {
    quiz: [
      { label: 'Rapid Fire', note: 'Shorter timer, higher speed reward.', timeDelta: -10, totalDelta: 0, multiplier: 1.15 },
      { label: 'Deep Cut', note: 'More questions, more room to climb.', timeDelta: 15, totalDelta: 3, multiplier: 1 },
      { label: 'Clean Run', note: 'Balanced round with normal scoring.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
    cipher: [
      { label: 'Decode Sprint', note: 'Fast phrases and stronger time pressure.', timeDelta: -12, totalDelta: 0, multiplier: 1.18 },
      { label: 'Verse Trail', note: 'More decoded phrases in one attempt.', timeDelta: 15, totalDelta: 2, multiplier: 1 },
      { label: 'Steady Decode', note: 'Balanced cipher round.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
    logic: [
      { label: 'Pressure Council', note: 'Harder timing for leadership decisions.', timeDelta: -10, totalDelta: 1, multiplier: 1.18 },
      { label: 'Strategy Table', note: 'More scenarios, steady scoring.', timeDelta: 15, totalDelta: 2, multiplier: 1 },
      { label: 'Wisdom Round', note: 'Balanced judgment puzzles.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
    sequence: [
      { label: 'Order Sprint', note: 'Sequence puzzles with tighter time.', timeDelta: -10, totalDelta: 0, multiplier: 1.15 },
      { label: 'Flow Builder', note: 'More ministry flows in one round.', timeDelta: 12, totalDelta: 2, multiplier: 1 },
      { label: 'Clean Sequence', note: 'Balanced order puzzles.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
    wordlock: [
      { label: 'Word Sprint', note: 'Unlock words under tighter pressure.', timeDelta: -10, totalDelta: 0, multiplier: 1.18 },
      { label: 'Long Lock', note: 'More hidden words to solve.', timeDelta: 14, totalDelta: 2, multiplier: 1 },
      { label: 'Steady Lock', note: 'Balanced word puzzle round.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
    memory: [
      { label: 'Fast Pattern', note: 'Shorter timer with a stronger score boost.', timeDelta: -8, totalDelta: 0, multiplier: 1.15 },
      { label: 'Long Chain', note: 'More rounds and more memory pressure.', timeDelta: 12, totalDelta: 2, multiplier: 1 },
      { label: 'Steady Chain', note: 'Balanced memory round.', timeDelta: 0, totalDelta: 0, multiplier: 1 },
    ],
  };

  let selectedGame = 'verse_rush';
  let active = false;
  let submitted = false;
  let score = 0;
  let streak = 0;
  let current = 0;
  let total = 0;
  let timeLeft = 0;
  let startedAt = 0;
  let attemptId = '';
  let timer = null;
  let order = [];
  let memorySequence = [];
  let memoryInput = [];
  let sequenceExpected = [];
  let sequenceInput = [];
  let wordAnswer = '';
  let wordInput = '';
  let activeMemoryPads = [];
  let selectedMode = null;

  function getCookie(name) {
    return document.cookie
      .split(';')
      .map((cookie) => cookie.trim())
      .find((cookie) => cookie.startsWith(`${name}=`))
      ?.split('=')
      .slice(1)
      .join('=') || '';
  }

  function shuffle(items) {
    return [...items].sort(() => Math.random() - 0.5);
  }

  function chooseRandom(items) {
    return items[Math.floor(Math.random() * items.length)];
  }

  function pickRoundMode(game) {
    return chooseRandom(roundModes[game.type] || [{ label: 'Fresh Round', note: 'Randomized attempt.', timeDelta: 0, totalDelta: 0, multiplier: 1 }]);
  }

  function roundLimit(game, mode) {
    const available = Array.isArray(game.items) ? game.items.length : game.total + Math.max(0, mode.totalDelta);
    return Math.max(1, Math.min(available, game.total + mode.totalDelta));
  }

  function durationSeconds() {
    return startedAt ? Math.max(0, Math.round((Date.now() - startedAt) / 1000)) : 0;
  }

  function localKey() {
    return 'campusPulseGameLeaders';
  }

  function activeKey() {
    return 'campusPulseActiveGameAttempt';
  }

  function cooldownKey() {
    return 'campusPulseGameCooldownUntil';
  }

  function cooldownRemainingMs() {
    const lockedUntil = Number(localStorage.getItem(cooldownKey()) || 0);
    return Math.max(0, lockedUntil - Date.now());
  }

  function formatDuration(ms) {
    const totalMinutes = Math.ceil(ms / 60000);
    const hours = Math.floor(totalMinutes / 60);
    const minutes = totalMinutes % 60;
    if (hours <= 0) return `${minutes} min`;
    return `${hours} hr ${minutes} min`;
  }

  function lockDeviceForNextRound() {
    localStorage.setItem(cooldownKey(), String(Date.now() + DEVICE_COOLDOWN_MS));
    updateCooldownState();
  }

  function updateCooldownState() {
    const remaining = cooldownRemainingMs();
    if (!startButton || active) return remaining;
    startButton.disabled = remaining > 0;
    if (remaining > 0) {
      feedbackEl.textContent = `This device can play again in ${formatDuration(remaining)}.`;
    }
    return remaining;
  }

  function readLeaders() {
    try {
      return JSON.parse(localStorage.getItem(localKey()) || '[]');
    } catch (error) {
      return [];
    }
  }

  function writeLeaders(leaders) {
    localStorage.setItem(localKey(), JSON.stringify(leaders.slice(0, 10)));
  }

  function renderLeaderboard(leaders = null, keepServerMarkup = false) {
    const ranked = leaders || readLeaders();
    if (keepServerMarkup && !ranked.length && leaderboardEl.children.length) return;
    leaderboardEl.innerHTML = '';
    if (!ranked.length) {
      leaderboardEl.innerHTML = '<p class="muted-copy">No players ranked yet.</p>';
      return;
    }
    ranked.forEach((leader, index) => {
      const row = document.createElement('div');
      row.className = 'leaderboard-row';
      const leaderName = leader.name || leader.player_name || 'Campus Pulser';
      const gameName = games[leader.game]?.title || leader.game_title || 'Game';
      row.innerHTML = `<span>${index + 1}</span><strong>${leaderName}<small>${gameName}</small></strong><em>${leader.score} pts</em>`;
      leaderboardEl.appendChild(row);
    });
  }

  function saveLocalScore() {
    const name = playerName.value.trim() || 'Campus Pulser';
    const leaders = readLeaders();
    leaders.push({ name, game: selectedGame, score, date: new Date().toISOString() });
    leaders.sort((a, b) => b.score - a.score);
    writeLeaders(leaders);
    renderLeaderboard(leaders);
    return name;
  }

  function submitPayload(reason) {
    const payload = new FormData();
    payload.set('player_name', playerName.value.trim() || 'Campus Pulser');
    payload.set('game', selectedGame);
    payload.set('attempt_id', attemptId);
    payload.set('score', score);
    payload.set('streak', streak);
    payload.set('questions_answered', current);
    payload.set('duration_seconds', durationSeconds());
    payload.set('ended_reason', reason);
    return payload;
  }

  async function submitScore(reason = 'completed', quiet = false) {
    if (submitted || !attemptId) return;
    submitted = true;
    active = false;
    window.clearInterval(timer);
    localStorage.removeItem(activeKey());
    lockDeviceForNextRound();
    const name = saveLocalScore();
    if (!quiet) feedbackEl.textContent = reason === 'page_left' ? 'Attempt locked because the page was left.' : 'Auto-saving your score for reward review...';
    if (!submitUrl) return;

    try {
      const response = await fetch(submitUrl, {
        method: 'POST',
        credentials: 'same-origin',
        keepalive: reason === 'page_left',
        headers: {
          'X-CSRFToken': decodeURIComponent(getCookie('csrftoken')),
        },
        body: submitPayload(reason),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Score was not saved.');
      if (Array.isArray(data.leaderboard)) renderLeaderboard(data.leaderboard);
      if (!quiet) feedbackEl.textContent = `${name}, your score is saved. Leaders can award winners in the dashboard.`;
    } catch (error) {
      if (!quiet) feedbackEl.textContent = 'Score saved on this device. Server ranking will update when the connection is ready.';
    }
  }

  function autoSubmitForLeaving() {
    if (!active || submitted) return;
    submitScore('page_left', true);
  }

  function updateStats() {
    scoreEl.textContent = score;
    streakEl.textContent = streak;
    timeEl.textContent = timeLeft;
    indexEl.textContent = Math.min(current, total);
    totalEl.textContent = total;
  }

  function clearStage() {
    answersEl.innerHTML = '';
    answersEl.className = 'answer-grid';
  }

  function setSelectedGame(gameKey) {
    if (active) {
      feedbackEl.textContent = 'Finish this live round before changing games.';
      return;
    }
    selectedGame = gameKey;
    const game = games[gameKey];
    labelEl.textContent = game.label;
    titleEl.textContent = game.title;
    descriptionEl.textContent = game.description;
    ruleEl.textContent = game.rule;
    categoryEl.textContent = 'Ready';
    questionEl.textContent = `Start ${game.title} when you are ready.`;
    feedbackEl.textContent = 'No reporting needed. The system saves the score when your round ends.';
    updateCooldownState();
    totalEl.textContent = game.total;
    timeEl.textContent = game.time;
    clearStage();
    gameCards.forEach((card) => card.classList.toggle('active', card.dataset.gameSelect === gameKey));
  }

  function startTimer() {
    window.clearInterval(timer);
    timer = window.setInterval(() => {
      if (!active) return;
      timeLeft -= 1;
      updateStats();
      if (timeLeft <= 0) {
        endRound('time_up');
      }
    }, 1000);
  }

  function startRound() {
    const cooldownMs = cooldownRemainingMs();
    if (cooldownMs > 0) {
      feedbackEl.textContent = `This device already played. Try again in ${formatDuration(cooldownMs)}.`;
      updateCooldownState();
      return;
    }
    const previousAttempt = localStorage.getItem(activeKey());
    if (previousAttempt) {
      localStorage.removeItem(activeKey());
      lockDeviceForNextRound();
      feedbackEl.textContent = `Your previous live attempt was locked. This device can play again in ${formatDuration(cooldownRemainingMs())}.`;
      return;
    }
    const game = games[selectedGame];
    selectedMode = pickRoundMode(game);
    active = true;
    submitted = false;
    score = 0;
    streak = 0;
    current = 0;
    total = roundLimit(game, selectedMode);
    timeLeft = Math.max(30, game.time + selectedMode.timeDelta);
    startedAt = Date.now();
    attemptId = `${selectedGame}-${startedAt}-${Math.random().toString(36).slice(2, 10)}`;
    localStorage.setItem(activeKey(), attemptId);
    if (game.type === 'memory') {
      activeMemoryPads = shuffle(chooseRandom(game.padSets || [game.pads]));
      memorySequence = [];
      memoryInput = [];
    } else if (game.type === 'sequence' || game.type === 'wordlock') {
      order = shuffle(game.items).slice(0, total);
      sequenceExpected = [];
      sequenceInput = [];
      wordAnswer = '';
      wordInput = '';
    } else {
      order = shuffle(game.items).slice(0, total);
    }
    updateStats();
    startTimer();
    renderStep();
  }

  function endRound(reason = 'completed') {
    if (!active || submitted) return;
    categoryEl.textContent = reason === 'time_up' ? 'Time Up' : reason === 'page_left' ? 'Attempt Locked' : 'Round Complete';
    questionEl.textContent = `Final score: ${score} points`;
    clearStage();
    submitScore(reason);
  }

  function points(base = 100) {
    const multiplier = selectedMode?.multiplier || 1;
    return Math.round((base + streak * 20 + Math.max(0, timeLeft) * 2) * multiplier);
  }

  function renderStep() {
    const game = games[selectedGame];
    if (game.type === 'memory') return renderMemoryRound();
    if (game.type === 'sequence') return renderSequenceRound();
    if (game.type === 'wordlock') return renderWordLockRound();
    if (current >= total) return endRound('completed');
    const item = order[current];
    categoryEl.textContent = `${selectedMode.label} - ${item[0]}`;
    questionEl.textContent = game.type === 'cipher' ? `Decode: ${item[0]}` : item[1];
    feedbackEl.textContent = game.type === 'logic' ? `${selectedMode.note} Read the clues. Choose the wise move.` : `${selectedMode.note} Choose carefully. Wrong answers break your streak.`;
    clearStage();
    const answers = item[2].map((text, index) => ({ text, originalIndex: index }));
    shuffle(answers).forEach((answer) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = answer.text;
      button.addEventListener('click', () => chooseAnswer(button, answer.originalIndex === item[3]));
      answersEl.appendChild(button);
    });
    current += 1;
    updateStats();
  }

  function chooseAnswer(button, isCorrect) {
    if (!active) return;
    [...answersEl.children].forEach((child) => { child.disabled = true; });
    if (isCorrect) {
      streak += 1;
      score += points(selectedGame === 'mission_logic' ? 180 : 120);
      button.classList.add('correct');
      feedbackEl.textContent = `Correct. Streak ${streak}.`;
    } else {
      streak = 0;
      button.classList.add('wrong');
      feedbackEl.textContent = 'Wrong move. Streak reset.';
    }
    updateStats();
    window.setTimeout(renderStep, 850);
  }

  function renderMemoryRound() {
    const game = games.memory_chain;
    const pads = activeMemoryPads.length ? activeMemoryPads : game.pads;
    if (current >= total) return endRound('completed');
    memorySequence.push(Math.floor(Math.random() * pads.length));
    memoryInput = [];
    current += 1;
    categoryEl.textContent = `${selectedMode.label} - Round ${current}`;
    questionEl.textContent = 'Watch the pattern, then repeat it.';
    feedbackEl.textContent = `${selectedMode.note} Pattern showing...`;
    clearStage();
    answersEl.classList.add('memory-pad-grid');
    pads.forEach((pad, index) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = pad;
      button.disabled = true;
      button.dataset.pad = index;
      button.addEventListener('click', () => chooseMemoryPad(button, index));
      answersEl.appendChild(button);
    });
    updateStats();
    playSequence();
  }

  function playSequence() {
    const buttons = [...answersEl.children];
    buttons.forEach((button) => { button.disabled = true; });
    memorySequence.forEach((padIndex, step) => {
      window.setTimeout(() => {
        buttons[padIndex].classList.add('active-memory');
        window.setTimeout(() => buttons[padIndex].classList.remove('active-memory'), 380);
      }, step * 620);
    });
    window.setTimeout(() => {
      feedbackEl.textContent = 'Your turn. Repeat the full pattern.';
      buttons.forEach((button) => { button.disabled = false; });
    }, memorySequence.length * 620 + 120);
  }

  function chooseMemoryPad(button, padIndex) {
    if (!active) return;
    button.classList.add('active-memory');
    window.setTimeout(() => button.classList.remove('active-memory'), 180);
    memoryInput.push(padIndex);
    const expected = memorySequence[memoryInput.length - 1];
    if (padIndex !== expected) {
      streak = 0;
      feedbackEl.textContent = 'Pattern broken. Auto-saving this round.';
      return window.setTimeout(() => endRound('completed'), 500);
    }
    if (memoryInput.length === memorySequence.length) {
      streak += 1;
      score += points(160 + memorySequence.length * 20);
      feedbackEl.textContent = `Pattern correct. Chain length ${memorySequence.length}.`;
      updateStats();
      window.setTimeout(renderMemoryRound, 750);
    }
  }

  function renderSequenceRound() {
    if (current >= total) return endRound('completed');
    const item = order[current];
    sequenceExpected = item[1];
    sequenceInput = [];
    current += 1;
    categoryEl.textContent = `${selectedMode.label} - ${item[0]}`;
    questionEl.textContent = 'Build the correct order.';
    feedbackEl.textContent = `${selectedMode.note} Click the tiles from first step to last step.`;
    clearStage();
    answersEl.classList.add('sequence-grid');
    shuffle(sequenceExpected).forEach((step) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = step;
      button.addEventListener('click', () => chooseSequenceStep(button, step));
      answersEl.appendChild(button);
    });
    updateStats();
  }

  function chooseSequenceStep(button, step) {
    if (!active || button.disabled) return;
    const expectedStep = sequenceExpected[sequenceInput.length];
    button.disabled = true;
    sequenceInput.push(step);
    if (step !== expectedStep) {
      streak = 0;
      button.classList.add('wrong');
      feedbackEl.textContent = `Wrong order. Expected: ${expectedStep}.`;
      updateStats();
      return window.setTimeout(renderSequenceRound, 850);
    }
    button.classList.add('correct');
    feedbackEl.textContent = `${sequenceInput.length}/${sequenceExpected.length} locked in.`;
    if (sequenceInput.length === sequenceExpected.length) {
      streak += 1;
      score += points(220);
      feedbackEl.textContent = `Sequence solved. Streak ${streak}.`;
      updateStats();
      return window.setTimeout(renderSequenceRound, 850);
    }
    updateStats();
  }

  function renderWordLockRound() {
    if (current >= total) return endRound('completed');
    const item = order[current];
    current += 1;
    wordAnswer = item[1].toUpperCase();
    wordInput = '';
    categoryEl.textContent = `${selectedMode.label} - Word Lock`;
    questionEl.textContent = item[0];
    feedbackEl.textContent = renderWordProgress();
    clearStage();
    answersEl.classList.add('word-lock-grid');
    shuffle(wordAnswer.split('')).forEach((letter) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = letter;
      button.addEventListener('click', () => chooseWordLetter(button, letter));
      answersEl.appendChild(button);
    });
    const clearButton = document.createElement('button');
    clearButton.type = 'button';
    clearButton.textContent = 'Clear word';
    clearButton.className = 'word-clear';
    clearButton.addEventListener('click', () => {
      wordInput = '';
      [...answersEl.children].forEach((child) => { child.disabled = false; });
      feedbackEl.textContent = renderWordProgress();
    });
    answersEl.appendChild(clearButton);
    updateStats();
  }

  function renderWordProgress() {
    const blanks = wordAnswer
      .split('')
      .map((_, index) => wordInput[index] || '_')
      .join(' ');
    return `Unlock: ${blanks}`;
  }

  function chooseWordLetter(button, letter) {
    if (!active || button.disabled) return;
    button.disabled = true;
    wordInput += letter;
    feedbackEl.textContent = renderWordProgress();
    if (wordInput.length < wordAnswer.length) return;
    if (wordInput === wordAnswer) {
      streak += 1;
      score += points(210);
      feedbackEl.textContent = `Unlocked ${wordAnswer}. Streak ${streak}.`;
    } else {
      streak = 0;
      feedbackEl.textContent = `Lock failed. Correct word: ${wordAnswer}.`;
    }
    updateStats();
    window.setTimeout(renderWordLockRound, 900);
  }

  gameCards.forEach((card) => {
    card.addEventListener('click', () => setSelectedGame(card.dataset.gameSelect));
  });

  startButton.addEventListener('click', startRound);
  if (submitButton) submitButton.addEventListener('click', () => endRound('manual_submit'));
  window.setInterval(updateCooldownState, 30000);
  window.addEventListener('pagehide', autoSubmitForLeaving);
  window.addEventListener('beforeunload', autoSubmitForLeaving);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') autoSubmitForLeaving();
  });

  setSelectedGame(selectedGame);
  renderLeaderboard(null, true);
  updateCooldownState();
}
