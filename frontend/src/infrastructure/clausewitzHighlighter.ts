export type ClausewitzSyntaxKind =
  | 'comment'
  | 'string'
  | 'date'
  | 'number'
  | 'boolean'
  | 'brace'
  | 'operator'
  | 'identifier'
  | 'whitespace';

export interface HighlightedSegment {
  readonly kind: ClausewitzSyntaxKind;
  readonly text: string;
}

const CLAUSEWITZ_TOKEN_PATTERN =
  /(#[^\n]*)|("(?:[^"\\]|\\.)*")|(\b\d{1,4}\.\d{1,2}\.\d{1,2}\b)|(\b\d+\b)|(\b(?:yes|no)\b)|([{}])|(=)|([A-Za-z_][A-Za-z0-9_]*)|(\s+|[^\s])/g;

export function tokenizeClausewitzLine(line: string): readonly HighlightedSegment[] {
  const segments: HighlightedSegment[] = [];
  CLAUSEWITZ_TOKEN_PATTERN.lastIndex = 0;

  let regexMatch = CLAUSEWITZ_TOKEN_PATTERN.exec(line);
  while (regexMatch !== null) {
    segments.push(classifyRegexMatch(regexMatch));
    regexMatch = CLAUSEWITZ_TOKEN_PATTERN.exec(line);
  }
  return segments;
}

function classifyRegexMatch(match: RegExpExecArray): HighlightedSegment {
  if (match[1] !== undefined) return { kind: 'comment', text: match[1] };
  if (match[2] !== undefined) return { kind: 'string', text: match[2] };
  if (match[3] !== undefined) return { kind: 'date', text: match[3] };
  if (match[4] !== undefined) return { kind: 'number', text: match[4] };
  if (match[5] !== undefined) return { kind: 'boolean', text: match[5] };
  if (match[6] !== undefined) return { kind: 'brace', text: match[6] };
  if (match[7] !== undefined) return { kind: 'operator', text: match[7] };
  if (match[8] !== undefined) return { kind: 'identifier', text: match[8] };
  return { kind: 'whitespace', text: match[0] };
}

export function triggerTextFileDownload(filename: string, scriptContent: string): void {
  const blob = new Blob([scriptContent], { type: 'text/plain;charset=utf-8' });
  const objectUrl = URL.createObjectURL(blob);
  const anchorElement = document.createElement('a');
  anchorElement.href = objectUrl;
  anchorElement.download = filename;
  document.body.appendChild(anchorElement);
  anchorElement.click();
  document.body.removeChild(anchorElement);
  URL.revokeObjectURL(objectUrl);
}
