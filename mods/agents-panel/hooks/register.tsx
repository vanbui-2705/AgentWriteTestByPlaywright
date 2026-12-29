import { atom, read, update } from 'claude-code'
import type { AgentInfo, EngineInterface, Register } from 'claude-code'

import type { AgentRow, CronRow, Snapshot, TaskRow } from '../types'

const PANE = 'agents-panel'
const TITLE = 'Agents & Tasks'
const KEEP = 30
const SHOW_FINISHED = 10
const DONE = new Set(['completed', 'failed', 'killed'])
const REFRESH_MS = 2000
const CRON_LIST_MS = 20000

// Change the tag when a type in ../types changes: it declines what an
// earlier version stored, which outlives a reload.
const snapshot = atom(
  { plugin: 'agents-panel', key: 'snapshot' } as const,
  { now: 0, agentTokens: 0, agents: [], tasks: [], crons: [], rateLimits: [] } as Snapshot,
  { shape: 'snapshot-4' },
)

// ---------- palette ----------

const C = {
  violet: '#8B5CF6',
  lilac: '#C4B5FD',
  blue: '#3B82F6',
  sky: '#7DD3FC',
  cyan: '#06B6D4',
  green: '#10B981',
  lime: '#84CC16',
  amber: '#F59E0B',
  gold: '#FDE68A',
  orange: '#F97316',
  pink: '#EC4899',
  rose: '#FDA4AF',
  red: '#EF4444',
  slate: '#64748B',
  ink: '#0B0B12',
  track: '#2E2A45',
  card: '#17142A',
  tile: '#211C38',
  headerBg: '#221A3D',
}

function modelColor(model?: string): string {
  const m = (model ?? '').toLowerCase()
  if (m.includes('opus')) return '#A78BFA'
  if (m.includes('sonnet')) return '#60A5FA'
  if (m.includes('haiku')) return '#34D399'
  if (m.includes('fable')) return '#F472B6'
  return C.slate
}

function effortColor(effort?: string): string {
  switch (effort) {
    case 'low':
      return '#94A3B8'
    case 'medium':
      return C.cyan
    case 'high':
      return C.amber
    case 'xhigh':
    case 'max':
      return C.red
    default:
      return C.slate
  }
}

function statusColor(status: string): string {
  if (status === 'running' || status === 'pending') return C.amber
  if (status === 'waiting' || status === 'idle') return C.pink
  if (status === 'completed') return C.green
  if (status === 'failed' || status === 'killed') return C.red
  return C.slate
}

const STATUS_VI: Record<string, string> = {
  pending: 'chờ chạy',
  running: 'đang chạy',
  waiting: 'chờ',
  idle: 'rảnh',
  completed: 'xong',
  failed: 'lỗi',
  killed: 'bị dừng',
}

function levelColor(pct: number): string {
  if (pct >= 80) return C.red
  if (pct >= 50) return C.amber
  return C.green
}

function taskLook(type: string): { icon: string; color: string } {
  if (type === 'shell') return { icon: '⌨', color: C.cyan }
  if (type === 'monitor') return { icon: '📡', color: C.pink }
  if (type === 'workflow') return { icon: '🔀', color: C.violet }
  return { icon: '⚙', color: C.blue }
}

const SHARE_COLORS = [C.pink, C.violet, C.blue, C.cyan, C.green, C.lime, C.amber, C.orange]

// ---------- formatting ----------

function shortModel(id?: string): string {
  if (!id) return '?'
  const base = id.replace(/\[.*\]$/, '').replace(/^claude-/, '')
  const parts = base.split('-')
  const name = parts[0] ?? base
  const version = parts.slice(1).filter(p => /^\d{1,2}$/.test(p))
  const head = name.charAt(0).toUpperCase() + name.slice(1)
  return version.length ? `${head} ${version.join('.')}` : head
}

function tokens(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2)}M`
  if (n >= 10_000) return `${Math.round(n / 1_000)}k`
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}k`
  return String(n)
}

function usd(n?: number): string {
  if (n === undefined) return '≈$?'
  if (n >= 10) return `≈$${n.toFixed(2)}`
  return `≈$${n.toFixed(3)}`
}

function duration(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000))
  const h = Math.floor(s / 3600)
  const m = Math.floor((s % 3600) / 60)
  const sec = String(s % 60).padStart(2, '0')
  return h > 0 ? `${h}:${String(m).padStart(2, '0')}:${sec}` : `${m}:${sec}`
}

function two(n: number): string {
  return String(n).padStart(2, '0')
}

function hhmm(ms: number): string {
  const d = new Date(ms)
  return `${two(d.getHours())}:${two(d.getMinutes())}`
}

