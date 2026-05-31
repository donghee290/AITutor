# Design Document: AI Tutor Frontend

## Overview

A premium, dark-mode AI Tutor web application built with Next.js (App Router), Tailwind CSS, Framer Motion, and Lucide React. The application provides a two-page experience: a session selector home page and a full-featured chat workspace with a dynamic layout that adapts when media content is present. All data is mocked client-side; the UI is fully interactive with smooth animations and glassmorphic styling throughout.

The design prioritizes visual depth (slate palette + glassmorphism), fluid motion (Framer Motion layout animations), and structured content rendering (typed tutor message sub-types). The chat workspace is the core experience — a three-panel layout (sidebar, chat area, optional media panel) that transitions smoothly between 1-column and 2-column modes.

## Architecture

```mermaid
graph TD
    A[Next.js App Router] --> B[Home Page /app/page.tsx]
    A --> C[Chat Page /app/chat/page.tsx]

    B --> D[SessionSelector Component]
    D --> E[NewSessionCard]
    D --> F[RecentSessionsCard]

    C --> G[ChatLayout]
    G --> H[Sidebar]
    G --> I[ChatMain]
    G --> J[FloatingPanels]

    I --> K[ChatHeader]
    I --> L[MessageList]
    I --> M[MediaPanel]
    I --> N[ChatInput]

    J --> O[KnowledgeGraphPanel]
    J --> P[SessionArchivePanel]

    L --> Q[UserMessage]
    L --> R[SystemMessage]
    L --> S[TutorMessage]
    S --> T[TutorTalk]
    S --> U[AcademicConcept]
    S --> V[InteractiveQuestion]
    S --> W[TelemetryMessage]

    X[Mock Data Layer] --> B
    X --> C
```

## Sequence Diagrams

### Session Start Flow

```mermaid
sequenceDiagram
    participant U as User
    participant H as HomePage
    participant R as Router
    participant C as ChatPage
    participant M as MockData

    U->>H: Selects topic from dropdown
    U->>H: Clicks "Start Session"
    H->>H: Show loading state (Loader2 spinner)
    H->>M: Fetch mock session data
    M-->>H: Return session + chat history
    H->>R: router.push('/chat?sessionId=...')
    R->>C: Load ChatPage
    C->>M: Load mock messages for session
    M-->>C: Return structured message array
    C->>C: Render Sidebar + MessageList + ChatInput
```

### Media Panel Toggle Flow

```mermaid
sequenceDiagram
    participant U as User
    participant ML as MessageList
    participant MP as MediaPanel
    participant FM as FramerMotion

    U->>ML: Clicks "View Media" button on tutor message
    ML->>FM: Trigger layout animation
    FM->>ML: Animate chat column width shrink (flex-1 → constrained)
    FM->>MP: Animate media panel slide in from right
    MP->>MP: Render media content (image/video/table/diagram)
    U->>ML: Clicks "Close Media"
    ML->>FM: Trigger reverse layout animation
    FM->>MP: AnimatePresence exit animation
    FM->>ML: Animate chat column expand back
```

### Floating Panel Toggle Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CH as ChatHeader
    participant FP as FloatingPanel
    participant FM as FramerMotion

    U->>CH: Clicks "Knowledge Graph" or "Session Archive" button
    CH->>FP: Toggle panel visibility state
    FP->>FM: AnimatePresence mounts panel
    FM->>FP: Spring animation (scale + opacity from top-right origin)
    U->>CH: Clicks same button again
    CH->>FP: Toggle off
    FM->>FP: AnimatePresence exit (reverse spring)
