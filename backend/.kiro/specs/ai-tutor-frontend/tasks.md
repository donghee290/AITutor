# Implementation Plan: AI Tutor Frontend

## Overview

Implement a premium dark-mode AI Tutor web application using Next.js 14 (App Router), Tailwind CSS, Framer Motion, Lucide React, and React Markdown. All data is mocked client-side. The implementation proceeds from project scaffolding → shared types and mock data → home page → chat page components → dynamic layout and animations → integration and wiring.

## Tasks

- [x] 1. Scaffold Next.js project and configure tooling
  - Initialize Next.js 14 project with App Router at `frontend/` using `create-next-app` with TypeScript and Tailwind CSS
  - Install dependencies: `framer-motion`, `lucide-react`, `react-markdown`
  - Configure `tailwind.config.ts` to extend the slate palette and add custom `drop-shadow` utilities for the glowing blue icon effect
  - Set up `app/globals.css` with dark-mode base styles (html/body background `slate-900`, `color-scheme: dark`)
  - _Requirements: 11.1, 11.2_

- [x] 2. Define TypeScript types and mock data
  - [x] 2.1 Create `/lib/types.ts` with all shared interfaces
    - Define `Topic`, `Session`, `Chapter`, `Concept`, `BaseMessage`, `UserMessage`, `SystemMessage`, `TutorMessageData`, `Message`, `MediaContent`, `TelemetryData` interfaces
    - Define union types: `MessageRole`, `TutorSubType`, `MediaType`
    - _Requirements: 12.1_

  - [x] 2.2 Create `/lib/mockData.ts` with comprehensive mock data
    - Export `MOCK_TOPICS` (≥3 nursing topics with id, name, description, chapterCount)
    - Export `MOCK_SESSIONS` (≥3 sessions with varying completionPercent values)
    - Export `MOCK_CHAPTERS` (≥4 chapters per topic)
    - Export `MOCK_CONCEPTS` (≥4 concepts per session with varying masteryPercent: 0, partial, 100)
    - Export `MOCK_MESSAGES` with at least one of each `TutorSubType` and at least one message with `media` of each `MediaType`
    - _Requirements: 12.2, 12.3, 12.4_

  - [ ]* 2.3 Write property tests for mock data coverage
    - **Property 14: Mock data coverage is complete**
    - **Validates: Requirements 12.2, 12.3, 12.4**

- [x] 3. Implement shared utility functions
  - [x] 3.1 Create `/lib/utils.ts` with pure utility functions
    - Implement `getConceptStatus(masteryPercent: number): 'mastered' | 'started' | 'not_started'`
    - Implement `getConceptStyles(status): string` returning Tailwind class strings
    - Implement `paginateSessions(sessions, page, perPage): Session[]`
    - Implement `formatSessionDate(isoString: string): string`
    - _Requirements: 5.7, 5.8, 5.9, 3.3, 3.5_

  - [ ]* 3.2 Write property tests for utility functions
    - **Property 1: Concept mastery styling matches classification** — test all three branches with fast-check `fc.integer({ min: 0, max: 100 })`
    - **Property 2: Pagination never exceeds page size** — test with `fc.array(fc.record(...))`, `fc.integer({ min: 1 })`, `fc.integer({ min: 1 })`
    - **Property 15: Session date formatting is total** — test with `fc.date()` converted to ISO string
    - **Validates: Requirements 5.7, 5.8, 5.9, 3.3, 3.4, 3.5**

