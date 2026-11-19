export interface SourcePosition {
  line: number
  column: number
}

export interface SourceSpan {
  start: SourcePosition
  end: SourcePosition
}

export interface Diagnostic {
  message: string
  span: SourceSpan
  code?: string
  severity?: 'error' | 'warning'
  expected?: string[]
  found?: string | null
}

export interface Token {
  kind: string
  lexeme: string
  span: SourceSpan
}

export interface ParseNode {
  name: string
  children: ParseNode[]
  span?: SourceSpan
  lexeme?: string
}

export interface AnalysisReport {
  tokens: Token[]
  lexical: {
    errors: Diagnostic[]
  }
  syntax: {
    status: 'errors' | 'ok' | 'skipped'
    errors: Diagnostic[]
  }
  security: {
    findings: Diagnostic[]
  }
  tree: ParseNode | null
  syntax_valid: boolean | null
  automaton: {
    recognizers: Array<{
      name: string
      states: string[]
      alphabet: string[]
      startState: string
      acceptingStates: string[]
      transitions: Record<string, Record<string, string>>
    }>
  }
  summary: {
    token_count: number
    lexical_error_count: number
    syntax_error_count: number
    security_finding_count: number
  }
  success: boolean
  [key: string]: unknown
}