```

## Components and Interfaces

### Component: HomePage (`/app/page.tsx`)

**Purpose**: Session selector landing page. Allows users to start a new session or resume a recent one.

**Interface**:
```typescript
// No props — top-level page component
// Internal state:
interface HomePageState {
  selectedTopicId: string
  isLoading: boolean
  currentPage: number
}
```

**Responsibilities**:
- Render full-screen centered layout with slate-900 background
- Display `NewSessionCard` with topic dropdown
- Display `RecentSessionsCard` with paginated session list
- Handle navigation to `/chat` on session start

---

### Component: NewSessionCard

**Purpose**: Glassmorphic card for starting a new tutoring session.

**Interface**:
```typescript
interface NewSessionCardProps {
  topics: Topic[]
  selectedTopicId: string
  isLoading: boolean
  onTopicChange: (topicId: string) => void
  onStart: () => void
}
```

**Responsibilities**:
- Render styled `<select>` dropdown with topic options
- Show `Loader2` spinner when `isLoading` is true
- Disable controls during loading state
- Apply glassmorphic styles: `backdrop-blur-xl bg-white/5 rounded-2xl border border-white/10 shadow-2xl`

---

### Component: RecentSessionsCard

**Purpose**: Glassmorphic card listing recent sessions with progress indicators.

**Interface**:
```typescript
interface RecentSessionsCardProps {
  sessions: Session[]
  currentPage: number
  sessionsPerPage: number
  onPageChange: (page: number) => void
  onSessionSelect: (sessionId: string) => void
}
```

**Responsibilities**:
- Display total session count
- Render each session row: title, date, topic name, gradient progress bar
- Implement compact pagination controls
- Apply hover transitions on session rows

---

### Component: Sidebar (`/components/Sidebar.tsx`)

**Purpose**: Left navigation panel showing curriculum index and concept mastery.

**Interface**:
```typescript
interface SidebarProps {
  session: Session
  curriculum: Chapter[]
  activeChapterId: string
  concepts: Concept[]
  onChapterSelect: (chapterId: string) => void
}
```

**Responsibilities**:
- Render app logo + active topic name in header
- Render scrollable chapter list with active/inactive states
- Render concept mastery tags at bottom (mastered/started/not-started)
- Width: 25% of viewport, min 300px, max 360px

---

### Component: ChatHeader (`/components/ChatHeader.tsx`)

**Purpose**: Sticky top bar for the chat workspace.

**Interface**:
```typescript
interface ChatHeaderProps {
  sessionTitle: string
  progressPercent: number
  showKnowledgeGraph: boolean
  showSessionArchive: boolean
  onToggleKnowledgeGraph: () => void
  onToggleSessionArchive: () => void
}
```

**Responsibilities**:
- Display session title on the left
- Render animated progress bar (gradient blue→emerald) with percentage text in the center
- Render two pill-shaped toggle buttons on the right
- Sticky positioning within the chat main area

---

### Component: MessageList (`/components/MessageList.tsx`)

**Purpose**: Scrollable message feed with dynamic layout switching for media content.

**Interface**:
```typescript
interface MessageListProps {
  messages: Message[]
  showMediaPanel: boolean
  activeMedia: MediaContent | null
  onShowMedia: (media: MediaContent) => void
  onHideMedia: () => void
}
```

**Responsibilities**:
- Render all message types with correct alignment and styling
- Detect media content in tutor messages and show "View Media" button
- Trigger Framer Motion `layout` animation when `showMediaPanel` toggles
- Manage scroll position (auto-scroll to latest message)

---

### Component: MediaPanel (`/components/MediaPanel.tsx`)

**Purpose**: Sticky right panel that renders media content alongside the chat.

**Interface**:
```typescript
interface MediaPanelProps {
  media: MediaContent
  onClose: () => void
}
```

**Responsibilities**:
- Render image with source link
- Render video as 16:9 iframe
- Render markdown table with styled headers and borders
- Render Mermaid diagram placeholder
- Glassmorphic card: `bg-slate-800/50 backdrop-blur-md`
- Sticky positioning: `sticky top-24`

---

### Component: ChatInput (`/components/ChatInput.tsx`)

**Purpose**: Auto-resizing message input pinned to the bottom of the chat area.

**Interface**:
```typescript
interface ChatInputProps {
  value: string
  isLoading: boolean
  onChange: (value: string) => void
  onSubmit: (message: string) => void
}
```

**Responsibilities**:
- Auto-resize textarea as content grows
- Show blue send button when text is present, grey when empty
- Show spinner icon when `isLoading` is true
- Submit on Enter key (Shift+Enter for newline)
- Pill-shaped / rounded-2xl styling, floating appearance

---

### Component: FloatingPanel (`/components/FloatingPanel.tsx`)

**Purpose**: Reusable animated floating panel for Knowledge Graph and Session Archive.

**Interface**:
```typescript
interface FloatingPanelProps {
  isVisible: boolean
  title: string
  icon: React.ReactNode
  children: React.ReactNode
  onClose: () => void
}
```

**Responsibilities**:
- Render as `w-[450px] h-[600px]` panel positioned `fixed top-20 right-4`
- Use `AnimatePresence` + spring animation: `{ type: "spring", damping: 25, stiffness: 200 }`
- Transform origin: top-right (`originX: 1, originY: 0`)
- Glassmorphic styling with close button

---

### Component: TutorMessage Sub-types

**Purpose**: Render structured tutor message content based on `subType` field.

**Interface**:
```typescript
interface TutorMessageProps {
  message: TutorMessageData
  onShowMedia: (media: MediaContent) => void
}