function hhmmss(ms: number): string {
  const d = new Date(ms)
  return `${two(d.getHours())}:${two(d.getMinutes())}:${two(d.getSeconds())}`
}

function stamp(ms: number, now: number): string {
  const d = new Date(ms)
  const today = new Date(now)
  const sameDay = d.toDateString() === today.toDateString()
  return sameDay ? hhmmss(ms) : `${two(d.getDate())}/${two(d.getMonth() + 1)} ${hhmm(ms)}`
}

function until(ms: number): string {
  const s = Math.max(0, Math.round(ms / 1000))
  if (s < 60) return `${s}s`
  const m = Math.floor(s / 60)
  if (m < 60) return `${m} phút ${two(s % 60)}s`
  const h = Math.floor(m / 60)
  if (h < 48) return `${h}h${two(m % 60)}`
  return `${Math.floor(h / 24)} ngày`
}

function pctOf(part: number, whole?: number): number | undefined {
  if (!whole || whole <= 0) return undefined
  return Math.round((part / whole) * 100)
}

function why(err: unknown): string {
  return err instanceof Error ? err.message : String(err)
}

// ---------- cron ----------

function field(spec: string, lo: number, hi: number): Set<number> {
  const out = new Set<number>()
  for (const part of spec.split(',')) {
    const [range, stepText] = part.split('/')
    const step = stepText ? Math.max(1, Number(stepText)) : 1
    let a = lo
    let b = hi
    if (range && range !== '*') {
      const [x = '0', y] = range.split('-')
      a = Number(x)
      b = y === undefined ? (stepText ? hi : a) : Number(y)
    }
    for (let v = a; v <= b; v += step) out.add(v)
  }
  return out
}

function nextFire(expr: string, from: number): number | undefined {
  const f = expr.trim().split(/\s+/)
  if (f.length !== 5) return undefined
  const [fm = '*', fh = '*', fd = '*', fmo = '*', fw = '*'] = f
  const min = field(fm, 0, 59)
  const hour = field(fh, 0, 23)
  const dom = field(fd, 1, 31)
  const mon = field(fmo, 1, 12)
  const dow = field(fw, 0, 6)
  const d = new Date(from)
  d.setSeconds(0, 0)
  for (let i = 0; i < 8 * 24 * 60; i++) {
    d.setMinutes(d.getMinutes() + 1)
    if (
      min.has(d.getMinutes()) &&
      hour.has(d.getHours()) &&
      dom.has(d.getDate()) &&
      mon.has(d.getMonth() + 1) &&
      (dow.has(d.getDay()) || (d.getDay() === 0 && dow.has(7)))
    ) {
      return d.getTime()
    }
  }
  return undefined
}

function humanCron(expr: string): string {
  const f = expr.trim().split(/\s+/)
  if (f.length !== 5) return expr
  const [m = '', h, dom, mon, dow] = f
  const rest = h === '*' && dom === '*' && mon === '*' && dow === '*'
  if (!rest) return expr
  const step = /^\*\/(\d+)$/.exec(m)
  if (step) return `mỗi ${step[1]} phút`
  const list = m.split(',').map(Number)
  if (list.length > 1 && list.every(n => Number.isInteger(n))) {
    const gap = (list[1] ?? 0) - (list[0] ?? 0)
    if (gap > 0 && list.every((n, i) => i === 0 || n - (list[i - 1] ?? 0) === gap) && gap * list.length === 60) {
      return `mỗi ${gap} phút (phút ${m})`
    }
  }
  if (/^\d+$/.test(m)) return `mỗi giờ, phút ${m}`
  return expr
}

// ---------- reading the engine ----------

function toRow(agent: AgentInfo, before: AgentRow | undefined, now: number): AgentRow {
  const isDone = DONE.has(agent.status)
  const usage = agent.usage ?? []
  const sum = (pick: (u: (typeof usage)[number]) => number) => usage.reduce((n, u) => n + pick(u), 0)
  const input = sum(u => u.input_tokens)
  const output = sum(u => u.output_tokens)
  const cacheRead = sum(u => u.cache_read_input_tokens)
  const cacheWrite = sum(u => u.cache_creation_input_tokens)
  const processed = input + output + cacheRead + cacheWrite
  const kept = before && before.processed > processed
  const window = agent.contextWindowSize
  return {
    id: agent.id,
    name: agent.name,
    parentId: agent.parentId,
    description: agent.description || agent.type,
    label: agent.label,
    type: agent.type,
    status: agent.status,
    model: agent.model ?? agent.lastRequest?.model,
    effort: agent.effort === undefined ? undefined : String(agent.effort),
    window,
    contextPercent: pctOf(agent.tokenCount, window),
    tokens: agent.tokenCount,
    input: kept ? before.input : input,
    output: kept ? before.output : output,
    cacheRead: kept ? before.cacheRead : cacheRead,
    cacheWrite: kept ? before.cacheWrite : cacheWrite,
    processed: kept ? before.processed : processed,
    turns: Math.max(usage.length, before?.turns ?? 0),
    costUsd: agent.cost?.usd ?? before?.costUsd,
    priceUnknown: agent.cost?.hasUnknownPrice ?? before?.priceUnknown,
    lastAt: agent.lastRequest?.at ?? before?.lastAt,
    startTime: agent.startTime,
    endTime: isDone ? (before?.endTime ?? now) : undefined,
  }
}

