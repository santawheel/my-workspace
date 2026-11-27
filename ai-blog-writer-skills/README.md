<!--
  ai-blog-writer-skills: free, open-source blog writing and SEO skill for multiple AI agents by Agrici Daniel.
  AI blog writer that researches current sources, writes answer-first posts, checks on-page SEO, scores every post
  out of 100 with an independent reviewer and runs five delivery gates. Google rankings and AI citations (GEO) in
  ChatGPT, Perplexity, Gemini and Google AI Overviews, Schema.org, fact-checking, topic clusters, multilingual
  hreflang publishing, images and audio. 32 skills, 30 commands, 5 agents. MIT licensed.
-->

<img src="assets/readme/hero.svg" width="1200" height="420" alt="ai-blog-writer-skills hero: in the agent runtime you type /blog write with a topic, the bots search the web, tag tier 1 to 3 sources and throw a clickbait page in the trash, and a blog post writes itself line by line. The blog-reviewer scores it 87 with one P0 for an unsourced statistic, the green bot slaps on a source as citation [1], the score climbs to 94, all five delivery gates open and the post is delivered, ready for Google and AI answers." />

<h1 align="center">ai-blog-writer-skills</h1>

<p align="center">
  <b>Free, open-source AI blog writer for any Agent Skills–compatible runtime.</b><br />
  Posts that are researched, sourced and reviewed before you read a word.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#see-it-in-action">Demo</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#meet-the-team">Team</a> ·
  <a href="#pricing">Pricing</a> ·
  <a href="#how-a-post-ships">How it works</a> ·
  <a href="#faq">FAQ</a>
</p>

<p align="center">
  <a href="https://github.com/xiaohongaiweno/my-workspace/actions/workflows/ci.yml"><img src="https://github.com/xiaohongaiweno/my-workspace/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/Agent%20Skills-compatible-2563eb" alt="Agent Skills compatible" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" /></a>
  <a href="https://github.com/xiaohongaiweno/my-workspace/releases"><img src="https://img.shields.io/github/v/release/xiaohongaiweno/my-workspace" alt="Latest release" /></a>
  <a href="https://github.com/xiaohongaiweno/my-workspace/stargazers"><img src="https://img.shields.io/github/stars/xiaohongaiweno/my-workspace?style=flat" alt="GitHub stars" /></a>
  <a href="https://www.skool.com/ai-marketing-hub-pro"><img src="https://img.shields.io/badge/AI%20Marketing%20Hub-Pro%20community-purple" alt="AI Marketing Hub Pro community" /></a>
</p>

**ai-blog-writer-skills is a free blog writing skill for the agent runtime.** Give it a topic and it researches current sources, writes the post, checks the SEO, has an independent reviewer score it and runs five delivery gates. You only see the post once it passes.

What you get:

- **A finished post.** Markdown, rendered HTML and PDF, a hero image with its license, and screenshots at phone, tablet and desktop widths plus dark mode.
- **A reviewer that can say no.** The `blog-reviewer` agent scores every post out of 100 and blocks anything under 90 or with a P0 issue.
- **Sources you can check.** Statistics come from tier 1 to 3 sources with dates, and `/blog factcheck` fetches every cited page to confirm the claim is there.
- **SEO for Google and AI answers.** Answer-first structure, Schema.org markup and Google's latest guidance, so one post works for rankings and for citations in Google AI Overviews, ChatGPT, Perplexity and Gemini.
- **Any language.** `/blog multilingual` writes the post, translates and localizes it, and adds the hreflang tags.

ai-blog-writer-skills is built from 32 skills and 5 specialist agents, with 30 `/blog` commands for everything around the post: strategy, topic clusters, audits, refreshes, images and audio.

## See it in action

Type `/blog` in the agent runtime to see every command:

![ai-blog-writer-skills /blog command demo: routing /blog subcommands through the orchestrator](assets/blog-command-demo.gif)

