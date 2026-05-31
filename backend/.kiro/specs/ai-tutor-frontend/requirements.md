# Requirements Document

## Introduction

This document specifies the functional requirements for the AI Tutor Frontend — a premium, dark-mode web application built with Next.js, Tailwind CSS, and Framer Motion. The application provides two primary views: a session selector home page and a full-featured chat workspace. All data is mocked client-side. Requirements are derived directly from the approved design document.

## Glossary

- **App**: The AI Tutor Next.js web application
- **Home_Page**: The session selector page at route `/`
- **Chat_Page**: The main chat workspace at route `/chat`
- **Sidebar**: The left navigation panel in the Chat_Page showing curriculum and concept mastery
- **Chat_Header**: The sticky top bar in the Chat_Page showing session title, progress, and panel toggles
- **Message_List**: The scrollable feed of messages in the Chat_Page
- **Media_Panel**: The right-side panel that renders media content alongside the chat
- **Chat_Input**: The auto-resizing message input pinned to the bottom of the chat area
- **Floating_Panel**: An animated overlay panel for Knowledge Graph or Session Archive content
- **Tutor_Message**: A message from the AI tutor with a structured sub-type
- **Session**: A tutoring session with a topic, progress, and message history
- **Topic**: A subject area containing an ordered curriculum of chapters
- **Chapter**: A unit within a topic curriculum
- **Concept**: A knowledge entity tracked for mastery within a session
- **Mock_Data**: Static in-memory data used in place of a live API
- **Glassmorphic**: A visual style using `backdrop-blur`, semi-transparent backgrounds, and subtle borders

---

## Requirements

### Requirement 1: Home Page Layout and Structure

**User Story:** As a student, I want a clean, full-screen session selector page, so that I can easily start a new session or resume a recent one.

#### Acceptance Criteria

1. THE Home_Page SHALL render a full-screen layout with a `slate-900` background color and vertically centered content.
2. THE Home_Page SHALL constrain its content to a maximum width of `xl` (Tailwind `max-w-xl`) and center it horizontally.
3. THE Home_Page SHALL display a header containing a `BookOpen` icon with a glowing blue drop-shadow and an "AI Tutor" title.
4. THE Home_Page SHALL display a "New Session" card and a "Recent Sessions" card as the primary content sections.
5. WHEN the Home_Page loads, THE App SHALL load topic and session data from Mock_Data without making external network requests.

---

### Requirement 2: New Session Card

**User Story:** As a student, I want to select a topic and start a new tutoring session, so that I can begin learning.

#### Acceptance Criteria

1. THE Home_Page SHALL render a "New Session" card with glassmorphic styling (`backdrop-blur-xl`, `bg-white/5`, `rounded-2xl`, `border-white/10`, `shadow-2xl`).
2. THE Home_Page SHALL display a styled `<select>` dropdown populated with all available topics from Mock_Data.
3. WHEN a user selects a topic and initiates a session start, THE Home_Page SHALL display a loading state with the start button disabled and a spinning `Loader2` icon.
4. WHEN the loading state completes, THE App SHALL navigate to the Chat_Page route (`/chat`) with the selected topic and session identifiers as query parameters.
5. WHILE the loading state is active, THE Home_Page SHALL prevent the user from changing the topic selection or submitting again.

---

### Requirement 3: Recent Sessions Card

**User Story:** As a student, I want to see my recent sessions with progress indicators, so that I can quickly resume where I left off.

#### Acceptance Criteria

1. THE Home_Page SHALL render a "Recent Sessions" card with glassmorphic styling matching the New Session card.
2. THE Home_Page SHALL display the total count of sessions at the top of the Recent Sessions card.
3. THE Home_Page SHALL render each session row containing: session title, formatted creation date, topic name, and a horizontal gradient progress bar showing completion percentage.
4. THE Home_Page SHALL render the progress bar using a blue gradient that fills proportionally to the session's `completionPercent` value (0–100).
5. THE Home_Page SHALL implement compact pagination controls to navigate between pages of sessions.
6. WHEN a user clicks a session row, THE App SHALL navigate to the Chat_Page with that session's identifier.
7. THE Home_Page SHALL apply hover transition effects (`transition-all duration-300`) to session rows.

---

### Requirement 4: Chat Page Layout

**User Story:** As a student, I want a full-screen chat workspace that never scrolls at the outer level, so that the interface feels like a native application.

#### Acceptance Criteria

1. THE Chat_Page SHALL render a full-width, full-height (`100vh`) flex layout with no outer-level scroll.
2. THE Chat_Page SHALL compose the layout from: Sidebar (left), a main chat area (center/right), and optionally a Media_Panel.
3. THE Chat_Page SHALL load session, curriculum, concept, and message data from Mock_Data on mount.
4. IF the session identifier in the URL does not match any Mock_Data session, THEN THE App SHALL redirect the user to the Home_Page.