async function refresh($: EngineInterface): Promise<void> {
  const errors: string[] = []
  const safe = async <T,>(name: string, call: () => Promise<T>): Promise<T | undefined> => {
    try {
      return await call()
    } catch (err) {
      errors.push(`${name}: ${why(err)}`)
      return undefined
    }
  }
  const now = (await safe('clock.now', () => $.clock.now())) ?? Date.now()
  const [agents, usage, info] = await Promise.all([
    safe('agent.list', () => $.agent.list()),
    safe('session.usage', () => $.session.usage()),
    safe('session.info', () => $.session.info()),
  ])
  const live = new Set((agents ?? []).map(a => a.id))
  await update($, snapshot, (old: Snapshot) => {
    const byId = new Map(old.agents.map((a: AgentRow) => [a.id, a] as const))
    for (const agent of agents ?? []) byId.set(agent.id, toRow(agent, byId.get(agent.id), now))
    // An agent the engine dropped keeps its last row, marked finished.
    const rows = [...byId.values()].map(row =>
      !agents || live.has(row.id) || DONE.has(row.status)
        ? row
        : { ...row, status: 'completed', endTime: row.endTime ?? now },
    )
    const kept = rows.sort((a, b) => a.startTime - b.startTime).slice(-KEEP)
    const state = info?.state?.status ?? old.mainState
    const cache = usage?.promptCache
    return {
      ...old,
      now,
      refreshedAt: now,
      errors: errors.length ? errors : undefined,
      startedAt: usage?.startedAt ?? old.startedAt,
      costUsd: usage?.cost?.usd ?? old.costUsd,
      priceUnknown: usage?.cost?.hasUnknownPrice ?? old.priceUnknown,
      contextPercent: usage?.context?.percent ?? old.contextPercent,
      contextTokens: usage?.context?.tokens ?? old.contextTokens,
      contextWindow: usage?.context?.window ?? old.contextWindow,
      rateLimits: usage
        ? usage.rateLimits.map(r => ({ kind: r.kind, percentUsed: r.percentUsed, resetsAt: r.resetsAt }))
        : old.rateLimits,
      cache: cache ? { isWarm: cache.isWarm, expiresAt: cache.expiresAt, ttl: cache.ttl } : old.cache,
      mainState: state,
      mainSince: state !== old.mainState ? now : (old.mainSince ?? now),
      waitingFor: info ? info.state?.waitingFor : old.waitingFor,
      agentTokens: kept.reduce((n, a) => n + a.processed, 0),
      agents: kept,
    }
  })
}

type CronJob = {
  id: string
  cron: string
  humanSchedule: string
  prompt: string
  recurring?: boolean
  durable?: boolean
  nextFireAt?: number
}

function mergeCrons(old: CronRow[], jobs: readonly CronJob[]): CronRow[] {
  const before = new Map(old.map(c => [c.id, c] as const))
  return jobs.map(j => {
    const was = before.get(j.id)
    return {
      id: j.id,
      schedule: j.cron,
      human: j.humanSchedule,
      recurring: j.recurring ?? was?.recurring ?? true,
      durable: j.durable ?? was?.durable,
      prompt: j.prompt,
      nextFireAt: j.nextFireAt,
      createdAt: was?.createdAt,
      expiresAt: was?.expiresAt,
      fired: was?.fired ?? 0,
      lastFiredAt: was?.lastFiredAt,
    }
  })
}

let cronListBroken = false

async function listCrons($: EngineInterface): Promise<void> {
  if (cronListBroken) return
  const ran = await $.tool.call({ tool: 'CronList' })
  if (ran.deny !== undefined || ran.isError || !ran.result) {
    // A refused read is not asked again this load: the Stop event still fills it.
    cronListBroken = true
    return
  }
  const jobs = ran.result.jobs
  const now = await $.clock.now()
  await update($, snapshot, (old: Snapshot) => ({ ...old, crons: mergeCrons(old.crons, jobs), cronsAt: now }))
}