- [x] 4. Build Home Page
  - [x] 4.1 Create `/app/page.tsx` with full-screen layout
    - Implement `'use client'` page component with `HomePageState` (selectedTopicId, isLoading, currentPage)
    - Render full-screen centered layout: `min-h-screen flex flex-col items-center justify-center bg-slate-900`
    - Render header with `BookOpen` icon (Lucide, with `drop-shadow-[0_0_12px_rgba(59,130,246,0.8)]`) and "AI Tutor" title
    - Constrain content with `max-w-xl w-full mx-auto px-4`
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 4.2 Create `NewSessionCard` component
    - Implement glassmorphic card: `backdrop-blur-xl bg-white/5 rounded-2xl border border-white/10 shadow-2xl p-6`
    - Render styled `<select>` dropdown populated from `MOCK_TOPICS`
    - Implement loading state: disable select + button, show `Loader2` with `animate-spin`
    - Implement `handleStartSession` with 800ms simulated delay then `router.push('/chat?...')`
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [ ]* 4.3 Write property test for topic dropdown completeness
    - **Property 4: Topic dropdown options match mock data**
    - **Validates: Requirements 2.2**

  - [x] 4.4 Create `RecentSessionsCard` component
    - Implement glassmorphic card matching `NewSessionCard` styling
    - Display total session count
    - Render session rows: title, `formatSessionDate(createdAt)`, topicName, gradient progress bar (`bg-gradient-to-r from-blue-500 to-blue-600`, width = `${completionPercent}%`)
    - Apply `hover:bg-white/5 transition-all duration-300` to session rows
    - Implement pagination: slice sessions by `currentPage` and `sessionsPerPage=5`, render prev/next controls
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

  - [ ]* 4.5 Write property test for session row rendering
    - **Property 3: Session row renders all required fields**
    - **Validates: Requirements 3.3, 3.4**

- [x] 5. Checkpoint — Home page complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Build Sidebar component
  - [x] 6.1 Create `/components/Sidebar.tsx`
    - Implement `SidebarProps` interface
    - Apply width constraints: `w-1/4 min-w-[300px] max-w-[360px] bg-slate-800 flex flex-col h-full`
    - Render header with app logo (BookOpen icon) and active topic name
    - Render scrollable chapter list with `overflow-y-auto flex-1`
    - Apply active chapter styles: `bg-blue-600/90 border border-blue-400/50 shadow-[0_0_12px_rgba(59,130,246,0.4)] text-white`
    - Apply inactive chapter styles: `text-slate-300 hover:bg-slate-700/50 hover:text-white transition-all duration-200`
    - Render "Current Concepts" section using `getConceptStatus` and `getConceptStyles`
    - Render `Check` icon (Lucide) on mastered concepts
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9_

  - [ ]* 6.2 Write property tests for Sidebar concept and chapter rendering
    - **Property 1: Concept mastery styling matches classification** (component-level)
    - **Property 5: Message role determines alignment and background styling** (chapter active state)
    - **Validates: Requirements 5.3, 5.4, 5.7, 5.8, 5.9**

- [x] 7. Build ChatHeader component
  - [x] 7.1 Create `/components/ChatHeader.tsx`
    - Implement `ChatHeaderProps` interface
    - Apply sticky header: `sticky top-0 z-10 bg-slate-800 border-b border-white/5 px-4 py-3 flex items-center`
    - Render session title on the left
    - Render progress bar in center: outer `bg-slate-700 rounded-full h-2`, inner `bg-gradient-to-r from-blue-500 to-emerald-500 h-full rounded-full transition-all duration-300`, width = `${progressPercent}%`
    - Render percentage text next to bar
    - Render two pill-shaped toggle buttons: `rounded-full px-3 py-1.5 text-sm flex items-center gap-1.5 transition-all duration-200`
    - Active button style: `bg-blue-600 text-white`; inactive: `bg-slate-700 text-slate-300 hover:bg-slate-600`
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [ ]* 7.2 Write property test for progress bar rendering
    - **Property 6 (partial): Progress bar width matches progressPercent**
    - **Validates: Requirements 6.3**

