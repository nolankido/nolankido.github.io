/* A reload may restore the scroll offset without expanding the fragment's
   parent. Open only the topic, leaving hints and solutions untouched. */
(() => {
  'use strict';
  function revealTopic() {
    const target = document.getElementById(location.hash.slice(1));
    const topic = target?.closest('details.course-extra');
    if (topic) topic.open = true;
  }
  revealTopic();
  window.addEventListener('hashchange', revealTopic);
})();

/* Private, optional practice. Native explanations remain when this is blocked. */
(() => {
  'use strict';
  const root = document.querySelector('[data-course-hand]');
  if (!root) return;
  const scenes = [...root.querySelectorAll('[data-course-scene]')];
  const progress = root.querySelector('[data-course-progress]');
  const back = root.querySelector('[data-course-back]');
  const next = root.querySelector('[data-course-next]');
  const finish = root.querySelector('[data-course-finish]');
  if (scenes.length !== 6 || !progress || !back || !next || !finish || scenes.some(scene => {
    const inputs = [...scene.querySelectorAll('input[type="radio"]')];
    return inputs.length !== 3 || !inputs.some(input => input.value === scene.dataset.answer) ||
      !scene.querySelector('[data-course-solution]') || !scene.querySelector('[data-course-status]') ||
      !scene.querySelector('[data-course-check]') || !scene.querySelector('[data-course-retry]');
  })) return;
  let current = 0;
  const answered = scenes.map(() => false);
  const reveal = (scene, focus) => {
    if (focus) scene.querySelector('h3').focus({preventScroll: true});
    const header = document.querySelector('.site-header');
    const clearance = header ? header.getBoundingClientRect().height + 20 : 20;
    scrollTo({top: scrollY + scene.getBoundingClientRect().top - clearance, behavior: 'instant'});
  };
  root.classList.add('course-enhanced');
  root.querySelectorAll('[data-course-enhanced], input[type="radio"]').forEach(el => { el.hidden = false; });
  const show = (index, focus) => {
    current = index;
    scenes.forEach((scene, i) => { scene.hidden = i !== current; });
    progress.textContent = 'Scene ' + (current + 1) + ' of ' + scenes.length + '. Explain your reason before checking.';
    back.disabled = current === 0;
    next.disabled = !answered[current];
    next.hidden = current === scenes.length - 1;
    finish.hidden = current !== scenes.length - 1 || !answered[current];
    if (focus) reveal(scenes[current], true);
  };
  const clear = (scene, index, resetInputs) => {
    answered[index] = false;
    const solution = scene.querySelector('[data-course-solution]');
    solution.open = false;
    solution.hidden = true;
    scene.querySelector('[data-course-status]').textContent = '';
    if (resetInputs) scene.querySelectorAll('input').forEach(input => { input.checked = false; });
    show(current, false);
  };
  scenes.forEach((scene, index) => {
    const solution = scene.querySelector('[data-course-solution]');
    const status = scene.querySelector('[data-course-status]');
    solution.hidden = true;
    scene.querySelectorAll('input').forEach(input => input.addEventListener('change', () => clear(scene, index, false)));
    scene.querySelector('[data-course-check]').addEventListener('click', () => {
      const selected = scene.querySelector('input:checked');
      if (!selected) {
        status.textContent = 'Choose one answer first. You can also use the lessons below.';
        return;
      }
      const correct = selected.value === scene.dataset.answer;
      status.textContent = correct ? 'That matches the explanation. Say why, then continue when you are ready.' : 'Compare your reason with the explanation below. You can retry or continue.';
      scene.querySelectorAll('[data-choice-note]').forEach(note => { note.hidden = note.dataset.choiceNote !== selected.value; });
      solution.hidden = false;
      solution.open = true;
      answered[index] = true;
      show(current, false);
    });
    scene.querySelector('[data-course-retry]').addEventListener('click', () => {
      clear(scene, index, true);
      scene.querySelector('input').focus();
    });
  });
  back.addEventListener('click', () => { if (current > 0) show(current - 1, true); });
  next.addEventListener('click', () => { if (answered[current] && current + 1 < scenes.length) show(current + 1, true); });
  const followFragment = () => {
    const index = scenes.findIndex(scene => '#' + scene.id === location.hash);
    if (index >= 0) {
      show(index, false);
      requestAnimationFrame(() => reveal(scenes[index], false));
    }
  };
  show(0, false);
  followFragment();
  addEventListener('hashchange', followFragment);
})();

