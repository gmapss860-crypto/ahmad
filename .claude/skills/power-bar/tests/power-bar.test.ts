import { expect, mock, test } from 'claude-code/testing'

const NOW = 1_800_000_000_000
const MIN = 60_000
const BAND = {
  plugin: 'power-bar',
  component: 'AbovePrompt',
  requestId: 'band',
  viewport: { columns: 100, rows: 30 },
  props: {
    hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 10, bodyColumns: 95,
    scroll: { offset: 0, bodyRows: 10 }, view: {},
  },
} as const
const tokens = { input_tokens: 1, output_tokens: 9, cache_read_input_tokens: 0, cache_creation_input_tokens: 0 }

/** Stands in for Claude Code: usage figures, the prompt box and the model. */
function host(on: any, given: any = {}) {
  const seen = { calls: [] as any[], fills: [] as string[], toasts: [] as string[], box: given.draft ?? '' }
  const clock = mock.clock(on, { now: NOW })
  on('session.usage', () => ({
    value: given.usage ?? {
      startedAt: NOW,
      context: { window: 200000, tokens: 84000, percent: 42 },
      rateLimits: [
        { kind: 'five_hour', percentUsed: 71.5, resetsAt: new Date(NOW + 90 * MIN).toISOString() },
        { kind: 'seven_day', percentUsed: 93, resetsAt: new Date(NOW + 9000 * MIN).toISOString() },
      ],
      promptCache: { isWarm: true, ttl: '1h', expiresAt: NOW + 54 * MIN },
    },
  }))
  on('session.model', () => ({ value: 'claude-test' }))
  on('prompt.read', () => ({ value: { text: seen.box, cursor: 0 } }))
  on('prompt.fill', (_$: any, e: any) => {
    seen.fills.push(e.text)
    seen.box = e.text
    return { isFilled: true }
  })
  on('ui.toast', (_$: any, e: any) => {
    seen.toasts.push(e.text)
    return { value: undefined }
  })
  on('model.complete', (_$: any, e: any) => {
    seen.calls.push(e)
    if (given.typeMeanwhile) seen.box = given.typeMeanwhile
    return { value: given.reply ?? { isAnswered: true, text: 'A stronger prompt', usage: tokens } }
  })
  return { seen, clock }
}
const has = async (ui: any, text: string) => expect(await ui.find({ type: 'Text', text })).toBeDefined()

for (const surface of ['terminal', 'desktop'] as const) {
  test(surface + ': shows every figure and calls no model', async ($, on) => {
    const { seen, clock } = host(on)
    const ui = await $.ui.mount({ ...BAND, surface })
    for (const t of ['context 42%', '5h 72%', '7d 93%', 'cache warm 54m']) await has(ui, t)
    const svg = await ui.find({ type: 'Svg' })
    if (surface === 'desktop') expect(svg).toBeDefined()
    else {
      expect(svg).toBeUndefined()
      await has(ui, '◑')
    }
    await clock.advance(10 * MIN)
    expect(seen.calls).toEqual([])
    await ui.unmount()
  })

  test(surface + ': a press puts the rewrite in the box', async ($, on) => {
    const { seen } = host(on, { draft: 'fix login' })
    const ui = await $.ui.mount({ ...BAND, surface })
    await ui.press({ key: 'master-prompt' })
    expect(seen.calls).toHaveLength(1)
    expect(seen.calls[0].prompt).toContain('fix login')
    expect(seen.fills).toEqual(['A stronger prompt'])
    await ui.unmount()
  })
}

test('no readings yet: dashes and cold', async ($, on) => {
  host(on, { usage: { startedAt: NOW, context: { window: 200000 }, rateLimits: [] } })
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  for (const t of ['context –', '5h –', '7d –', 'cache cold']) await has(ui, t)
  await ui.unmount()
})

test('an expired cache is cold and a reset limit has no figure', async ($, on) => {
  host(on, {
    usage: {
      startedAt: NOW, context: { window: 1, percent: 5 },
      rateLimits: [{ kind: 'five_hour', percentUsed: 88, resetsAt: new Date(NOW - 1).toISOString() }],
      promptCache: { isWarm: false, ttl: '1h', expiresAt: NOW - 1 },
    },
  })
  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  for (const t of ['5h –', 'cache cold']) await has(ui, t)
  await ui.unmount()
})

const keeps: [string, any, number][] = [
  ['an empty box calls no model', { draft: '  ' }, 0],
  ['a failed call', { draft: 'x', reply: { isAnswered: false, reason: 'api-error', usage: tokens } }, 1],
  ['an empty reply', { draft: 'x', reply: { isAnswered: true, text: ' ', usage: tokens } }, 1],
  ['a cut-off reply', { draft: 'x', reply: { isAnswered: true, text: 'y', usage: { ...tokens, output_tokens: 8000 } } }, 1],
  ['a lost attachment', { draft: 'see [Image #1]' }, 1],
  ['typing during the rewrite', { draft: 'x', typeMeanwhile: 'x and more' }, 1],
]
for (const [name, given, calls] of keeps) {
  test('the draft stays: ' + name, async ($, on) => {
    const { seen } = host(on, given)
    const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
    await ui.press({ key: 'master-prompt' })
    expect(seen.calls).toHaveLength(calls)
    expect(seen.fills).toEqual([])
    expect(seen.toasts).toHaveLength(1)
    // The button works again afterwards
    expect((await ui.find({ key: 'master-prompt' }))?.props.label).toBe('Master prompt (m)')
    await ui.unmount()
  })
}
