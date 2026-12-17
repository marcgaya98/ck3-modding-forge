import type { FormEvent } from 'react';
import {
  Dna,
  ImagePlus,
  Loader2,
  Palette,
  Scale,
  Sliders,
} from 'lucide-react';
import type {
  CharacterSexOption,
  DnaScriptFormat,
  GeneratedDnaResult,
  PaletteUvSample,
} from '../../domain/models';
import { ClausewitzCodeViewer } from './ClausewitzCodeViewer';

export interface DnaGeneratorPanelProps {
  readonly previewImageUrl: string | null;
  readonly characterKey: string;
  readonly sexOption: CharacterSexOption;
  readonly enableSymmetryCorrection: boolean;
  readonly scriptFormat: DnaScriptFormat;
  readonly generatedDna: GeneratedDnaResult | null;
  readonly isAnalyzing: boolean;
  readonly errorMessage: string | null;
  onSelectFile(file: File | null): void;
  onChangeCharacterKey(key: string): void;
  onChangeSexOption(sex: CharacterSexOption): void;
  onToggleSymmetryCorrection(enabled: boolean): void;
  onChangeScriptFormat(format: DnaScriptFormat): void;
  onSubmit(): Promise<void>;
}

export function DnaGeneratorPanel(props: DnaGeneratorPanelProps) {
  function handleSubmit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
    void props.onSubmit();
  }

  const activeScript =
    props.generatedDna === null
      ? ''
      : props.scriptFormat === 'ruler_designer'
        ? props.generatedDna.ruler_designer_script
        : props.generatedDna.persistent_dna_script;

  const targetHint =
    props.scriptFormat === 'ruler_designer'
      ? 'Enganxar directament al botó "Paste DNA" dins del Ruler Designer de CK3'
      : `common/dna_data/${props.generatedDna?.suggested_filename ?? '00_dna.txt'}`;

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
      <section className="lg:col-span-5 rounded-lg border border-paradox-border bg-paradox-panel p-6 shadow-paradox">
        <div className="mb-5 flex items-center gap-2.5 border-b border-paradox-border pb-3">
          <Dna className="h-5 w-5 text-paradox-gold" />
          <div>
            <h2 className="font-display text-base font-bold text-paradox-goldBright">
              Retrat → Codi Persistent DNA
            </h2>
            <p className="text-xs text-paradox-muted">
              MediaPipe Face Mesh (468+ punts 3D), paleta UV i gens Clausewitz (0-255)
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="portrait-file-input"
              className="flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-paradox-goldMuted/60 bg-paradox-obsidian p-4 text-center transition hover:border-paradox-gold"
            >
              {props.previewImageUrl ? (
                <img
                  src={props.previewImageUrl}
                  alt="Previsualització del retrat"
                  className="mb-2 max-h-48 rounded border border-paradox-border object-contain"
                />
              ) : (
                <ImagePlus className="mb-2 h-8 w-8 text-paradox-gold" />
              )}
              <span className="text-xs font-medium text-paradox-goldBright">
                {props.previewImageUrl
                  ? 'Canviar fotografia o quadre històric'
                  : 'Puja una foto o quadre històric (JPG, PNG, WebP)'}
              </span>
              <span className="mt-0.5 text-[11px] text-paradox-muted">
                Frontal o retrat medieval/renaixentista en perspectiva 3/4
              </span>
              <input
                id="portrait-file-input"
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={(event) =>
                  props.onSelectFile(event.target.files?.[0] ?? null)
                }
                className="sr-only"
              />
            </label>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label
                htmlFor="dna-key-input"
                className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
              >
                Identificador DNA
              </label>
              <input
                id="dna-key-input"
                type="text"
                required
                value={props.characterKey}
                onChange={(event) => props.onChangeCharacterKey(event.target.value)}
                className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 font-mono text-xs text-paradox-goldBright focus:border-paradox-gold focus:outline-none"
              />
            </div>

            <div>
              <label
                htmlFor="dna-sex-select"
                className="mb-1 block text-xs font-semibold uppercase tracking-wider text-paradox-muted"
              >
                Gènere del Model
              </label>
              <select
                id="dna-sex-select"
                value={props.sexOption}
                onChange={(event) =>
                  props.onChangeSexOption(event.target.value as CharacterSexOption)
                }
                className="w-full rounded border border-paradox-border bg-paradox-obsidian px-3 py-2 text-xs text-paradox-parchment focus:border-paradox-gold focus:outline-none"
              >
                <option value="auto">Auto-detectar (IA)</option>
                <option value="male">Masculí (male)</option>
                <option value="female">Femení (female)</option>
              </select>
            </div>
          </div>

          <label className="flex items-start gap-2.5 rounded border border-paradox-border bg-paradox-obsidian/70 p-3 cursor-pointer">
            <input
              type="checkbox"
              checked={props.enableSymmetryCorrection}
              onChange={(event) =>
                props.onToggleSymmetryCorrection(event.target.checked)
              }
              className="mt-0.5 rounded border-paradox-border bg-paradox-obsidian accent-paradox-gold"
            />
            <div>
              <span className="block text-xs font-semibold text-paradox-parchment">
                Correcció automàtica de simetria 3D (quadres en 3/4)
              </span>
              <span className="text-[11px] text-paradox-muted">
                Compensa l&apos;angle de rotació Yaw i l&apos;escurçament perspectiu típic de
                retrats medievals i renaixentistes.
              </span>
            </div>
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
            disabled={props.isAnalyzing}
            className="flex w-full items-center justify-center gap-2 rounded border border-paradox-gold bg-gradient-to-r from-paradox-gold/25 via-paradox-gold/35 to-paradox-gold/25 px-4 py-2.5 font-display text-sm font-bold tracking-wider text-paradox-goldBright shadow-paradox transition hover:from-paradox-gold/35 hover:to-paradox-gold/45 disabled:opacity-50"
          >
            {props.isAnalyzing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Mesurant malla facial 3D...</span>
              </>
            ) : (
              <>
                <Dna className="h-4 w-4" />
                <span>Generar Persistent DNA</span>
              </>
            )}
          </button>
        </form>
      </section>

      <section className="lg:col-span-7 space-y-5">
        {props.generatedDna ? (
          <>
            <DnaTelemetryCard dna={props.generatedDna} />

            <div className="flex items-center gap-2">
              <FormatSwitchButton
                active={props.scriptFormat === 'ruler_designer'}
                label="Ruler Designer (Paste DNA)"
                onClick={() => props.onChangeScriptFormat('ruler_designer')}
              />
              <FormatSwitchButton
                active={props.scriptFormat === 'persistent_dna'}
                label="common/dna_data/ (Persistent DNA)"
                onClick={() => props.onChangeScriptFormat('persistent_dna')}
              />
            </div>

            <ClausewitzCodeViewer
              title={
                props.scriptFormat === 'ruler_designer'
                  ? `Ruler Designer DNA — ${props.generatedDna.character_key}`
                  : `Persistent DNA — ${props.generatedDna.character_key}_dna`
              }
              targetPathHint={targetHint}
              filename={props.generatedDna.suggested_filename}
              scriptContent={activeScript}
            />
          </>
        ) : (
          <EmptyDnaPlaceholder />
        )}
      </section>
    </div>
  );
}

