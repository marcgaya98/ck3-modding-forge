import { useState } from 'react';
import { Crown, Database, KeyRound, ShieldCheck } from 'lucide-react';
import type {
  CatalogSnapshot,
  ModProfile,
  SystemHealthStatus,
} from '../../domain/models';

export interface TopLauncherHeaderProps {
  readonly profiles: readonly ModProfile[];
  readonly selectedProfileId: string;
  readonly snapshot: CatalogSnapshot | null;
  readonly health: SystemHealthStatus | null;
  readonly geminiApiKey: string;
  onSelectProfile(profileId: string): void;
  onChangeGeminiApiKey(nextKey: string): void;
  onOpenCatalogModal(): void;
}

export function TopLauncherHeader({
  profiles,
  selectedProfileId,
  snapshot,
  health,
  geminiApiKey,
  onSelectProfile,
  onChangeGeminiApiKey,
  onOpenCatalogModal,
}: TopLauncherHeaderProps) {
  const [isKeyPopoverOpen, setIsKeyPopoverOpen] = useState<boolean>(false);
  const hasActiveGemini =
    Boolean(geminiApiKey.trim()) || Boolean(health?.gemini_configured_on_server);

  return (
    <header className="border-b border-paradox-border bg-paradox-panel/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-4">
        <div className="flex items-center gap-3.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-md border border-paradox-gold/60 bg-gradient-to-b from-paradox-gold/25 to-paradox-obsidian shadow-paradox">
            <Crown className="h-5 w-5 text-paradox-goldBright" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-display text-lg font-bold tracking-wide text-paradox-goldBright">
                CK3 MODDING FORGE
              </h1>
              <span className="rounded border border-paradox-goldMuted/50 bg-paradox-obsidian px-2 py-0.5 text-[10px] font-semibold uppercase tracking-widest text-paradox-gold">
                Clausewitz Studio
              </span>
            </div>
            <p className="text-xs text-paradox-muted">
              Generador de Personatges Històrics i Persistent DNA per a Crusader Kings III
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 rounded-md border border-paradox-border bg-paradox-obsidian px-3 py-1.5">
            <label
              htmlFor="mod-profile-selector"
              className="text-[11px] font-semibold uppercase tracking-wider text-paradox-muted"
            >
              Compatibilitat:
            </label>
            <select
              id="mod-profile-selector"
              value={selectedProfileId}
              onChange={(event) => onSelectProfile(event.target.value)}
              className="bg-transparent text-xs font-medium text-paradox-goldBright focus:outline-none"
            >
              {profiles.map((profile) => (
                <option
                  key={profile.profile_id}
                  value={profile.profile_id}
                  className="bg-paradox-panel text-paradox-parchment"
                >
                  {profile.display_name}
                </option>
              ))}
            </select>
          </div>

          <button
            type="button"
            onClick={onOpenCatalogModal}
            className="inline-flex items-center gap-2 rounded-md border border-paradox-border bg-paradox-elevated px-3 py-1.5 text-xs font-medium text-paradox-parchment transition hover:border-paradox-goldMuted"
          >
            <Database className="h-3.5 w-3.5 text-paradox-gold" />
            <span>
              Catàleg CK3
              {snapshot
                ? ` (${snapshot.traits_count} trets · ${snapshot.cultures_count} cultures)`
                : ''}
            </span>
          </button>

          <div className="relative">
            <button
              type="button"
              onClick={() => setIsKeyPopoverOpen((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-md border border-paradox-border bg-paradox-elevated px-3 py-1.5 text-xs font-medium text-paradox-parchment transition hover:border-paradox-goldMuted"
            >
              <KeyRound className="h-3.5 w-3.5 text-paradox-gold" />
              <span>
                {hasActiveGemini
                  ? `Gemini IA: ${health?.active_gemini_model ?? 'Actiu'}`
                  : 'IA: Mode Local'}
              </span>
            </button>

            {isKeyPopoverOpen && (
              <div className="absolute right-0 z-30 mt-2 w-80 rounded-lg border border-paradox-goldMuted/60 bg-paradox-panel p-4 shadow-paradox">
                <div className="mb-2 flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase tracking-wider text-paradox-goldBright">
                    Motor d&apos;IA (Gemini API)
                  </span>
                  {health?.face_landmarker_ready && (
                    <span className="inline-flex items-center gap-1 text-[11px] text-emerald-400">
                      <ShieldCheck className="h-3.5 w-3.5" />
                      MediaPipe 3D OK
                    </span>
                  )}
                </div>
                <p className="mb-3 text-[11px] leading-relaxed text-paradox-muted">
                  {health?.gemini_configured_on_server
                    ? 'El servidor ja té GEMINI_API_KEY configurada. Pots sobreescriure-la opcionalment per a aquesta sessió:'
                    : 'Sense clau configurada s’usa l’analitzador heurístic local. Introdueix una Gemini API Key per activar LLM + Visió Multimodal:'}
                </p>
                <input
                  type="password"
                  value={geminiApiKey}
                  onChange={(event) => onChangeGeminiApiKey(event.target.value)}
                  placeholder="AQ... / AIzaSy..."
                  className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-1.5 font-mono text-xs text-paradox-parchment focus:border-paradox-gold focus:outline-none"
                />
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}
