/**
 * Unix timestamp (초) → "Jan 15, 2024" 형식 문자열
 */
export function formatSessionDate(unixTs: number): string {
  return new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  }).format(new Date(unixTs * 1000))
}

/**
 * 0.0~1.0 진행률 → 0~100 퍼센트 정수
 */
export function toPercent(progress: number): number {
  return Math.round(progress * 100)
}

/**
 * mastery score (0.0~1.0) → 상태 분류
 */
export function getMasteryStatus(score: number): 'mastered' | 'started' | 'not_started' {
  if (score >= 1.0) return 'mastered'
  if (score > 0) return 'started'
  return 'not_started'
}

/**
 * mastery 상태 → Tailwind 클래스 문자열
 */
export function getMasteryStyles(status: 'mastered' | 'started' | 'not_started'): string {
  const map: Record<string, string> = {
    mastered: 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30',
    started: 'bg-blue-500/20 text-blue-400 border border-blue-500/30',
    not_started: 'bg-slate-700/50 text-slate-400 border border-slate-600/30',
  }
  return map[status]
}

/**
 * 배열 페이지네이션 (1-indexed)
 */
export function paginate<T>(items: T[], page: number, perPage: number): T[] {
  const start = (page - 1) * perPage
  return items.slice(start, start + perPage)
}

export function totalPages(count: number, perPage: number): number {
  return Math.max(1, Math.ceil(count / perPage))
}