---

### Requirement 5: Sidebar

**User Story:** As a student, I want a sidebar showing my curriculum progress and concept mastery, so that I can track what I've learned.

#### Acceptance Criteria

1. THE Sidebar SHALL render with a width of 25% of the viewport, a minimum of 300px, and a maximum of 360px, with a `slate-800` background.
2. THE Sidebar SHALL display the app logo and the active topic name in its header section.
3. THE Sidebar SHALL render a scrollable list of chapters from the current topic's curriculum.
4. WHEN a chapter is the active chapter, THE Sidebar SHALL style it with a blue background (`bg-blue-600/90`), a glowing blue border, and white text.
5. WHEN a chapter is not the active chapter, THE Sidebar SHALL apply a hover effect (`hover:bg-slate-700/50`) and a smooth transition on mouse enter/leave.
6. THE Sidebar SHALL render a "Current Concepts" section at the bottom displaying concept mastery tags.
7. WHEN a concept has `masteryPercent === 100`, THE Sidebar SHALL render its tag with emerald green styling and a checkmark icon.
8. WHEN a concept has `masteryPercent > 0` and `masteryPercent < 100`, THE Sidebar SHALL render its tag with blue background styling.
9. WHEN a concept has `masteryPercent === 0`, THE Sidebar SHALL render its tag with slate grey styling.

---

### Requirement 6: Chat Header

**User Story:** As a student, I want a persistent header showing my session progress and quick access to panels, so that I always know where I am in the session.

#### Acceptance Criteria

1. THE Chat_Header SHALL render with sticky positioning at the top of the main chat area with a `slate-800` background.
2. THE Chat_Header SHALL display the current session title on the left side.
3. THE Chat_Header SHALL display a progress bar in the center using a gradient from blue to emerald, with the percentage value displayed as text.
4. THE Chat_Header SHALL render two pill-shaped toggle buttons on the right: "Session Archive" (with `Archive` icon) and "Knowledge Graph" (with `Network` icon).
5. WHEN a toggle button is active (its panel is visible), THE Chat_Header SHALL apply a visually distinct active style to that button.

---

### Requirement 7: Message List and Message Types

**User Story:** As a student, I want to see clearly differentiated message types in the chat, so that I can easily distinguish my messages from the tutor's structured content.

#### Acceptance Criteria

1. THE Message_List SHALL render user messages right-aligned with a `blue-600` background and `rounded-2xl` corners (with a smaller radius on the bottom-right).
2. THE Message_List SHALL render system messages centered with `amber-300` text on a pill-shaped dark background.
3. THE Message_List SHALL render tutor messages left-aligned with a `slate-800/30` background.
4. WHEN a tutor message has `subType === 'tutor_talk'`, THE Message_List SHALL render the content as formatted Markdown using `react-markdown`.
5. WHEN a tutor message has `subType === 'academic_concept'`, THE Message_List SHALL render a card with a thick left blue border, a `Book` icon, and a heading.
6. WHEN a tutor message has `subType === 'interactive_question'`, THE Message_List SHALL render a box with a `blue-500/10` background containing the question prompt.
7. WHEN a tutor message has `subType === 'telemetry'`, THE Message_List SHALL render token usage and latency statistics in a small monospace font.
8. WHEN a new message is appended to the list, THE Message_List SHALL automatically scroll to display the latest message.

---

### Requirement 8: Media Panel and Dynamic Layout

**User Story:** As a student, I want to view media content alongside the chat without losing my place in the conversation, so that I can reference visual materials while reading the tutor's explanation.

#### Acceptance Criteria

1. WHEN a tutor message contains a `media` property, THE Message_List SHALL display a "View Media" button on that message.
2. WHEN a user clicks "View Media", THE Chat_Page SHALL transition from a single-column layout to a two-column (1:1 split) layout using Framer Motion `layout` animations.
3. WHEN the two-column layout is active, THE Media_Panel SHALL appear on the right side with a sticky position (`sticky top-24`) and glassmorphic styling (`bg-slate-800/50`, `backdrop-blur-md`).
4. WHEN the two-column layout is active, THE Message_List column SHALL shrink to occupy the left half of the available space.
5. THE layout transition SHALL be fluid, using Framer Motion spring physics (`type: "spring"`, `damping: 25`, `stiffness: 200`).
6. WHEN the media type is `'image'`, THE Media_Panel SHALL render the image with a source attribution link.
7. WHEN the media type is `'video'`, THE Media_Panel SHALL render an iframe with a 16:9 aspect ratio.
8. WHEN the media type is `'table'`, THE Media_Panel SHALL render a styled Markdown table with formatted headers and borders.
9. WHEN the media type is `'diagram'`, THE Media_Panel SHALL render a Mermaid diagram placeholder.
10. WHEN a user closes the Media_Panel, THE Chat_Page SHALL transition back to single-column layout with an exit animation.

