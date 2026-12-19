"""Optional, private course marks on the existing Poker Study Desk."""
from hashlib import sha256
from html import escape
import json

import poker_beginner_path
import poker_checkpoint
import poker_course
import poker_final_hands
import poker_practice


ROUTE = '/poker/study/'
CSS = 'assets/poker-progress.css'
SCRIPT = 'assets/poker-progress.js'
FORMAT = 'nolan-kido-poker-progress'
VERSION = 1
COURSE = 'poker-foundations'
STORAGE_KEY = 'nolan-kido:poker-foundations:progress:v1'
MAX_BYTES = 8192
HAND_B_ID = 'checkpoint-hand-b'
HAND_B_URL = poker_final_hands.ROUTE + '#course-hand-b'
# Progress revisions mapped to the commits containing their Study Desk configurations.
COMPATIBLE_REVISIONS = {
    '0e4001fd1c7456e3d6954c8300888c0cb164197f9bb263ffc31226812e7c6828': 'd77c48f0839f49a89cf829ce17740d7d847aaf68',
    'ec37e7701ef523b785e4411b13cab50235674b90bd54255117b0f381ee06c440': '3833db8fd84363bd27cd7d749c8a90a887cbaf51',
    'b3ca69c3b303fa154ef1c699caa35c1d279887d9ef1496c5a9b619dabde7c76c': 'ef0b12579b05297d495e37acadf29445228254a6',
    '800e6e4efddc74ca9d1a5b35e64e51ce3b99b4682abbf47222a304956266d31b': '85843c98cdace929ec383ff842dd2a02706687a0',
    '93ce9518282713365b4c91e0af0469fa0e6c397b40be1506006f0acbd88b95fe': 'ab5a02eb93e5de972cca16f26c3338910327dfdc',
    '1a0d2903e1e343f983ab3681321599cefcf66c6532c8ae3ac046924b67b885c5': 'c9d507657bd33fc7fbafcb9e310a726eda4718fe',
    '4337b61629feedb32a336823090d22ab1e690b1566b9cc9f165f79997a50d964': '05a9e38c31f584e4e228e33289c2b6dcb419599b',
    'b90fd016d8d8be1a4f7f8f1ebe7ef51385c505a3a1db887f47e08730a8259e2b': '54c71d556d27fb0a1c8212e9081691954377089d',
    'b4591efca0c59159a3d96b042f8a6ed282bc899c0b75282d32828f1ad2b4bace': '056a0ea96f19c0ec0d0333409beab86039773469',
    '16cee28b8eb1c128079858cdd4435635c6989323e7bf8d9f36a1f85fbb93983e': '583b568418558ca64c62e252a9cec71aafbed04a',
    '277aa6910e5fae53806661990ec904e8a00f1d68361f97c35ced94385b430819': '870930ef38cbbfd5b390154e16a7c7d68d424c40',
    'b07434d6b3802a63b37097a6474b381191e4a1f0d86f479b2a43cce65963b12b': '80c6c4b591183755bcdc573487f72782c9b33094',
    '015c0e983410f4deb82b6d48d4b1b0081eaf4753f5c729b3cc3e95c20dd3b065': '7135616b587631ce3f39eb6cbdfe85c588b9540e',
    '4b4a9543a67f2db90a522b99420cd4b290e3b0b2ccd754e401b0cc3db43bbcc0': '29edc907052141e115c62f09fe2d8bc0441cd940',
    'f5d48b1a153ad3de03cb886d207faf8ffca86f32dc420bc7fdce02e7a3ed16fe': 'd2ab0a926cfb627ecbb61a7593abe791e872b3db',
    'c259312d45a7fbf0526a2483662ec30ac880456712a6d829221ac0e647195cc1': 'a2b9ba9d7252a073f429c845b321e844d49ed953',
    '636068642085a35e00cb71f585fdbf462c6da05aa608e9a344f5ea39b16478a7': 'c5f5d6c0ddc69972da463adc25a4b6d9f0afbfe3',
    'a4aa1ac1c73448d8c4e53995d1845acc0070609e628b8c7a7e431c3ab593def5': 'f71c7598d3849d1dceaf43a82e6af598a2c824fc',
    'f251c5474a2a869aa3970213b3072487c17fca6f135659d14d89600453101df8': '031d212861066c7292045cc5c0814d8fb49266a9',
    '7067bae53fd6ef2632af2bc9b01025bcd2f8a3e23f7cc534263fa43627d624d6': 'c1dc935376edd7e26cc02beb9c3cc54ca3092d86',
    '27bbbade3373274ae733a695faa775677847aa92c04d759052ad11fa34734103': '7e8b6a7dce91beedda1b29b77ad45898e095b13b',
    '2cffd122bdd6bf436c25de0c17b09faf40df0ec92de641ef0d2ae5897468fe28': '5a97e3e82772572060692727355d8838b2078e9e',
    'b6e21928830b36c80bcd0b56f7648b153b0e4aa4b9c93108ed9dd44fc8da0469': '590271457821b47fc305f6f5f3164c289f47c301',
    '23f74ac7eb6bda3d31503b947d6b9072a2eaeb6aa77af94ba322e337134522eb': 'd77e9be6dd02331582b2ce0f758e8d0564135036',
    '6f22956442abdf186bf7c17554d44a163947d7816d807c49313e932fc873cc1c': '116a1bdf754b94c873b01f1df2ac5465c449c808',
    'ea3dc18b5804d430973ebbe4f1bfcbf0e19760b4c7729187e7b632d2b2b68d7b': '9c78b045b0a03d453c0f145e3fcd26c439aae084',
    'a19479a16265cb2d4071a9aec53aad911c6048e2a7f294c1ebbd0aad8bed16a0': '32506731e4d818e135fd5d57ae44d7b32fbc33ca',
    '43ffb49b8a17abcd28eeb5699a4314d5a759536ec33f1c1c6bc0e8ceb715dfd4': '6fdd18e5e45c105e25904e36c3314b57df2ba1b7',
    '5b3ec3551e04cf1e80d857332ba5b3c84111c2600f9c361e94b7dc1d12ad4e65': 'd736efcef184735c1efb4614ae478e8491b5af0a',
    '4854cd54dea83fe5283bea93fb822e6b37b996324a4f0209c3d0f74cde842c95': '81ca11158f344f9245fdd27a0510493f8af2cd80',
    '804b6e90426ca501ddbeff48906adb3897a401ae5a1b653995e534c8ba79336a': '860c02fc864324748cefde32855cdf9b94daae38',
    'c7c36b545a0dba89379f047d17a206e9b91f5ff7bc29fc7ffa80da099611fb62': '76b77bdbf4a776b53cefe555a7a8eef7bd2731cb',
    'd775f457c401829cffb6b78dc4e88372abc1ad6a35bcaed8e5c13aa280ff6ecb': '5a8348e5b3320e5da2c26dbdb4d0ba005ea49686',
    'a3d752ced31e5c898b896b3efe997295729ad9e2a5185900c4fa34d95d45d5fa': '6c415104880e29e81be43523533b206bb3e01767',
    '42f442bc694bf6b3c1020a021194c7a153a37483b52f08d268f9c966fb483cba': '260dac4cfd12eb73e696540e004ca5b7f69cfabc',
    '9c5618cd9d68f7302211eef8e21ae612962aaec3616717201733f522da92da17': '3447e5c87118fae1848e29221864eee65c057f47',
    '1993a21b390a51bba7e2b4241bcf7420a65cf1abdf4169579b565a344feeb369': '7f911a344b6751266dd524ce067a446c980cb5a2',
    '4c6ee2637e8201f32d9ccfe141860584e79fb7f52a5ed340c16f74313870a47d': 'e9edcecc06b2ad70a8b126076df8a3bef20e79c4',
    'bdef2eb616fc06cc2830468c942772fdb8050ab50ae355127ad6c34b7d24bec6': '55979efe47a88c19af51a4659a28d4b0f554dd39',
    '29f80a1eec00b99920ebbf12fb06d365e2674a44267ecdb9860588289b62146c': '47bc95c20bbc4d357319053b7c1c432f8412fed5',
    '2bc6c15a668b93a4831e4dc2c887de580294a6fce5c8cdc0b415a5adb79eff2c': 'b0ca75a5163c83f9535da22519693aff5dfca407',
    'f37939bca640efa375db120b654525ada829f9b2c0c49eba08a34886b2670ccf': '1e5bd6a37bc896f6437452389bc337a0286293c9',
    '4c10507968fc3a2bbdf913d5e6b126b7496f0062833a3fb65e30b3474911f3ed': '89288bccfc0396bd7d2e8100ba77cace5cf39888',
    '5a5ef9843741c750736ee23f42b07c36731d8a1baedb14d7bb9a6af38e6ba0da': '305049e6c2873dd300f4e4c47aa47ea49601bea2',
    '17b46eade034691e151c2abdc6c29354f0d6e770549e46746e86f3f797e7d83d': '4c4fb1cc42ca7d4ca9ac98e25613a227c83a2ce1',
    '67e3293b14bcf23d0607a3c336071925eb5fb024c22e65596cc788f84f634b9f': '2d3cfd4faf63140aeeb70ef707445be4d74d8e9d',
    'acf505084919691caf61f23d6e632b17c56c3eba10d9366cf177eeaa7f5eabb9': '688ab6480af85500777f619fadfd03c885db4495',
    'b451a01c4821b9348f524d5e890ad9190371d90d1e0a38e79bd9ba17be575a12': '2601522f2bcaf2778880dfc54a9b69e511768be6',
    '830d9c38e82c869e3afe64848d1b1ec501277afe212fde457b001ed4f3c1d3d4': '4ddc6bed083bbd30be08e84a042c5ffa0de3cdde',
}
STATES = (
    ('not-started', 'Not started'),
    ('working', 'Working on it'),
    ('practiced', 'Practiced'),
    ('revisit', 'Revisit'),
)


