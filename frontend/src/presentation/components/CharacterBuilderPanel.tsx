import type { FormEvent } from 'react';
import {
  BookOpen,
  Loader2,
  ScrollText,
  Sparkles,
  Swords,
  UserCheck,
} from 'lucide-react';
import {
  HISTORICAL_WIKIPEDIA_PRESETS,
  type HistoricalPreset,
} from '../../application/useCharacterBuilder';
import type {
  CharacterSexOption,
  GeneratedCharacterResult,
} from '../../domain/models';
import { ClausewitzCodeViewer } from './ClausewitzCodeViewer';

export interface CharacterBuilderPanelProps {
  readonly wikipediaUrl: string;
  readonly characterId: number;
  readonly dynastyIdText: string;
  readonly includeBaseSkills: boolean;
  readonly generatedCharacter: GeneratedCharacterResult | null;
  readonly isGenerating: boolean;
  readonly errorMessage: string | null;
  onChangeUrl(url: string): void;
  onChangeCharacterId(id: number): void;
  onChangeDynastyIdText(value: string): void;
  onToggleBaseSkills(enabled: boolean): void;
  onSelectPreset(preset: HistoricalPreset): void;
  onSubmit(): Promise<void>;
  onSendPortraitToDna(
    portraitUrl: string,
    suggestedKey: string,
    sex: CharacterSexOption,
  ): void;
}

export function CharacterBuilderPanel(props: CharacterBuilderPanelProps) {
  function handleFormSubmit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
    void props.onSubmit();
  }

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
      <section className="lg:col-span-5 rounded-lg border border-paradox-border bg-paradox-panel p-6 shadow-paradox">
        <div className="mb-5 flex items-center gap-2.5 border-b border-paradox-border pb-3">
          <BookOpen className="h-5 w-5 text-paradox-gold" />
          <div>
            <h2 className="font-display text-base font-bold text-paradox-goldBright">
              Viquipèdia → Script de Personatge
            </h2>
            <p className="text-xs text-paradox-muted">
              Extreu Infobox, cronologia i biografia i mapeja trets reals de CK3
            </p>
          </div>
        </div>

        <div className="mb-4">
          <span className="mb-1.5 block text-[11px] font-semibold uppercase tracking-wider text-paradox-muted">
            Exemples històrics ràpids
          </span>
          <div className="flex flex-wrap gap-1.5">
            {HISTORICAL_WIKIPEDIA_PRESETS.map((preset) => (
              <button
                key={preset.wikipediaUrl}
                type="button"
                onClick={() => props.onSelectPreset(preset)}
                className="rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1 text-xs text-paradox-parchment transition hover:border-paradox-goldMuted hover:text-paradox-goldBright"
              >
                {preset.label}
              </button>
            ))}
          </div>
        </div>

        <form onSubmit={handleFormSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="wikipedia-url-input"
              className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
            >
              URL de l&apos;article de Viquipèdia (qualsevol idioma)
            </label>
            <input
              id="wikipedia-url-input"
              type="url"
              required
              value={props.wikipediaUrl}
              onChange={(event) => props.onChangeUrl(event.target.value)}
              placeholder="https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor"
              className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 text-sm text-paradox-parchment placeholder-slate-600 focus:border-paradox-gold focus:outline-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label
                htmlFor="character-id-input"
                className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
              >
                ID Inicial Personatge
              </label>
              <input
                id="character-id-input"
                type="number"
                min={1}
                required
                value={props.characterId}
                onChange={(event) =>
                  props.onChangeCharacterId(Math.max(1, Number(event.target.value) || 1))
                }
                className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 font-mono text-sm text-paradox-goldBright focus:border-paradox-gold focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="dynasty-id-input"
                className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
              >
                ID Dinastia (opcional)
              </label>
              <input
                id="dynasty-id-input"
                type="number"
                min={1}
                value={props.dynastyIdText}
                onChange={(event) => props.onChangeDynastyIdText(event.target.value)}
                placeholder="Ex: 10050"
                className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 font-mono text-sm text-paradox-parchment focus:border-paradox-gold focus:outline-none"
              />
            </div>
          </div>

          <label className="flex items-center gap-2.5 text-xs text-paradox-muted cursor-pointer">
            <input
              type="checkbox"
              checked={props.includeBaseSkills}
              onChange={(event) => props.onToggleBaseSkills(event.target.checked)}
              className="rounded border-paradox-border bg-paradox-obsidian accent-paradox-gold"
            />
            <span>Incloure atributs base deduïts (diplomacy, martial, stewardship...)</span>
          </label>

          {props.errorMessage && (
            <div
              role="alert"
              className="rounded border border-rose-800/70 bg-rose-950/40 px-3.5 py-2.5 text-xs text-rose-200"
            >
              {props.errorMessage}
            </div>
          )}

          <button
            type="submit"
            disabled={props.isGenerating}
            className="flex w-full items-center justify-center gap-2 rounded border border-paradox-gold bg-gradient-to-r from-paradox-gold/25 via-paradox-gold/35 to-paradox-gold/25 px-4 py-2.5 font-display text-sm font-bold tracking-wider text-paradox-goldBright shadow-paradox transition hover:from-paradox-gold/35 hover:to-paradox-gold/45 disabled:opacity-50"
          >
            {props.isGenerating ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Analitzant crònica històrica...</span>
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                <span>Forjar Codi de Personatge CK3</span>
              </>
            )}
          </button>
        </form>
      </section>

      <section className="lg:col-span-7 space-y-5">
        {props.generatedCharacter ? (
          <>
            <CharacterSummaryCard
              character={props.generatedCharacter}
              onSendPortraitToDna={props.onSendPortraitToDna}
            />
            <ClausewitzCodeViewer
              title={`Script CK3 — ${props.generatedCharacter.given_name} (#${props.generatedCharacter.character_id})`}
              targetPathHint={`history/characters/${props.generatedCharacter.suggested_filename}`}
              filename={props.generatedCharacter.suggested_filename}
              scriptContent={props.generatedCharacter.clausewitz_script}
            />
          </>
        ) : (
          <EmptyCharacterPlaceholder />
        )}
      </section>
    </div>
  );
}