// Sub-type rendering:
// subType === 'tutor_talk'       → ReactMarkdown prose
// subType === 'academic_concept' → Card with thick left blue border + Book icon + heading
// subType === 'interactive_question' → Box with blue-500/10 bg + question prompt
// subType === 'telemetry'        → Small mono font, token usage + latency stats
```

## Data Models

### Topic

```typescript
interface Topic {
  id: string
  name: string
  description: string
  chapterCount: number
}
```

### Session

```typescript
interface Session {
  id: string
  title: string
  topicId: string
  topicName: string
  createdAt: string          // ISO date string
  completionPercent: number  // 0–100
  messageCount: number
  activeChapterId: string
}
```

### Chapter

```typescript
interface Chapter {
  id: string
  topicId: string
  title: string
  order: number
  isActive: boolean
}
```

### Concept

```typescript
interface Concept {
  id: string
  name: string
  masteryPercent: number  // 0–100
  // 100 → mastered (emerald), >0 → started (blue), 0 → not started (slate)
}
```

### Message

```typescript
type MessageRole = 'user' | 'system' | 'tutor'
type TutorSubType = 'tutor_talk' | 'academic_concept' | 'interactive_question' | 'telemetry'

interface BaseMessage {
  id: string
  role: MessageRole
  timestamp: string
}

interface UserMessage extends BaseMessage {
  role: 'user'
  content: string
}

interface SystemMessage extends BaseMessage {
  role: 'system'
  content: string
}

interface TutorMessageData extends BaseMessage {
  role: 'tutor'
  subType: TutorSubType
  content: string
  heading?: string          // for 'academic_concept'
  media?: MediaContent      // optional media attachment
  telemetry?: TelemetryData // for 'telemetry' subType
}

type Message = UserMessage | SystemMessage | TutorMessageData
```

### MediaContent

```typescript
type MediaType = 'image' | 'video' | 'table' | 'diagram'

interface MediaContent {
  type: MediaType
  url?: string           // for image/video
  sourceLabel?: string   // for image source link
  markdownTable?: string // for table type
  diagramCode?: string   // for diagram type (Mermaid)
  caption?: string
}
```

### TelemetryData

```typescript
interface TelemetryData {
  promptTokens: number
  completionTokens: number
  totalTokens: number
  latencyMs: number
  model: string
}
```

### Mock Data Structure

```typescript
// /lib/mockData.ts
export const MOCK_TOPICS: Topic[] = [
  {
    id: 'nursing-fundamentals',
    name: 'Nursing Fundamentals',
    description: 'Core principles of nursing practice',
    chapterCount: 8
  },
  {
    id: 'pharmacology',
    name: 'Pharmacology',
    description: 'Drug classifications, mechanisms, and nursing implications',
    chapterCount: 12
  },
  {
    id: 'medical-surgical',
    name: 'Medical-Surgical Nursing',
    description: 'Care of adult patients with medical and surgical conditions',
    chapterCount: 15
  }
]

