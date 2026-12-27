const gameRoot = document.querySelector('[data-game-root]');

if (gameRoot) {
  const submitUrl = gameRoot.dataset.scoreSubmitUrl;
  const gameCards = [...document.querySelectorAll('[data-game-select]')];
  const scoreEl = gameRoot.querySelector('[data-game-score]');
  const streakEl = gameRoot.querySelector('[data-game-streak]');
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
  const playerEmail = gameRoot.querySelector('[data-player-email]');
  const playerStatusEl = gameRoot.querySelector('[data-player-status]');
  const leaderboardEl = gameRoot.querySelector('[data-game-leaderboard]');
  const gameModesEl = gameRoot.querySelector('[data-game-modes]');
  const onlineControlsEl = gameRoot.querySelector('[data-online-controls]');
  const roomCodeInput = gameRoot.querySelector('[data-game-room-code]');
  const roomStatusEl = gameRoot.querySelector('[data-game-room-status]');
  const createRoomButton = gameRoot.querySelector('[data-game-create]');
  const joinRoomButton = gameRoot.querySelector('[data-game-join]');
  const copyRoomButton = gameRoot.querySelector('[data-game-copy-link]');
  const modeButtons = [...gameRoot.querySelectorAll('[data-game-mode]')];

  const games = {
    verse_rush: {
      label: 'Verse Rush',
      title: 'Verse Rush',
      description: 'Answer Bible and Campus Pulse questions. Keep your streak going.',
      rule: 'Finish the question set. Wrong answers break your streak.',
      total: 12,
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
      label: 'Memory Chain',
      title: 'Memory Chain',
      description: 'Watch the growing pattern, then repeat it. Each correct round adds a new step.',
      rule: 'Keep matching the sequence until the chain ends.',
      total: 10,
      type: 'memory',
      pads: ['Prayer', 'Word', 'Worship', 'Mission'],
    },
    scripture_cipher: {
      label: 'Scripture Cipher',
      title: 'Scripture Cipher',
      description: 'Unscramble the pressure. Choose the phrase that correctly completes the verse or thought.',
      rule: 'Decode each phrase to finish the round.',
      total: 10,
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
      label: 'Mission Logic',
      title: 'Mission Logic',
      description: 'Solve ministry strategy puzzles. Read the clues and choose the best next move.',
      rule: 'Work through each judgment puzzle at your own pace.',
      total: 8,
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
      label: 'Pulse Grid',
      title: 'Pulse Grid',
      description: 'Arrange ministry moves in the right order. It is part puzzle, part leadership instinct.',
      rule: 'Click the tiles in the correct order.',
      total: 8,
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
      label: 'Word Lock',
      title: 'Word Lock',
      description: 'Use scrambled letters to unlock the hidden Bible or ministry word.',
      rule: 'Build each answer from the letter bank.',
      total: 10,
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
    snakes_ladders: {
      label: 'Snakes & Ladders',
      title: 'Snakes & Ladders',
      description: 'Race to square 100. Play against the computer or invite a friend.',
      rule: 'Roll the die and reach square 100. Land exactly on the finish to win.',
      total: 24,
      type: 'snakes',
    },
    ludo: {
      label: 'Ludo',
      title: 'Ludo',
      description: 'Race four pieces around the board, send rivals home, and bring every piece safely in.',
      rule: 'Roll a six to leave base. Tap one of your playable pieces after each roll.',
      total: 24,
      type: 'ludo',
    },
    block_blast: {
      label: 'Block Blast',
      title: 'Block Blast',
      description: 'Place colorful shapes, complete full rows and columns, and keep the board open.',
      rule: 'Choose a shape, then tap a starting square. Clear rows and columns for bonus points.',
      total: 30,
      type: 'blockblast',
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
      { label: 'Focused Round', note: 'A compact question set.', totalDelta: 0, multiplier: 1.15 },
      { label: 'Deep Cut', note: 'More questions, more room to climb.', totalDelta: 3, multiplier: 1 },
      { label: 'Clean Run', note: 'Balanced round with normal scoring.', totalDelta: 0, multiplier: 1 },
    ],
    cipher: [
      { label: 'Decode Set', note: 'A compact set of phrases.', totalDelta: 0, multiplier: 1.18 },
      { label: 'Verse Trail', note: 'More decoded phrases in one attempt.', totalDelta: 2, multiplier: 1 },
      { label: 'Steady Decode', note: 'Balanced cipher round.', totalDelta: 0, multiplier: 1 },
    ],
    logic: [
      { label: 'Pressure Council', note: 'A focused set of leadership decisions.', totalDelta: 1, multiplier: 1.18 },
      { label: 'Strategy Table', note: 'More scenarios, steady scoring.', totalDelta: 2, multiplier: 1 },
      { label: 'Wisdom Round', note: 'Balanced judgment puzzles.', totalDelta: 0, multiplier: 1 },
    ],
    sequence: [
      { label: 'Order Set', note: 'A focused set of sequence puzzles.', totalDelta: 0, multiplier: 1.15 },
      { label: 'Flow Builder', note: 'More ministry flows in one round.', totalDelta: 2, multiplier: 1 },
      { label: 'Clean Sequence', note: 'Balanced order puzzles.', totalDelta: 0, multiplier: 1 },
    ],
    wordlock: [
      { label: 'Word Set', note: 'A focused word set.', totalDelta: 0, multiplier: 1.18 },
      { label: 'Long Lock', note: 'More hidden words to solve.', totalDelta: 2, multiplier: 1 },
      { label: 'Steady Lock', note: 'Balanced word puzzle round.', totalDelta: 0, multiplier: 1 },
    ],
    memory: [
      { label: 'Focused Pattern', note: 'A compact memory chain.', totalDelta: 0, multiplier: 1.15 },
      { label: 'Long Chain', note: 'More rounds to remember.', totalDelta: 2, multiplier: 1 },
      { label: 'Steady Chain', note: 'Balanced memory round.', totalDelta: 0, multiplier: 1 },
    ],
    snakes: [{ label: 'Race to 100', note: 'Take turns with the computer.', totalDelta: 0, multiplier: 1 }],
    ludo: [{ label: 'Classic Ludo', note: 'Race all four pieces home.', totalDelta: 0, multiplier: 1 }],
    blockblast: [{ label: 'Block Blast', note: 'Clear rows and columns to build your score.', totalDelta: 0, multiplier: 1 }],
  };

  let selectedGame = 'verse_rush';
  let active = false;
  let submitted = false;
  let score = 0;
  let streak = 0;
  let current = 0;
  let total = 0;
  let startedAt = 0;
  let attemptId = '';
  let order = [];
  let memorySequence = [];
  let memoryInput = [];
  let sequenceExpected = [];
  let sequenceInput = [];
  let wordAnswer = '';
  let wordInput = '';
  let activeMemoryPads = [];
  let selectedMode = null;
  let snakesPositions = { player: 0, cpu: 0 };
  let snakesTurn = 0;
  let snakesLastRoll = null;
  let snakesLastMove = 'Roll the die to begin.';
  let snakesBusy = false;
  let ludoPieces = { player: [-1, -1, -1, -1], cpu: [-1, -1, -1, -1] };
  let ludoTurn = 0;
  let ludoMoves = 0;
  let ludoCurrentSide = 0;
  let ludoCurrentRoll = null;
  let blockCells = Array(64).fill(false);
  let blockPieces = [];
  let blockSelected = -1;
  let blockCpuCells = Array(64).fill(false);
  let blockCpuPieces = [];
  let blockCpuScore = 0;
  let playMode = 'ai';
  let onlineRoom = null;
  let onlinePollTimer = null;
  let onlineRevision = -1;
  let onlineSnakeTurnSeen = -1;
  let onlineSnakeAnimating = false;
  let onlineBlockSelected = -1;
  const roomStorageKey = 'campusPulseOnlineGameRoom';
  const playerStorageKey = 'campusPulseRegisteredGamePlayer';
  let verifiedPlayerEmail = '';
  let verifiedPlayerName = '';
  const snakeJumps = { 4: 25, 13: 46, 33: 49, 42: 63, 50: 69, 62: 81, 74: 92, 27: 5, 40: 3, 43: 18, 54: 31, 66: 45, 76: 58, 89: 53, 99: 41 };
  const ludoStarts = [0, 13, 26, 39];
  const ludoColors = ['red', 'green', 'yellow', 'blue'];
  const ludoTrack = [
    ...Array.from({ length: 5 }, (_, i) => [6, i + 1]),
    ...Array.from({ length: 6 }, (_, i) => [5 - i, 6]),
    [0, 7], [0, 8],
    ...Array.from({ length: 5 }, (_, i) => [i + 1, 8]),
    ...Array.from({ length: 6 }, (_, i) => [6, i + 9]),
    [7, 14], [8, 14],
    ...Array.from({ length: 5 }, (_, i) => [8, 13 - i]),
    ...Array.from({ length: 6 }, (_, i) => [i + 9, 8]),
    [14, 7], [14, 6],
    ...Array.from({ length: 5 }, (_, i) => [13 - i, 6]),
    ...Array.from({ length: 6 }, (_, i) => [8, 5 - i]),
    [7, 0], [6, 0],
  ];
  const ludoHomeLanes = [
    Array.from({ length: 6 }, (_, i) => [7, i + 1]),
    Array.from({ length: 6 }, (_, i) => [i + 1, 7]),
    Array.from({ length: 6 }, (_, i) => [7, 13 - i]),
    Array.from({ length: 6 }, (_, i) => [13 - i, 7]),
  ];
  const ludoBaseStarts = [[0, 0], [0, 9], [9, 9], [9, 0]];
  const ludoBaseSlots = [[2, 2], [2, 3], [3, 2], [3, 3]];
  const blockShapes = [
    [[0, 0]], [[0, 0], [0, 1]], [[0, 0], [1, 0]],
    [[0, 0], [0, 1], [1, 0], [1, 1]],
    [[0, 0], [0, 1], [0, 2]], [[0, 0], [1, 0], [2, 0]],
    [[0, 0], [1, 0], [1, 1]], [[0, 0], [0, 1], [1, 1]],
    [[0, 0], [0, 1], [0, 2], [1, 1]], [[0, 0], [1, 0], [2, 0], [2, 1]],
  ];
  const blockColors = ['#e6bd63', '#56d7c5', '#ea7869', '#8c8df2', '#8ac46f'];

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
    return chooseRandom(roundModes[game.type] || [{ label: 'Fresh Round', note: 'Randomized attempt.', totalDelta: 0, multiplier: 1 }]);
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
    const name = playerName.value.trim();
    const leaders = readLeaders();
    leaders.push({ name, game: selectedGame, score, date: new Date().toISOString() });
    leaders.sort((a, b) => b.score - a.score);
    writeLeaders(leaders);
    renderLeaderboard(leaders);
    return name;
  }

  function submitPayload(reason) {
    const payload = new FormData();
    payload.set('player_name', playerName.value.trim());
    payload.set('player_email', playerEmail.value.trim().toLowerCase());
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
    const name = saveLocalScore();
    startButton.disabled = false;
    startButton.innerHTML = 'Play again <i class="bi bi-arrow-repeat"></i>';
    if (!quiet) feedbackEl.textContent = reason === 'page_left' ? 'Your round was saved.' : 'Auto-saving your score for reward review...';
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
    if (onlineRoom && onlineRoom.status === 'playing') {
      feedbackEl.textContent = 'Finish the online match before switching games.';
      return;
    }
    stopOnlinePolling();
    onlineRoom = null;
    localStorage.removeItem(roomStorageKey);
    selectedGame = gameKey;
    const game = games[gameKey];
    gameRoot.classList.toggle('snakes-mode', game.type === 'snakes');
    gameRoot.classList.toggle('ludo-mode', game.type === 'ludo');
    gameRoot.classList.toggle('blockblast-mode', game.type === 'blockblast');
    labelEl.textContent = game.label;
    titleEl.textContent = game.title;
    descriptionEl.textContent = game.description;
    if (ruleEl) ruleEl.textContent = game.rule;
    categoryEl.textContent = 'Ready';
    questionEl.textContent = `Start ${game.title} when you are ready.`;
    feedbackEl.textContent = 'No reporting needed. The system saves the score when your round ends.';
    totalEl.textContent = game.total;
    clearStage();
    gameCards.forEach((card) => card.classList.toggle('active', card.dataset.gameSelect === gameKey));
    const supportsRooms = ['snakes_ladders', 'ludo', 'block_blast'].includes(gameKey);
    gameModesEl.hidden = !supportsRooms;
    startButton.hidden = false;
    startButton.innerHTML = game.type === 'snakes' ? 'Start Snakes &amp; Ladders <i class="bi bi-play-fill"></i>' : 'Start game <i class="bi bi-play-fill"></i>';
    onlineControlsEl.hidden = true;
    modeButtons.forEach((button) => button.classList.toggle('active', button.dataset.gameMode === 'ai'));
    playMode = 'ai';
    copyRoomButton.hidden = true;
    if (supportsRooms) {
      const url = new URL(window.location.href);
      const requestedGame = url.searchParams.get('game');
      if (url.searchParams.get('room') && (!requestedGame || requestedGame === gameKey)) {
        roomCodeInput.value = url.searchParams.get('room').toUpperCase();
        setPlayMode('online');
      }
    }
  }

  function setPlayMode(mode) {
    playMode = mode;
    modeButtons.forEach((button) => button.classList.toggle('active', button.dataset.gameMode === mode));
    onlineControlsEl.hidden = mode !== 'online';
    startButton.hidden = mode === 'online';
    if (mode === 'online' && !onlineRoom) {
      roomStatusEl.textContent = 'Create a room or enter a friend’s code.';
      questionEl.textContent = 'Connect to a friend to start the match.';
      clearStage();
    }
    if (mode === 'ai') {
      if (onlineRoom?.status === 'playing') sendOnlineAction({ action: 'leave' });
      if (onlineRoom) stopOnlinePolling();
      onlineRoom = null;
      localStorage.removeItem(roomStorageKey);
      copyRoomButton.hidden = true;
      feedbackEl.textContent = 'Play against the built-in computer opponent.';
    }
  }

  function startRound() {
    if (active && !submitted) {
      feedbackEl.textContent = 'Finish this round before starting another.';
      return;
    }
    const game = games[selectedGame];
    selectedMode = pickRoundMode(game);
    active = true;
    startButton.textContent = 'Game in progress';
    submitted = false;
    score = 0;
    streak = 0;
    current = 0;
    total = game.type === 'blockblast' ? 9999 : roundLimit(game, selectedMode);
    startedAt = Date.now();
    attemptId = `${selectedGame}-${startedAt}-${Math.random().toString(36).slice(2, 10)}`;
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
    } else if (game.type === 'snakes') {
      snakesPositions = { player: 0, cpu: 0 };
      snakesTurn = 0;
      snakesLastRoll = null;
      snakesLastMove = 'Roll the die to begin.';
      snakesBusy = false;
    } else if (game.type === 'ludo') {
      ludoPieces = { player: [-1, -1, -1, -1], cpu: [-1, -1, -1, -1] };
      ludoTurn = 0;
      ludoMoves = 0;
      ludoCurrentSide = 0;
      ludoCurrentRoll = null;
    } else if (game.type === 'blockblast') {
      blockCells = Array(64).fill(false);
      blockPieces = makeBlockPieces();
      blockSelected = -1;
      blockCpuCells = Array(64).fill(false);
      blockCpuPieces = makeBlockPieces();
      blockCpuScore = 0;
    } else {
      order = shuffle(game.items).slice(0, total);
    }
    updateStats();
    renderStep();
  }

  function endRound(reason = 'completed') {
    if (!active || submitted) return;
    categoryEl.textContent = reason === 'page_left' ? 'Round saved' : 'Round Complete';
    questionEl.textContent = selectedGame === 'block_blast' && playMode === 'ai'
      ? (score === blockCpuScore ? `Tie game · ${score} points each` : score > blockCpuScore ? `You beat the AI · ${score} to ${blockCpuScore}` : `AI wins · ${blockCpuScore} to ${score}`)
      : `Final score: ${score} points`;
    clearStage();
    submitScore(reason);
  }

  function points(base = 100) {
    const multiplier = selectedMode?.multiplier || 1;
    return Math.round((base + streak * 20) * multiplier);
  }

  function renderStep() {
    const game = games[selectedGame];
    if (game.type === 'memory') return renderMemoryRound();
    if (game.type === 'sequence') return renderSequenceRound();
    if (game.type === 'wordlock') return renderWordLockRound();
    if (game.type === 'snakes') return renderSnakesBoard();
    if (game.type === 'ludo') return renderLudoBoard();
    if (game.type === 'blockblast') return renderBlockBlast();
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

  function renderSnakesBoard() {
    categoryEl.textContent = snakesBusy ? 'Computer turn' : `Your turn · Turn ${snakesTurn + 1}`;
    questionEl.textContent = 'Roll the die. Reach square 100 first.';
    feedbackEl.textContent = snakesLastMove;
    clearStage();
    answersEl.classList.add('snakes-game');
    const players = document.createElement('div');
    players.className = 'snakes-players';
    players.append(
      createSnakesPlayerCard('You', 'Your square', snakesPositions.player, 'player-token'),
      createSnakesPlayerCard('AI', 'Computer square', snakesPositions.cpu, 'cpu-token'),
    );
    answersEl.appendChild(players);
    const board = document.createElement('div');
    board.className = 'snakes-board';
    board.setAttribute('aria-label', 'Snakes and Ladders board from square 1 to square 100');
    for (let row = 9; row >= 0; row -= 1) {
      const values = Array.from({ length: 10 }, (_, col) => row % 2 === 0 ? row * 10 + col + 1 : row * 10 + 10 - col);
      values.forEach((number) => {
        const cell = document.createElement('div');
        cell.className = `snakes-cell${snakeJumps[number] ? (snakeJumps[number] > number ? ' ladder' : ' snake') : ''}`;
        cell.innerHTML = `<span>${number}</span>`;
        if (snakeJumps[number]) {
          const isLadder = snakeJumps[number] > number;
          cell.title = `${isLadder ? 'Ladder' : 'Snake'} on square ${number}, moves to ${snakeJumps[number]}`;
          cell.insertAdjacentHTML('beforeend', `<small>${isLadder ? 'UP' : 'DOWN'} ${snakeJumps[number]}</small>`);
        }
        if (snakesPositions.player === number) cell.insertAdjacentHTML('beforeend', '<b class="race-token player-token">You</b>');
        if (snakesPositions.cpu === number) cell.insertAdjacentHTML('beforeend', '<b class="race-token cpu-token">CPU</b>');
        board.appendChild(cell);
      });
    }
    appendSnakesOverlay(board);
    answersEl.appendChild(board);
    const guide = document.createElement('p');
    guide.className = 'snakes-guide';
    guide.innerHTML = '<span>🪜 Ladder sends you up</span><span>🐍 Snake slides you down</span>';
    answersEl.appendChild(guide);
    const actions = document.createElement('div');
    actions.className = 'board-actions';
    const die = document.createElement('div');
    die.className = 'board-die';
    die.dataset.snakesDie = '';
    setDieFace(die, snakesLastRoll);
    const roll = document.createElement('button');
    roll.type = 'button';
    roll.className = 'btn btn-gold snakes-roll-button';
    roll.textContent = snakesBusy ? 'Computer rolling…' : 'Roll dice';
    roll.disabled = snakesBusy;
    roll.addEventListener('click', async () => {
      if (!active || snakesBusy) return;
      snakesBusy = true;
      roll.disabled = true;
      categoryEl.textContent = 'Your turn';
      feedbackEl.textContent = 'Rolling the die…';
      const playerRoll = 1 + Math.floor(Math.random() * 6);
      await animateDie(die, playerRoll, 760);
      if (!active) return;
      snakesLastRoll = playerRoll;
      snakesPositions.player = advanceSnakes(snakesPositions.player, playerRoll);
      score += playerRoll * 5;
      updateStats();
      if (snakesPositions.player === 100) {
        snakesBusy = false;
        return finishRace('You reached 100 and won!', true);
      }

      snakesLastMove = `You rolled ${playerRoll} and landed on square ${snakesPositions.player}.`;
      renderSnakesBoard();
      categoryEl.textContent = 'Computer turn';
      feedbackEl.textContent = 'The computer is rolling…';
      const computerDie = answersEl.querySelector('[data-snakes-die]');
      const cpuRoll = 1 + Math.floor(Math.random() * 6);
      await new Promise((resolve) => window.setTimeout(resolve, 350));
      if (!active) return;
      await animateDie(computerDie, cpuRoll, 900);
      if (!active) return;
      snakesPositions.cpu = advanceSnakes(snakesPositions.cpu, cpuRoll);
      if (snakesPositions.cpu === 100) {
        snakesBusy = false;
        return finishRace(`The computer rolled ${cpuRoll} and reached 100.`);
      }
      snakesTurn += 1;
      current = Math.min(snakesTurn, total);
      snakesLastMove = `You rolled ${playerRoll}. The computer rolled ${cpuRoll}. Your turn.`;
      snakesLastRoll = null;
      snakesBusy = false;
      renderSnakesBoard();
      updateStats();
    });
    actions.append(die, roll);
    answersEl.appendChild(actions);
    updateStats();
  }

  function createSnakesPlayerCard(badgeText, labelText, position, tokenClass) {
    const card = document.createElement('div');
    const badge = document.createElement('b');
    badge.className = `race-token ${tokenClass}`;
    badge.textContent = badgeText;
    const label = document.createElement('span');
    label.textContent = labelText;
    const square = document.createElement('strong');
    square.textContent = position;
    label.appendChild(square);
    card.append(badge, label);
    return card;
  }

  const diePips = {
    1: [[2, 2]],
    2: [[1, 1], [3, 3]],
    3: [[1, 1], [2, 2], [3, 3]],
    4: [[1, 1], [1, 3], [3, 1], [3, 3]],
    5: [[1, 1], [1, 3], [2, 2], [3, 1], [3, 3]],
    6: [[1, 1], [2, 1], [3, 1], [1, 3], [2, 3], [3, 3]],
  };

  function setDieFace(die, value) {
    if (!die) return;
    die.replaceChildren();
    die.classList.add('dice-face');
    if (!value) {
      die.textContent = '🎲';
      die.setAttribute('aria-label', 'Dice ready to roll');
      return;
    }
    die.setAttribute('aria-label', `Dice showing ${value}`);
    diePips[value].forEach(([row, column]) => {
      const pip = document.createElement('i');
      pip.className = 'dice-pip';
      pip.style.gridRow = String(row);
      pip.style.gridColumn = String(column);
      die.appendChild(pip);
    });
  }

  function animateDie(die, result, duration = 850) {
    if (!die) return Promise.resolve();
    die.classList.add('dice-rolling');
    const rollTimer = window.setInterval(() => setDieFace(die, 1 + Math.floor(Math.random() * 6)), 75);
    return new Promise((resolve) => {
      window.setTimeout(() => {
        window.clearInterval(rollTimer);
        setDieFace(die, result);
        die.classList.remove('dice-rolling');
        resolve();
      }, duration);
    });
  }

  function advanceSnakes(position, roll) {
    const next = position + roll;
    if (next > 100) return position;
    return snakeJumps[next] || next;
  }

  function snakesPoint(number) {
    const row = Math.floor((number - 1) / 10);
    const offset = (number - 1) % 10;
    const col = row % 2 === 0 ? offset : 9 - offset;
    return [(col + .5) * 100, (9 - row + .5) * 100];
  }

  function appendSnakesOverlay(board) {
    const svgNS = 'http://www.w3.org/2000/svg';
    const overlay = document.createElementNS(svgNS, 'svg');
    overlay.setAttribute('viewBox', '0 0 1000 1000');
    overlay.setAttribute('aria-hidden', 'true');
    overlay.classList.add('snakes-art');
    Object.entries(snakeJumps).forEach(([fromText, to]) => {
      const from = Number(fromText);
      const [x1, y1] = snakesPoint(from);
      const [x2, y2] = snakesPoint(to);
      const ladder = to > from;
      const group = document.createElementNS(svgNS, 'g');
      group.classList.add(ladder ? 'ladder-art' : 'snake-art');
      if (ladder) {
        const dx = x2 - x1;
        const dy = y2 - y1;
        const length = Math.hypot(dx, dy) || 1;
        const nx = (-dy / length) * 10;
        const ny = (dx / length) * 10;
        [[-1, 1], [1, -1]].forEach(([a, b]) => {
          const rail = document.createElementNS(svgNS, 'line');
          rail.setAttribute('x1', String(x1 + nx * a)); rail.setAttribute('y1', String(y1 + ny * a));
          rail.setAttribute('x2', String(x2 + nx * b)); rail.setAttribute('y2', String(y2 + ny * b));
          rail.classList.add('ladder-rail'); group.appendChild(rail);
        });
        for (let step = 1; step < 7; step += 1) {
          const t = step / 7;
          const rung = document.createElementNS(svgNS, 'line');
          rung.setAttribute('x1', String(x1 + dx * t - nx)); rung.setAttribute('y1', String(y1 + dy * t - ny));
          rung.setAttribute('x2', String(x1 + dx * t + nx)); rung.setAttribute('y2', String(y1 + dy * t + ny));
          rung.classList.add('ladder-rung'); group.appendChild(rung);
        }
      } else {
        const curve = document.createElementNS(svgNS, 'path');
        const bend = ((from + to) % 2 ? 65 : -65);
        curve.setAttribute('d', `M ${x1} ${y1} C ${x1 + bend} ${y1 - 55}, ${x2 - bend} ${y2 + 55}, ${x2} ${y2}`);
        curve.classList.add('snake-body'); group.appendChild(curve);
        const head = document.createElementNS(svgNS, 'circle');
        head.setAttribute('cx', String(x2)); head.setAttribute('cy', String(y2)); head.setAttribute('r', '17');
        head.classList.add('snake-head'); group.appendChild(head);
        [-5, 5].forEach((offset) => {
          const eye = document.createElementNS(svgNS, 'circle');
          eye.setAttribute('cx', String(x2 + offset)); eye.setAttribute('cy', String(y2 - 2)); eye.setAttribute('r', '2.3');
          eye.classList.add('snake-eye'); group.appendChild(eye);
        });
      }
      overlay.appendChild(group);
    });
    board.appendChild(overlay);
  }

  function ludoPosition(side, progress) {
    if (progress < 52) return ludoTrack[(ludoStarts[side] + progress) % 52];
    if (progress < 58) return ludoHomeLanes[side][progress - 52];
    return [7, 7];
  }

  function ludoSafeSquare(globalPosition) {
    return [0, 8, 13, 21, 26, 34, 39, 47].includes(globalPosition);
  }

  function createLudoBoard(piecesBySide, actionSide = -1, legalMoves = [], onPick = null) {
    const board = document.createElement('div');
    board.className = 'ludo-board';
    board.setAttribute('role', 'group');
    board.setAttribute('aria-label', 'Ludo board with four home yards, a shared track, and a center finish');
    const occupied = new Map();
    piecesBySide.forEach((pieces, side) => pieces.forEach((progress, pieceIndex) => {
      const coordinate = progress < 0 ? [ludoBaseStarts[side][0] + ludoBaseSlots[pieceIndex][0], ludoBaseStarts[side][1] + ludoBaseSlots[pieceIndex][1]] : ludoPosition(side, progress);
      const key = `${coordinate[0]}-${coordinate[1]}`;
      if (!occupied.has(key)) occupied.set(key, []);
      occupied.get(key).push({ side, pieceIndex, progress });
    }));
    const trackLookup = new Map(ludoTrack.map(([row, col], index) => [`${row}-${col}`, index]));
    const laneLookup = new Map();
    ludoHomeLanes.forEach((lane, side) => lane.forEach(([row, col], step) => laneLookup.set(`${row}-${col}`, { side, step })));
    for (let row = 0; row < 15; row += 1) {
      for (let col = 0; col < 15; col += 1) {
        const cell = document.createElement('div');
        cell.className = 'ludo-cell';
        let baseSide = -1;
        if (row < 6 && col < 6) baseSide = 0;
        else if (row < 6 && col > 8) baseSide = 1;
        else if (row > 8 && col > 8) baseSide = 2;
        else if (row > 8 && col < 6) baseSide = 3;
        const coordinateKey = `${row}-${col}`;
        const trackIndex = trackLookup.get(coordinateKey);
        const lane = laneLookup.get(coordinateKey);
        if (baseSide >= 0) cell.classList.add('ludo-home-zone', `ludo-${ludoColors[baseSide]}`);
        if (trackIndex !== undefined) {
          cell.classList.add('ludo-track');
          if (ludoSafeSquare(trackIndex)) cell.classList.add('safe-cell');
          const startingSide = ludoStarts.indexOf(trackIndex);
          if (startingSide >= 0) cell.classList.add(`ludo-start-${ludoColors[startingSide]}`);
        }
        if (lane) cell.classList.add('ludo-home-lane', `ludo-${ludoColors[lane.side]}`);
        if (row === 7 && col === 7) cell.classList.add('ludo-finish');
        if (row === 6 && col >= 6 && col <= 8) cell.classList.add('ludo-center-green');
        if (row === 7 && col === 6) cell.classList.add('ludo-center-red');
        if (row === 7 && col === 8) cell.classList.add('ludo-center-yellow');
        if (row === 8 && col >= 6 && col <= 8) cell.classList.add('ludo-center-blue');
        if (baseSide >= 0 && ludoBaseSlots.some(([dy, dx]) => row === ludoBaseStarts[baseSide][0] + dy && col === ludoBaseStarts[baseSide][1] + dx)) {
          cell.classList.add('ludo-yard-slot');
          const yard = document.createElement('span');
          yard.className = 'ludo-yard-hole';
          cell.appendChild(yard);
        }
        const occupants = occupied.get(coordinateKey) || [];
        occupants.forEach(({ side, pieceIndex, progress }) => {
          const token = document.createElement('button');
          token.type = 'button';
          token.className = `ludo-token ludo-${ludoColors[side]}${progress === 58 ? ' home-token' : ''}`;
          token.textContent = progress === 58 ? '★' : String(pieceIndex + 1);
          token.setAttribute('aria-label', `${ludoColors[side]} piece ${pieceIndex + 1}${progress === 58 ? ', home' : ''}`);
          const canMove = side === actionSide && legalMoves.includes(pieceIndex);
          token.disabled = !canMove;
          if (canMove) {
            token.classList.add('move-ready');
            token.addEventListener('click', (event) => { event.stopPropagation(); onPick?.(pieceIndex); });
          }
          cell.appendChild(token);
        });
        board.appendChild(cell);
      }
    }
    return board;
  }

  function localLudoMoves(side, value) {
    const pieces = side === 0 ? ludoPieces.player : ludoPieces.cpu;
    return pieces.map((position, index) => ({ position, index }))
      .filter(({ position }) => (position === -1 && value === 6) || (position >= 0 && position < 58 && position + value <= 58))
      .map(({ index }) => index);
  }

  function moveLocalLudoPiece(side, pieceIndex, value) {
    const moving = side === 0 ? ludoPieces.player : ludoPieces.cpu;
    const rivals = side === 0 ? ludoPieces.cpu : ludoPieces.player;
    moving[pieceIndex] = moving[pieceIndex] < 0 ? 0 : moving[pieceIndex] + value;
    let captured = false;
    if (moving[pieceIndex] < 52) {
      const globalSquare = (ludoStarts[side] + moving[pieceIndex]) % 52;
      if (!ludoSafeSquare(globalSquare)) {
        rivals.forEach((progress, rivalIndex) => {
          if (progress >= 0 && progress < 52 && (ludoStarts[1 - side] + progress) % 52 === globalSquare) {
            rivals[rivalIndex] = -1;
            captured = true;
          }
        });
      }
    }
    return captured;
  }

  function renderLudoBoard() {
    const isCpu = ludoCurrentSide === 1;
    const sidePieces = [ludoPieces.player, ludoPieces.cpu, [-1, -1, -1, -1], [-1, -1, -1, -1]];
    const legalMoves = isCpu || ludoCurrentRoll === null ? [] : localLudoMoves(0, ludoCurrentRoll);
    categoryEl.textContent = isCpu ? 'AI turn' : `Your turn · Move ${ludoTurn + 1}`;
    questionEl.textContent = 'Get all four pieces home. A six brings a piece onto the track and gives you another roll.';
    feedbackEl.textContent = ludoCurrentRoll === null
      ? (isCpu ? 'The computer is choosing a piece…' : 'Roll a six to leave the yard. Tap a highlighted piece after rolling.')
      : `You rolled ${ludoCurrentRoll}. Tap a glowing piece to move it.`;
    clearStage();
    answersEl.classList.add('ludo-game');
    answersEl.appendChild(createLudoBoard(sidePieces, 0, legalMoves, (pieceIndex) => {
      const value = ludoCurrentRoll;
      const captured = moveLocalLudoPiece(0, pieceIndex, value);
      score += value * 10 + (captured ? 100 : 0);
      ludoMoves += 1;
      ludoTurn += 1;
      streak = ludoPieces.player.filter((piece) => piece === 58).length;
      if (streak === 4) return finishRace('All four pieces reached the center. You win!', true);
      ludoCurrentRoll = null;
      current = ludoMoves;
      ludoCurrentSide = value === 6 || captured ? 0 : 1;
      renderLudoBoard();
      updateStats();
      if (ludoCurrentSide === 1) window.setTimeout(cpuLudoTurn, 500);
    }));
    const actions = document.createElement('div');
    actions.className = 'board-actions ludo-controls';
    const die = document.createElement('div');
    die.className = 'board-die';
    setDieFace(die, ludoCurrentRoll);
    actions.appendChild(die);
    const roll = document.createElement('button');
    roll.type = 'button';
    roll.className = 'btn btn-gold ludo-roll-button';
    roll.textContent = isCpu ? 'AI is rolling…' : ludoCurrentRoll === null ? 'Roll the die' : 'Choose a glowing piece';
    roll.disabled = isCpu || ludoCurrentRoll !== null;
    roll.addEventListener('click', async () => {
      if (!active || ludoCurrentSide !== 0 || ludoCurrentRoll !== null) return;
      roll.disabled = true;
      const value = 1 + Math.floor(Math.random() * 6);
      await animateDie(die, value, 720);
      ludoCurrentRoll = value;
      const moves = localLudoMoves(0, value);
      if (!moves.length) {
        ludoTurn += 1;
        ludoMoves += 1;
        current = ludoMoves;
        ludoCurrentRoll = null;
        ludoCurrentSide = value === 6 ? 0 : 1;
        feedbackEl.textContent = `You rolled ${value}, but no piece can move. ${value === 6 ? 'Roll again.' : 'The AI takes its turn.'}`;
        renderLudoBoard();
        if (ludoCurrentSide === 1) window.setTimeout(cpuLudoTurn, 500);
        return;
      }
      renderLudoBoard();
      updateStats();
    });
    actions.appendChild(roll);
    answersEl.appendChild(actions);
    updateStats();
  }

  function cpuLudoTurn() {
    if (!active || ludoCurrentSide !== 1) return;
    const die = answersEl.querySelector('.board-die');
    const value = 1 + Math.floor(Math.random() * 6);
    animateDie(die, value, 680).then(() => {
      if (!active || ludoCurrentSide !== 1) return;
      ludoCurrentRoll = value;
      const moves = localLudoMoves(1, value);
      if (!moves.length) {
        ludoCurrentRoll = null;
        ludoTurn += 1;
        ludoMoves += 1;
        current = ludoMoves;
        ludoCurrentSide = value === 6 ? 1 : 0;
        renderLudoBoard();
        if (ludoCurrentSide === 1) window.setTimeout(cpuLudoTurn, 350);
        return;
      }
      const pieceIndex = moves.sort((a, b) => {
        const aPos = ludoPieces.cpu[a]; const bPos = ludoPieces.cpu[b];
        const aCapture = aPos >= 0 && aPos + value < 52 && ludoPieces.player.some((p) => p >= 0 && p < 52 && (ludoStarts[0] + p) % 52 === (ludoStarts[1] + aPos + value) % 52) ? 1 : 0;
        const bCapture = bPos >= 0 && bPos + value < 52 && ludoPieces.player.some((p) => p >= 0 && p < 52 && (ludoStarts[0] + p) % 52 === (ludoStarts[1] + bPos + value) % 52) ? 1 : 0;
        return bCapture - aCapture || bPos - aPos;
      })[0];
      const captured = moveLocalLudoPiece(1, pieceIndex, value);
      score += 0;
      ludoMoves += 1;
      ludoTurn += 1;
      current = ludoMoves;
      ludoCurrentRoll = null;
      if (ludoPieces.cpu.every((piece) => piece === 58)) return finishRace('The computer got every piece home first.');
      ludoCurrentSide = value === 6 || captured ? 1 : 0;
      renderLudoBoard();
      updateStats();
      if (ludoCurrentSide === 1) window.setTimeout(cpuLudoTurn, 450);
    });
  }

  function makeBlockPieces() {
    return Array.from({ length: 3 }, () => {
      const shape = blockShapes[Math.floor(Math.random() * blockShapes.length)];
      return { shape, color: blockColors[Math.floor(Math.random() * blockColors.length)] };
    });
  }

  function canPlaceBlock(shape, row, col) {
    return shape.every(([dy, dx]) => row + dy < 8 && col + dx < 8 && !blockCells[(row + dy) * 8 + col + dx]);
  }

  function renderBlockBlast() {
    categoryEl.textContent = `${selectedMode.label} · ${current} placements`;
    questionEl.textContent = 'Choose a shape, then tap where it should go.';
    feedbackEl.textContent = `${selectedMode.note} Every completed row or column earns a bonus.`;
    clearStage();
    answersEl.classList.add('blockblast-game');
    const rival = document.createElement('div');
    rival.className = 'ai-rival-score';
    rival.innerHTML = `<span>Computer rival</span><strong>${blockCpuScore} pts</strong>`;
    answersEl.appendChild(rival);
    const tray = document.createElement('div');
    tray.className = 'block-tray';
    blockPieces.forEach((piece, index) => {
      if (!piece) return;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `block-piece${blockSelected === index ? ' selected' : ''}`;
      button.setAttribute('aria-label', `Select shape ${index + 1}`);
      piece.shape.forEach(([row, col]) => {
        const dot = document.createElement('i');
        dot.style.gridRow = String(row + 1);
        dot.style.gridColumn = String(col + 1);
        dot.style.background = piece.color;
        button.appendChild(dot);
      });
      button.addEventListener('click', () => {
        blockSelected = index;
        renderBlockBlast();
      });
      tray.appendChild(button);
    });
    const board = document.createElement('div');
    board.className = 'block-board';
    blockCells.forEach((occupied, index) => {
      const cell = document.createElement('button');
      cell.type = 'button';
      cell.className = `block-cell${occupied ? ' occupied' : ''}`;
      if (occupied) cell.style.setProperty('--block-color', occupied);
      cell.setAttribute('aria-label', `Row ${Math.floor(index / 8) + 1}, column ${index % 8 + 1}`);
      cell.addEventListener('click', () => placeBlock(index));
      board.appendChild(cell);
    });
    answersEl.append(tray, board);
    if (!blockPieces.some((piece) => piece && [...Array(64).keys()].some((cell) => canPlaceBlock(piece.shape, Math.floor(cell / 8), cell % 8)))) {
      feedbackEl.textContent = 'No remaining shape fits. Round over.';
      window.setTimeout(() => { if (active) endRound('completed'); }, 500);
    }
    updateStats();
  }

  function placeBlock(index) {
    if (!active || blockSelected < 0 || !blockPieces[blockSelected]) {
      feedbackEl.textContent = 'Choose one of the three shapes first.';
      return;
    }
    const row = Math.floor(index / 8);
    const col = index % 8;
    const piece = blockPieces[blockSelected];
    if (!canPlaceBlock(piece.shape, row, col)) {
      feedbackEl.textContent = 'That shape does not fit there. Try another starting square.';
      return;
    }
    piece.shape.forEach(([dy, dx]) => { blockCells[(row + dy) * 8 + col + dx] = piece.color; });
    score += piece.shape.length * 10;
    const fullRows = Array.from({ length: 8 }, (_, r) => r).filter((r) => blockCells.slice(r * 8, r * 8 + 8).every(Boolean));
    const fullCols = Array.from({ length: 8 }, (_, c) => c).filter((c) => blockCells.filter((_, i) => i % 8 === c).every(Boolean));
    const cleared = new Set();
    fullRows.forEach((r) => Array.from({ length: 8 }, (_, c) => cleared.add(r * 8 + c)));
    fullCols.forEach((c) => Array.from({ length: 8 }, (_, r) => cleared.add(r * 8 + c)));
    cleared.forEach((cell) => { blockCells[cell] = false; });
    if (cleared.size) score += (fullRows.length + fullCols.length) * 100;
    makeCpuBlockMove();
    blockPieces[blockSelected] = null;
    blockSelected = -1;
    current += 1;
    streak = cleared.size ? streak + 1 : 0;
    if (blockPieces.every((candidate) => !candidate)) blockPieces = makeBlockPieces();
    renderBlockBlast();
    feedbackEl.textContent = cleared.size ? `Great clear! ${fullRows.length + fullCols.length} line${fullRows.length + fullCols.length === 1 ? '' : 's'} removed.` : 'Shape placed. Keep building.';
    updateStats();
  }

  function makeCpuBlockMove() {
    const choices = [];
    blockCpuPieces.forEach((piece, index) => {
      if (!piece) return;
      for (let row = 0; row < 8; row += 1) {
        for (let col = 0; col < 8; col += 1) {
          const fits = piece.shape.every(([dy, dx]) => row + dy < 8 && col + dx < 8 && !blockCpuCells[(row + dy) * 8 + col + dx]);
          if (fits) choices.push({ index, piece, row, col });
        }
      }
    });
    if (!choices.length) {
      blockCpuCells = Array(64).fill(false);
      blockCpuPieces = makeBlockPieces();
      return;
    }
    const choice = choices[Math.floor(Math.random() * choices.length)];
    choice.piece.shape.forEach(([dy, dx]) => { blockCpuCells[(choice.row + dy) * 8 + choice.col + dx] = choice.piece.color; });
    blockCpuScore += choice.piece.shape.length * 10;
    const rows = Array.from({ length: 8 }, (_, row) => row).filter((row) => blockCpuCells.slice(row * 8, row * 8 + 8).every(Boolean));
    const cols = Array.from({ length: 8 }, (_, col) => col).filter((col) => blockCpuCells.filter((_, index) => index % 8 === col).every(Boolean));
    const cleared = new Set();
    rows.forEach((row) => Array.from({ length: 8 }, (_, col) => cleared.add(row * 8 + col)));
    cols.forEach((col) => Array.from({ length: 8 }, (_, row) => cleared.add(row * 8 + col)));
    cleared.forEach((cell) => { blockCpuCells[cell] = false; });
    blockCpuScore += (rows.length + cols.length) * 100;
    blockCpuPieces[choice.index] = null;
    if (blockCpuPieces.every((piece) => !piece)) blockCpuPieces = makeBlockPieces();
  }

  function finishRace(message, playerWon = false) {
    if (!active) return;
    if (selectedGame === 'snakes_ladders') streak = playerWon ? 1 : 0;
    score += playerWon ? 100 : 0;
    current = total;
    categoryEl.textContent = 'Round complete';
    questionEl.textContent = message;
    feedbackEl.textContent = `Final score: ${score} points. Saving your result…`;
    clearStage();
    submitScore('completed');
  }

  function csrfHeaders() {
    return { 'Content-Type': 'application/json', 'X-CSRFToken': decodeURIComponent(getCookie('csrftoken')) };
  }

  async function createOnlineRoom() {
    if (!(await ensureRegisteredPlayer())) return;
    roomStatusEl.textContent = 'Creating your room…';
    try {
      const response = await fetch(gameRoot.dataset.roomCreateUrl, {
        method: 'POST', credentials: 'same-origin', headers: csrfHeaders(),
        body: JSON.stringify({ game: selectedGame, player_name: playerName.value.trim(), player_email: playerEmail.value.trim().toLowerCase() }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Could not create a room.');
      onlineRoom = { code: data.code, token: data.player_token, side: data.side, game: data.game, shareUrl: data.share_url };
      roomCodeInput.value = data.code;
      copyRoomButton.hidden = false;
      localStorage.setItem(roomStorageKey, JSON.stringify(onlineRoom));
      applyOnlineRoomState(data, true);
      startOnlinePolling();
    } catch (error) {
      roomStatusEl.textContent = error.message || 'Could not create a room.';
    }
  }

  async function joinOnlineRoom() {
    const code = roomCodeInput.value.trim().toUpperCase();
    if (!code) {
      roomStatusEl.textContent = 'Enter the room code your friend shared.';
      roomCodeInput.focus();
      return;
    }
    if (!(await ensureRegisteredPlayer())) return;
    roomStatusEl.textContent = 'Joining room…';
    try {
      const response = await fetch(gameRoot.dataset.roomJoinUrl, {
        method: 'POST', credentials: 'same-origin', headers: csrfHeaders(),
        body: JSON.stringify({ code, player_name: playerName.value.trim(), player_email: playerEmail.value.trim().toLowerCase() }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Could not join that room.');
      onlineRoom = { code: data.code, token: data.player_token, side: data.side, game: data.game };
      setSelectedGame(data.game);
      playMode = 'online';
      gameModesEl.hidden = false;
      onlineControlsEl.hidden = false;
      startButton.hidden = true;
      modeButtons.forEach((button) => button.classList.toggle('active', button.dataset.gameMode === 'online'));
      onlineRoom = { code: data.code, token: data.player_token, side: data.side, game: data.game };
      localStorage.setItem(roomStorageKey, JSON.stringify(onlineRoom));
      roomCodeInput.value = data.code;
      copyRoomButton.hidden = true;
      applyOnlineRoomState(data, true);
      startOnlinePolling();
    } catch (error) {
      roomStatusEl.textContent = error.message || 'Could not join that room.';
    }
  }

  function stopOnlinePolling() {
    window.clearInterval(onlinePollTimer);
    onlinePollTimer = null;
    onlineRevision = -1;
  }

  function startOnlinePolling() {
    stopOnlinePolling();
    onlineSnakeTurnSeen = -1;
    onlineSnakeAnimating = false;
    pollOnlineRoom();
    onlinePollTimer = window.setInterval(pollOnlineRoom, 1100);
  }

  async function pollOnlineRoom() {
    if (!onlineRoom) return;
    try {
      const url = gameRoot.dataset.roomStateUrlPrefix.replace('ROOMCODE', encodeURIComponent(onlineRoom.code));
      const response = await fetch(url, { credentials: 'same-origin', headers: { 'X-Game-Token': onlineRoom.token } });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Lost connection to the room.');
      applyOnlineRoomState(data);
    } catch (error) {
      roomStatusEl.textContent = error.message || 'Reconnecting to your game…';
    }
  }

  async function sendOnlineAction(action) {
    if (!onlineRoom) return;
    const url = gameRoot.dataset.roomActionUrlPrefix.replace('ROOMCODE', encodeURIComponent(onlineRoom.code));
    try {
      const response = await fetch(url, {
        method: 'POST', credentials: 'same-origin', headers: { ...csrfHeaders(), 'X-Game-Token': onlineRoom.token },
        body: JSON.stringify(action),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'That move could not be made.');
      applyOnlineRoomState(data, true);
    } catch (error) {
      roomStatusEl.textContent = error.message || 'That move could not be made.';
    }
  }

  function applyOnlineRoomState(data, force = false) {
    if (!onlineRoom || data.code !== onlineRoom.code) return;
    onlineRoom.side = data.side;
    onlineRoom.game = data.game;
    onlineRoom.status = data.status;
    onlineRoom.state = data.state;
    if (data.revision === onlineRevision && !force) return;
    onlineRevision = data.revision;
    const waiting = data.status === 'waiting';
    roomStatusEl.textContent = waiting
      ? `Room ${data.code} is ready. Share the code or invite link with a friend.`
      : data.status === 'finished'
        ? (data.state.winner === null ? `Room ${data.code}: the match ended in a tie.` : `${data.state.winner === data.side ? 'You won' : `${data.opponent} won`} · room ${data.code}`)
        : `Room ${data.code} · You: ${data.you} · Opponent: ${data.opponent}`;
    if (data.status === 'waiting') {
      categoryEl.textContent = 'Waiting for a friend';
      questionEl.textContent = 'Share the room code to start the match.';
      feedbackEl.textContent = `Room code: ${data.code}`;
      clearStage();
      return;
    }
    if (data.status === 'finished') {
      categoryEl.textContent = 'Match complete';
      questionEl.textContent = data.state.winner === null ? 'It is a tie!' : (data.state.winner === data.side ? 'You win!' : `${data.opponent} wins!`);
      feedbackEl.textContent = `Final score: ${data.state.scores?.[data.side] || 0} points.`;
      clearStage();
      stopOnlinePolling();
      return;
    }
    if (data.game === 'snakes_ladders') renderOnlineSnakes(data);
    else if (data.game === 'ludo') renderOnlineLudo(data);
    else if (data.game === 'block_blast') renderOnlineBlockBlast(data);
  }

  function buildOnlineSnakesBoard(state) {
    const board = document.createElement('div');
    board.className = 'snakes-board';
    board.setAttribute('aria-label', 'Snakes and Ladders board from square 1 to square 100');
    for (let row = 9; row >= 0; row -= 1) {
      const values = Array.from({ length: 10 }, (_, col) => row % 2 === 0 ? row * 10 + col + 1 : row * 10 + 10 - col);
      values.forEach((number) => {
        const cell = document.createElement('div');
        cell.className = `snakes-cell${snakeJumps[number] ? (snakeJumps[number] > number ? ' ladder' : ' snake') : ''}`;
        cell.innerHTML = `<span>${number}</span>`;
        if (snakeJumps[number]) {
          const isLadder = snakeJumps[number] > number;
          cell.title = `${isLadder ? 'Ladder' : 'Snake'} on square ${number}, moves to ${snakeJumps[number]}`;
          cell.insertAdjacentHTML('beforeend', `<small>${isLadder ? '🪜' : '🐍'} ${snakeJumps[number]}</small>`);
        }
        state.positions.forEach((position, side) => {
          if (position === number) cell.insertAdjacentHTML('beforeend', `<b class="race-token ${side === 0 ? 'player-token' : 'cpu-token'}">${side === 0 ? 'P1' : 'P2'}</b>`);
        });
        board.appendChild(cell);
      });
    }
    appendSnakesOverlay(board);
    return board;
  }

  function renderOnlineSnakes(data) {
    const state = data.state;
    const myTurn = state.turn === data.side;
    const newRoll = state.die !== null && state.turn_count > onlineSnakeTurnSeen;
    if (newRoll) {
      onlineSnakeTurnSeen = state.turn_count;
      onlineSnakeAnimating = true;
    }
    categoryEl.textContent = myTurn ? 'Your turn' : `${data.opponent} is rolling`;
    questionEl.textContent = 'Race your friend to square 100.';
    feedbackEl.textContent = state.die ? `Last roll: ${state.die}. ${myTurn ? 'Roll when you are ready.' : 'Waiting for your friend.'}` : 'Take turns rolling. First to square 100 wins.';
    score = state.positions[data.side] * 10;
    streak = state.winner === data.side ? 1 : 0;
    current = state.turn_count;
    total = 24;
    clearStage();
    answersEl.classList.add('snakes-game');
    const players = document.createElement('div');
    players.className = 'snakes-players';
    players.append(
      createSnakesPlayerCard('You', 'Your square', state.positions[data.side], 'player-token'),
      createSnakesPlayerCard('Friend', data.opponent, state.positions[1 - data.side], 'cpu-token'),
    );
    answersEl.appendChild(players);
    answersEl.appendChild(buildOnlineSnakesBoard(state));
    const guide = document.createElement('p');
    guide.className = 'snakes-guide';
    guide.innerHTML = '<span>🪜 Ladder sends you up</span><span>🐍 Snake slides you down</span>';
    answersEl.appendChild(guide);
    const actions = document.createElement('div');
    actions.className = 'board-actions';
    const die = document.createElement('div');
    die.className = 'board-die';
    setDieFace(die, state.die);
    const roll = document.createElement('button');
    roll.type = 'button';
    roll.className = 'btn btn-gold snakes-roll-button';
    roll.textContent = onlineSnakeAnimating ? 'Dice rolling…' : myTurn ? 'Roll dice' : 'Waiting for your friend…';
    roll.disabled = !myTurn || onlineSnakeAnimating;
    roll.addEventListener('click', async () => {
      if (!myTurn || onlineSnakeAnimating || roll.disabled) return;
      roll.disabled = true;
      roll.textContent = 'Sending roll…';
      await sendOnlineAction({ action: 'roll' });
      if (roll.isConnected && !onlineSnakeAnimating) {
        roll.disabled = false;
        roll.textContent = 'Roll dice';
      }
    });
    actions.append(die, roll);
    answersEl.appendChild(actions);
    updateStats();
    if (newRoll) {
      const renderedRevision = data.revision;
      animateDie(die, state.die, 900).then(() => {
        if (onlineRevision !== renderedRevision) return;
        onlineSnakeAnimating = false;
        renderOnlineSnakes(data);
      });
    }
  }

  function renderOnlineLudo(data) {
    const state = data.state;
    const side = data.side;
    const myTurn = state.turn === side;
    categoryEl.textContent = myTurn ? 'Your turn' : `${data.opponent} is moving`;
    questionEl.textContent = 'Race four pieces home. Safe squares protect your pieces.';
    feedbackEl.textContent = state.die !== null && myTurn ? `You rolled ${state.die}. Choose a highlighted piece.` : 'Roll a six to leave base; landing on a rival sends them home.';
    score = state.scores[side];
    streak = state.pieces[side].filter((piece) => piece === 58).length;
    current = state.moves;
    total = 24;
    clearStage();
    answersEl.classList.add('ludo-game');
    const piecesBySide = [...state.pieces, [-1, -1, -1, -1], [-1, -1, -1, -1]];
    const legalMoves = myTurn && state.die !== null ? (state.legal_moves || []) : [];
    answersEl.appendChild(createLudoBoard(piecesBySide, myTurn ? side : -1, legalMoves, (pieceIndex) => sendOnlineAction({ action: 'move', piece: pieceIndex })));
    const actions = document.createElement('div');
    actions.className = 'board-actions ludo-controls';
    const die = document.createElement('div');
    die.className = 'board-die';
    setDieFace(die, state.die);
    actions.appendChild(die);
    if (myTurn && state.die === null) {
      const roll = document.createElement('button');
      roll.type = 'button';
      roll.className = 'btn btn-gold ludo-roll-button';
      roll.textContent = 'Roll the die';
      roll.addEventListener('click', () => sendOnlineAction({ action: 'roll' }));
      actions.appendChild(roll);
    } else if (myTurn && state.die !== null) {
      actions.insertAdjacentHTML('beforeend', '<strong class="ludo-turn-prompt">Tap a glowing token to move it</strong>');
    } else {
      actions.insertAdjacentHTML('beforeend', '<strong class="ludo-turn-prompt">Waiting for your opponent’s turn</strong>');
    }
    answersEl.appendChild(actions);
    updateStats();
  }

  function renderOnlineBlockBlast(data) {
    const state = data.state;
    const side = data.side;
    score = state.scores[side];
    streak = 0;
    current = state.moves;
    total = 30;
    categoryEl.textContent = `Live score race · ${data.opponent}: ${state.scores[1 - side]}`;
    questionEl.textContent = 'Clear rows and columns. Play until neither board has a move.';
    feedbackEl.textContent = state.blocked?.[side]
      ? `Your board is locked. You: ${state.scores[side]} · ${data.opponent}: ${state.scores[1 - side]}`
      : `Your score: ${state.scores[side]} · ${data.opponent}: ${state.scores[1 - side]}`;
    clearStage();
    answersEl.classList.add('blockblast-game');
    const pieceTray = document.createElement('div');
    pieceTray.className = 'block-tray';
    state.pieces[side].forEach((shapeId, pieceIndex) => {
      const shape = blockShapes[shapeId];
      const button = document.createElement('button');
      button.type = 'button';
      button.className = `block-piece${onlineBlockSelected === pieceIndex ? ' selected' : ''}`;
      button.disabled = Boolean(state.blocked?.[side]);
      shape.forEach(([row, col]) => {
        const dot = document.createElement('i');
        dot.style.gridRow = String(row + 1);
        dot.style.gridColumn = String(col + 1);
        dot.style.background = side === 0 ? '#e6bd63' : '#6fc9de';
        button.appendChild(dot);
      });
      button.addEventListener('click', () => {
        onlineBlockSelected = pieceIndex;
        renderOnlineBlockBlast(data);
      });
      pieceTray.appendChild(button);
    });
    const boards = document.createElement('div');
    boards.className = 'online-block-boards';
    [side, 1 - side].forEach((playerSide) => {
      const card = document.createElement('div');
      card.className = 'online-block-card';
      const title = document.createElement('strong');
      title.textContent = playerSide === side ? `You · ${state.scores[playerSide]}` : `${data.opponent} · ${state.scores[playerSide]}`;
      card.appendChild(title);
      const board = document.createElement('div');
      board.className = 'block-board online-block-board';
      state.boards[playerSide].forEach((occupied, index) => {
        const cell = document.createElement('button');
        cell.type = 'button';
        cell.className = `block-cell${occupied ? ' occupied' : ''}`;
        cell.disabled = playerSide === side && Boolean(state.blocked?.[side]);
        if (occupied) cell.style.setProperty('--block-color', playerSide === 0 ? '#e6bd63' : '#6fc9de');
        if (playerSide === side) {
          cell.addEventListener('click', () => {
            if (onlineBlockSelected < 0) {
              feedbackEl.textContent = 'Choose one of your three shapes first.';
              return;
            }
            sendOnlineAction({ action: 'place', piece: onlineBlockSelected, row: Math.floor(index / 8), col: index % 8 });
            onlineBlockSelected = -1;
          });
        } else {
          cell.disabled = true;
        }
        board.appendChild(cell);
      });
      card.appendChild(board);
      boards.appendChild(card);
    });
    answersEl.append(pieceTray, boards);
    updateStats();
  }

  async function copyRoomInvite() {
    if (!onlineRoom?.shareUrl) return;
    try {
      await navigator.clipboard.writeText(onlineRoom.shareUrl);
      roomStatusEl.textContent = `Invite link copied. Room code: ${onlineRoom.code}`;
    } catch (error) {
      roomCodeInput.value = onlineRoom.code;
      roomCodeInput.select();
      roomStatusEl.textContent = `Copy and share room code ${onlineRoom.code}.`;
    }
  }

  async function lookupRegisteredPlayer() {
    const email = playerEmail.value.trim().toLowerCase();
    if (!email) {
      verifiedPlayerEmail = '';
      verifiedPlayerName = '';
      playerStatusEl.textContent = 'Enter the email used when you registered.';
      return false;
    }
    playerStatusEl.textContent = 'Checking your registration…';
    try {
      const response = await fetch(gameRoot.dataset.playerLookupUrl, {
        method: 'POST', credentials: 'same-origin', headers: csrfHeaders(),
        body: JSON.stringify({ player_email: email }),
      });
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'We could not verify that registration.');
      verifiedPlayerEmail = email;
      verifiedPlayerName = data.name;
      playerName.value = data.name;
      playerStatusEl.textContent = `Registration found. Welcome, ${data.name}.`;
      localStorage.setItem(playerStorageKey, JSON.stringify({ email, name: data.name }));
      return true;
    } catch (error) {
      verifiedPlayerEmail = '';
      verifiedPlayerName = '';
      playerStatusEl.textContent = error.message || 'Register on the Join page before playing.';
      return false;
    }
  }

  async function ensureRegisteredPlayer() {
    const email = playerEmail.value.trim().toLowerCase();
    if (!email) {
      playerStatusEl.textContent = 'Enter your registered email before playing.';
      playerEmail.focus();
      return false;
    }
    if (verifiedPlayerEmail !== email) return lookupRegisteredPlayer();
    if (playerName.value.trim().replace(/\s+/g, ' ').toLowerCase() !== verifiedPlayerName.replace(/\s+/g, ' ').toLowerCase()) {
      playerStatusEl.textContent = `Use your registered name: ${verifiedPlayerName}.`;
      playerName.value = verifiedPlayerName;
      return false;
    }
    return true;
  }

  gameCards.forEach((card) => {
    card.addEventListener('click', () => setSelectedGame(card.dataset.gameSelect));
  });

  modeButtons.forEach((button) => button.addEventListener('click', () => setPlayMode(button.dataset.gameMode)));
  createRoomButton.addEventListener('click', createOnlineRoom);
  joinRoomButton.addEventListener('click', joinOnlineRoom);
  copyRoomButton.addEventListener('click', copyRoomInvite);

  startButton.addEventListener('click', async () => {
    if (await ensureRegisteredPlayer()) startRound();
  });
  playerEmail.addEventListener('blur', lookupRegisteredPlayer);
  playerEmail.addEventListener('input', () => {
    if (playerEmail.value.trim().toLowerCase() !== verifiedPlayerEmail) {
      verifiedPlayerEmail = '';
      verifiedPlayerName = '';
      playerStatusEl.textContent = 'We’ll check this email against your Campus Pulse registration.';
    }
  });
  if (submitButton) submitButton.addEventListener('click', () => endRound('manual_submit'));
  window.addEventListener('pagehide', autoSubmitForLeaving);
  window.addEventListener('beforeunload', autoSubmitForLeaving);

  const pageUrl = new URL(window.location.href);
  const requestedGame = pageUrl.searchParams.get('game');
  let savedRoom = null;
  try {
    savedRoom = JSON.parse(localStorage.getItem(roomStorageKey) || 'null');
  } catch (error) {
    localStorage.removeItem(roomStorageKey);
  }
  const roomFromLink = pageUrl.searchParams.get('room')?.toUpperCase();
  const initialGame = games[requestedGame] ? requestedGame : (games[savedRoom?.game] ? savedRoom.game : selectedGame);
  try {
    const savedPlayer = JSON.parse(localStorage.getItem(playerStorageKey) || 'null');
    if (savedPlayer?.email && savedPlayer?.name) {
      playerEmail.value = savedPlayer.email;
      playerName.value = savedPlayer.name;
      playerStatusEl.textContent = 'Saved registered profile. We’ll verify it when you start.';
    }
  } catch (error) {
    localStorage.removeItem(playerStorageKey);
  }
  setSelectedGame(initialGame);
  if (savedRoom?.code && savedRoom?.token && savedRoom.game === selectedGame && (!roomFromLink || roomFromLink === savedRoom.code)) {
    onlineRoom = savedRoom;
    roomCodeInput.value = savedRoom.code;
    setPlayMode('online');
    copyRoomButton.hidden = !savedRoom.shareUrl;
    startOnlinePolling();
  }
  renderLeaderboard(null, true);
}
