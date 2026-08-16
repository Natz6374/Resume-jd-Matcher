---
title: Resume JD Matcher
emoji: 🎯
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# 🎯 Resume ↔ Job Description Matcher

Paste a resume and a job description → get an instant match score, matched
skills, honest skill gaps, and AI-rewritten bullet points that better mirror
the JD's language.

Built with Streamlit + Hugging Face's **free** Inference API, hosted on
**Hugging Face Spaces**.

## Why I built this

Tailoring a resume for every job application is repetitive and easy to get
wrong — you either miss keywords the ATS is scanning for, or you don't
realize how big the skill gap actually is until an interviewer asks. This
tool automates that first pass: it scores the fit honestly, tells you what's
missing, and rewrites weak bullets to better match the role — without
fabricating skills you don't have.

## Features

- 🎯 **Match score (0–100)** — an honest fit rating, not a flattering one
- ✅ **Matched skills** — what already lines up
- ⚠️ **Gap analysis** — what's missing, so you know exactly what to learn or address in an interview
- ✍️ **Bullet rewrites** — JD-aligned phrasing for your weakest bullets
- 💡 **Actionable advice** — a short, concrete verdict
- 🆓 **Fully free to run** — Hugging Face Inference API + free Spaces hosting

## Try it

Click "Load sample data" in the sidebar for an instant demo, or paste your
own resume and a job description you're targeting.

## A note on the free tier

Hugging Face's Inference API is free but shared and rate-limited. If a model
is "cold" it may take a few seconds to spin up on first request, and you may
occasionally hit rate limits during busy periods. If one model is slow or
errors out, switch models in the sidebar dropdown.

## Tech stack

`Python` · `Streamlit` · `Hugging Face Inference API` · `Hugging Face Spaces`

## License

MIT — free to use, fork, and adapt.