---

### Requirement 9: Chat Input

**User Story:** As a student, I want a comfortable, auto-resizing message input, so that I can type multi-line responses without the interface feeling cramped.

#### Acceptance Criteria

1. THE Chat_Input SHALL be pinned to the bottom of the main chat area with a floating, pill-shaped (`rounded-2xl`) appearance.
2. THE Chat_Input SHALL use a `<textarea>` element that automatically resizes vertically as the user types, up to a maximum height of 200px.
3. WHEN the textarea content exceeds 200px in height, THE Chat_Input SHALL make the textarea scrollable within its fixed maximum height.
4. WHEN the input contains text, THE Chat_Input SHALL display the send button with a blue (`blue-600`) active style.
5. WHEN the input is empty, THE Chat_Input SHALL display the send button in a disabled grey style.
6. WHEN a message is being processed (loading state), THE Chat_Input SHALL replace the send icon with a spinner and disable the input.
7. WHEN the user presses the `Enter` key without `Shift`, THE Chat_Input SHALL submit the message.
8. WHEN the user presses `Shift+Enter`, THE Chat_Input SHALL insert a newline without submitting.

---

### Requirement 10: Floating Panels

**User Story:** As a student, I want to access the Knowledge Graph and Session Archive as floating overlays, so that I can reference them without leaving the chat.

#### Acceptance Criteria

1. WHEN a user clicks the "Knowledge Graph" toggle button, THE Chat_Page SHALL display a floating panel (`w-[450px]`, `h-[600px]`) positioned at the top-right of the viewport.
2. WHEN a user clicks the "Session Archive" toggle button, THE Chat_Page SHALL display a floating panel with the same dimensions and position.
3. THE floating panel SHALL animate in using `AnimatePresence` with a spring animation (`type: "spring"`, `damping: 25`, `stiffness: 200`) originating from the top-right corner (`originX: 1`, `originY: 0`).
4. THE floating panel SHALL animate out with a reverse spring animation when dismissed.
5. WHEN one floating panel is open and the user opens the other, THE Chat_Page SHALL close the first panel before opening the second (mutual exclusion).
6. WHEN a user clicks the same toggle button while its panel is open, THE Chat_Page SHALL close that panel.
7. THE floating panel SHALL use glassmorphic styling consistent with other cards in the application.

---

### Requirement 11: Global Visual Design System

**User Story:** As a user, I want a consistent, premium dark-mode aesthetic throughout the application, so that the interface feels polished and professional.

#### Acceptance Criteria

1. THE App SHALL use a dark-mode color palette based on Tailwind's slate scale: `slate-900` for page backgrounds, `slate-800` for panel backgrounds, `slate-700` for secondary surfaces.
2. THE App SHALL use `blue-500`/`blue-600` as the primary accent color for interactive elements, active states, and highlights.
3. THE App SHALL use `emerald-400`/`emerald-500` to indicate mastery, success, and completion states.
4. THE App SHALL apply subtle borders using `border-white/5` or `border-slate-700/50` on glassmorphic surfaces.
5. THE App SHALL apply `transition-all duration-300` to all interactive elements that change visual state on hover or focus.
6. THE App SHALL use glassmorphic card styling (`backdrop-blur-xl`, semi-transparent backgrounds, `rounded-2xl`, `shadow-2xl`) consistently across all card components.

---

### Requirement 12: Mock Data and State Management

**User Story:** As a developer, I want all application data to be served from a static mock data layer, so that the frontend can be developed and demonstrated without a live backend.

#### Acceptance Criteria

1. THE App SHALL define all mock data (topics, sessions, chapters, concepts, messages) in a dedicated `/lib/mockData.ts` file.
2. THE Mock_Data SHALL include at least 3 topics, at least 3 sessions, at least 4 chapters per topic, at least 4 concepts per session, and at least 6 messages per session.
3. THE Mock_Data messages SHALL include at least one example of each `TutorSubType`: `tutor_talk`, `academic_concept`, `interactive_question`, and `telemetry`.
4. THE Mock_Data SHALL include at least one tutor message with a `media` property of each `MediaType`: `image`, `video`, `table`, and `diagram`.
5. THE App SHALL manage all UI state (active panels, media panel visibility, active chapter, loading states) using React component state (`useState`, `useReducer`).
6. THE App SHALL NOT make any external network requests during normal operation.
