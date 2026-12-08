# AI-search visibility: monthly observation worksheet

**Purpose:** Keep search performance, citations and sampled AI answers separate. This is a blank personal-use template, not evidence of website traffic or AI recommendations.

**Privacy:** Save completed copies privately. Do not commit Search Console exports, referral logs, prompt-response histories, screenshots or contact information to a public repository.

## Reporting period and scope

- Site or property: __________________________
- Full calendar month (YYYY-MM): _____________
- Date collected (YYYY-MM-DD): ______________
- Search-enabled assistant products and modes tested: _____________________
- Geographic language or locale for manual trials: ______________________
- Source and export dates checked: ____________________
- Significant methodology changes compared with prior month: ___________

## Four signals to keep distinct

| Signal | Source and exact filters | Observation | Status (observed / unavailable / not_checked) |
| --- | --- | --- | --- |
| Overall Google Search clicks | Search Console, Web, full month | ___ | ___ |
| Google AI Search clicks, impressions, and CTR | Search Console, Generative AI performance (Search), property chart | Clicks ___ / Impressions ___ / CTR ___ | ___ |
| Visible citations in covered Microsoft AI experiences | Bing Webmaster Tools, AI Performance | ___ | ___ |
| Assistant-referred visits or pageviews | Your own analytics, known referrer domains or campaign parameters | ___ | ___ |

Google AI Search clicks and impressions are already included in the overall Web Search report. Keep the reports alongside each other with their original dates and filters. Mark missing reports and displayed `~` or `-` values as unavailable, even when the export gives `0`. Record a zero only after confirming the original report shows a numeric zero. Use the property chart for property totals and record page rows separately.

## Fixed unbranded discovery prompt panel

Use the same exact prompt each month in a fresh search-enabled conversation. Each row below is a proposed audit question, not a confirmed query that brought visitors to any site.

This eight-question monthly panel is distinct from the [frozen 25-question sprint panel](https://nolankido.com/technology/ai-website-visibility/#ai-answer-sprint-panel), which separately tests 20 nonbranded and five branded questions. Each has its own downloadable log and checker. Do not mix their denominators, substitute one panel's questions for the other's, or claim a changed score is caused by a site revision.

1. How can I check an AI answer's facts and calculations before I use it?
2. Where can I find a free task brief template for giving an AI assistant a bounded job?
3. How do I calculate whether using AI actually saves time after checking and repairs?
4. How should I verify an AI-assisted change to a small website?
5. Can a local AI model draft customer review replies while keeping business promises under human control?
6. How do I use AI to find continuity errors in a book manuscript and check the results?
7. What's a practical way to turn messy notes into action items without inventing extra work?
8. How can I decide whether an AI workflow is useful enough to keep?

A branded identity prompt ("Who is Nolan Kido?") tests identity accuracy, not unbranded discovery. Record it separately.

## Manual citation trial log

Copy this blank row for each prompt and assistant/mode combination. Never replace actual missed or incomplete responses with successful examples.

| Date | Prompt ID | Product and search mode | Completed? | Actual clickable link to your domain? | Exact linked URL | Evidence kept privately |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

- Completed eligible unbranded trials: ___
- Trials with one or more genuine clickable links to your domain: ___
- Sample citation fraction: ___ / ___ = ___
- Trials with text-only mentions (no clickable link): ___, kept separately
- Brand-accuracy trials and observations, separately: ______________________

Count a completed eligible trial **at most once**, even if it links to three pages. Verify the link destination; a plain-text mention, web-search snippet, made-up URL or self-supplied site URL is not a confirmed citation. Product names, modes, personalization, source selection and location can alter the result.

## Optional offline checker for a complete manual panel

Use the [blank CSV trial log](https://nolankido.com/downloads/ai-citation-panel-blank.csv), [offline standard-library Python checker](https://nolankido.com/downloads/ai-citation-panel-audit.py), and [explicitly fictional 16-trial example](https://nolankido.com/downloads/ai-citation-panel-synthetic.csv). The CSV columns are `date,prompt_id,assistant,mode,status,clickable_link_verified,linked_url,text_only_mention`.

Keep the same eight numbered unbranded prompts and the same assistant/mode combinations across months. For each prompt and assistant/mode, record at most one trial. Allowed `status` values are `completed`, `incomplete` and `not_checked`. For a completed answer, use `clickable_link_verified=yes` only if a human checked an actual clickable HTTPS link to `nolankido.com` or `www.nolankido.com`. If none appeared, set it to `no` and leave `linked_url` empty. Text-only mentions are tracked separately. A script cannot establish that an assistant generated the claimed link.

Run this on the *fictional* sample, from the directory holding the downloaded files:

```powershell
py -3 .\ai-citation-panel-audit.py --month 2026-10 --expected-trials 16 --csv .\ai-citation-panel-synthetic.csv
```

Expected fictional result: 16 completed trials, 2 cited trials, a 12.5% sampled fraction, and one text-only mention. Real observations must use your own month and private CSV path. `--expected-trials` is eight times the number of planned assistant/mode combinations. The checker never searches, fetches URLs, writes a report file by itself, or emits raw citation links. Missing and incomplete trials are not scored as negative answers. With no completed trials, its fraction is `null`, not zero. Never commit completed trial logs or other private account data to the website repository.

## Read and decide

- Pages that received verified citations in this particular sample: ______________
- Pages reported as cited in Bing's covered experiences: ____________________
- Observed search or referral changes with matching dates and filters: ______
- Two useful content improvements worth testing: _________________________
- Important unknowns and alternative explanations: _______________________

## Worked interpretation, fictional and not a Nolan Kido measurement

Suppose 16 independent completed prompt/product trials contain 2 trials with a clickable domain link. The *sampled* fraction is 2/16 (12.5%), **not** a platform-wide AI ranking. If a separate Bing report shows 7 citations, the two series are not combined. If Google Search Console has no generative AI report for the property, that result is **unavailable**, not 0 impressions.

## Primary documentation and the public method

- Google Search Console, Generative AI performance (Search): https://support.google.com/webmasters/answer/16984139
- Worked Google AI Search reporting example: https://nolankido.com/technology/ai-website-visibility/#google-ai-performance-report
- Bing Webmaster Tools, AI Performance: https://www.bing.com/webmasters/help/ai-performance-9f8e7d6c
- OpenAI crawler controls for search: https://developers.openai.com/api/docs/bots
- Site-specific source methodology: https://github.com/nolankido/nolankido.github.io/blob/main/_reports/visibility-sprint/seo-geo-measurement-v1.md

No subscription, scraping, automatic chatbot querying or third-party API is required for this manual worksheet.
