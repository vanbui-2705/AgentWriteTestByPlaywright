// The agents-panel mod's state contract: one snapshot the pane draws from.

export type AgentRow = {
  id: string
  name?: string
  parentId?: string
  description: string
  /** Latest progress summary, line breaks kept. */
  label: string
  type: string
  status: string
  model?: string
  effort?: string
  /** Context window of `model`, tokens. */
  window?: number
  contextPercent?: number
  /** Latest request's input plus all output, as the engine counts it. */
  tokens: number
  input: number
  output: number
  cacheRead: number
  cacheWrite: number
  /** Sum of the four counts above. */
  processed: number
  /** Model turns counted. */
  turns: number
  /** Estimated, not a bill. */
  costUsd?: number
  priceUnknown?: boolean
  lastAt?: number
  startTime: number
  endTime?: number
}

export type TaskRow = {
  id: string
  type: string
  status: string
  description: string
  command?: string
  agentType?: string
  server?: string
  tool?: string
  name?: string
  firstSeen: number
  lastSeen: number
}

export type CronRow = {
  id: string
  schedule: string
  human?: string
  recurring: boolean
  durable?: boolean
  prompt: string
  nextFireAt?: number
  createdAt?: number
  expiresAt?: number
  fired: number
  lastFiredAt?: number
}

export type RateRow = { kind: string; percentUsed: number; resetsAt?: string }

export type CacheRow = { isWarm: boolean; expiresAt?: number; ttl: string }

export type Snapshot = {
  now: number
  startedAt?: number
  /** Session total, estimated, not a bill. */
  costUsd?: number
  priceUnknown?: boolean
  contextPercent?: number
  contextTokens?: number
  contextWindow?: number
  rateLimits: RateRow[]
  cache?: CacheRow
  mainState?: 'busy' | 'waiting' | 'idle'
  waitingFor?: string
  mainSince?: number
  agentTokens: number
  agents: AgentRow[]
  tasks: TaskRow[]
  /** When `tasks` was last read from the engine, epoch ms. */
  tasksAt?: number
  crons: CronRow[]
  cronsAt?: number
  errors?: string[]
  refreshedAt?: number
}

declare module 'claude-code' {
  interface PluginState {
    'agents-panel': { snapshot: Shaped<Snapshot> }
  }
}