type StopLike = {
  background_tasks?: readonly {
    id: string
    type: string
    status: string
    description: string
    command?: string
    agent_type?: string
    server?: string
    tool?: string
    name?: string
  }[]
  session_crons?: readonly { id: string; schedule: string; recurring: boolean; prompt: string }[]
}

async function takeStop($: EngineInterface, e: StopLike): Promise<void> {
  const now = await $.clock.now()
  await update($, snapshot, (old: Snapshot) => {
    const seen = new Map(old.tasks.map(t => [t.id, t] as const))
    const tasks: TaskRow[] | undefined = e.background_tasks
      ?.filter(t => t.type !== 'subagent')
      .map(t => ({
        id: t.id,
        type: t.type,
        status: t.status,
        description: t.description,
        command: t.command,
        agentType: t.agent_type,
        server: t.server,
        tool: t.tool,
        name: t.name,
        firstSeen: seen.get(t.id)?.firstSeen ?? now,
        lastSeen: now,
      }))
    const before = new Map(old.crons.map(c => [c.id, c] as const))
    const crons: CronRow[] | undefined = e.session_crons?.map(c => {
      const was = before.get(c.id)
      return {
        ...(was ?? { fired: 0 }),
        id: c.id,
        schedule: c.schedule,
        recurring: c.recurring,
        prompt: c.prompt,
      }
    })
    return {
      ...old,
      tasks: tasks ?? old.tasks,
      tasksAt: tasks ? now : old.tasksAt,
      crons: crons ?? old.crons,
      cronsAt: crons ? now : old.cronsAt,
    }
  })
}

