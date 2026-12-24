<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/banner-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/banner-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Kim Julongbayan. “Simplicity is prerequisite for reliability.” Edsger W. Dijkstra" src="assets/banner-light.svg" width="846">
</picture>

Full-stack developer in Quezon City, Philippines. TypeScript, Postgres and LLMs, in production systems that people use every workday.

[kimlj.dev](https://kimlj.dev) · [Live demos](https://kimlj.dev/hub) · [LinkedIn](https://www.linkedin.com/in/kimjulongbayan)

## Merged upstream

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/upstream-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/upstream-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/upstream-dark.svg">
  <img alt="Timeline of my merged pull requests, one lane per project. The same list is below." src="assets/upstream-light.svg" width="846">
</picture>

<!-- upstream:start -->

- **[mastra-ai/mastra](https://github.com/mastra-ai/mastra)** · 30,000+ stars
  - [#19906](https://github.com/mastra-ai/mastra/pull/19906) Honor `Retry-After` when an agent retries a model call
- **[recharts/recharts](https://github.com/recharts/recharts)** · 27,000+ stars
  - [#7798](https://github.com/recharts/recharts/pull/7798) Website example for `height="auto"`
  - [#7570](https://github.com/recharts/recharts/pull/7570) `XAxis height="auto"`, sized to its tick labels
  - [#7566](https://github.com/recharts/recharts/pull/7566) `connectNulls` across stacked points where every series is null
  - [#7565](https://github.com/recharts/recharts/pull/7565) Fix "Maximum update depth exceeded" when scrubbing fast
- **[getagentseal/codeburn](https://github.com/getagentseal/codeburn)** · 12,000+ stars
  - [#1791](https://github.com/getagentseal/codeburn/pull/1791) Keep every parallel tool call of a streamed Claude message

<!-- upstream:end -->

Also traced the root cause of focus-stealing terminal windows in [openai/codex](https://github.com/openai/codex/issues/48074) on Windows to two process-launch lines in its sandbox. Codex takes no outside code; OpenAI wrote and shipped the fix.

## This month, measured by codeburn

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/usage-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/usage-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/usage-dark.svg">
  <img alt="codeburn usage this month: sessions, model calls, tokens, cache hit rate, model share and top tools" src="assets/usage-light.svg" width="846">
</picture>

My own Claude Code and Codex usage, read from local session files by [codeburn](https://github.com/getagentseal/codeburn) and redrawn every night.

## What I'm building

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/mdspro-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/mdspro-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/mdspro-dark.svg">
  <img alt="MDS Pro. Used by 15 people every workday. Time records are append-only: a missed clock in becomes a request, then a new approved row, and the timesheet, payroll and client invoice are built from those rows." src="assets/mdspro-light.svg" width="846">
</picture>

**MDS Pro Solutions platform** · private, client work · [demo](https://kimlj.dev/hub#mdspro)<br>
Timekeeping and billing for a US nursing company. Postgres stamps every punch, so nobody can change their own recorded time, and a fix is a new row with the approver's name on it. TypeScript, Fastify, Supabase, and a Chrome extension side panel the nurses clock in from.

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/wordwarz-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/wordwarz-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/wordwarz-dark.svg">
  <img alt="WordWarz.io, live on web, iOS and Android. 40 to 70 people play on a given day, 570 players since launch. A finished five-letter board beside three opponents' boards." src="assets/wordwarz-light.svg" width="846">
</picture>

**[WordWarz.io](https://wordwarz.io)** · [App Store](https://apps.apple.com/us/app/word-warz-royale/id6758613687) · [Google Play](https://play.google.com/store/apps/details?id=io.wordwarz.royale)<br>
Real-time multiplayer word game, with ELO-matched bots so a lobby is never empty. One React and Capacitor codebase over Node.js and Socket.IO. 1,045 multiplayer matches since launch and 40 to 70 players on a given day, all by word of mouth (Sep 2026).

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/cockpit-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/cockpit-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cockpit-dark.svg">
  <img alt="Cockpit, not public yet. One agent builds, tests check with no AI, a second agent reviews and sends problems back, then I approve and a checkpoint is saved." src="assets/cockpit-light.svg" width="846">
</picture>

**Cockpit** · not public yet · [film](https://kimlj.dev/cockpit) (made with Claude Code)<br>
A local control plane for coding agents, built on DeepSeek Harness. The agent that builds never reviews its own work, and nothing is checkpointed until I approve it. I can give a live walkthrough.

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/jobsift-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/jobsift-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/jobsift-dark.svg">
  <img alt="Jobsift, running 24/7 on a VPS. Board APIs, alert emails and, last, HTML feed plain rules that drop misfits before any AI call. The rest are extracted, scored against my resume and sent to Telegram." src="assets/jobsift-light.svg" width="846">
</picture>

**[Jobsift](https://github.com/kimlj/jobsift)** · open source, Python<br>
Job pipeline that reads boards' own APIs and alert emails before it ever touches HTML. Applications are drafted by separate roles: one reads the posting and never sees me, one writes, and one checks every claim against the evidence without seeing the posting.

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="assets/shiftops-dark-small.svg">
  <source media="(max-width: 640px)" srcset="assets/shiftops-light-small.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/shiftops-dark.svg">
  <img alt="Shift Ops Console, simulated data. The same nine-hour shift owes a 60-minute break in the Philippines, 45 in Singapore, 30 in India, 20 in the UK and none under US federal law." src="assets/shiftops-light.svg" width="846">
</picture>

**[Shift Ops Console](https://github.com/kimlj/shift-ops-console)** · simulated data<br>
Did every shift comply with the law where that person works? The law is a table, so adding a country is adding a row. Built across n8n, Apps Script, Make, Power Automate, Zapier and Looker Studio.
