/* Pure integer arithmetic plus a local-only, progressively enhanced interface. */
(function (root) {
  "use strict";
  const keys = ["manual", "assisted", "review", "count", "setup", "upkeep"];
  function parse(value, key) {
    if (typeof value !== "string" || value.length > 16) throw new Error("Enter a number for " + key + ".");
    const raw = value.trim();
    const whole = key === "count";
    if (!(whole ? /^\d+$/ : /^\d+(?:\.\d{1,2})?$/).test(raw)) {
      throw new Error(whole ? "Enter a whole repetition count from 1 to 100,000." : "Enter minutes from 0 to 100,000, using at most two decimal places. Use 0 when none.");
    }
    const parts = raw.split(".");
    const result = whole ? Number(parts[0]) : Number(parts[0]) * 100 + Number((parts[1] || "").padEnd(2, "0"));
    if (!Number.isSafeInteger(result) || result > (whole ? 100000 : 10000000) || result < ((whole || key === "manual") ? 1 : 0)) {
      throw new Error(key === "manual" ? "Usual time must be greater than zero and at most 100,000 minutes." : "The number is outside the stated range.");
    }
    return result;
  }
  function calculate(input) {
    const v = {};
    keys.forEach(key => { v[key] = parse(input[key], key); });
    const perRun = v.manual - v.assisted - v.review;
    const overhead = v.setup + v.upkeep;
    const usual = v.manual * v.count;
    const changed = overhead + (v.assisted + v.review) * v.count;
    const net = usual - changed;
    return Object.freeze({ usual, changed, net, perRun, overhead, count: v.count,
      breakEven: perRun > 0 ? Math.max(1, Math.ceil(overhead / perRun)) : null,
      firstSaving: perRun > 0 ? Math.floor(overhead / perRun) + 1 : null,
      reduction: 100 * net / usual });
  }
  const api = Object.freeze({ parse, calculate });
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.WorkflowTime = api;
  if (typeof document === "undefined") return;
  const editor = document.getElementById("time-editor");
  if (!editor) return;
  const byId = id => document.getElementById(id);
  const fields = Object.fromEntries(keys.map(k => [k, byId("time-" + k)]));
  const result = byId("time-result"), status = byId("time-status"), report = byId("time-report");
  const printReport = byId("time-print-report");
  const quality = byId("time-quality"), basis = byId("time-basis");
  const personalChoice = byId("time-personal-choice"), personalReason = byId("time-personal-reason");
  const personalReview = byId("time-personal-review"), personalStatus = byId("time-personal-status");
  const canRecordDecision = Boolean(personalChoice && personalReason && personalReview && personalStatus);
  const personalChoices = Object.freeze({keep: "Keep", adjust: "Adjust", stop: "Stop", observe: "Gather more observations"});
  let comparisonText = "", decisionNeedsReview = false;
  const examplePicker = byId("time-example-picker"), exampleConfirm = byId("time-example-confirm");
  const exampleNote = byId("time-example-origin");
  let exampleOrigin = "", pendingExample = null, exampleTrigger = null;
  function dismissExample() {
    if (exampleConfirm) exampleConfirm.hidden = true;
    pendingExample = null; exampleTrigger = null;
  }
  const moneyFree = n => (n / 100).toLocaleString("en-US", {minimumFractionDigits: 0, maximumFractionDigits: 2}) + " min";
  function hasDecisionNotes() {
    return canRecordDecision && Boolean(personalChoice.value || personalReason.value || personalReview.value);
  }
  function hasEntries() {
    return keys.some(k => fields[k].value) || quality.value !== "unknown" || basis.value !== "estimate" || hasDecisionNotes();
  }
  function requireNewDecision() {
    if (hasDecisionNotes()) {
      personalChoice.value = "";
      decisionNeedsReview = true;
    }
    return decisionNeedsReview;
  }
  function updateReport() {
    if (!comparisonText) return;
    let personal = "";
    if (canRecordDecision) {
      // Match the declared input limits, including programmatically filled fields.
      personalReason.value = personalReason.value.slice(0, 1000);
      personalReview.value = personalReview.value.slice(0, 300);
      const selected = Object.prototype.hasOwnProperty.call(personalChoices, personalChoice.value) ? personalChoices[personalChoice.value] : "";
      const note = decisionNeedsReview ?
        "The comparison changed. Your previous choice was cleared; retained notes are drafts. Choose again after reviewing the new result." :
        selected ? "Your choice is included in the comparison. The quality condition above still applies; this choice is not independently verified." :
        "No personal decision recorded. You can save the comparison and decide later; any notes below are drafts.";
      if (personalStatus.textContent !== note) personalStatus.textContent = note;
      personal = ["", "YOUR DECISION", "Your decision: " + (selected || "Not recorded"), note,
        "Reason and remaining uncertainty:", personalReason.value.trim() || "Not recorded",
        "Next review point:", personalReview.value.trim() || "Not recorded"].join("\n") + "\n";
    }
    report.value = comparisonText + personal;
    if (printReport) printReport.textContent = report.value;
    byId("time-copy-status").textContent = "";
  }
  function invalidate() {
    dismissExample();
    comparisonText = "";
    result.hidden = true; report.value = ""; byId("time-copy-status").textContent = "";
    if (printReport) printReport.textContent = "";
    byId("time-clear-confirm").hidden = true;
  }
  function clearErrors() {
    keys.forEach(k => { fields[k].removeAttribute("aria-invalid"); byId("time-" + k + "-error").textContent = ""; });
  }
  function reset() {
    invalidate(); clearErrors(); keys.forEach(k => { fields[k].value = ""; });
    quality.value = "unknown"; basis.value = "estimate"; status.textContent = "";
    decisionNeedsReview = false;
    if (canRecordDecision) {
      personalChoice.value = ""; personalReason.value = ""; personalReview.value = ""; personalStatus.textContent = "";
    }
    exampleOrigin = "";
    if (exampleNote) { exampleNote.hidden = true; exampleNote.textContent = ""; }
  }
  if (examplePicker && exampleConfirm && exampleNote && byId("time-example-yes") && byId("time-example-no")) {
    function loadExample(example) {
      reset(); keys.forEach(k => { fields[k].value = example.values[k]; });
      exampleOrigin = "Fictional example starting point: " + example.label + ". The starting values are illustrative, not observed results.";
      status.textContent = example.label + " example loaded. Review or adjust the values, then calculate. Quality has not been checked.";
      fields.manual.focus({preventScroll: true});
      fields.manual.scrollIntoView({block: "center", behavior: "instant"});
    }
    let available = 0;
    for (const button of examplePicker.querySelectorAll("[data-time-example]")) {
      let values;
      try {
        values = JSON.parse(button.dataset.timeExample);
        if (!values || Object.keys(values).length !== keys.length || !button.dataset.timeLabel) throw new Error("Incomplete example");
        calculate(values);
      } catch (_) { button.hidden = true; continue; }
      const example = {values, label: button.dataset.timeLabel};
      button.addEventListener("click", () => {
        if (hasEntries()) {
          byId("time-clear-confirm").hidden = true;
          pendingExample = example; exampleTrigger = button;
          byId("time-example-message").textContent = "Load the fictional " + example.label.toLowerCase() + " example? This replaces all six values and resets the basis to planning estimates and quality to not yet checked. It also clears your decision and notes.";
          exampleConfirm.hidden = false;
          byId("time-example-no").focus({preventScroll: true});
          exampleConfirm.scrollIntoView({block: "center", behavior: "instant"});
        } else loadExample(example);
      });
      available += 1;
    }
    byId("time-example-yes").addEventListener("click", () => {
      const example = pendingExample; dismissExample(); if (example) loadExample(example);
    });
    byId("time-example-no").addEventListener("click", () => {
      const button = exampleTrigger; dismissExample(); if (button) button.focus();
    });
    examplePicker.hidden = available === 0;
  }
  if (canRecordDecision) {
    personalChoice.addEventListener("change", () => { decisionNeedsReview = false; updateReport(); });
    [personalReason, personalReview].forEach(field => field.addEventListener("input", updateReport));
  }
  keys.forEach(k => fields[k].addEventListener("input", () => {
    const hadResult = !result.hidden, needsDecision = requireNewDecision(); invalidate();
    fields[k].removeAttribute("aria-invalid"); byId("time-" + k + "-error").textContent = "";
    status.textContent = needsDecision ? "Inputs changed. Calculate again, then choose your decision again. Your notes are kept." :
      hadResult ? "Inputs changed. Calculate again for an up-to-date comparison." : "";
  }));
  [quality, basis].forEach(el => el.addEventListener("change", () => {
    const needsDecision = requireNewDecision(); invalidate();
    status.textContent = needsDecision ? "Comparison changed. Calculate again, then choose your decision again. Your notes are kept." : "Comparison changed. Calculate again.";
  }));
  byId("time-calculate").addEventListener("click", () => {
    invalidate(); clearErrors();
    const input = Object.fromEntries(keys.map(k => [k, fields[k].value]));
    let first = null;
    keys.forEach(k => { try { parse(input[k], k); } catch (e) {
      fields[k].setAttribute("aria-invalid", "true"); byId("time-" + k + "-error").textContent = e.message;
      first = first || fields[k];
    }});
    if (first) { status.textContent = "Check the highlighted fields. Enter 0 for a cost that does not apply."; first.focus(); return; }
    if (!["unknown", "pass", "fail"].includes(quality.value) || !["estimate", "observed"].includes(basis.value)) return;
    const v = calculate(input);
    const outcome = v.net > 0 ? moneyFree(v.net) + " saved in this window" :
      v.net < 0 ? moneyFree(-v.net) + " extra time in this window" : "No net time saved in this window";
    byId("time-result-title").textContent = outcome;
    const gate = quality.value === "fail" ? "Quality check not met: a faster result is not an acceptable replacement. The arithmetic is shown for diagnosis, not as a recommendation." :
      quality.value === "unknown" ? "Quality is unverified: time savings alone do not establish usefulness. Compare outputs against the same acceptance standard before deciding." :
      "You marked the quality check as met. This calculator has not verified it. Consider privacy, reliability, enjoyment, and the people affected separately.";
    byId("time-quality-note").textContent = gate;
    byId("time-usual-total").textContent = moneyFree(v.usual);
    byId("time-changed-total").textContent = moneyFree(v.changed);
    byId("time-per-run").textContent = moneyFree(v.perRun);
    byId("time-overhead").textContent = moneyFree(v.overhead);
    let threshold;
    if (v.perRun > 0) threshold = "With setup and upkeep held fixed at these values, no net time loss starts at repetition " + v.breakEven.toLocaleString("en-US") + "; strictly positive time savings start at repetition " + v.firstSaving.toLocaleString("en-US") + ". Recalculate if upkeep grows with usage.";
    else if (v.perRun === 0 && v.overhead === 0) threshold = "The methods take equal time at every repetition count in this model. Repeating the task does not create a time saving.";
    else threshold = "There is no time-saving break-even at these per-task costs. Repetition does not recover the overhead unless the method changes.";
    byId("time-threshold").textContent = threshold;
    const precision = v.reduction !== 0 && Math.abs(v.reduction) < 0.05 ? "less than 0.1% " + (v.reduction > 0 ? "less" : "more") + " time" :
      Math.abs(v.reduction).toFixed(1) + "% " + (v.reduction >= 0 ? "less" : "more") + " time";
    byId("time-percent").textContent = precision + " versus the usual method";
    // A deliberately small sensitivity test: two extra review minutes per run.
    // Integer hundredths preserve the calculator's exact break-even arithmetic.
    const reviewNow = parse(input.review, "review");
    const reviewBudgetNumerator = v.count * (parse(input.manual, "manual") - parse(input.assisted, "assisted")) - v.overhead;
    const stressNet = v.net - 200 * v.count;
    const decision = quality.value === "fail" ?
      "STOP OR REDESIGN: the assisted result failed your quality check. Time savings do not make it an acceptable replacement." :
      quality.value === "unknown" ?
      "MEASURE MORE: check that both methods meet the same acceptance standard before acting on this time estimate." :
      v.net < 0 ?
      "ADJUST OR STOP: the assisted workflow costs more time at these inputs. Keep it only if a separate benefit justifies that cost." :
      v.net === 0 ?
      "RECONSIDER: the methods break even on time. Compare reliability, privacy, cost, and effort before deciding." :
      basis.value === "estimate" ?
      "TRIAL AND MEASURE: the model favors assisted work, but the inputs are estimates, not measured savings." :
      "CONSIDER KEEPING: your entered times favor assisted work and you marked quality as met. Verify repeatability and non-time costs.";
    byId("time-decision").textContent = decision;
    const budget = reviewBudgetNumerator < 0 ?
      "At this repetition count, the assisted workflow costs more time even with zero review and repair." :
      "At this repetition count, you can enter up to " +
      moneyFree(Math.floor(reviewBudgetNumerator / v.count)) +
      " of review and repair per task without a modeled time loss. You entered " + moneyFree(reviewNow) + ".";
    const budgetExplanation = budget + " This holds usual effort, assisted production, setup, and total upkeep fixed.";
    byId("time-review-budget").textContent = budgetExplanation;
    const stress = stressNet > 0 ? moneyFree(stressNet) + " saved" :
      stressNet === 0 ? "break-even" : moneyFree(-stressNet) + " extra time";
    const sensitivity = "What if verification takes 2 more minutes per task? The modeled result becomes " +
      stress + " across " + v.count.toLocaleString("en-US") +
      " repetitions. This is an illustration, not observed variation.";
    byId("time-sensitivity").textContent = sensitivity;
    const basisText = basis.value === "estimate" ? "Planning estimate, not a measured outcome." : "User-entered observations, not independently verified or a causal experiment.";
    byId("time-basis-note").textContent = basisText;
    if (exampleNote) { exampleNote.textContent = exampleOrigin; exampleNote.hidden = !exampleOrigin; }
    comparisonText = ["WORKFLOW TIME COMPARISON", "https://nolankido.com/technology/ai-time-savings/", basisText,
      ...(exampleOrigin ? [exampleOrigin] : []),
      "", ...keys.map(k => k + ": " + input[k].trim() + (k === "count" ? " repetitions" : " minutes")),
      "", outcome, "Usual total: " + moneyFree(v.usual), "Changed total: " + moneyFree(v.changed),
      "Per-task difference before overhead: " + moneyFree(v.perRun), "Fixed overhead: " + moneyFree(v.overhead),
      precision, threshold, "", gate, "", "Suggested next step: " + decision, budgetExplanation, sensitivity,
      "Model: N*(usual - assisted - review) - setup - upkeep. Compare the same task and quality. Count active effort consistently and avoid double-counting waiting. This is not a financial ROI or quality score."].join("\n") + "\n";
    // Every output uses one current comparison plus the person's explicit record.
    updateReport();
    result.hidden = false; status.textContent = "Comparison ready. Read the quality condition and assumptions.";
    byId("time-result-title").focus();
  });
  byId("time-copy").addEventListener("click", async () => {
    if (result.hidden || !report.value) return;
    const text = report.value;
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("Unavailable");
      await navigator.clipboard.writeText(text);
      if (!result.hidden && report.value === text) byId("time-copy-status").textContent = "Comparison copied. Review it before sharing.";
    } catch (_) {
      if (!result.hidden && report.value === text) { report.focus(); report.select(); byId("time-copy-status").textContent = "Automatic copy is unavailable. Copy the selected text manually."; }
    }
  });
  const printButton = byId("time-print");
  if (printButton) printButton.addEventListener("click", () => {
    if (result.hidden || !report.value) return;
    const text = report.value;
    try {
      if (!printReport || typeof root.print !== "function") throw new Error("Unavailable");
      byId("time-copy-status").textContent = "Print requested. Check the preview, then choose a printer or Save as PDF if your browser offers it.";
      root.print();
    } catch (_) {
      if (!result.hidden && report.value === text) {
        report.focus(); report.select();
        byId("time-copy-status").textContent = "Printing is unavailable. Save as text or copy the selected comparison into your own notes.";
      }
    }
  });
  byId("time-download").addEventListener("click", () => {
    if (result.hidden || !report.value) return;
    const text = report.value;
    let url, a;
    try {
      url = URL.createObjectURL(new Blob([text], {type:"text/plain;charset=utf-8"}));
      a = document.createElement("a"); a.href = url; a.download = "workflow-time-comparison.txt";
      a.hidden = true; document.body.appendChild(a); a.click();
      if (!result.hidden && report.value === text) byId("time-copy-status").textContent = "Text download requested. Keep the comparison in your own notes.";
    } catch (_) {
      if (!result.hidden && report.value === text) {
        report.focus(); report.select();
        byId("time-copy-status").textContent = "Download unavailable. Copy the selected comparison into your own notes.";
      }
    } finally {
      if (a) a.remove();
      if (url) setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  });
  byId("time-clear").addEventListener("click", () => {
    dismissExample();
    if (hasEntries()) { byId("time-clear-confirm").hidden = false; byId("time-clear-no").focus(); }
    else { reset(); fields.manual.focus(); }
  });
  byId("time-clear-yes").addEventListener("click", () => { reset(); status.textContent = "Entries cleared."; fields.manual.focus(); });
  byId("time-clear-no").addEventListener("click", () => { byId("time-clear-confirm").hidden = true; byId("time-clear").focus(); });
  root.addEventListener("pagehide", reset);
  root.addEventListener("pageshow", event => { if (event.persisted) reset(); });
  editor.hidden = false; byId("time-unavailable").hidden = true;
})(typeof window === "undefined" ? globalThis : window);