Write a post from one line, through research, review and all five gates:

![ai-blog-writer-skills /blog write demo: end-to-end article generation with the 5-gate delivery contract](assets/blog-write-demo.gif)

[Watch the full walkthrough on YouTube](https://youtu.be/7Q4GaSgUFHo) or read [how it works](https://agricidaniel.com/blog/claude-code-blog-writer).

## Install

<img src="assets/readme/install.svg" width="1200" height="420" alt="Install ai-blog-writer-skills by copying the whole directory into an agent skills folder. The bundle contains 32 skills, 5 agents and a generic bootstrap; the first /blog task starts with source-grounded research." />

You need an Agent Skills–compatible runtime and Python 3.11 or newer. Installation is one copy: put the whole `ai-blog-writer-skills/` directory into the target agent's skills discovery directory.

```bash
cp -R ai-blog-writer-skills <target-agent-skills-dir>/
# optional convenience helper (same result, plus bootstrap and doctor output)
bash install.sh --dest <target-agent-skills-dir>/ai-blog-writer-skills --home <runtime-home>
```

The first call to `adapters/render.py` or `adapters/run.py` resolves and caches all absolute paths. See `docs/GENERIC_PROTOCOL.md` for the full sequence.

The analyzer's two packages install with `pip install -r requirements.txt`. Rendering, screenshots and generated heroes use the optional `presentation` extra in [`pyproject.toml`](pyproject.toml) (Patchright, WeasyPrint, Markdown, Pillow, requests and google-genai); without a renderer, gate 3 blocks delivery instead of skipping it.

<details>
<summary><b>Standalone installer for Unix, macOS and Windows, with digests and uninstall</b></summary>
<br />

Recommended: clone, review, then install. `<commit-sha-or-release-tag>` is a release from `v2.3.0` on or a commit you reviewed, ideally a full commit SHA.

```bash
git clone https://github.com/xiaohongaiweno/my-workspace.git
cd my-workspace/ai-blog-writer-skills
git checkout <commit-sha-or-release-tag>
# Review install.sh, uninstall.sh and scripts/installer_ownership.py.
chmod +x install.sh
./install.sh
```

Download and run on Unix and macOS, with the digest check:

```bash
curl -fsSL -o install.sh https://raw.githubusercontent.com/xiaohongaiweno/my-workspace/main/ai-blog-writer-skills/install.sh
python3 -c 'import hashlib,pathlib; p=pathlib.Path("install.sh"); assert hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest()=="0527476f3d298858d321ef5365fcb4648e26b7b723bfcdc1e8921eaf675e6976"'
BLOG_REF=<commit-sha-or-release-tag> bash install.sh
```

Windows PowerShell:

```powershell
$env:BLOG_REF = "<commit-sha-or-release-tag>"
irm https://raw.githubusercontent.com/xiaohongaiweno/my-workspace/main/ai-blog-writer-skills/install.ps1 -OutFile install.ps1
pwsh -File ./install.ps1
```

Integrity is only as pinned as `BLOG_REF`. Each digest is the SHA-256 of that one file with CRLF line endings normalized to LF, the form `raw.githubusercontent.com` serves (`install.sh`: the digest above; `install.ps1`: `4b2f6096f7d9c24e98a7d18bff08e2735fb8a2f1538a2a8b58b6dc7cff72eea3`). The digests do not cover the code that does the work: the wrapper clones the repository at `BLOG_REF` and hands over to that revision's own installer. A branch such as `main` moves, a tag can be re-pointed by whoever controls the repository, and a full commit SHA cannot. Pin a commit SHA you reviewed.

Do not install or uninstall from the `v2.2.0` tag: its `uninstall.sh` deletes whole `blog` and `blog-*` skill folders, including files you added. The safe installer starts at `v2.3.0`. It never uses `sudo`, backs up any file it replaces to `~/.ai-blog-writer-skills/ai-blog-writer-skills-backups/<timestamp>/`, and stops with recovery steps if it finds a managed file you edited.

Uninstall with `./uninstall.sh` (Unix, macOS) or `.\uninstall.ps1` (Windows). More in [`docs/INSTALLATION.md`](docs/INSTALLATION.md).

</details>

**Your first post:**

```bash
ai-blog-writer-skills                                  # start your Agent Skills runtime

/blog strategy "freelance CRM software"      # find the topics worth writing
/blog write "best CRM for freelancers"       # research, write, review, gates
/blog analyze posts/best-crm.md              # score any post you already have
/blog multilingual "best CRM for freelancers" --languages de,fr,es
```

The platform is detected for you (Next.js MDX, Astro, Hugo, Jekyll, WordPress, Ghost, 11ty, Gatsby or static HTML), and frontmatter, images and schema follow it.

## Commands

<img src="assets/readme/map.svg" width="1200" height="420" alt="ai-blog-writer-skills commands map: the three the agent runtime bots walk a small publishing town with six stops, from writing a blog post to planning, quality checks, Google and AI answers, languages and media, and tick off all 30 /blog commands in the parchment log." />

30 commands in six groups. Open one to see what is inside; the full reference is in [`docs/COMMANDS.md`](docs/COMMANDS.md).

<details>
<summary><b>Write and shape</b> (7 commands)</summary>
<br />

- <code>/blog write &lt;topic&gt;</code>: A new post: researched, written, reviewed and gated
- <code>/blog rewrite &lt;file&gt;</code>: Improve an existing post with sourced statistics (alias <code>/blog update</code>)
- <code>/blog outline &lt;topic&gt;</code>: An outline shaped by what already ranks
- <code>/blog brief &lt;topic&gt;</code>: A content brief with competitive analysis
- <code>/blog style learn &lt;paths&gt;</code>: Learn your voice from 5 to 10 of your posts
- <code>/blog persona [create | list | use | show]</code>: Writing personas with tone settings
- <code>/blog brand [init | show | update]</code>: BRAND.md and VOICE.md that every skill reads

</details>

<details>
<summary><b>Plan and research</b> (5 commands)</summary>
<br />

- <code>/blog strategy &lt;niche&gt;</code>: Positioning and the topics worth writing
- <code>/blog calendar [monthly | quarterly] [niche]</code>: An editorial calendar built on topic clusters
- <code>/blog cluster [plan | execute] &lt;seed or cluster-plan.json&gt;</code>: Plan and write a pillar with its supporting posts
- <code>/blog discourse &lt;topic&gt;</code>: What people ask on Reddit, YouTube and Hacker News, no API keys
- <code>/blog notebooklm ask &lt;question&gt;</code>: Source-grounded answers from your NotebookLM notebooks

</details>

<details>
<summary><b>Check quality</b> (6 commands)</summary>
<br />

- <code>/blog analyze &lt;file or url&gt;</code>: The 100-point score in five categories
- <code>/blog seo-check &lt;file&gt;</code>: On-page SEO checklist after writing
- <code>/blog factcheck &lt;file&gt;</code>: Fetch every cited source and check the claim
- <code>/blog audit [directory]</code>: Health check for a whole blog
- <code>/blog cannibalization [directory]</code>: Posts competing for the same keyword
- <code>/blog decay &lt;current&gt; &lt;previous&gt;</code>: Posts losing clicks, from Search Console exports

</details>

<details>
<summary><b>Search and AI answers</b> (4 commands)</summary>
<br />

- <code>/blog geo &lt;file&gt;</code>: How ready a post is to be cited by AI answers
- <code>/blog schema &lt;file&gt;</code>: JSON-LD structured data for the post
- <code>/blog google [command]</code>: PageSpeed, CrUX, Search Console, GA4, NLP, YouTube and Keyword Planner data
- <code>/blog flow [find | optimize | win | prompts | sync]</code>: FLOW framework prompts

</details>

<details>
<summary><b>More languages</b> (4 commands)</summary>
<br />

- <code>/blog multilingual &lt;topic&gt; --languages &lt;codes&gt;</code>: Write, translate, localize and add hreflang in one go
- <code>/blog translate &lt;file&gt; --to &lt;language&gt;</code>: Translation that keeps formatting, schema and charts
- <code>/blog localize &lt;file&gt; --locale &lt;locale&gt;</code>: Cultural adaptation for one market
- <code>/blog locale-audit &lt;directory&gt;</code>: Quality checks across every language version

</details>

<details>
<summary><b>Media and distribution</b> (4 commands)</summary>
<br />

- <code>/blog image [generate | edit]</code>: Hero and inline images with Gemini, after you approve the cost
- <code>/blog audio [generate | voices | setup]</code>: Narration with Gemini text to speech, after you approve the cost
- <code>/blog repurpose &lt;file&gt;</code>: Turn a post into posts for Reddit, LinkedIn, YouTube and newsletters
- <code>/blog taxonomy [suggest | sync | audit]</code>: Tags and categories for your CMS

</details>

## Meet the team

<img src="assets/readme/team.svg" width="1200" height="420" alt="The ai-blog-writer-skills team: an editor and five agents step onto a turntable one by one. Your the agent runtime session plans and renders the blog post, the researcher finds tiered sources, the writer adds a cited answer, the SEO agent checks the page, the reviewer scores it 94 out of 100 and the translator ships it with hreflang." />

<details>
<summary><b>All five agents and the editor</b></summary>
<br />

| Agent | Job | Tools |
|---|---|---|
| `/blog` (your session) | Plans the post, resolves images, charts and links, renders, runs the gates | Skills and scripts |
| [`blog-researcher`](agents/blog-researcher.md) | Current statistics from tier 1 to 3 sources, image leads, content gaps | WebSearch, WebFetch, Read, Grep, Glob |
| [`blog-writer`](agents/blog-writer.md) | Answer-first drafts with every number sourced | Read, Write, Edit, Grep, Glob |
| [`blog-seo`](agents/blog-seo.md) | Title, meta description, headings, links, canonical and Open Graph tags | Read, Grep, Glob |
| [`blog-reviewer`](agents/blog-reviewer.md) | The 100-point score and the blocking verdict | Read, Grep, Glob |
| [`blog-translator`](agents/blog-translator.md) | Native translations that keep markdown, schema and charts intact | Read, Write, Edit, Glob, Grep |

Of the five agents, only the writer and the translator can edit files. The researcher is the only agent with web access, and agents cannot start other agents: `/blog` sends each one its job.

</details>

**Who it is for:**

- **Bloggers and solo founders** who want posts they can publish without rewriting them first.
- **Content and SEO teams** that want every post scored, sourced and checked the same way.
- **Agencies** that write for several clients, in several languages, from one setup.

## Pricing

<img src="assets/readme/shop.svg" width="1200" height="420" alt="ai-blog-writer-skills pricing, same blog post at two shops: a freelance writer rings up $720 for research, a 1,500-word post, an SEO pass and a fact check, and a year of weekly posts climbs to $37,440. At the ai-blog-writer-skills stall, which is MIT licensed and runs on your the agent runtime plan, the crew fills a cart for 0 coins, ready for Google and AI answers, and the writer faints." />

<details>
<summary><b>The full comparison</b></summary>
<br />

| | Writing it yourself | Hiring a writer | AI writing apps | **ai-blog-writer-skills** |
|---|---|---|---|---|
| **Cost per post** | Your hours | $300 to $1,000 or more | A monthly plan | **Free, with your the agent runtime plan** |
| **Every statistic sourced and dated** | Depends | Depends | Rarely | **Yes, tier 1 to 3 sources** |
| **Independent review before delivery** | You | An editor, if you pay for one | No | **Yes, 90 out of 100 to ship** |
| **Checked for AI answers** | Rarely | Rarely | Sometimes | **Yes, scored out of 15** |
| **Translations with hreflang** | No | Extra cost | Sometimes | **Yes, `/blog multilingual`** |
| **Your files stay with you** | Yes | Yes | Often in their cloud | **Yes, on your machine** |

> Typical market prices, for illustration. Your numbers may differ. Generated images and narration use the paid Gemini API, and ai-blog-writer-skills asks before it spends anything.

</details>

## How a post ships

1. **It researches first.** `blog-researcher` finds current statistics from tier 1 to 3 sources, with dates, plus image leads and the gaps other posts leave open.
2. **It writes answer first.** `blog-writer` drafts the post with every number sourced, and `/blog` renders it as Markdown, HTML and PDF with a hero image.
3. **It has to pass.** `blog-reviewer` scores the exact draft that ships, and five gates check it. When a gate blocks, the draft is fixed, rendered again and reviewed again, with 3 runs in all. If the third still fails you get the diagnostic, never a half-checked post.

| Gate | What it checks |
|---|---|
| 1. Capability | The reviewer agent and a way to get a hero image are there before writing starts |
| 2. Format | `.md`, `.html`, `.pdf` and a valid hero exist, no leftover `[IMAGE]`, `[CHART]` or `[INTERNAL-LINK]` markers, clean HTML |
| 3. Visual | Screenshots at 375, 768 and 1280 pixels and in dark mode, valid JSON-LD, nothing overflowing |
| 4. Review | `blog-reviewer` gives 90 or more with zero P0 issues, on the exact draft that ships |
| 5. Links | Images resolve, links work, and the word count matches the schema |

<details>
<summary><b>See a review</b>: the scorecard the reviewer returns</summary>

```markdown
## Quality Review: Best CRM for Freelancers

### Overall Score: 94/100 - Exceptional
| Category              | Score | Max |
|-----------------------|-------|-----|
| Content Quality       | 28    | 30  |
| SEO Optimization      | 24    | 25  |
| E-E-A-T Signals       | 14    | 15  |
| Technical Elements    | 14    | 15  |
| AI Citation Readiness | 14    | 15  |

zero P0 issues found

Nonce: 3f9c1e...
BLOCKING: false (cleared review gate; 94/100 overall, no P0)
```

The nonce ties the review to the draft it read. Change the post and the gates ask for a new review. Example scores.

</details>

Every rule lives in one file: [`blog-delivery-contract.md`](skills/blog/references/blog-delivery-contract.md). Read the [architecture](docs/ARCHITECTURE.md) for the rest.

## FAQ

<details>
<summary><b>Is it really free?</b></summary>
<br />

Yes. ai-blog-writer-skills is MIT licensed and runs on your the agent runtime plan. Gemini images, narration and NotebookLM are optional, and ai-blog-writer-skills asks before using any of them.

</details>

<details>
<summary><b>Does it make up statistics?</b></summary>
<br />

It is built to stop that. Statistics must come from tier 1 to 3 sources with a date, the reviewer blocks unsupported claims that the post depends on, and `/blog factcheck` fetches each cited page to check the number is there. You should still read what you publish.

</details>

<details>
<summary><b>Do I need API keys?</b></summary>
<br />

No. Writing, reviewing and the gates work without keys, and the hero image falls back to free Openverse photos. Keys add options: Gemini for generated images and narration, Unsplash, Pexels or Pixabay for stock photos, and Google APIs for Search Console, PageSpeed and Analytics data.

</details>

<details>
<summary><b>Will my posts get cited by ChatGPT and Google AI Overviews?</b></summary>
<br />

Nobody can promise a citation. ai-blog-writer-skills writes in the shape AI answers quote: a direct answer first, sourced numbers, clear headings, FAQ sections and schema, and the reviewer scores AI citation readiness out of 15. `/blog geo` checks any post you already have.

</details>

<details>
<summary><b>How is it different from asking Claude to write a post?</b></summary>
<br />

A prompt gives you one draft. ai-blog-writer-skills runs a pipeline: research with sources, an outline, the draft, an independent review and five gates that code enforces, plus commands for everything around the post such as audits, refreshes, clusters and translations.

</details>

<details>
<summary><b>Does it work with WordPress, Next.js or Hugo?</b></summary>
<br />

Yes. It detects Next.js MDX, Astro, Hugo, Jekyll, WordPress, Ghost, 11ty, Gatsby and static HTML, and writes frontmatter, image paths and schema the way that platform expects.

</details>

<details>
<summary><b>Does my content leave my computer?</b></summary>
<br />

ai-blog-writer-skills runs inside the agent runtime, so your drafts are sent to Claude, the same as anything else you work on there. The researcher reads public web pages to find sources. Files are written to your machine. When you have no image keys, the free hero search sends the post title and a few tags to Openverse. No other service sees your content unless you turn on an optional API yourself.

</details>

<details>
<summary><b>Good to know: requirements, Blog Studio and a known warning</b></summary>
<br />

**Requirements.** the agent runtime and Python 3.11 or newer. PDF rendering and screenshots need the `presentation` extra in `pyproject.toml`.

**Blog Studio.** An optional companion UI from the upstream project is not part of this generic skill bundle and has no platform-specific install command here. This directory works without it; all pipeline state and gate checks stay in the local files and scripts.

</details>

## What's new

**v2.3.2** makes Blog Studio work with the real engine, makes paid image calls opt-in in code and tightens the review gate. **v2.3.1** added Blog Studio as an optional second plugin, and **v2.3.0** brought the safe standalone installer, which backs up what it replaces and never deletes your own files. Full notes in the [changelog](CHANGELOG.md).

## More from the same family

| Project | What it does |
|---|---|
| [External SEO CLI](https://github.com/AgriciDaniel/external-seo-cli) | SEO audits for Google and AI search, with 19 specialist agents |
| [Blog Obsidian](https://github.com/AgriciDaniel/blog-obsidian) | An AI second brain that turns your sources into a linked Obsidian wiki |
| [Blog Ads](https://github.com/AgriciDaniel/blog-ads) | Paid ads audits across 12 platforms, from Google and Meta to TikTok |
| [Banana Image](https://github.com/AgriciDaniel/banana-blog) | AI image generation for posts and social previews |
| [FLOW](https://github.com/AgriciDaniel/flow) | An evidence-led SEO framework with AI prompts (CC BY 4.0) |

**Docs:** [Installation](docs/INSTALLATION.md) · [Commands](docs/COMMANDS.md) · [Architecture](docs/ARCHITECTURE.md) · [Templates](docs/TEMPLATES.md) · [Troubleshooting](docs/TROUBLESHOOTING.md) · [MCP integration](docs/MCP-INTEGRATION.md) · [Publishing](docs/PUBLISHING.md) · [Security](.github/SECURITY.md) · [Citation](CITATION.cff)

## Star history

<a href="https://www.star-history.com/#xiaohongaiweno/my-workspace&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=xiaohongaiweno/my-workspace&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=xiaohongaiweno/my-workspace&type=Date" />
    <img alt="ai-blog-writer-skills GitHub stars over time" src="https://api.star-history.com/svg?repos=xiaohongaiweno/my-workspace&type=Date" width="720" />
  </picture>
</a>

## Supported agents

ai-blog-writer-skills runs on any Agent Skills–compatible runtime. Installation is one shared directory, not one bootstrap per agent.

| Requirement | Status (see [COMPATIBILITY.md](COMPATIBILITY.md)) | Install |
|---|---|---|
| Reads `SKILL.md`, runs Python 3.11+, provides file/shell tools | 仓库内验证 (generic protocol tests) | Copy the whole `ai-blog-writer-skills/` directory into the host's skills discovery directory |
| Any specific agent client | 真实宿主未验证 | No platform-specific entry is provided |

Real-client verification is deliberately not claimed. Only tests that actually ran in this repository are marked verified.

## Running the full writing workflow

A complete task follows one protocol in `docs/EXECUTION_PROTOCOL.md`, regardless of agent:

1. Load root `SKILL.md` → resolve absolute `BLOG_*` roots via `adapters/resolve.py`.
2. Pick the module from `docs/SKILL_REGISTRY.md` (e.g. `skills/blog-write/SKILL.md`).
3. Research → outline → draft → SEO check → fact-check → editorial review → delivery.
4. Gate 4 always runs the blocking reviewer (`agents/blog-reviewer.md`): 100-point score, ≥90, zero P0, nonce-bound `BLOCKING` line.
5. Gate 1/2/5 are executed by scripts under `scripts/`; no step is skipped when the platform lacks subagents — single-agent mode replays all five roles with `[ROLE:]` / `[HANDOFF:]` markers.

Run it manually in any agent by saying: "Use ai-blog-writer-skills to write and review a post about `<topic>`." Run the automated equivalent with `python3 -m pytest tests/test_generic_end_to_end.py -q`.

## Using a new agent host

There are no per-agent adapters to extend. One directory works everywhere:

1. Copy the whole `ai-blog-writer-skills/` directory into the new host's skills discovery directory.
2. Ensure the host can read `SKILL.md`, run Python 3.11+, and provide file/shell tools.
3. Run `python3 adapters/doctor.py --root <install-root>` to see the generic status.
4. Fill `adapters/tool-profile.json` with the host's real tool names if web or subagent capabilities are needed.
5. Never mark a host "已验证" until the full workflow has actually run inside that host's real client.

## Contributing

See [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md) and [docs/CONTRIBUTING_DEVELOPMENT.md](docs/CONTRIBUTING_DEVELOPMENT.md). Before opening a PR:

```bash
python3 -m pytest tests/                 # full suite
python3 scripts/validate_skills.py --root .
python3 scripts/validate_release.py --root .
python3 adapters/resolve.py --platform generic --root "$PWD" --format json
```

Report which checks you ran, do not lower the ≥90 / zero-P0 / 5-gate quality bar, and keep all professional knowledge in the single shared engine.

## License and contributing

MIT License, see [LICENSE](LICENSE). Contributions are welcome: read [CONTRIBUTING.md](.github/CONTRIBUTING.md) first and mention the checks you ran in your pull request. The animated scenes star the three bots from my GitHub profile; brand marks belong to their owners.

## Author

Built by **[Agrici Daniel](https://agricidaniel.com/about)**, AI Workflow Architect, with help from the [AI Marketing Hub](https://www.skool.com/ai-marketing-hub) community.

<img src="assets/readme/credits.svg" width="1200" height="420" alt="Credits for ai-blog-writer-skills, the agent runtime skill that writes reviewed blog posts. Two bots crumple drafts that scored under 90 and throw them on a bonfire while the third toasts a marshmallow, as an opening crawl rolls: Episode V, The First Draft, built by Agrici Daniel with the AI Marketing Hub community, MIT license. Continue? Star the repo." />

<p align="center">
  <a href="https://www.youtube.com/@AgriciDaniel"><img src="assets/readme/btn-youtube.svg" width="137" height="44" alt="the agent runtime tutorials and demos on YouTube" /></a>
  <a href="https://www.skool.com/ai-marketing-hub"><img src="assets/readme/btn-hub.svg" width="210" height="44" alt="AI Marketing Hub, the free community on Skool" /></a>
  <a href="https://www.skool.com/ai-marketing-hub-pro"><img src="assets/readme/btn-pro.svg" width="155" height="44" alt="AI Marketing Hub Pro community" /></a>
</p>
