<h1 align="center">🦉 OIndex</h1>

<p align="center"><b>Google Dork Builder &amp; OSINT Search</b><br/>
70+ templates · interactive builder · batch runs · multi-domain URLs · combinator · favorites · history</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000" alt="Category ORecon"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OIndex/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Use dorks only against targets you own or are permitted to research. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · Python standard library (automation deps optional).

OIndex builds, organises and runs Google-dork / search-engine queries for OSINT.
It ships 70+ built-in templates across many categories (login, files, config,
database, cameras, vulnerabilities, cloud, api, git, pastebin, …), an interactive
dork builder, batch runs from a file, a multi-domain URL generator, a dork
combinator, favorites and session history, search-engine switching
(Google / Bing / DuckDuckGo / Startpage / Brave / Yandex), an offline
`--print-urls` mode, and TXT / JSON / CSV / HTML reports. Automated search and
clipboard are optional (`googlesearch-python`, `pyperclip`); everything else
works with the standard library.

## 💭 Why I built this

Good dorking is a library plus a workflow: a set of proven templates, a fast way
to point them at a domain, somewhere to keep the good ones, and clean output you
can hand off. I wanted that in one terminal tool — build or pick a dork, generate
the URLs offline, optionally run them, and export a report — without memorising
operators or copy-pasting into a browser bar.

## ✨ Features

- **70+ templates** across many categories (`--list-categories`)
- **Interactive dork builder** and a **template browser**
- **Batch** dork runs from a file, **multi-domain** URL generator
- **Dork combinator** — merge operators into one query
- **Favorites** and session **history** (JSON-backed)
- **Search-engine switching** — Google / Bing / DDG / Startpage / Brave / Yandex
- **Offline `--print-urls`** mode (no network needed)
- Optional automated search (`googlesearch-python`) and clipboard (`pyperclip`)
- **Reports** — TXT / JSON / CSV / **HTML**
- Interactive menu-driven TUI and a full non-interactive CLI

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: nothing else needed
- From source: Python 3.8+, standard library only
- Optional (`pip install .[automation]`): `googlesearch-python`, `pyperclip`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OIndex.git
cd OIndex
pip install .                 # core tool
pip install ".[automation]"   # + googlesearch-python & pyperclip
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
OIndex --version
```

## 🗂️ Project layout

A Python package (`oindex/`): `identity_constants`, `optional_deps`,
`terminal_size`, `logging_setup`, `colour_design_system`, `session_state`,
`dork_db`, `validation`, `search_url`, `banner`, `input_helpers`, `clipboard`,
`dork_executor`, `history`, `save_results`, `execute_widget`, the action modules
(`action_templates`, `action_builder`, `action_batch`, `action_browse`,
`action_history`, `action_multidomain`, `action_combinator`, `action_favorites`,
`action_settings`), `help_screen`, `signal_handler`, `main_menu`, `cli_mode` and
`entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OIndex/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