/* Check each part independently, without opening the worked solution. */
(() => {
  'use strict';
  const panel = document.getElementById('river-math');
  if (!panel) return;
  const call = 18 - 6;
  const pot = 14 + 18 + 18;
  const price = 100 * call / pot;
  const steps = [...panel.querySelectorAll('[data-river-step]')];

  function number(step, key) {
    const input = step.querySelector('[data-value="' + key + '"]');
    let raw = input.value.trim().replace(',', '.');
    if (key === 'share' || key === 'price') raw = raw.replace(/%$/, '').trim();
    return /^(?:\d+(?:\.\d+)?|\.\d+)$/.test(raw) ? Number(raw) : null;
  }

  function hint(step) {
    if (step.dataset.riverStep === 'price') {
      const extra = number(step, 'call');
      if (extra === null) return 'Enter the number of chips you still need to add.';
      if (extra !== call) return 'The raise is to 18. Subtract the 6 chips you already put in.';
      const percent = number(step, 'price');
      if (percent === null) return 'Your call amount is right. Enter the break-even share as a percentage.';
      if (percent !== price) return 'Your call amount is right. Divide it by the pot after calling, including both players’ full river bets. Multiply by 100.';
      return '';
    }
    const ties = Number(step.dataset.ties);
    const share = (1 + ties / 2) / (1 + ties + 7);
    const percent = number(step, 'share');
    if (percent === null) return 'Enter your expected share as a percentage.';
    if (percent !== 100 * share) {
      if (step.dataset.riverStep === 'B' && percent === 30) return 'When the tie weight rises, the total weight also rises. Add 1, 4 and 7 again before dividing.';
      if (percent === price) return 'That is the price of the call. Use the weights to find the share you expect to get back.';
      return 'Count each win in full and each tie as half a win. Divide by the total weight, including losses, then multiply by 100.';
    }
    const net = share * pot - call;
    const direction = step.querySelector('select').value;
    if (!direction) return 'Your share is right. Choose how calling compares with folding.';
    if (direction !== (net > 0 ? 'gain' : 'loss')) return 'Your share is right. A share below the break-even price loses chips. A share above it gains chips.';
    const amount = number(step, 'amount');
    if (amount === null) return 'Your share and direction are right. Enter the chip amount without a plus or minus sign.';
    if (amount !== Math.abs(net)) return 'Your share and direction are right. Multiply the final pot by your share as a decimal. Find the difference between that payout and the extra cost to call.';
    return '';
  }

  const completion = panel.querySelector('[data-river-complete]');
  function clearFeedback(step) {
    completion.textContent = '';
    step.removeAttribute('data-correct');
    step.querySelector('[role="status"]').textContent = '';
  }
  for (const step of steps) {
    const check = step.querySelector('button');
    step.addEventListener('input', () => clearFeedback(step));
    step.addEventListener('keydown', event => {
      if (event.key === 'Enter' && event.target.matches('input') && !event.isComposing) check.click();
    });
    check.addEventListener('click', () => {
      const message = hint(step);
      step.toggleAttribute('data-correct', !message);
      const all = steps.every(row => row.hasAttribute('data-correct'));
      const success = step.dataset.riverStep === 'price' ? 'Correct. This price applies to both models.'
        : 'Correct. Your share, direction and chip amount agree.';
      const status = step.querySelector('[role="status"]');
      status.textContent = message || success;
      completion.textContent = all ? 'All three checks match. Explain why the same price leads to different decisions.' : '';
      status.scrollIntoView({block: 'nearest', behavior: 'instant'});
    });
  }
  panel.querySelector('[data-river-clear]').addEventListener('click', () => {
    panel.querySelectorAll('input, select').forEach(field => { field.value = ''; });
    steps.forEach(clearFeedback);
    panel.querySelector('input').focus();
  });
  panel.hidden = false;
})();

/* Choices are native disclosures. Without scripting all three turns remain usable. */
(() => {
  'use strict';
  const root = document.querySelector('.course-starter');
  if (!root) return;
  const steps = [...root.querySelectorAll('.starter-step')];
  const restart = root.querySelector('[data-restart]');
  const advance = [...root.querySelectorAll('[data-advance]')];
  if (!restart || steps.length !== 3 || advance.length !== steps.length - 1) return;

  function show(index) {
    steps.forEach((step, i) => { step.hidden = i !== index; });
    const heading = index === 0 ? root.querySelector('h2') : steps[index].querySelector('h3');
    heading.focus({preventScroll: true});
    heading.scrollIntoView({block: 'start', behavior: 'instant'});
  }
  root.querySelectorAll('details').forEach(choice => choice.addEventListener('toggle', () => {
    if (!choice.open) return;
    // Older browsers may ignore the native disclosure group.
    if (choice.hasAttribute('name')) {
      for (const other of choice.parentElement.querySelectorAll(':scope > details')) {
        if (other !== choice) other.open = false;
      }
    }
    choice.scrollIntoView({block: 'nearest', behavior: 'instant'});
  }));
  for (const step of steps) {
    for (const choice of step.querySelectorAll(':scope > details:not([data-match])')) {
      const retry = document.createElement('button');
      retry.type = 'button';
      retry.textContent = 'Try this decision again';
      retry.setAttribute('data-retry-choice', '');
      retry.addEventListener('click', () => {
        choice.open = false;
        const heading = step.querySelector('h3');
        heading.focus({preventScroll: true});
        heading.scrollIntoView({block: 'start', behavior: 'instant'});
      });
      choice.querySelector(':scope > div').append(retry);
    }
  }
  advance.forEach((button, i) => {
    button.addEventListener('click', () => show(i + 1));
    button.hidden = false;
  });
  restart.addEventListener('click', () => {
    root.querySelectorAll('details[open]').forEach(item => { item.open = false; });
    show(0);
  });
  restart.hidden = false;
  steps.slice(1).forEach(step => { step.hidden = true; });
})();

/* Share only the public starting point, even on a visit with query parameters. */
(() => {
  const link = document.querySelector('[data-starter-link]');
  const copy = document.querySelector('[data-copy-starter]');
  const status = document.querySelector('[data-copy-status]');
  if (!link || !copy || !status || !navigator.clipboard?.writeText) return;
  copy.hidden = false;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(link.href);
      status.textContent = 'Lesson link copied. It opens at decision 1.';
    } catch {
      status.textContent = 'Copy the direct link above using your browser’s link menu.';
    }
  });
})();