def config(root):
    """Bind marks to the canonical route and the instructional material it uses."""
    course = poker_course.load(root)
    practice = poker_practice.load(root)
    material = {'beginner-practice.json': practice}
    for name in ['beginner-course.json', 'course-lessons.json', 'final-hands.json']:
        material[name] = json.loads((root / '_source/poker' / name).read_text(encoding='utf-8'))
    for name in [r['slug'] + '.html' for r in course['lessons']] + ['beginner-checkpoint.html', 'beginner-learning-path.html']:
        material[name] = (root / '_source/poker' / name).read_text(encoding='utf-8')
    for path in ['_scripts/poker_course.py', '_scripts/poker_lessons.py', '_scripts/poker_final_hands.py']:
        material[path] = (root / path).read_text(encoding='utf-8')
    revision = sha256(json.dumps(material, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()
    lessons = [
        {'id': lesson['slug'], 'title': lesson['title'], 'goal': lesson['goal'],
         'read': '/poker/' + lesson['slug'] + '/#course-first-pass-title',
         'practice': lesson['practice']}
        for lesson in course['lessons']
    ]
    destinations = []
    for number, lesson in enumerate(lessons, 1):
        destinations.extend([
            {'id': 'read:' + lesson['id'], 'label': f'Read lesson {number}: ' + lesson['title'], 'href': lesson['read']},
            {'id': 'practice:' + lesson['id'], 'label': f'Practice lesson {number}: ' + lesson['title'], 'href': lesson['practice']},
        ])
    destinations.extend([
        {'id': 'foundations', 'label': 'Open the Poker Foundations course map', 'href': poker_course.ROUTE},
        {'id': 'checkpoint', 'label': 'Try the beginner checkpoint', 'href': '/poker/beginner-checkpoint/'},
        {'id': 'checkpoint-hand-a', 'label': 'Start Hand A', 'href': poker_final_hands.ROUTE + '#course-hand'},
        {'id': HAND_B_ID, 'label': 'Try checkpoint Hand B', 'href': HAND_B_URL},
    ])
    destinations.extend(
        {'id': 'river:' + href.split('#', 1)[1], 'label': label, 'href': href}
        for label, href in (*poker_course.RIVER_PRACTICE, poker_beginner_path.RIVER_SELF_CHECK,
                            poker_course.RIVER_RETRY)
    )
    destinations.extend(
        {'id': 'question:' + case['id'], 'label': 'Practice “' + case['title'] + '”',
         'href': poker_practice.ROUTE + '#exercise-' + case['id']}
        for unit in practice['units'] for case in unit['cases']
    )
    for lesson in lessons:
        _, label = poker_checkpoint.REPAIR_RETURNS[f'/poker/{lesson["id"]}/']
        destinations.append({'id': 'retry:' + label, 'label': 'Checkpoint retry for “' + lesson['title'] + '”',
                             'href': poker_checkpoint.retry_url(label)})
    destinations.extend(
        {'id': f'hand-{hand}:{street}', 'label': f'Hand {hand.upper()} {street} decision',
         'href': poker_checkpoint.hand_street_url(hand, street)}
        for hand in poker_checkpoint.HAND_IDS for street in poker_checkpoint.HAND_STREETS
    )
    return {'format': FORMAT, 'version': VERSION, 'course': COURSE, 'revision': revision,
            'compatibleRevisions': list(COMPATIBLE_REVISIONS),
            'storageKey': STORAGE_KEY, 'maxBytes': MAX_BYTES,
            'states': [{'id': value, 'label': label} for value, label in STATES],
            'lessons': lessons, 'destinations': destinations, 'defaultNext': destinations[0]['id']}


def new_tab_link(href, label, extra=''):
    return (f'<a href="{escape(href, quote=True)}" target="_blank" rel="noopener"'
            f' aria-label="{escape(label + " (opens in a new tab)", quote=True)}"{extra}>{escape(label)}</a>')


def render(root):
    data = config(root)
    options = ''.join(f'<option value="{value}">{escape(label)}</option>' for value, label in STATES)
    rows = []
    for number, lesson in enumerate(data['lessons'], 1):
        ident = lesson['id']
        rows.append(
            '<li class="progress-lesson">'
            f'<h3 id="progress-title-{ident}">{number}. {escape(lesson["title"])}</h3>'
            '<div class="progress-pause">'
            '<p class="small-copy">To return later, bookmark the “Read lesson” link below.</p>'
            '<div class="progress-state-control" data-progress-enhanced hidden>'
            f'<p class="small-copy" id="pause-note-{ident}" data-pause-note tabindex="-1"></p>'
            f'<button type="button" value="read:{ident}" data-save-lesson hidden aria-describedby="pause-note-{ident}">Save Lesson {number} on this device</button>'
            f'<button type="button" value="read:{ident}" data-progress-next aria-describedby="progress-title-{ident}">Choose Lesson {number} as my next task</button></div>'
            '</div>'
            f'<p class="small-copy">{escape(lesson["goal"])}</p>'
            '<p class="progress-lesson-links">'
            + new_tab_link(lesson['read'], 'Read lesson', f' data-progress-read="{ident}" aria-describedby="progress-title-{ident}"') + ' '
            + new_tab_link(lesson['practice'], 'Practice', f' data-progress-practice="{ident}" aria-describedby="progress-title-{ident}"')
            + '</p>'
            f'<div class="progress-state-control" data-progress-enhanced hidden><label for="progress-status-{ident}">Your note for lesson {number}</label>'
            f'<select id="progress-status-{ident}" data-progress-lesson="{ident}">{options}</select>'
            '</div>'
            f'<p class="progress-state-print" id="progress-print-{ident}">Your note: Not started</p></li>'
        )
    next_choices, exercise_plans = [], []
    exercise_groups = {'river': 'River practice', 'question': 'Practice room questions',
                       'retry': 'Checkpoint retries'}
    exercise_groups.update((f'hand-{hand}', f'Hand {hand.upper()} decisions') for hand in poker_checkpoint.HAND_IDS)
    exercise_choices = {kind: [] for kind in exercise_groups}
    visits = {href: (number, label, minutes) for number, (label, _, minutes, href)
              in enumerate(poker_course.study_visits(), 1) if number > 1}
    for item in data['destinations']:
        ident = escape(item['id'], quote=True)
        option = f'<option value="{ident}">{escape(item["label"])}</option>'
        kind, _, case_id = item['id'].partition(':')
        visit = visits.get(item['href'])
        if kind in exercise_choices:
            exercise_choices[kind].append(option)
        else:
            next_choices.append(option)
            if not visit:
                continue
        intro = ''
        if visit:
            number, label, minutes = visit
            plan = f'plan-visit-{number}'
            intro = (f'<p><strong>Visit {number} · {escape(label)} · {minutes} min</strong></p>'
                     '<p>Bookmark the starting link below or open it now.</p>')
        elif kind == 'river':
            plan = poker_course.river_plan_anchor(item['href'])
        elif kind == 'retry':
            plan = poker_checkpoint.retry_plan_anchor(case_id)
        elif kind.startswith('hand-'):
            plan = poker_checkpoint.hand_plan_anchor(kind.removeprefix('hand-'), case_id)
        else:
            plan = poker_practice.plan_anchor(case_id)
        plan = escape(plan, quote=True)
        exercise = new_tab_link(item['href'], item['label'], f' id="{plan}-exercise"')
        persistence = ('<p class="small-copy" data-progress-enhanced hidden>Use device saving or download a progress file '
                       'to keep your choice for a later visit.</p>') if kind != 'river' else ''
        panel_class = 'progress-river-plan' if kind == 'river' else 'progress-question-plan'
        exercise_plans.append(
            f'<div class="{panel_class}" id="{plan}">{intro}<p>{exercise}</p>'
            '<p class="progress-state-control" data-progress-enhanced hidden>'
            f'<button type="button" value="{ident}" data-progress-next aria-describedby="{plan}-exercise">'
            'Choose as my next task</button></p>' + persistence + '</div>'
        )
    next_options = ''.join(next_choices) + ''.join(
        f'<optgroup label="{label}">' + ''.join(exercise_choices[kind]) + '</optgroup>'
        for kind, label in exercise_groups.items()
    )
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
    first = data['destinations'][0]
    return (
        '<section class="section folio-row progress-companion" id="course-progress" aria-labelledby="progress-heading">'
        '<div class="section-meta"><p class="section-label">Resume / Practice / Keep</p></div><div class="section-content">'
        '<h2 class="section-title" id="progress-heading">Your next Poker Foundations task.</h2>'
        '<p>Keep a place in the six lessons and choose what to revisit. These marks are your own notes, not a skill score. Reading a page or answering an exercise does not change them.</p>'
        '<p class="small-copy">Lesson and practice links open in a new tab so this desk stays open. Use these tools before or after play.</p>'
        '<div class="progress-next">' + ''.join(exercise_plans) +
        '<div id="progress-next-field" data-progress-enhanced hidden><label for="progress-next">Where do you want to pick up next time?</label>'
        f'<select id="progress-next">{next_options}</select></div>'
        '<p class="resume-choice"><span id="progress-return-note" class="small-copy" data-progress-enhanced hidden></span>' + new_tab_link(first['href'], first['label'], ' class="button" id="progress-resume"') + '</p>'
        '<details class="poker-details" id="progress-storage" data-progress-enhanced hidden><summary>Saving is off · Save my place</summary><div>'
        '<label class="progress-checkbox" for="progress-remember"><input type="checkbox" id="progress-remember">Remember on this device</label>'
        '<p id="progress-storage-status" role="status" aria-live="polite" aria-atomic="true"></p>'
        '<p class="small-copy">Check to save your six lesson marks and chosen task in this browser. Uncheck to remove the saved copy. Enabling it replaces this tool’s earlier saved record. No answers, names or hand histories are recorded. Anyone using this browser profile can see the saved marks.</p>'
        '<div class="progress-buttons"><button type="button" id="progress-forget">Remove saved copy</button>'
        '<button type="button" id="progress-reset" aria-controls="progress-reset-review" aria-expanded="false">Reset marks and stop saving</button></div>'
        '<p class="small-copy">Remove saved copy keeps the marks in this open page. Download a progress file to keep a copy.</p>'
        '<section id="progress-reset-review" hidden aria-labelledby="progress-reset-title">'
        '<h3 id="progress-reset-title" tabindex="-1">Review your reset</h3>'
        '<p>Reset clears all six lesson notes, sets the next task to the first lesson, and removes the Study Desk’s saved copy from this browser. It also turns off device saving.</p>'
        '<div class="progress-buttons"><a id="progress-reset-backup" download="poker-foundations-progress-backup.json" hidden>'
        'Download current progress backup</a>'
        '<button type="button" id="progress-reset-backup-text" hidden>Select current progress backup text</button></div>'
        '<div class="progress-buttons"><button type="button" id="progress-cancel-reset">Cancel reset</button>'
        '<button type="button" id="progress-confirm-reset">Reset course progress</button></div></section>'
        '</div></details>'
        '<p class="small-copy" data-progress-enhanced hidden>Choose your next task before you leave. To return, use “Resume in the Study Desk” in the same browser or restore a progress file.</p>'
        '<p class="progress-state-control" data-progress-enhanced hidden>'
        '<button type="button" id="progress-open-restore" aria-controls="progress-transfer">Restore a progress file</button></p>'
        '<div id="progress-hand-b"><p>For a later visit, ' + new_tab_link(HAND_B_URL, 'open Hand B') + ' with the lessons closed.</p>'
        '<p class="progress-state-control" data-progress-enhanced hidden>'
        f'<button type="button" value="{HAND_B_ID}" data-progress-next>Choose Hand B as my next task</button></p></div></div>'
        '<p id="progress-status" role="status" aria-live="polite" aria-atomic="true"></p>'
        '<p id="progress-summary">Choose a lesson or use the blank study card to keep your own record.</p>'
        '<ol class="progress-lessons">' + ''.join(rows) + '</ol>'
        '<section class="progress-revisit" data-progress-enhanced hidden aria-labelledby="progress-revisit-heading">'
        '<h3 id="progress-revisit-heading">To revisit</h3><p id="progress-revisit-empty">Nothing is marked Revisit. You can change any lesson note above.</p><ul id="progress-revisit-list"></ul></section>'
        '<div class="progress-tools" data-progress-enhanced hidden>'
        '<details class="poker-details" id="progress-transfer"><summary>Keep or restore a progress file</summary><div>'
        '<h3>Keep a copy</h3><p>A progress file contains only the six marks, your chosen next task and the course version. It does not include answers or a saving preference.</p>'
        '<div class="progress-buttons"><a id="progress-download" download="poker-foundations-progress.json" hidden>Download progress file</a><button type="button" id="progress-select-export">Select the complete progress text</button></div>'
        '<label for="progress-export-text">Complete progress file</label><textarea id="progress-export-text" rows="9" readonly spellcheck="false" aria-describedby="progress-export-help"></textarea>'
        '<p class="small-copy" id="progress-export-help">You can copy the selected text with your device’s Copy command and keep it in your own notes. Paste the complete text below on a later visit to restore it.</p>'
        '<h3 id="progress-restore-heading" tabindex="-1">Restore a copy</h3>'
        '<label for="progress-import-file">Choose a progress file to review</label><input type="file" id="progress-import-file" accept=".json,application/json">'
        '<p class="small-copy">The file is read in this browser. It is not uploaded. You review it before replacing anything.</p>'
        '<label for="progress-import-text">Or paste the complete progress text</label><textarea id="progress-import-text" rows="7" maxlength="8192" spellcheck="false" autocomplete="off"></textarea>'
        '<button type="button" id="progress-review-import">Review pasted progress</button>'
        '<p id="progress-transfer-status" role="status" aria-live="polite" aria-atomic="true"></p>'
        '<section id="progress-import-preview" hidden aria-labelledby="progress-import-preview-title"><h3 id="progress-import-preview-title" tabindex="-1">Review this progress</h3>'
        '<p id="progress-import-summary" aria-live="polite" aria-atomic="true"></p>'
        '<div id="progress-import-next-choice" hidden><label class="progress-checkbox" for="progress-import-keep-next">'
        '<input type="checkbox" id="progress-import-keep-next">Keep my current next task</label></div>'
        '<ul id="progress-import-lessons"></ul><p id="progress-import-saving" class="small-copy"></p>'
        '<div class="progress-buttons"><a id="progress-import-backup" download="poker-foundations-progress-backup.json" hidden>'
        'Download current progress backup</a>'
        '<button type="button" id="progress-import-backup-text" hidden>Select current progress backup text</button></div>'
        '<div class="progress-buttons"><button type="button" id="progress-apply-import">Replace the current record</button><button type="button" id="progress-cancel-import">Cancel</button></div></section>'
        '</div></details></div>'
        '<p id="progress-fallback">The lesson links and blank study card work without JavaScript. '
        '<a href="/poker/free-poker-learning-path/#river-practice">Open the river practice list</a> '
        'to reach each exercise directly. Progress controls become available when scripts run.</p>'
        '<p><a href="/downloads/poker-beginner-study-card.txt" download>Download the complete blank study card (TXT)</a> or <a href="/poker/free-poker-learning-path/">return to the free course</a>.</p>'
        '<p class="small-copy">The course remains usable without saving anything. Progress stays in this page unless you choose device saving or keep a copy yourself. It is not sent to the site. See the <a href="/privacy/">privacy notice</a> for ordinary pageview analytics and browser storage.</p>'
        f'<script type="application/json" id="poker-progress-data">{payload}</script>'
        '</div></section>'
    )


def head(page, root):
    if page['path'] != ROUTE:
        return ''
    css_version = sha256((root / CSS).read_bytes()).hexdigest()[:12]
    js_version = sha256((root / SCRIPT).read_bytes()).hexdigest()[:12]
    return (f'\n  <link rel="stylesheet" href="/{CSS}?v={css_version}">'
            f'\n  <script defer src="/{SCRIPT}?v={js_version}"></script>')
