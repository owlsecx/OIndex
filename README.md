<h1 align="center">🦉 OIndex</h1>

<p align="center"><b>Google Dork Builder &amp; OSINT Search</b><br/>
100+ templates · interactive builder · batch runs · multi-domain URLs · combinator · favorites · history</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.9%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OIndex/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED OSINT AND SECURITY RESEARCH ONLY.** Use dorks only against
> targets you own or are permitted to research.

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems and data you own or have
> explicit written permission to assess. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · Python standard library (clipboard support optional).

OIndex builds, organises and runs Google-dork / search-engine queries for OSINT.
It ships 100+ built-in templates across many categories (login, files, config,
database, cameras, vulnerabilities, cloud, api, git, pastebin, …), an interactive
dork builder, batch runs from a file, a multi-domain URL generator, a dork
combinator, favorites and session history, search-engine switching
(Google / Bing / DuckDuckGo / Startpage / Brave / Yandex), an offline
`--print-urls` mode, your own templates, and TXT / JSON / CSV / HTML reports.
Automated search is optional and uses the official Brave Search API with your own
key; everything else works without one.

## 💭 Why I built this

Good dorking is a library plus a workflow: a set of proven templates, a fast way
to point them at a domain, somewhere to keep the good ones, and clean output you
can hand off. I wanted that in one terminal tool — build or pick a dork, generate
the URLs offline, optionally run them, and export a report — without memorising
operators or copy-pasting into a browser bar.

## ✨ Features

- **100+ templates** across many categories (`--list-categories`)
- **Interactive dork builder** and a **template browser**
- **Batch** dork runs from a file, **multi-domain** URL generator
- **Dork combinator** — merge operators into one query
- **Favorites** and session **history** (JSON-backed)
- **Search-engine switching** — Google / Bing / DDG / Startpage / Brave / Yandex
- **Offline `--print-urls`** mode (no network needed)
- **Your own templates** from a JSON file, added to the built-in library
- Optional **automated search** through the Brave Search API (`$BRAVE_API_KEY`) and clipboard (`pyperclip`)
- **No duplicates** — a link found by several dorks is listed once, with all of them
- **Reports** — self-contained **HTML**, TXT, JSON and CSV
- Interactive menu-driven TUI and a full non-interactive CLI

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.9+
- **Optional / third-party Python packages:** `pyperclip`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OIndex.git
cd OIndex
pip install .                 # core tool
pip install ".[clipboard]"    # + pyperclip
# or: python3 -m oindex
```

## 🚀 Usage

```bash
OIndex                                                   # interactive menu
OIndex --list-categories                                 # show template categories
OIndex --print-urls --domain example.com --category login
OIndex --print-urls --domain example.com --query 'intitle:"index of"'
OIndex --print-urls --domain example.com --category files --engine bing --num 5
OIndex --batch dorks.txt --domain example.com
OIndex --category login --domain example.com --print-urls -o login.html
OIndex --templates mine.json --category intranet --domain example.com
BRAVE_API_KEY=… OIndex --category files --domain example.com --num 20 -o files.html
OIndex --version
```

`--print-urls` writes nothing but addresses to standard output, so it can be piped.

### Your own templates

Put them in `~/.config/oindex/templates.json` (read automatically) or name a file
with `--templates`. `{domain}` is replaced by the target; a new category is created,
an existing one is extended:

```json
{
  "intranet": [
    {"name": "Wiki pages", "dork": "site:{domain} inurl:wiki", "description": "Internal wikis"}
  ]
}
```

### Automated search

Search engines answer programs with a page that needs a browser. For automated
results OIndex therefore uses the [Brave Search API](https://brave.com/search/api/):
set `BRAVE_API_KEY` to your key. Without it, OIndex opens the browser or lists the
search links. Not every Google operator exists there; `inurl:`, for example, does not.

## 🗂️ Project layout

A Python package (`oindex/`): `identity_constants`, `optional_deps`,
`terminal_size`, `htmlkit`, `own_templates`, `logging_setup`, `colour_design_system`, `session_state`,
`dork_db`, `validation`, `search_url`, `banner`, `input_helpers`, `clipboard`,
`dork_executor`, `history`, `save_results`, `execute_widget`, the action modules
(`action_templates`, `action_builder`, `action_batch`, `action_browse`,
`action_history`, `action_multidomain`, `action_combinator`, `action_favorites`,
`action_settings`), `help_screen`, `signal_handler`, `main_menu`, `cli_mode` and
`entry_point`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OIndex/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