export const MOCK_SESSIONS: Session[] = [
  {
    id: 'session-001',
    title: 'Introduction to Vital Signs',
    topicId: 'nursing-fundamentals',
    topicName: 'Nursing Fundamentals',
    createdAt: '2024-01-15T10:30:00Z',
    completionPercent: 75,
    messageCount: 24,
    activeChapterId: 'chapter-003'
  },
  // ... additional sessions
]

export const MOCK_MESSAGES: TutorMessageData[] = [
  // tutor_talk example
  {
    id: 'msg-001',
    role: 'tutor',
    subType: 'tutor_talk',
    content: 'Welcome! Today we\'ll explore **vital signs** and their clinical significance...',
    timestamp: '2024-01-15T10:30:05Z'
  },
  // academic_concept example with media
  {
    id: 'msg-002',
    role: 'tutor',
    subType: 'academic_concept',
    heading: 'Blood Pressure Measurement',
    content: 'Blood pressure is the force exerted by circulating blood on vessel walls...',
    timestamp: '2024-01-15T10:31:00Z',
    media: {
      type: 'image',
      url: 'https://example.com/bp-diagram.png',
      sourceLabel: 'American Heart Association',
      caption: 'Sphygmomanometer placement diagram'
    }
  },
  // interactive_question example
  {
    id: 'msg-003',
    role: 'tutor',
    subType: 'interactive_question',
    content: 'A patient\'s blood pressure reads 145/92 mmHg. How would you classify this reading?',
    timestamp: '2024-01-15T10:32:00Z'
  },
  // telemetry example
  {
    id: 'msg-004',
    role: 'tutor',
    subType: 'telemetry',
    content: '',
    timestamp: '2024-01-15T10:32:01Z',
    telemetry: {
      promptTokens: 512,
      completionTokens: 128,
      totalTokens: 640,
      latencyMs: 843,
      model: 'gpt-4o'
    }
  }
]
```

## Algorithmic Pseudocode

### Dynamic Layout Algorithm (Media Panel Toggle)

```typescript
// ChatPage state management
interface ChatPageState {
  showMediaPanel: boolean
  activeMedia: MediaContent | null
  showKnowledgeGraph: boolean
  showSessionArchive: boolean
}

function handleShowMedia(media: MediaContent): void {
  // Precondition: media is a valid MediaContent object
  setActiveMedia(media)
  setShowMediaPanel(true)
  // Postcondition: showMediaPanel === true, activeMedia === media
  // Framer Motion layout prop on parent div triggers smooth column transition
}

function handleHideMedia(): void {
  setShowMediaPanel(false)
  // AnimatePresence handles exit animation before unmounting MediaPanel
  // After exit completes: activeMedia can be cleared
  setTimeout(() => setActiveMedia(null), 300) // match exit duration
}
```

### Layout Transition Structure

```typescript
// In ChatPage render:
<motion.div
  layout
  className={`flex flex-1 overflow-hidden transition-all duration-300 ${
    showMediaPanel ? 'gap-4' : ''
  }`}
>
  {/* Chat column — shrinks when media panel is open */}
  <motion.div
    layout
    className={`flex flex-col overflow-hidden ${
      showMediaPanel ? 'w-1/2' : 'flex-1'
    }`}
  >
    <MessageList ... />
    <ChatInput ... />
  </motion.div>

  {/* Media panel — AnimatePresence for mount/unmount */}
  <AnimatePresence>
    {showMediaPanel && activeMedia && (
      <motion.div
        layout
        initial={{ opacity: 0, x: 40 }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: 40 }}
        transition={{ type: 'spring', damping: 25, stiffness: 200 }}
        className="w-1/2 overflow-y-auto"
      >
        <MediaPanel media={activeMedia} onClose={handleHideMedia} />
      </motion.div>
    )}
  </AnimatePresence>
