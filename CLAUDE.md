# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
pip install -r requirements-dev.txt
python -m pytest -q                                   # all tests, no API key needed
python -m pytest -q tests/test_insta_auto.py::test_generate_post
python -m insta_auto make "마이야르 반응"               # calls the Claude API (billed)
python -m insta_auto render posts/<folder>            # re-render, no API call
```

Rendering (and its tests) needs a Korean font: Malgun Gothic on Windows, `fonts-nanum` on Linux, or `FONT_REGULAR` / `FONT_BOLD` set to font files.

## Architecture

CLI that turns a cooking-theory topic into an Instagram carousel. The end user is a non-developer on Windows, so user-facing text (CLI output, errors, README) is Korean and README commands are PowerShell.

- `content.py` calls Claude with structured output. The `Post` model is both the API schema (field descriptions steer length and style) and the on-disk format, so changing it affects saved posts.
- `store.py` keeps each post in `posts/<timestamp>_<topic>/` (gitignored). `post.json` is the source of truth and is meant to be edited by hand; `caption.txt` and `card_*.jpg` are derived from it by `render`.
- `cards.py` draws the cards, shrinking text to fit and raising `CardError` rather than clipping it.
- `__main__.py` prints `GenerationError` and `CardError` messages directly to the user, so they must be readable Korean.

## Not built yet

Scheduled publishing, insights reports, and comment reply drafts. These need an Instagram business/creator account and a Meta developer app. Publishing and replying must only act on items the user has approved.