// ---------- hooks ----------

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    cronListBroken = false
    await $.command.register({
      name: 'agents-panel',
      description: 'Mở pane Agents & Tasks: agent, task nền, lịch cron, token, chi phí ước tính',
    })
    void $.ui.open({ id: PANE, title: TITLE })
    void refresh($).catch(() => undefined)
    void listCrons($).catch(() => undefined)
    $.clock.every(REFRESH_MS, () => {
      void refresh($).catch(() => undefined)
    })
    $.clock.every(CRON_LIST_MS, () => {
      void listCrons($).catch(() => undefined)
    })
    return next(e)
  })

  on('command.run', { command: 'agents-panel' }, async $ => {
    const opened = await $.ui.open({ id: PANE, title: TITLE })
    cronListBroken = false
    void refresh($).catch(() => undefined)
    void listCrons($).catch(() => undefined)
    return {
      text: opened.isPlaced
        ? 'Đã mở pane Agents & Tasks (đang hiển thị).'
        : `Pane Agents & Tasks đã mở nhưng chưa hiển thị: ${opened.reason}`,
    }
  })

  on('session.state', async ($, e, next) => {
    const now = await $.clock.now().catch(() => Date.now())
    await update($, snapshot, (old: Snapshot) => ({
      ...old,
      mainState: e.status,
      mainSince: e.status !== old.mainState ? now : old.mainSince,
      waitingFor: e.waitingFor,
    })).catch(() => undefined)
    return next(e)
  })

  on('classic.Stop', async ($, e, next) => {
    await takeStop($, e).catch(() => undefined)
    return next(e)
  })

  on('classic.SubagentStop', async ($, e, next) => {
    await takeStop($, e).catch(() => undefined)
    return next(e)
  })

  // A scheduled fire arrives as a prompt: count it against its job.
  on('classic.UserPromptSubmit', async ($, e, next) => {
    if (e.source === 'schedule_wakeup' || e.source === 'loop_wakeup') {
      const now = await $.clock.now().catch(() => Date.now())
      const text = e.prompt.trim()
      await update($, snapshot, (old: Snapshot) => ({
        ...old,
        crons: old.crons.map(c =>
          c.prompt.trim() === text ? { ...c, fired: c.fired + 1, lastFiredAt: now } : c,
        ),
      })).catch(() => undefined)
    }
    return next(e)
  })

  on('tool.call', { tool: 'CronCreate' }, async ($, e, next) => {
    const ran = await next(e)
    type Created = {
      id?: string
      humanSchedule?: string
      recurring?: boolean
      durable?: boolean
      nextFireAt?: number
      maxAgeMs?: number
    }
    const job = ran.result as Created | undefined
    if (job?.id && !ran.isError) {
      const now = await $.clock.now().catch(() => Date.now())
      const row: CronRow = {
        id: job.id,
        schedule: e.cron,
        human: job.humanSchedule,
        recurring: job.recurring ?? e.recurring ?? true,
        durable: job.durable,
        prompt: e.prompt,
        nextFireAt: job.nextFireAt,
        createdAt: now,
        expiresAt: job.maxAgeMs ? now + job.maxAgeMs : undefined,
        fired: 0,
      }
      await update($, snapshot, (old: Snapshot) => ({
        ...old,
        crons: [...old.crons.filter(c => c.id !== row.id), row],
      })).catch(() => undefined)
    }
    return ran
  })

  on('tool.call', { tool: 'CronDelete' }, async ($, e, next) => {
    const ran = await next(e)
    if (!ran.isError && ran.deny === undefined) {
      await update($, snapshot, (old: Snapshot) => ({
        ...old,
        crons: old.crons.filter(c => c.id !== e.id),
      })).catch(() => undefined)
    }
    return ran
  })

  on('tool.call', { tool: 'CronList' }, async ($, e, next) => {
    const ran = await next(e)
    if (ran.result && !ran.isError) {
      const jobs = ran.result.jobs
      const now = await $.clock.now().catch(() => Date.now())
      await update($, snapshot, (old: Snapshot) => ({
        ...old,
        crons: mergeCrons(old.crons, jobs),
        cronsAt: now,
      })).catch(() => undefined)
    }
    return ran
  })

  // ---------- drawing ----------

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Progress } = $.ui.resolve(e)
    const snap = await read($, snapshot)
    const isTerminal = e.surface === 'terminal'
    const barHeight = isTerminal ? 1 : 0.35
    const now = snap.now

    const running = snap.agents.filter(a => !DONE.has(a.status))
    const finished = snap.agents.filter(a => DONE.has(a.status)).reverse()
    const elapsed = snap.startedAt ? duration(now - snap.startedAt) : '?'
    const mainPct = snap.contextPercent === undefined ? undefined : Math.round(snap.contextPercent)
    const agentCost = snap.agents.reduce((n, a) => n + (a.costUsd ?? 0), 0)
    const mainCost = snap.costUsd === undefined ? undefined : Math.max(0, snap.costUsd - agentCost)

    const badge = (text: string, bg: string, key?: string) => (
      <Text key={key} backgroundColor={bg} color={C.ink} bold size="caption">
        {` ${text} `}
      </Text>
    )

    const bar = (pct: number, color: string) => (
      <Box width="100%" height={barHeight} backgroundColor={C.track}>
        <Box width={`${Math.min(100, Math.max(0, Math.round(pct)))}%`} height={barHeight} backgroundColor={color} />
      </Box>
    )

    const fact = (label: string, value: string, color?: string) => (
      <Box flexDirection="row" gap={1}>
        <Text dimColor size="caption">
          {label}
        </Text>
        <Text color={color} size="caption" bold tabular>
          {value}
        </Text>
      </Box>
    )

    const section = (icon: string, title: string, count: number, color: string, extra?: string) => (
      <Box flexDirection="row" gap={1} alignItems="center" marginTop={1}>
        <Text color={color} bold size="heading">
          {icon} {title}
        </Text>
        {badge(String(count), color)}
        {extra && (
          <Text dimColor size="caption">
            {extra}
          </Text>
        )}
      </Box>
    )

    const stat = (label: string, value: string, color: string, sub?: string) => (
      <Box
        flexDirection="column"
        flexGrow={1}
        borderStyle="round"
        borderColor={color}
        paddingX={1}
        backgroundColor={C.tile}
      >
        <Text dimColor size="caption">
          {label}
        </Text>
        <Text color={color} bold size="title" tabular>
          {value}
        </Text>
        {sub && (
          <Text dimColor size="caption">
            {sub}
          </Text>
        )}
      </Box>
    )

    const tokenTile = (label: string, value: number, color: string, total: number) => (
      <Box flexDirection="column" flexGrow={1} backgroundColor={C.tile} paddingX={1}>
        <Text dimColor size="caption">
          {label}
        </Text>
        <Text color={color} bold tabular>
          {tokens(value)}
        </Text>
        {bar(pctOf(value, total) ?? 0, color)}
      </Box>
    )

    const stateLook =
      snap.mainState === 'busy'
        ? { text: '● Đang làm', color: C.amber }
        : snap.mainState === 'waiting'
          ? { text: `◐ Chờ bạn${snap.waitingFor ? `: ${snap.waitingFor}` : ''}`, color: C.pink }
          : { text: '○ Rảnh', color: C.green }

    // ----- agent card, running or finished -----

    const agentCard = (a: AgentRow) => {
      const isRunning = !DONE.has(a.status)
      const tone = statusColor(a.status)
      const mark = isRunning ? '●' : a.status === 'completed' ? '✓' : '✗'
      const took = duration((a.endTime ?? now) - a.startTime)
      const pct = a.contextPercent
      const share = pctOf(a.costUsd ?? 0, snap.costUsd)
      const doing = a.label && a.label !== a.description ? a.label : undefined
      return (
        <Box
          key={a.id}
          flexDirection="column"
          borderStyle="round"
          borderColor={tone}
          backgroundColor={C.card}
          paddingX={1}
          gap={0}
        >
          <Box flexDirection="row" justifyContent="space-between" gap={1}>
            <Text bold color={isRunning ? C.gold : tone} wrap="truncate-end">
              {mark} {a.description}
            </Text>
            <Text color={tone} bold tabular>
              {took}
            </Text>
          </Box>
          <Box flexDirection="row" gap={1} flexWrap="wrap">
            {badge(STATUS_VI[a.status] ?? a.status, tone)}
            {badge(a.type, C.blue)}
            {badge(shortModel(a.model), modelColor(a.model))}
            {a.effort ? badge(`effort ${a.effort}`, effortColor(a.effort)) : null}
            {a.name ? badge(`@${a.name}`, C.sky) : null}
          </Box>
          {isRunning && <Progress label={a.description} valueText="đang chạy" color={C.amber} />}

          <Box flexDirection="row" gap={2} flexWrap="wrap">
            {fact('bắt đầu', stamp(a.startTime, now))}
            {a.endTime !== undefined && fact('kết thúc', stamp(a.endTime, now))}
            {a.lastAt !== undefined && fact('gọi model cuối', stamp(a.lastAt, now))}
            {fact('lượt gọi', String(a.turns), C.sky)}
          </Box>

          {pct !== undefined && (
            <Box flexDirection="column" gap={0}>
              <Box flexDirection="row" justifyContent="space-between">
                <Text dimColor size="caption">
                  Context
                </Text>
                <Text color={levelColor(pct)} bold size="caption" tabular>
                  {pct}% · {tokens(a.tokens)} / {a.window ? tokens(a.window) : '?'}
                </Text>
              </Box>
              {bar(pct, levelColor(pct))}
            </Box>
          )}

          <Box flexDirection="row" gap={1}>
            {tokenTile('Input', a.input, C.blue, a.processed)}
            {tokenTile('Output', a.output, C.pink, a.processed)}
            {tokenTile('Cache đọc', a.cacheRead, C.green, a.processed)}
            {tokenTile('Cache ghi', a.cacheWrite, C.amber, a.processed)}
          </Box>

          <Box flexDirection="row" justifyContent="space-between" gap={1}>
            <Text color={C.cyan} size="caption">
              Tổng xử lý {tokens(a.processed)} tok
            </Text>
            <Text color={C.green} bold>
              {usd(a.costUsd)}
              {a.priceUnknown ? ' (*)' : ''}
              {share !== undefined ? ` · ${share}% phiên` : ''}
            </Text>
          </Box>
          {share !== undefined && bar(share, C.green)}

          {doing && (
            <Text dimColor italic wrap="wrap" maxLines={isRunning ? 4 : 2}>
              {doing}
            </Text>
          )}
          <Text dimColor size="caption" mono wrap="truncate-end">
            id {a.id}
            {a.parentId ? ` · cha ${a.parentId}` : ''}
          </Text>
        </Box>
      )
    }

    // ----- cost ranking -----

    const ranked = snap.agents
      .filter(a => (a.costUsd ?? 0) > 0)
      .sort((a, b) => (b.costUsd ?? 0) - (a.costUsd ?? 0))
      .slice(0, 8)
    const topCost = ranked[0]?.costUsd ?? 0

    const costRow = (a: AgentRow, i: number) => {
      const color = SHARE_COLORS[i % SHARE_COLORS.length] ?? C.pink
      return (
        <Box key={`cost-${a.id}`} flexDirection="column" gap={0}>
          <Box flexDirection="row" justifyContent="space-between" gap={1}>
            <Text color={color} wrap="truncate-end" size="caption">
              {i + 1}. {a.description}
            </Text>
            <Text color={color} bold size="caption" tabular>
              {usd(a.costUsd)} · {tokens(a.processed)}
            </Text>
          </Box>
          {bar(pctOf(a.costUsd ?? 0, topCost) ?? 0, color)}
        </Box>
      )
    }

    // ----- background task -----

    const taskCard = (t: TaskRow) => {
      const look = taskLook(t.type)
      const isLive = t.status === 'running' || t.status === 'pending'
      return (
        <Box
          key={t.id}
          flexDirection="column"
          borderStyle="round"
          borderColor={look.color}
          backgroundColor={C.card}
          paddingX={1}
          gap={0}
        >
          <Box flexDirection="row" gap={1} justifyContent="space-between">
            <Text color={look.color} bold wrap="truncate-end">
              {look.icon} {t.description}
            </Text>
            <Text color={look.color} bold tabular>
              {duration((isLive ? now : t.lastSeen) - t.firstSeen)}
            </Text>
          </Box>
          <Box flexDirection="row" gap={1} flexWrap="wrap">
            {badge(STATUS_VI[t.status] ?? t.status, statusColor(t.status))}
            {badge(t.type, look.color)}
            {t.agentType ? badge(t.agentType, C.blue) : null}
            {t.server ? badge(`mcp ${t.server}`, C.violet) : null}
            {t.tool ? badge(t.tool, C.sky) : null}
            {t.name ? badge(t.name, C.lime) : null}
          </Box>
          {t.command && (
            <Box backgroundColor={C.tile} paddingX={1}>
              <Text color={C.sky} mono wrap="wrap" maxLines={4} size="caption">
                $ {t.command}
              </Text>
            </Box>
          )}
          <Box flexDirection="row" gap={2} flexWrap="wrap">
            {fact('thấy lần đầu', stamp(t.firstSeen, now))}
            {fact('cập nhật', stamp(t.lastSeen, now))}
          </Box>
          <Text dimColor size="caption" mono>
            id {t.id}
          </Text>
        </Box>
      )
    }

    // ----- cron job -----

    const cronCard = (c: CronRow) => {
      const planned = c.nextFireAt && c.nextFireAt > now ? c.nextFireAt : nextFire(c.schedule, now)
      const color = c.recurring ? C.violet : C.pink
      return (
        <Box
          key={c.id}
          flexDirection="column"
          borderStyle="round"
          borderColor={color}
          backgroundColor={C.card}
          paddingX={1}
          gap={0}
        >
          <Box flexDirection="row" gap={1} justifyContent="space-between">
            <Text color={C.lilac} bold wrap="truncate-end">
              ⏰ {c.human ?? humanCron(c.schedule)}
            </Text>
            {badge(c.id, color)}
          </Box>
          <Box flexDirection="row" gap={1} flexWrap="wrap">
            {badge(c.recurring ? 'lặp lại' : 'chạy 1 lần', c.recurring ? C.cyan : C.pink)}
            {c.durable !== undefined && badge(c.durable ? 'lưu qua phiên' : 'chỉ phiên này', c.durable ? C.lime : C.slate)}
            {badge(`đã chạy ${c.fired}`, C.amber)}
          </Box>
          {planned !== undefined && (
            <Box flexDirection="row" gap={1} justifyContent="space-between">
              <Text color={C.green} bold>
                ⏭ lần tới {stamp(planned, now)}
              </Text>
              <Text color={C.green} tabular>
                còn {until(planned - now)}
              </Text>
            </Box>
          )}
          <Box flexDirection="row" gap={2} flexWrap="wrap">
            {fact('cron', c.schedule, C.sky)}
            {c.lastFiredAt !== undefined && fact('chạy lần cuối', stamp(c.lastFiredAt, now))}
            {c.createdAt !== undefined && fact('tạo lúc', stamp(c.createdAt, now))}
            {c.expiresAt !== undefined && fact('hết hạn', stamp(c.expiresAt, now), C.rose)}
          </Box>
          <Box backgroundColor={C.tile} paddingX={1}>
            <Text color={C.gold} mono wrap="wrap" maxLines={3} size="caption">
              ▸ {c.prompt}
            </Text>
          </Box>
        </Box>
      )
    }

    // ----- layout -----

    return (
      <Box flexDirection="column" gap={1}>
        <Box
          flexDirection="column"
          borderStyle="round"
          borderColor={C.violet}
          backgroundColor={C.headerBg}
          paddingX={1}
          gap={1}
        >
          <Box flexDirection="row" justifyContent="space-between" alignItems="center">
            <Text bold size="heading" color={C.lilac}>
              ⚡ Phiên làm việc
            </Text>
            {badge(stateLook.text, stateLook.color)}
          </Box>
          {snap.mainSince !== undefined && (
            <Text dimColor size="caption">
              trạng thái này từ {stamp(snap.mainSince, now)} ({duration(now - snap.mainSince)})
            </Text>
          )}
          <Box flexDirection="row" gap={1}>
            {stat(
              'Chi phí phiên (ước tính)',
              usd(snap.costUsd),
              C.green,
              snap.priceUnknown ? 'có model chưa rõ giá' : undefined,
            )}
            {stat('Thời gian', elapsed, C.pink, snap.startedAt ? `từ ${stamp(snap.startedAt, now)}` : undefined)}
          </Box>
          <Box flexDirection="row" gap={1}>
            {stat('Luồng chính', usd(mainCost), C.lime, 'ước tính')}
            {stat('Agent', usd(agentCost), C.amber, `${snap.agents.length} agent`)}
            {stat('Token agent', tokens(snap.agentTokens), C.cyan, 'tổng xử lý')}
          </Box>

          {mainPct !== undefined && (
            <Box flexDirection="column" gap={0}>
              <Box flexDirection="row" justifyContent="space-between">
                <Text dimColor size="caption">
                  Context luồng chính
                </Text>
                <Text color={levelColor(mainPct)} bold size="caption" tabular>
                  {mainPct}%
                  {snap.contextTokens !== undefined
                    ? ` · ${tokens(snap.contextTokens)} / ${tokens(snap.contextWindow ?? 0)}`
                    : ''}
                </Text>
              </Box>
              {bar(mainPct, levelColor(mainPct))}
            </Box>
          )}

          {snap.rateLimits.map(r => (
            <Box key={`rate-${r.kind}`} flexDirection="column" gap={0}>
              <Box flexDirection="row" justifyContent="space-between">
                <Text dimColor size="caption">
                  Hạn mức {r.kind.replace('_', ' ')}
                </Text>
                <Text color={levelColor(r.percentUsed)} bold size="caption" tabular>
                  {Math.round(r.percentUsed)}%
                  {r.resetsAt && !Number.isNaN(Date.parse(r.resetsAt))
                    ? ` · reset ${stamp(Date.parse(r.resetsAt), now)}`
                    : ''}
                </Text>
              </Box>
              {bar(r.percentUsed, levelColor(r.percentUsed))}
            </Box>
          ))}

          {snap.cache && (
            <Box flexDirection="row" gap={1} alignItems="center">
              {badge(snap.cache.isWarm ? '❄ cache ấm' : 'cache nguội', snap.cache.isWarm ? C.cyan : C.slate)}
              <Text dimColor size="caption">
                ttl {snap.cache.ttl}
                {snap.cache.expiresAt !== undefined && snap.cache.expiresAt > now
                  ? ` · hết sau ${until(snap.cache.expiresAt - now)}`
                  : ''}
              </Text>
            </Box>
          )}
        </Box>

        {section('🤖', 'Agent đang chạy', running.length, C.amber)}
        {running.length === 0 && <Text dimColor>Không có agent nào đang chạy.</Text>}
        {running.map(agentCard)}

        {section('⚙', 'Task nền', snap.tasks.length, C.cyan, snap.tasksAt ? `cập nhật ${hhmmss(snap.tasksAt)}` : undefined)}
        {snap.tasks.length === 0 && (
          <Text dimColor>
            {snap.tasksAt === undefined ? 'Chờ hết lượt chat để nhận danh sách task.' : 'Không có task nền nào.'}
          </Text>
        )}
        {snap.tasks.map(taskCard)}

        {section('⏰', 'Lịch hẹn', snap.crons.length, C.violet, snap.cronsAt ? `cập nhật ${hhmmss(snap.cronsAt)}` : undefined)}
        {snap.crons.length === 0 && (
          <Text dimColor>
            {snap.cronsAt === undefined ? 'Đang đọc danh sách lịch…' : 'Không có lịch nào.'}
          </Text>
        )}
        {snap.crons.map(cronCard)}

        {ranked.length > 0 && section('💰', 'Chi phí theo agent', ranked.length, C.green)}
        {ranked.map(costRow)}

        {section('✅', 'Agent đã xong', finished.length, C.green)}
        {finished.length === 0 && <Text dimColor>Chưa có agent nào xong.</Text>}
        {finished.slice(0, SHOW_FINISHED).map(agentCard)}
        {finished.length > SHOW_FINISHED && (
          <Text dimColor size="caption">
            … và {finished.length - SHOW_FINISHED} agent khác
          </Text>
        )}

        {(snap.errors ?? []).map((err, i) => (
          <Text key={`err-${i}`} color={C.red} size="caption" wrap="wrap">
            ⚠ {err}
          </Text>
        ))}
        <Text dimColor size="caption">
          {snap.refreshedAt ? `làm mới lúc ${hhmmss(snap.refreshedAt)} · ` : 'chưa làm mới lần nào · '}
          Chi phí là ước tính của Claude Code, không phải hoá đơn. (*) có model chưa rõ giá.
        </Text>
      </Box>
    )
  })
}