</motion.div>
```

### Concept Mastery Classification

```typescript
function getConceptStatus(masteryPercent: number): 'mastered' | 'started' | 'not_started' {
  // Precondition: 0 <= masteryPercent <= 100
  if (masteryPercent === 100) return 'mastered'
  if (masteryPercent > 0) return 'started'
  return 'not_started'
  // Postcondition: returns exactly one of three status values
}

function getConceptStyles(status: 'mastered' | 'started' | 'not_started'): string {
  const styleMap = {
    mastered: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
    started: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    not_started: 'bg-slate-700/50 text-slate-400 border-slate-600/30'
  }
  return styleMap[status]
}
```

### Auto-Resize Textarea Algorithm

```typescript
function handleTextareaResize(
  textareaRef: React.RefObject<HTMLTextAreaElement>
): void {
  // Precondition: textareaRef.current is a mounted textarea element
  const textarea = textareaRef.current
  if (!textarea) return
  textarea.style.height = 'auto'           // reset to measure scrollHeight
  textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`
  // Postcondition: textarea height is between default and 200px max
  // Loop invariant: height never exceeds 200px regardless of content length
}
```

## Key Functions with Formal Specifications

### `renderTutorMessage(message: TutorMessageData): JSX.Element`

**Preconditions:**
- `message.role === 'tutor'`
- `message.subType` is one of: `'tutor_talk' | 'academic_concept' | 'interactive_question' | 'telemetry'`
- `message.content` is a string (may be empty for telemetry)

**Postconditions:**
- Returns a valid JSX element
- For `academic_concept`: element contains a heading and left blue border
- For `telemetry`: element uses monospace font and displays token/latency data
- For `interactive_question`: element has `bg-blue-500/10` background
- If `message.media` is defined: element includes a "View Media" button

**Loop Invariants:** N/A (switch/match, no loops)

---

### `paginateSessions(sessions: Session[], page: number, perPage: number): Session[]`

**Preconditions:**
- `sessions` is a non-empty array
- `page >= 1`
- `perPage >= 1`

**Postconditions:**
- Returns a slice of `sessions` of length `<= perPage`
- Returned sessions are from index `(page-1)*perPage` to `page*perPage - 1`
- If `page` exceeds total pages, returns empty array

---

### `formatSessionDate(isoString: string): string`

**Preconditions:**
- `isoString` is a valid ISO 8601 date string

**Postconditions:**
- Returns a human-readable date string (e.g., "Jan 15, 2024")
- Never throws for valid ISO strings

## Example Usage

```typescript
// Starting a new session from HomePage
const handleStartSession = async () => {
  setIsLoading(true)
  // Simulate API delay with mock data
  await new Promise(resolve => setTimeout(resolve, 800))
  router.push(`/chat?topicId=${selectedTopicId}&sessionId=new`)
}

// Rendering message list with media detection
const messagesWithMedia = messages.filter(
  (m): m is TutorMessageData => m.role === 'tutor' && !!m.media
)

// Toggling floating panel (only one open at a time)
const handleToggleKnowledgeGraph = () => {
  setShowKnowledgeGraph(prev => !prev)
  if (showSessionArchive) setShowSessionArchive(false)
}

// Chapter active state styling
const getChapterClassName = (chapter: Chapter, activeId: string) =>
  chapter.id === activeId
    ? 'bg-blue-600/90 border border-blue-400/50 shadow-[0_0_12px_rgba(59,130,246,0.4)] text-white'
    : 'text-slate-300 hover:bg-slate-700/50 hover:text-white transition-all duration-200'
```

## Error Handling

### Error Scenario 1: Topic Load Failure

**Condition**: Mock topic data fails to load (simulated error)
**Response**: Display error state in `NewSessionCard` with retry button
**Recovery**: Re-fetch mock data on retry click

### Error Scenario 2: Invalid Session ID in URL

**Condition**: `sessionId` query param doesn't match any mock session
**Response**: Redirect to home page with `router.replace('/')`
**Recovery**: User selects a valid session from the home page

### Error Scenario 3: Media Content Render Failure

**Condition**: Image URL fails to load, iframe fails to render
**Response**: Show placeholder with error icon and caption text
**Recovery**: User can close the media panel and continue chatting

### Error Scenario 4: Textarea Resize Edge Case

**Condition**: Content exceeds 200px max height
**Response**: Textarea becomes scrollable within its fixed max height
**Recovery**: Automatic — height capped at 200px, overflow scrolls

## Testing Strategy

### Unit Testing Approach

Test pure utility functions and component rendering logic:
- `getConceptStatus()` — all three branches
- `paginateSessions()` — boundary conditions (page 1, last page, empty)
- `formatSessionDate()` — valid ISO strings, edge dates
- `renderTutorMessage()` — each `subType` renders correct structure
- `handleTextareaResize()` — height clamping at 200px

### Property-Based Testing Approach

**Property Test Library**: fast-check (TypeScript-native)

Properties to test:
- For any valid `Concept`, `getConceptStatus(concept.masteryPercent)` returns exactly one of three values
- For any `Session[]` and valid page/perPage, `paginateSessions` never returns more items than `perPage`
- For any `TutorMessageData` with `media` defined, `renderTutorMessage` output contains a "View Media" button
- For any valid ISO date string, `formatSessionDate` returns a non-empty string

### Integration Testing Approach

- Home page → Chat page navigation flow
- Media panel open/close cycle (layout animation state)
- Floating panel mutual exclusion (only one open at a time)
- Message list auto-scroll on new message append

## Performance Considerations

- Framer Motion `layout` prop is applied only to the chat column container, not individual messages, to minimize layout recalculation scope
- Message list uses `React.memo` on individual message components to prevent re-renders when only new messages are appended
- Mock data is imported statically (no async fetch overhead)
- Images in MediaPanel use `next/image` with explicit dimensions to prevent layout shift
- Floating panels are rendered via `AnimatePresence` — they are fully unmounted when hidden, not just hidden with CSS

## Security Considerations

- All URLs in `MediaContent` are from mock data only; no user-supplied URLs are rendered as iframes or images in production
- Markdown content is rendered via `react-markdown` with no `dangerouslySetInnerHTML`
- No authentication or session tokens are handled in this frontend-only mock implementation

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `next` | 14.x | App Router, routing, image optimization |
| `react` | 18.x | UI framework |
| `tailwindcss` | 3.x | Utility-first CSS |
| `framer-motion` | 11.x | Layout animations, AnimatePresence, spring physics |
| `lucide-react` | latest | Icon set (BookOpen, Loader2, Archive, Network, Book, Check, Send) |
| `react-markdown` | 9.x | Markdown rendering for tutor messages |
| `typescript` | 5.x | Type safety |

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Concept mastery styling matches classification

*For any* `Concept` object with a `masteryPercent` value in the range [0, 100], `getConceptStatus` returns exactly one of `'mastered'`, `'started'`, or `'not_started'`, and the CSS classes returned by `getConceptStyles` for that status are mutually exclusive (emerald for mastered, blue for started, slate for not started). Every integer in [0, 100] maps to exactly one status.

**Validates: Requirements 5.7, 5.8, 5.9**

### Property 2: Pagination never exceeds page size

*For any* array of sessions, any page number ≥ 1, and any perPage value ≥ 1, `paginateSessions` returns an array whose length is less than or equal to `perPage`.

**Validates: Requirements 3.5**

### Property 3: Session row renders all required fields

*For any* `Session` object, the rendered session row contains the session title, a formatted date string derived from `createdAt`, the topic name, and a progress bar element whose width style equals `${completionPercent}%`.

**Validates: Requirements 3.3, 3.4**

### Property 4: Topic dropdown options match mock data

*For any* array of `Topic` objects passed to `NewSessionCard`, every topic in the array appears as a selectable `<option>` in the dropdown, and no extra options are present beyond those in the array.

**Validates: Requirements 2.2**

### Property 5: Message role determines alignment and background styling

*For any* `Message` object, the rendered message element applies role-specific styles: user messages have right-aligned layout and `bg-blue-600`; system messages have centered layout and `text-amber-300`; tutor messages have left-aligned layout and `bg-slate-800/30`.

**Validates: Requirements 7.1, 7.2, 7.3**

### Property 6: Tutor message subType determines rendered structure

*For any* `TutorMessageData`, the rendered output structure is determined exclusively by `subType`: `tutor_talk` renders via ReactMarkdown; `academic_concept` renders a card with `border-l-4 border-blue-500`, a `Book` icon, and a heading; `interactive_question` renders a box with `bg-blue-500/10`; `telemetry` renders token and latency values in a monospace font.

**Validates: Requirements 7.4, 7.5, 7.6, 7.7**

### Property 7: Media button presence matches media content

*For any* `TutorMessageData` where `media` is defined and non-null, the rendered output contains a "View Media" interactive element. For any `TutorMessageData` where `media` is undefined or null, no such element is present.

**Validates: Requirements 8.1**

### Property 8: Media type determines rendered content element

*For any* `MediaContent` object, the `MediaPanel` renders the correct element type: `'image'` renders an `<img>` with a source attribution link; `'video'` renders an `<iframe>` with `aspect-video` class; `'table'` renders a `<table>` element; `'diagram'` renders a diagram placeholder element.

**Validates: Requirements 8.6, 8.7, 8.8, 8.9**

### Property 9: Floating panel mutual exclusion

*For any* sequence of toggle actions on Knowledge Graph and Session Archive panels, at most one panel is visible at any given time. Specifically, if `showKnowledgeGraph` is true, `showSessionArchive` must be false, and vice versa.

**Validates: Requirements 10.5**

### Property 10: Send button state reflects input content

*For any* non-empty, non-whitespace-only string in the chat input, the send button is enabled with `bg-blue-600` styling. For any empty or whitespace-only string, the send button is disabled with grey styling.

**Validates: Requirements 9.4, 9.5**

### Property 11: Keyboard submission behavior is correct

*For any* non-empty string in the chat input, pressing `Enter` (without `Shift`) calls `onSubmit` with that string. For any string, pressing `Shift+Enter` does not call `onSubmit`.

**Validates: Requirements 9.7, 9.8**

### Property 12: Textarea height is bounded

*For any* string content entered into the chat input, the textarea height after `handleTextareaResize` is called is always in the range [default single-line height, 200px]. No content, however long, can cause the textarea to exceed 200px in height.

**Validates: Requirements 9.2, 9.3**

### Property 13: Invalid session ID triggers redirect

*For any* string that does not match a session ID in Mock_Data, loading the Chat_Page with that string as the `sessionId` query parameter causes `router.replace('/')` to be called.

**Validates: Requirements 4.4**

### Property 14: Mock data coverage is complete

*For any* export of the mock data module, `MOCK_TOPICS` contains at least 3 items, `MOCK_SESSIONS` contains at least 3 items, the messages array contains at least one message of each `TutorSubType` (`tutor_talk`, `academic_concept`, `interactive_question`, `telemetry`), and at least one message with a `media` property of each `MediaType` (`image`, `video`, `table`, `diagram`).

**Validates: Requirements 12.2, 12.3, 12.4**

### Property 15: Session date formatting is total

*For any* valid ISO 8601 date string, `formatSessionDate` returns a non-empty string without throwing an exception.

**Validates: Requirements 3.3**
