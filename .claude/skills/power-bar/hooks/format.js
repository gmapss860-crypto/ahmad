// Plain helpers: no mods API here, so they are easy to test.

/** 'ok' below 70%, 'warn' from 70%, 'high' from 90%, 'none' without a reading. */
export function level(percent) {
  if (percent === undefined) return 'none'
  if (percent >= 90) return 'high'
  if (percent >= 70) return 'warn'
  return 'ok'
}

export function percentText(percent) {
  return percent === undefined ? '–' : Math.round(percent) + '%'
}

/** The terminal has no Svg, so a ring there is one character. */
export function glyph(percent) {
  if (percent === undefined) return '◌'
  if (percent < 12.5) return '○'
  if (percent < 37.5) return '◔'
  if (percent < 62.5) return '◑'
  if (percent < 87.5) return '◕'
  return '●'
}

const HEX = { ok: '#3fa36b', warn: '#d9912b', high: '#d9534f', none: '#8a8a8a' }

/** The ring for apps that draw Svg. */
export function ringSvg(percent) {
  const length = 2 * Math.PI * 6
  const filled = (Math.min(100, Math.max(0, percent ?? 0)) / 100) * length
  const circle = '<circle cx="8" cy="8" r="6" fill="none" stroke-width="3" '
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">' +
    circle + 'stroke="#8a8a8a" stroke-opacity="0.35"/>' +
    (filled > 0
      ? circle + 'stroke="' + HEX[level(percent)] + '" stroke-dasharray="' + filled.toFixed(2) +
        ' ' + length.toFixed(2) + '" transform="rotate(-90 8 8)"/>'
      : '') +
    '</svg>'
  )
}

/**
 * How much of a limit is used. Undefined without a reading, and also once the
 * window has reset: the old figure is then wrong and the new one isn't known.
 */
export function limitPercent(rateLimits, kind, now) {
  const limit = rateLimits.find(item => item.kind === kind)
  if (limit === undefined) return undefined
  if (limit.resetsAt !== undefined && Date.parse(limit.resetsAt) <= now) return undefined
  return limit.percentUsed
}

/** Claude Code's own expiry time decides, so a 5-minute cache is right too. */
export function cacheText(promptCache, now) {
  const left = (promptCache?.expiresAt ?? 0) - now
  return left > 0 ? 'warm ' + Math.ceil(left / 60000) + 'm' : 'cold'
}

/** Markers such as [Image #1] and [Pasted text #2 +40 lines] stand for attachments. */
export function markers(text) {
  return text.match(/\[[^\[\]\n]*#\d+[^\[\]\n]*\]/g) ?? []
}

/** The rewrite, or the reason it can't be used. */
export function checkRewrite(draft, reply) {
  const text = reply.trim().replace(/^<draft>\s*/, '').replace(/\s*<\/draft>$/, '')
  if (text === '') return { problem: 'the model sent back no text' }
  if (markers(draft).some(marker => !text.includes(marker))) {
    return { problem: 'the rewrite lost an attachment' }
  }
  return { text }
}
