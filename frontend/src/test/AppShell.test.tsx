import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import type {
  CatalogSnapshot,
  CharacterGenerationParams,
  ClausewitzImportCategory,
  ClausewitzImportOutcome,
  DnaUploadParams,
  GeneratedCharacterResult,
  GeneratedDnaResult,
  ModProfile,
  SystemHealthStatus,
  WikimediaDnaParams,
} from '../domain/models';
import type { ModdingForgeGateway } from '../domain/ports';
import { tokenizeClausewitzLine } from '../infrastructure/clausewitzHighlighter';
import { AppShell } from '../presentation/AppShell';

class FakeModdingGateway implements ModdingForgeGateway {
  public async checkHealth(): Promise<SystemHealthStatus> {
    return {
      status: 'ok',
      gemini_configured_on_server: false,
      active_gemini_model: 'gemini-3.5-flash-lite',
      face_landmarker_ready: true,
    };
  }

  public async listModProfiles(): Promise<readonly ModProfile[]> {
    return [
      {
        profile_id: 'vanilla',
        display_name: 'Vanilla CK3 (Joc Base)',
        description: 'Base game IDs',
      },
      {
        profile_id: 'rice',
        display_name: 'RICE Mod',
        description: 'RICE regional cultures',
      },
    ];
  }

  public async fetchCatalogSnapshot(profileId: string): Promise<CatalogSnapshot> {
    return {
      profile: {
        profile_id: profileId,
        display_name: profileId === 'rice' ? 'RICE Mod' : 'Vanilla CK3 (Joc Base)',
        description: '',
      },
      traits_count: 91,
      cultures_count: 45,
      religions_count: 18,
      genes_count: 55,
      traits: [],
      cultures: [],
      religions: [],
    };
  }

  public async importClausewitzScript(
    profileId: string,
    category: ClausewitzImportCategory,
  ): Promise<ClausewitzImportOutcome> {
    const snapshot = await this.fetchCatalogSnapshot(profileId);
    return { imported_count: 3, category, snapshot };
  }

  public async generateCharacter(
    params: CharacterGenerationParams,
  ): Promise<GeneratedCharacterResult> {
    return {
      character_id: params.character_id,
      given_name: 'Jaume',
      is_female: false,
      dynasty_id: params.dynasty_id,
      culture_id: 'catalan',
      religion_id: 'catholic',
      education_trait_id: 'education_martial_4',
      personality_trait_ids: ['brave', 'ambitious', 'diligent'],
      secondary_trait_ids: ['strategist'],
      base_skills: {
        diplomacy: 8,
        martial: 13,
        stewardship: 9,
        intrigue: 5,
        learning: 8,
        prowess: 11,
      },
      mod_profile_id: params.mod_profile_id,
      inference_engine: 'heuristic_fallback',
      reasoning_notes: 'Conqueridor de Mallorca i València i impulsor dels Furs.',
      clausewitz_script: `${params.character_id} = {\n\tname = "Jaume"\n\t1208.2.2 = { birth = yes }\n}\n`,
      suggested_filename: `${params.character_id}_jaume.txt`,
      biography: {
        full_title: 'Jaume I el Conqueridor',
        source_url: params.wikipedia_url,
        language_code: 'ca',
        birth_date: '1208.2.2',
        death_date: '1276.7.27',
        dynasty_hint: 'Casal de Barcelona',
        father_name: 'Pere el Catòlic',
        mother_name: 'Maria de Montpeller',
        spouse_names: ["Violant d'Hongria"],
        portrait_image_url: 'https://upload.wikimedia.org/jaume_i.jpg',
        excerpt: 'Rei de la Corona d’Aragó.',
      },
    };
  }

  public async generateDnaFromUpload(
    params: DnaUploadParams,
  ): Promise<GeneratedDnaResult> {
    return this.buildFakeDna(params.character_key);
  }

  public async generateDnaFromWikimedia(
    params: WikimediaDnaParams,
  ): Promise<GeneratedDnaResult> {
    return this.buildFakeDna(params.character_key);
  }

  private buildFakeDna(characterKey: string): GeneratedDnaResult {
    return {
      character_key: characterKey,
      sex: 'male',
      ruler_designer_script: `ruler_designer_${characterKey}={\n\ttype=male\n\tid=0\n}\n`,
      persistent_dna_script: `${characterKey}_dna = {\n\tenabled = yes\n}\n`,
      suggested_filename: `dna_${characterKey}.txt`,
      color_palette: {
        skin: { u_byte: 88, v_byte: 62, hex_preview: '#d6a98c' },
        eye: { u_byte: 175, v_byte: 140, hex_preview: '#6b4c35' },
        hair: { u_byte: 95, v_byte: 185, hex_preview: '#4a3222' },
      },
      symmetry_report: {
        estimated_yaw_degrees: 16.4,
        estimated_roll_degrees: 1.2,
        bilateral_asymmetry_ratio: 0.14,
        symmetry_correction_applied: true,
      },
      appearance: {
        hairstyle_template: 'western_hairstyles_wavy',
        beard_template: 'western_beards_straight',
        complexion_template: 'complexion_2',
        age_template: 'old_2',
        eyebrow_shape_template: 'avg_spacing_avg_thickness',
        analysis_engine: 'opencv_heuristic_fallback',
        visual_notes: 'Retrat reial amb barba.',
      },
      top_gene_deviations: [
        {
          identifier: 'gene_jaw_width',
          template: 'jaw_width_pos',
          value_byte: 162,
          deviation_from_neutral: 35,
        },
      ],
    };
  }
}

describe('Clausewitz syntax tokenizer', () => {
  it('classifies dates, strings, booleans, and braces', () => {
    const tokens = tokenizeClausewitzLine('\t1208.2.2 = { birth = yes name = "Jaume" }');
    const kinds = tokens.map((token) => token.kind);
    expect(kinds).toContain('date');
    expect(kinds).toContain('boolean');
    expect(kinds).toContain('string');
    expect(kinds).toContain('brace');
  });
});

describe('CK3 Modding Forge AppShell', () => {
  it('generates character script and bridges Wikimedia portrait to 3D DNA generator', async () => {
    const fakeGateway = new FakeModdingGateway();
    render(<AppShell gateway={fakeGateway} />);

    await waitFor(() => {
      expect(screen.getByText(/91 trets/i)).toBeInTheDocument();
    });

    fireEvent.click(
      screen.getByRole('button', { name: /Forjar Codi de Personatge CK3/i }),
    );

    await waitFor(() => {
      expect(screen.getByText('education_martial_4')).toBeInTheDocument();
    });
    expect(screen.getByText(/Script CK3 — Jaume/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Extreure DNA del retrat/i }));

    await waitFor(() => {
      expect(screen.getByText(/Simetria 3\/4 corregida/i)).toBeInTheDocument();
    });
    expect(screen.getByText(/Ruler Designer DNA/i)).toBeInTheDocument();

    fireEvent.click(
      screen.getByRole('button', { name: /common\/dna_data\/ \(Persistent DNA\)/i }),
    );
    expect(screen.getByText(/Persistent DNA — 1000001_jaume_dna/i)).toBeInTheDocument();
  });
});
