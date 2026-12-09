---
title: 'Reading Note Cards (type: book) & Ex Libris Marginalia Architecture'
description: 'Reading Note Card (`type: book` / `:book`) architecture: linked BookTitle/BookAuthor
  metadata bar (`BookMetaBar.svelte`), Markdown `>` excerpt vs marginalia parsing
  (`bookScroll.ts`), Ex Libris bookplate 200x190 & same-book 420x420 reader (`BookCardBody.svelte`),
  and `.book.md` backend persistence.'
date: '2026-11-17'
---

# Reading Note Cards (`type: book` / `:book`) Architecture

**Implemented In**: `cards.go`, `storage.go`, `app_capture.go`, `frontend/src/lib/bookScroll.ts`, `frontend/src/components/omnibar/BookMetaBar.svelte`, `frontend/src/components/cards/BookCardBody.svelte`

## 1. Conceptual Positioning & Decoupled Design
- **Standalone Consciousness Card**: Reading notes in Finnegan (`type: book`, file suffix `.book.md`) are 100% independent of external ebook file paths or custom URI schemes (`aiebook://`). They carry self-contained bibliographic anchors (`book_title`, `book_author`), excerpt quotes (`> ` blockquote lines), and personal marginalia commentary.
- **4-Dimensional Anchor Integration**: `CaptureBook` automatically seeds `bookTitle` and `bookAuthor` into `keywords.object` alongside user hashtags (`#tag`) and triggers `EventThoughtCaptured`, allowing reading notes to participate in `/bugu` and `/bsky` cross-network echo discovery as well as local full-card search (`SearchLocalCards`).
- **Native `@` Thread Synergy**: Chapter or passage-level multi-card rants/commentaries (`连续吐槽`) use Finnegan's native `@` thread reference mechanism (`threads`), surfacing in the 3D Peek Carousel when focusing the mother card.

## 2. OmniBar Linked Metadata Bar (`BookMetaBar.svelte`)
- **Prefix Trigger**: Entering `:book ` (or selecting `📖 读书笔记` from the `:` CardTypeDropdown) engages Writing Paper mode (`WritingPaper.svelte`) and mounts `BookMetaBar.svelte` directly above the sheet.
- **Two-Field Linked Bar**: Contains strictly two fields—`📖 书名` (`bookTitle`) and `✍️ 作者` (`bookAuthor`) (no chapter input box).
- **Historical Association & Auto-Fill**:
  - `extractBookHistory` aggregates deduplicated `(bookTitle, bookAuthor)` pairs across active stage cards (`cards`), vault cards (`localVaultPool`), and `localStorage` (`finnegan_book_history_v1`), sorted by most recent usage.
  - Pre-fills the most recently read book on mount for zero-friction sequential note-taking.
  - Selecting a book from the dropdown (or typing an exact known book title) automatically fills its linked `bookAuthor`.

## 3. Blockquote Excerpt & Ex Libris Dual-Mode Rendering (`BookCardBody.svelte` & `bookScroll.ts`)
- **Markdown Block Separation (`parseBookContentBlocks`)**:
  - Contiguous Markdown blockquote lines (`> ...`) are extracted as **Original Excerpts / Chapter Quotes (`quotes`)**.
  - Normal paragraphs are extracted as **Personal Marginalia (`comments`)**.
- **Scattered State (200×190 · Ex Libris Bookplate)**:
  - Warm cotton-paper background (`#faf7f0` -> `#f3ede0`), subtle serif `“` watermark, serif blockquote preview with left accent border, marginalia preview below, clickable foreground `#tags`, `@` thread badge, and `《书名》 · 作者` footer signature.
- **Focused State (420×420 · Immersive Marginalia & Same-Book Scroll)**:
  - Header displays `📖 《书名》 · 作者`, a book switcher dropdown when multiple books exist in the vault, and a count badge (`共 N 篇笔记`).
  - Chronologically aggregates all reading notes belonging to the selected book (`getSameBookCards`), rendering each note's Excerpt Quote Box, Markdown marginalia, and `CardImageGallery`, with double-click opening the entry in the external editor (`OpenCardInEditor`).