- [x] 8. Build message rendering components
  - [x] 8.1 Create `/components/messages/UserMessage.tsx`
    - Render right-aligned bubble: `flex justify-end`, inner `bg-blue-600 text-white rounded-2xl rounded-br-sm px-4 py-2 max-w-[75%]`
    - _Requirements: 7.1_

  - [x] 8.2 Create `/components/messages/SystemMessage.tsx`
    - Render centered pill: `flex justify-center`, inner `bg-slate-800 text-amber-300 text-sm px-4 py-1.5 rounded-full`
    - _Requirements: 7.2_

  - [x] 8.3 Create `/components/messages/TutorMessage.tsx`
    - Implement `TutorMessageProps` with `onShowMedia` callback
    - Render left-aligned container: `flex justify-start`, inner `bg-slate-800/30 rounded-2xl px-4 py-3 max-w-[85%]`
    - Switch on `subType`:
      - `tutor_talk`: render `<ReactMarkdown>` with prose styling
      - `academic_concept`: render card with `border-l-4 border-blue-500 pl-4`, `Book` icon, heading in `font-semibold text-blue-300`, content via ReactMarkdown
      - `interactive_question`: render `bg-blue-500/10 border border-blue-500/20 rounded-xl p-4` with question content
      - `telemetry`: render `font-mono text-xs text-slate-500` with token counts and latency
    - If `message.media` is defined, render "View Media" button: `bg-blue-600/20 hover:bg-blue-600/40 text-blue-300 text-sm px-3 py-1 rounded-lg transition-all duration-200`
    - _Requirements: 7.3, 7.4, 7.5, 7.6, 7.7_

  - [ ]* 8.4 Write property tests for message rendering
    - **Property 5: Message role determines alignment and background styling**
    - **Property 6: Tutor message subType determines rendered structure**
    - **Property 7: Media button presence matches media content**
    - **Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 8.1**

- [x] 9. Build MessageList component
  - [x] 9.1 Create `/components/MessageList.tsx`
    - Implement `MessageListProps` interface
    - Render `overflow-y-auto flex-1 px-4 py-4 space-y-4` scrollable container
    - Map messages to correct sub-component based on `role`
    - Implement auto-scroll: `useRef` on a bottom sentinel div, call `scrollIntoView({ behavior: 'smooth' })` when messages array changes
    - Pass `onShowMedia` callback to `TutorMessage` components
    - _Requirements: 7.1, 7.2, 7.3, 7.8_

- [x] 10. Build MediaPanel component
  - [x] 10.1 Create `/components/MediaPanel.tsx`
    - Implement `MediaPanelProps` interface
    - Apply glassmorphic card: `bg-slate-800/50 backdrop-blur-md rounded-2xl border border-white/10 p-4 sticky top-24`
    - Render close button in header
    - Switch on `media.type`:
      - `image`: render `<img>` with `rounded-lg` + source attribution `<a>` link
      - `video`: render `<div className="aspect-video">` containing `<iframe>`
      - `table`: render `<ReactMarkdown>` with table-specific prose styles (styled `<th>` and `<td>` with borders)
      - `diagram`: render placeholder `<div>` with Mermaid code block and "Diagram Preview" label
    - Render `media.caption` if present
    - _Requirements: 8.3, 8.6, 8.7, 8.8, 8.9_

  - [ ]* 10.2 Write property tests for MediaPanel rendering
    - **Property 8: Media type determines rendered content element**
    - **Validates: Requirements 8.6, 8.7, 8.8, 8.9**

- [x] 11. Build ChatInput component
  - [x] 11.1 Create `/components/ChatInput.tsx`
    - Implement `ChatInputProps` interface
    - Render `sticky bottom-0 px-4 pb-4` wrapper
    - Render `rounded-2xl bg-slate-800 border border-white/10 shadow-2xl` floating container
    - Implement `<textarea>` with `useRef` and `handleTextareaResize`: reset to `auto`, set to `Math.min(scrollHeight, 200)px`
    - Apply `resize-none overflow-y-auto` to textarea
    - Implement `onKeyDown`: submit on `Enter` (without Shift), newline on `Shift+Enter`
    - Render send button: `bg-blue-600` when value is non-empty, `bg-slate-700 cursor-not-allowed` when empty
    - Show `Loader2 animate-spin` icon when `isLoading` is true
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7, 9.8_

  - [ ]* 11.2 Write property tests for ChatInput behavior
    - **Property 10: Send button state reflects input content**
    - **Property 11: Keyboard submission behavior is correct**
    - **Property 12: Textarea height is bounded**
    - **Validates: Requirements 9.2, 9.3, 9.4, 9.5, 9.7, 9.8**