function CharacterSummaryCard({
  character,
  onSendPortraitToDna,
}: {
  readonly character: GeneratedCharacterResult;
  onSendPortraitToDna(
    portraitUrl: string,
    suggestedKey: string,
    sex: CharacterSexOption,
  ): void;
}) {
  const { biography } = character;
  const portraitUrl = biography.portrait_image_url;

  return (
    <div className="rounded-lg border border-paradox-border bg-paradox-panel p-5 shadow-paradox">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div className="flex items-start gap-4">
          {portraitUrl && (
            <img
              src={portraitUrl}
              alt={biography.full_title}
              className="h-20 w-20 rounded border border-paradox-goldMuted/60 object-cover"
            />
          )}
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-display text-lg font-bold text-paradox-goldBright">
                {biography.full_title}
              </h3>
              <span className="rounded border border-paradox-border bg-paradox-obsidian px-2 py-0.5 font-mono text-[11px] text-paradox-gold">
                {character.culture_id} · {character.religion_id}
              </span>
            </div>
            <p className="mt-0.5 text-xs text-paradox-muted">
              Naixement: <strong className="text-paradox-parchment">{biography.birth_date}</strong>
              {biography.death_date && (
                <>
                  {' '}
                  · Defunció:{' '}
                  <strong className="text-paradox-parchment">{biography.death_date}</strong>
                </>
              )}
              {biography.dynasty_hint && ` · ${biography.dynasty_hint}`}
            </p>
            <p className="mt-2 text-xs leading-relaxed text-paradox-parchment/90">
              {character.reasoning_notes}
            </p>
          </div>
        </div>

        {portraitUrl && portraitUrl.includes('upload.wikimedia.org') && (
          <button
            type="button"
            onClick={() =>
              onSendPortraitToDna(
                portraitUrl,
                `${character.character_id}_${character.given_name.toLowerCase()}`,
                character.is_female ? 'female' : 'male',
              )
            }
            className="shrink-0 inline-flex items-center gap-1.5 rounded border border-paradox-goldMuted bg-paradox-elevated px-3 py-1.5 text-xs font-medium text-paradox-goldBright transition hover:border-paradox-gold"
          >
            <UserCheck className="h-3.5 w-3.5" />
            <span>Extreure DNA del retrat</span>
          </button>
        )}
      </div>

      <div className="mt-4 flex flex-wrap gap-1.5 border-t border-paradox-border pt-3">
        <span className="rounded border border-amber-600/60 bg-amber-950/40 px-2.5 py-0.5 font-mono text-xs text-amber-200">
          {character.education_trait_id}
        </span>
        {character.personality_trait_ids.map((traitId) => (
          <span
            key={traitId}
            className="rounded border border-paradox-goldMuted/50 bg-paradox-obsidian px-2.5 py-0.5 font-mono text-xs text-paradox-goldBright"
          >
            {traitId}
          </span>
        ))}
        {character.secondary_trait_ids.map((traitId) => (
          <span
            key={traitId}
            className="rounded border border-sky-800/60 bg-sky-950/40 px-2.5 py-0.5 font-mono text-xs text-sky-200"
          >
            {traitId}
          </span>
        ))}
      </div>

      {character.base_skills && (
        <div className="mt-3 grid grid-cols-3 gap-2 sm:grid-cols-6">
          <SkillBadge label="DIP" value={character.base_skills.diplomacy} />
          <SkillBadge label="MAR" value={character.base_skills.martial} />
          <SkillBadge label="STE" value={character.base_skills.stewardship} />
          <SkillBadge label="INT" value={character.base_skills.intrigue} />
          <SkillBadge label="LEA" value={character.base_skills.learning} />
          <SkillBadge label="PRO" value={character.base_skills.prowess} />
        </div>
      )}
    </div>
  );
}

function SkillBadge({ label, value }: { readonly label: string; readonly value: number }) {
  return (
    <div className="flex items-center justify-between rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1">
      <span className="text-[10px] font-semibold tracking-wider text-paradox-muted">
        {label}
      </span>
      <span className="font-mono text-xs font-bold text-paradox-goldBright">{value}</span>
    </div>
  );
}

function EmptyCharacterPlaceholder() {
  return (
    <div className="flex min-h-[360px] flex-col items-center justify-center rounded-lg border border-dashed border-paradox-border bg-paradox-panel/50 p-8 text-center">
      <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full border border-paradox-goldMuted/40 bg-paradox-obsidian">
        <ScrollText className="h-6 w-6 text-paradox-gold" />
      </div>
      <h3 className="font-display text-base font-semibold text-paradox-goldBright">
        Cap personatge generat encara
      </h3>
      <p className="mt-1 max-w-md text-xs leading-relaxed text-paradox-muted">
        Introdueix qualsevol article biogràfic de la Viquipèdia i prem{' '}
        <span className="text-paradox-parchment">Forjar Codi de Personatge CK3</span> per
        obtindre el bloc llest per a <code className="text-paradox-gold">history/characters/</code>.
      </p>
      <div className="mt-4 inline-flex items-center gap-1.5 text-[11px] text-paradox-muted">
        <Swords className="h-3.5 w-3.5 text-paradox-goldMuted" />
        <span>Compatible amb Vanilla CK3, RICE i Historical Figure</span>
      </div>
    </div>
  );
}
