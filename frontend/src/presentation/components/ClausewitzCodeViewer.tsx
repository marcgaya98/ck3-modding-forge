import { useState } from 'react';
import { Check, Copy, Download, FileCode2 } from 'lucide-react';
import {
  type ClausewitzSyntaxKind,
  tokenizeClausewitzLine,
  triggerTextFileDownload,
} from '../../infrastructure/clausewitzHighlighter';

export interface ClausewitzCodeViewerProps {
  readonly title: string;
  readonly targetPathHint: string;
  readonly filename: string;
  readonly scriptContent: string;
}

const TOKEN_COLOR_CLASSES: Record<ClausewitzSyntaxKind, string> = {
  comment: 'text-slate-500 italic',
  string: 'text-emerald-300',
  date: 'text-paradox-goldBright font-semibold',
  number: 'text-amber-300',
  boolean: 'text-rose-300 font-semibold',
  brace: 'text-paradox-gold',
  operator: 'text-paradox-muted',
  identifier: 'text-sky-200',
  whitespace: 'text-paradox-parchment',
};

export function ClausewitzCodeViewer({
  title,
  targetPathHint,
  filename,
  scriptContent,
}: ClausewitzCodeViewerProps) {
  const [copiedRecently, setCopiedRecently] = useState<boolean>(false);
  const lines = scriptContent.trimEnd().split('\n');

  async function handleCopyClick(): Promise<void> {
    if (navigator.clipboard) {
      await navigator.clipboard.writeText(scriptContent);
      setCopiedRecently(true);
      window.setTimeout(() => setCopiedRecently(false), 2000);
    }
  }

  function handleDownloadClick(): void {
    triggerTextFileDownload(filename, scriptContent);
  }

  return (
    <div className="rounded-lg border border-paradox-border bg-[#080a0e] shadow-paradox overflow-hidden">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-paradox-border bg-paradox-panel px-4 py-3">
        <div className="flex items-center gap-2.5">
          <FileCode2 className="h-4 w-4 text-paradox-gold" />
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-paradox-goldBright">
              {title}
            </h4>
            <p className="text-[11px] font-mono text-paradox-muted">{targetPathHint}</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => void handleCopyClick()}
            className="inline-flex items-center gap-1.5 rounded border border-paradox-goldMuted/60 bg-paradox-elevated px-3 py-1.5 text-xs font-medium text-paradox-parchment transition hover:border-paradox-gold hover:text-paradox-goldBright"
          >
            {copiedRecently ? (
              <>
                <Check className="h-3.5 w-3.5 text-emerald-400" />
                <span>Copiat!</span>
              </>
            ) : (
              <>
                <Copy className="h-3.5 w-3.5 text-paradox-gold" />
                <span>Copiar codi</span>
              </>
            )}
          </button>

          <button
            type="button"
            onClick={handleDownloadClick}
            className="inline-flex items-center gap-1.5 rounded border border-paradox-gold/70 bg-paradox-gold/15 px-3 py-1.5 text-xs font-medium text-paradox-goldBright transition hover:bg-paradox-gold/25"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Descarregar .txt</span>
          </button>
        </div>
      </div>

      <div className="max-h-[460px] overflow-auto p-4 font-mono text-xs leading-relaxed">
        {lines.map((line, lineIndex) => (
          <div key={`${lineIndex}-${line.slice(0, 12)}`} className="flex">
            <span className="w-9 select-none pr-3 text-right text-slate-600">
              {lineIndex + 1}
            </span>
            <pre className="whitespace-pre-wrap break-all">
              {tokenizeClausewitzLine(line).map((segment, segIdx) => (
                <span
                  key={`${lineIndex}-${segIdx}`}
                  className={TOKEN_COLOR_CLASSES[segment.kind]}
                >
                  {segment.text}
                </span>
              ))}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
}