function DnaTelemetryCard({ dna }: { readonly dna: GeneratedDnaResult }) {
  const { symmetry_report, color_palette, appearance } = dna;

  return (
    <div className="rounded-lg border border-paradox-border bg-paradox-panel p-5 shadow-paradox space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-paradox-border pb-3">
        <div className="flex items-center gap-2">
          <Scale className="h-4 w-4 text-paradox-gold" />
          <span className="text-xs font-semibold uppercase tracking-wider text-paradox-goldBright">
            Telemetria Geomètrica i Simetria
          </span>
        </div>
        <span
          className={`rounded border px-2.5 py-0.5 text-[11px] font-medium ${
            symmetry_report.symmetry_correction_applied
              ? 'border-emerald-700/70 bg-emerald-950/50 text-emerald-300'
              : 'border-paradox-border bg-paradox-obsidian text-paradox-muted'
          }`}
        >
          {symmetry_report.symmetry_correction_applied
            ? `Simetria 3/4 corregida (Yaw ${symmetry_report.estimated_yaw_degrees}°)`
            : `Retrat frontal simètric (Yaw ${symmetry_report.estimated_yaw_degrees}°)`}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <ColorSwatch title="Pell (skin_color)" sample={color_palette.skin} />
        <ColorSwatch title="Ulls (eye_color)" sample={color_palette.eye} />
        <ColorSwatch title="Cabell (hair_color)" sample={color_palette.hair} />
      </div>

      <div className="flex flex-wrap gap-2 text-[11px] text-paradox-muted">
        <span className="rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1">
          Pentinat: <strong className="text-paradox-parchment">{appearance.hairstyle_template}</strong>
        </span>
        <span className="rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1">
          Barba: <strong className="text-paradox-parchment">{appearance.beard_template}</strong>
        </span>
        <span className="rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1">
          Pell: <strong className="text-paradox-parchment">{appearance.complexion_template}</strong>
        </span>
        <span className="rounded border border-paradox-border bg-paradox-obsidian px-2.5 py-1">
          Edat: <strong className="text-paradox-parchment">{appearance.age_template}</strong>
        </span>
      </div>

      <div>
        <div className="mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-paradox-muted">
          <Sliders className="h-3.5 w-3.5 text-paradox-gold" />
          <span>Trets Morfològics Destacats (0 - 255, neutre 127)</span>
        </div>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
          {dna.top_gene_deviations.slice(0, 6).map((gene) => (
            <div
              key={gene.identifier}
              className="rounded border border-paradox-border bg-paradox-obsidian px-3 py-1.5"
            >
              <div className="flex justify-between font-mono text-[11px]">
                <span className="text-paradox-parchment">
                  {gene.identifier.replace('gene_bs_', '').replace('gene_', '')}
                </span>
                <span className="text-paradox-goldBright">{gene.value_byte}</span>
              </div>
              <div className="mt-1 h-1.5 w-full rounded-full bg-paradox-panel overflow-hidden">
                <div
                  className="h-full bg-paradox-gold"
                  style={{ width: `${Math.round((gene.value_byte / 255) * 100)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function ColorSwatch({
  title,
  sample,
}: {
  readonly title: string;
  readonly sample: PaletteUvSample;
}) {
  return (
    <div className="flex items-center gap-2.5 rounded border border-paradox-border bg-paradox-obsidian p-2.5">
      <div
        className="h-8 w-8 shrink-0 rounded border border-white/15"
        style={{ backgroundColor: sample.hex_preview }}
      />
      <div>
        <div className="text-[11px] font-medium text-paradox-parchment">{title}</div>
        <div className="font-mono text-[10px] text-paradox-muted">
          UV ({sample.u_byte}, {sample.v_byte})
        </div>
      </div>
    </div>
  );
}

function FormatSwitchButton({
  active,
  label,
  onClick,
}: {
  readonly active: boolean;
  readonly label: string;
  onClick(): void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded border px-3.5 py-1.5 text-xs font-medium transition ${
        active
          ? 'border-paradox-gold bg-paradox-gold/20 text-paradox-goldBright'
          : 'border-paradox-border bg-paradox-panel text-paradox-muted hover:text-paradox-parchment'
      }`}
    >
      {label}
    </button>
  );
}

function EmptyDnaPlaceholder() {
  return (
    <div className="flex min-h-[360px] flex-col items-center justify-center rounded-lg border border-dashed border-paradox-border bg-paradox-panel/50 p-8 text-center">
      <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full border border-paradox-goldMuted/40 bg-paradox-obsidian">
        <Palette className="h-6 w-6 text-paradox-gold" />
      </div>
      <h3 className="font-display text-base font-semibold text-paradox-goldBright">
        Motor Biometric Clausewitz Preparat
      </h3>
      <p className="mt-1 max-w-md text-xs leading-relaxed text-paradox-muted">
        Puja un retrat frontal o quadre antic per calcular les ràtios dels 468 punts
        facials 3D i traduir-les a codi <code className="text-paradox-gold">Paste DNA</code> o{' '}
        <code className="text-paradox-gold">common/dna_data/</code>.
      </p>
    </div>
  );
}
