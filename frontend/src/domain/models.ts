export type ClausewitzImportCategory = 'traits' | 'cultures' | 'religions' | 'dna_data';
export type CharacterSexOption = 'auto' | 'male' | 'female';
export type DnaScriptFormat = 'ruler_designer' | 'persistent_dna';
export type ActiveWorkspaceTab = 'character_builder' | 'dna_generator';

export interface SystemHealthStatus {
  readonly status: string;
  readonly gemini_configured_on_server: boolean;
  readonly active_gemini_model: string;
  readonly face_landmarker_ready: boolean;
}

export interface ModProfile {
  readonly profile_id: string;
  readonly display_name: string;
  readonly description: string;
}

export interface CatalogEntrySummary {
  readonly identifier: string;
  readonly display_name: string;
  readonly group: string;
}

export interface CatalogSnapshot {
  readonly profile: ModProfile;
  readonly traits_count: number;
  readonly cultures_count: number;
  readonly religions_count: number;
  readonly genes_count: number;
  readonly traits: readonly CatalogEntrySummary[];
  readonly cultures: readonly CatalogEntrySummary[];
  readonly religions: readonly CatalogEntrySummary[];
}

export interface ClausewitzImportOutcome {
  readonly imported_count: number;
  readonly category: ClausewitzImportCategory;
  readonly snapshot: CatalogSnapshot;
}

export interface CharacterGenerationParams {
  readonly wikipedia_url: string;
  readonly character_id: number;
  readonly dynasty_id: number | null;
  readonly mod_profile_id: string;
  readonly include_base_skills: boolean;
}

export interface CharacterBaseSkills {
  readonly diplomacy: number;
  readonly martial: number;
  readonly stewardship: number;
  readonly intrigue: number;
  readonly learning: number;
  readonly prowess: number;
}

export interface CharacterBiographySummary {
  readonly full_title: string;
  readonly source_url: string;
  readonly language_code: string;
  readonly birth_date: string;
  readonly death_date: string | null;
  readonly dynasty_hint: string | null;
  readonly father_name: string | null;
  readonly mother_name: string | null;
  readonly spouse_names: readonly string[];
  readonly portrait_image_url: string | null;
  readonly excerpt: string;
}

export interface GeneratedCharacterResult {
  readonly character_id: number;
  readonly given_name: string;
  readonly is_female: boolean;
  readonly dynasty_id: number | null;
  readonly culture_id: string;
  readonly religion_id: string;
  readonly education_trait_id: string;
  readonly personality_trait_ids: readonly string[];
  readonly secondary_trait_ids: readonly string[];
  readonly base_skills: CharacterBaseSkills | null;
  readonly mod_profile_id: string;
  readonly inference_engine: string;
  readonly reasoning_notes: string;
  readonly clausewitz_script: string;
  readonly suggested_filename: string;
  readonly biography: CharacterBiographySummary;
}

export interface PaletteUvSample {
  readonly u_byte: number;
  readonly v_byte: number;
  readonly hex_preview: string;
}

export interface FacialColorPalette {
  readonly skin: PaletteUvSample;
  readonly eye: PaletteUvSample;
  readonly hair: PaletteUvSample;
}

export interface SymmetryAnalysisReport {
  readonly estimated_yaw_degrees: number;
  readonly estimated_roll_degrees: number;
  readonly bilateral_asymmetry_ratio: number;
  readonly symmetry_correction_applied: boolean;
}

export interface AppearanceSummary {
  readonly hairstyle_template: string;
  readonly beard_template: string;
  readonly complexion_template: string;
  readonly age_template: string;
  readonly eyebrow_shape_template: string;
  readonly analysis_engine: string;
  readonly visual_notes: string;
}

export interface GeneDeviationHighlight {
  readonly identifier: string;
  readonly template: string;
  readonly value_byte: number;
  readonly deviation_from_neutral: number;
}

export interface DnaUploadParams {
  readonly portrait_file: File;
  readonly character_key: string;
  readonly sex_override: CharacterSexOption;
  readonly enable_symmetry_correction: boolean;
  readonly mod_profile_id: string;
}

export interface WikimediaDnaParams {
  readonly portrait_url: string;
  readonly character_key: string;
  readonly sex_override: CharacterSexOption;
  readonly enable_symmetry_correction: boolean;
  readonly mod_profile_id: string;
}

export interface GeneratedDnaResult {
  readonly character_key: string;
  readonly sex: string;
  readonly ruler_designer_script: string;
  readonly persistent_dna_script: string;
  readonly suggested_filename: string;
  readonly color_palette: FacialColorPalette;
  readonly symmetry_report: SymmetryAnalysisReport;
  readonly appearance: AppearanceSummary;
  readonly top_gene_deviations: readonly GeneDeviationHighlight[];
}
