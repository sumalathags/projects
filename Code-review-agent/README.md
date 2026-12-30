# Code Review Agent for Eclipse iceoryx

**Autonomous C++ code review bot** for Eclipse iceoryx with MISRA, AUTOSAR, and project-specific standards compliance checking.

## 🎯 Overview

This project implements an **MVP (Minimum Viable Product)** code review bot that:

- ✅ Automatically analyzes C++ pull requests using clang-tidy, clang analyzer, and compiler warnings
- ✅ Maps findings to MISRA C++, AUTOSAR C++14, and project-specific policies
- ✅ Posts results to GitHub as check runs and inline comments
- ✅ Tracks baseline findings and reports only new issues
- ✅ Provides SARIF output for GitHub Code Scanning integration
- ✅ Fully configurable via YAML

## 📂 Project Structure

```
Code-review-agent/
├── code-review-bot/                 # Main bot implementation ⭐
│   ├── src/
│   │   ├── review_orchestrator.py  # Analysis pipeline (550L)
│   │   ├── github_reporter.py      # GitHub integration (350L)
│   │   └── baseline_manager.py     # Deduplication (168L)
│   ├── .github/workflows/
│   │   └── code-review.yml         # GitHub Actions
│   ├── review-config.yaml          # Rule mappings & config
│   ├── setup.sh                    # Installation script
│   ├── QUICKSTART.md               # 10-min setup guide ⭐⭐
│   ├── README.md                   # Full documentation
│   ├── IMPLEMENTATION.md           # Technical guide
│   └── CHEATSHEET.md               # Quick reference
│
├── DELIVERABLES.md                 # What was built (this file's parent)
├── requirement.txt                 # Original requirements
└── README.md                       # This file
```

## 🚀 Quick Start (10 minutes)

### 1. Install the bot

```bash
cd code-review-bot
./setup.sh . /path/to/your/iceoryx/fork
```

### 2. Configure GitHub

1. Go to your fork → Settings → Secrets and variables → Actions
2. Create new secret `GITHUB_TOKEN` with a personal access token (scopes: repo, pull-requests, checks)

### 3. Test

Open a PR on your fork → Bot runs automatically!

**📖 Detailed guide:** [code-review-bot/QUICKSTART.md](code-review-bot/QUICKSTART.md)

## ✨ Key Features

### Analysis

- **Clang Compiler:** -Wall, -Wextra, -Wconversion, -Wshadow, etc.
- **clang-tidy:** 100+ checks for safety, performance, style, modern C++
- **Clang Static Analyzer:** Path-sensitive bug detection
- **Build Integration:** CMake with compile_commands.json

### Standards

- **MISRA C++** ← customizable mappings
- **AUTOSAR C++14** ← safety-critical automotive
- **Project Policies** ← iceoryx-specific rules

### GitHub Integration
