import { cacheText, checkRewrite, glyph, level, limitPercent, percentText, ringSvg } from './format.js'

const MAX_TOKENS = 8000
const COLORS = { ok: 'success', warn: 'warning', high: 'error', none: 'inactive' }

const INSTRUCTIONS = `You rewrite draft prompts for Claude Code, an AI agent that works in a person's project.
The user message holds one draft between <draft> tags. Rewrite it. Never answer it or carry it out.

Make it stronger and more ambitious:
- State the goal and what an excellent result looks like.
- Ask for complete, finished work, for edge cases to be handled, and for the result to be checked.
- Say what to deliver, and give the steps only where their order matters.

Stay true to the draft:
- Keep its language, its intent, and every requirement, limit, name, path, URL and piece of code in it.
- Invent no facts, files, tools or requirements. Where something important is missing, tell Claude to find it out or ask.
- Copy markers such as [Image #1] or [Pasted text #1 +20 lines], and @file mentions, exactly.
- If the draft starts with a /command, keep that command at the start.
- Match the length to the task. A small request stays short.

Reply with the rewritten prompt only: no tags, no introduction, no comments.`

// True while a rewrite is on its way
let isRewriting = false

async function masterPrompt($) {
  if (isRewriting) return
  isRewriting = true
  $.ui.invalidate('ui.render')
  try {
    const draft = (await $.prompt.read()).text
    if (draft.trim() === '') {
      $.ui.toast('Type a draft first, then press Master prompt')
      return
    }
    const reply = await $.model.complete({
      model: await $.session.model(),
      system: INSTRUCTIONS,
      prompt: '<draft>\n' + draft + '\n</draft>',
      maxTokens: MAX_TOKENS,
      timeoutMs: 120000,
    })
    if (!reply.isAnswered) {
      $.ui.toast('Master prompt failed (' + reply.reason + '). Your draft is unchanged.')
      return
    }
    // A reply that used every token was cut off
    const result = reply.usage.output_tokens >= MAX_TOKENS
      ? { problem: 'the rewrite was too long' }
      : checkRewrite(draft, reply.text)
    if (result.text === undefined) {
      $.ui.toast('Master prompt: ' + result.problem + '. Your draft is unchanged.')
      return
    }
    // Never write over something typed or sent in the meantime
    if ((await $.prompt.read()).text !== draft) {
      $.ui.toast('Your draft changed during the rewrite, so it was left alone')
      return
    }
    const filled = await $.prompt.fill({ text: result.text, mode: 'replace' })
    $.ui.toast(filled.isFilled
      ? 'Master prompt is ready. Read it before you send it.'
      : 'Could not put the rewrite in the prompt box')
  } catch (error) {
    $.ui.toast('Master prompt failed: ' + String(error?.message ?? error))
  } finally {
    isRewriting = false
    $.ui.invalidate('ui.render')
  }
}

export function register(on) {
  on('session.start', async ($, e, next) => {
    // Keeps the minutes current. A redraw reads local numbers and calls no model.
    $.clock.every(15000, () => $.ui.invalidate('ui.render'))
    return next(e)
  })

  // Claude Code has new figures
  on('session.measure', async ($, e, next) => {
    $.ui.invalidate('ui.render')
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const usage = await $.session.usage()
    const now = await $.clock.now()
    const elements = $.ui.resolve(e)
    const { Box, Button, Text } = elements
    const hasSvg = e.surface === 'desktop' || e.surface === 'vscode'

    const ring = (name, percent) => {
      const value = percentText(percent)
      const color = COLORS[level(percent)]
      return Box({
        key: 'ring-' + name,
        flexDirection: 'row',
        alignItems: 'center',
        columnGap: 1,
        flexShrink: 0,
        children: [
          hasSvg
            ? elements.Svg({ source: ringSvg(percent), alt: name + ' ' + value, width: 16, height: 16 })
            : Text({ color, children: [glyph(percent)] }),
          Text({ children: [name + ' ' + value] }),
        ],
      })
    }

    const cache = cacheText(usage.promptCache, now)
    return Box({
      flexDirection: 'row',
      flexWrap: 'wrap',
      alignItems: 'center',
      columnGap: 2,
      children: [
        ring('context', usage.context.percent),
        ring('5h', limitPercent(usage.rateLimits, 'five_hour', now)),
        ring('7d', limitPercent(usage.rateLimits, 'seven_day', now)),
        Text({ color: cache === 'cold' ? 'inactive' : 'warning', children: ['cache ' + cache] }),
        Button({
          key: 'master-prompt',
          // The terminal doesn't show a bracketed button's hotkey, so name it there
          label: isRewriting ? 'Rewriting…' : e.surface === 'terminal' ? 'Master prompt (m)' : 'Master prompt',
          hotkey: 'm',
          onPress: () => masterPrompt($),
        }),
      ],
    })
  })
}
