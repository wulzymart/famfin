# Plan: FamFin — Family Finance Manager
Created: 2026-06-08
Approved: 2026-06-08 by Olawole
Trigger: "Build a family finance manager, AI integrated, track income/expenses, budget planning, categorize with AI, receipt OCR via Telegram, grocery price tracking with savings suggestions, Telegram bot for receipts and reminders, dashboard with daily/weekly/monthly/yearly views"
Settings: Self-hosted, You + spouse, Full Telegram bot, English, NGN only, Local-only
AI: Provider-agnostic (OpenRouter default, Ollama fallback), configured via .env

## Repository Guide Documents (in repo root)
- constitution.md — Coding standards, rules, and best practices (GOVERNING)
- design.md — Design system, UI patterns, and component library
- agents.md — Agent orientation and project reference

## Documents
1. Research Summary — 01-research-summary.md
2. Requirements & Specifications — 02-requirements-specifications.md
3. Compliance & Regulatory Report — 03-compliance-regulatory-report.md
4. System Architecture — 04-system-architecture.md

## Summary
FamFin is a self-hosted, local-only family finance manager for Olawole and spouse in Lagos. Python FastAPI + React + SQLite + Provider-agnostic AI (OpenRouter default) + Telegram bot. All data stays on local disk with zero cloud dependency.

## Compliance Summary
- NDPA 2023 personal/household exemption likely applies (2 users, personal use)
- SQLite encryption (SQLCipher) required, 6-year FIRS retention
- No external data transmission

## Tasks
See 05-implementation-plan.md for full task table (75 tasks)