- [x] 12. Checkpoint — All individual components complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 13. Build FloatingPanel component
  - [x] 13.1 Create `/components/FloatingPanel.tsx`
    - Implement `FloatingPanelProps` interface
    - Render `fixed top-20 right-4 z-50 w-[450px] h-[600px]` positioned container
    - Apply glassmorphic styling: `bg-slate-800/90 backdrop-blur-xl rounded-2xl border border-white/10 shadow-2xl`
    - Wrap with `AnimatePresence` in parent; apply `motion.div` with:
      - `initial={{ opacity: 0, scale: 0.9 }}`
      - `animate={{ opacity: 1, scale: 1 }}`
      - `exit={{ opacity: 0, scale: 0.9 }}`
      - `transition={{ type: 'spring', damping: 25, stiffness: 200 }}`
      - `style={{ originX: 1, originY: 0 }}`
    - Render panel header with title, icon, and close button
    - Render `children` in scrollable body
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.7_

- [x] 14. Build Chat Page and wire dynamic layout
  - [x] 14.1 Create `/app/chat/page.tsx` with full layout
    - Implement `'use client'` page component
    - Read `sessionId` and `topicId` from `useSearchParams()`
    - Load session, chapters, concepts, and messages from Mock_Data on mount; redirect to `/` if session not found
    - Manage state: `showMediaPanel`, `activeMedia`, `showKnowledgeGraph`, `showSessionArchive`, `activeChapterId`, `messages`, `inputValue`, `isLoading`
    - Render `h-screen flex overflow-hidden bg-slate-900` root layout
    - Render `<Sidebar>` on the left
    - Render main area as `flex flex-col flex-1 overflow-hidden`
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [x] 14.2 Implement dynamic 1-column ↔ 2-column layout transition
    - Wrap the chat column and media panel in a `<motion.div layout>` flex container
    - Chat column: `<motion.div layout>` with `className={showMediaPanel ? 'w-1/2' : 'flex-1'}` and `overflow-hidden flex flex-col`
    - Media panel: wrapped in `<AnimatePresence>`, rendered as `<motion.div layout initial={{ opacity: 0, x: 40 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 40 }} transition={{ type: 'spring', damping: 25, stiffness: 200 }} className="w-1/2 overflow-y-auto">`
    - Implement `handleShowMedia(media)` and `handleHideMedia()` handlers
    - _Requirements: 8.2, 8.3, 8.4, 8.5, 8.10_

  - [x] 14.3 Implement floating panel toggle logic with mutual exclusion
    - Implement `handleToggleKnowledgeGraph`: toggle `showKnowledgeGraph`, set `showSessionArchive` to false if opening
    - Implement `handleToggleSessionArchive`: toggle `showSessionArchive`, set `showKnowledgeGraph` to false if opening
    - Render `<AnimatePresence>` blocks for both `FloatingPanel` instances
    - Pass toggle handlers to `ChatHeader`
    - _Requirements: 10.1, 10.2, 10.5, 10.6_

  - [ ]* 14.4 Write property tests for Chat Page state logic
    - **Property 9: Floating panel mutual exclusion**
    - **Property 13: Invalid session ID triggers redirect**
    - **Validates: Requirements 4.4, 10.5**

- [x] 15. Apply global design system and polish
  - [x] 15.1 Audit all components for design system compliance
    - Verify slate palette usage: `slate-900` backgrounds, `slate-800` panels, `slate-700` secondary surfaces
    - Verify accent colors: `blue-500`/`blue-600` for interactive elements, `emerald-400`/`emerald-500` for mastery
    - Verify border styles: `border-white/5` or `border-slate-700/50` on glassmorphic surfaces
    - Verify `transition-all duration-300` on all hover/focus state changes
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 11.6_

  - [x] 15.2 Add `react-markdown` prose styling
    - Configure Tailwind Typography plugin or add custom prose styles for markdown content in tutor messages
    - Style markdown tables in `MediaPanel` with `border-collapse`, styled `<th>` (`bg-slate-700 text-slate-200`), and `<td>` (`border border-slate-600`)
    - _Requirements: 7.4, 8.8_

- [ ] 16. Final checkpoint — Full integration
  - Ensure all tests pass, ask the user if questions arise.
  - Verify the home page → chat page navigation flow works end-to-end
  - Verify media panel open/close cycle with layout animation
  - Verify floating panel mutual exclusion behavior
  - Verify all four tutor message sub-types render correctly with mock data

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests use `fast-check` (TypeScript-native PBT library)
- All data is mocked — no backend integration is required
- The `frontend/` directory is the Next.js project root; run `npm run dev` from there to start the dev server
