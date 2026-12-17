import { type FormEvent, useState } from 'react';
import { Upload, X } from 'lucide-react';
import type {
  CatalogSnapshot,
  ClausewitzImportCategory,
} from '../../domain/models';

export interface CatalogImportModalProps {
  readonly isOpen: boolean;
  readonly snapshot: CatalogSnapshot | null;
  readonly isImporting: boolean;
  readonly feedbackMessage: string | null;
  readonly errorMessage: string | null;
  onClose(): void;
  onImportFile(category: ClausewitzImportCategory, file: File): Promise<void>;
}

export function CatalogImportModal({
  isOpen,
  snapshot,
  isImporting,
  feedbackMessage,
  errorMessage,
  onClose,
  onImportFile,
}: CatalogImportModalProps) {
  const [category, setCategory] = useState<ClausewitzImportCategory>('traits');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  if (!isOpen) {
    return null;
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (!selectedFile) return;
    await onImportFile(category, selectedFile);
  }

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="w-full max-w-xl rounded-lg border border-paradox-goldMuted/60 bg-paradox-panel p-6 shadow-paradox">
        <div className="mb-4 flex items-center justify-between border-b border-paradox-border pb-3">
          <div>
            <h3 className="font-display text-base font-bold text-paradox-goldBright">
              Base de Dades CK3 i Importador Clausewitz (.txt)
            </h3>
            <p className="text-xs text-paradox-muted">
              Perfil actiu: {snapshot?.profile.display_name ?? 'Vanilla CK3'}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded p-1 text-paradox-muted hover:bg-paradox-elevated hover:text-paradox-parchment"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {snapshot && (
          <div className="mb-5 grid grid-cols-4 gap-2.5 text-center">
            <StatPill label="Trets" count={snapshot.traits_count} />
            <StatPill label="Cultures" count={snapshot.cultures_count} />
            <StatPill label="Religions" count={snapshot.religions_count} />
            <StatPill label="Gens DNA" count={snapshot.genes_count} />
          </div>
        )}

        <form onSubmit={(event) => void handleSubmit(event)} className="space-y-4">
          <div>
            <label
              htmlFor="clausewitz-category"
              className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
            >
              Tipus d&apos;arxiu del joc / mod
            </label>
            <select
              id="clausewitz-category"
              value={category}
              onChange={(event) =>
                setCategory(event.target.value as ClausewitzImportCategory)
              }
              className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 text-xs text-paradox-parchment focus:border-paradox-gold focus:outline-none"
            >
              <option value="traits">common/traits/00_traits.txt (Trets i Educació)</option>
              <option value="cultures">common/culture/cultures/*.txt (Cultures)</option>
              <option value="religions">common/religion/religions/*.txt (Religions i Fes)</option>
              <option value="dna_data">common/dna_data/*.txt (Plantilles de Gens)</option>
            </select>
          </div>

          <div>
            <label
              htmlFor="clausewitz-file-input"
              className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
            >
              Arxiu Clausewitz (.txt)
            </label>
            <input
              id="clausewitz-file-input"
              type="file"
              accept=".txt"
              onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
              className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 text-xs text-paradox-muted file:mr-3 file:rounded file:border-0 file:bg-paradox-gold/20 file:px-3 file:py-1 file:text-xs file:font-semibold file:text-paradox-goldBright"
            />
          </div>

          {feedbackMessage && (
            <div className="rounded border border-emerald-700/60 bg-emerald-950/40 px-3 py-2 text-xs text-emerald-300">
              {feedbackMessage}
            </div>
          )}

          {errorMessage && (
            <div className="rounded border border-rose-800/60 bg-rose-950/40 px-3 py-2 text-xs text-rose-300">
              {errorMessage}
            </div>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded border border-paradox-border px-4 py-2 text-xs text-paradox-muted hover:text-paradox-parchment"
            >
              Tancar
            </button>
            <button
              type="submit"
              disabled={!selectedFile || isImporting}
              className="inline-flex items-center gap-2 rounded border border-paradox-gold bg-paradox-gold/20 px-4 py-2 text-xs font-semibold text-paradox-goldBright transition hover:bg-paradox-gold/30 disabled:opacity-40"
            >
              <Upload className="h-3.5 w-3.5" />
              <span>{isImporting ? 'Parsejant...' : 'Importar al Catàleg'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function StatPill({ label, count }: { readonly label: string; readonly count: number }) {
  return (
    <div className="rounded border border-paradox-border bg-paradox-obsidian px-3 py-2">
      <div className="font-display text-base font-bold text-paradox-goldBright">
        {count}
      </div>
      <div className="text-[11px] uppercase tracking-wider text-paradox-muted">
        {label}
      </div>
    </div>
  );
}
