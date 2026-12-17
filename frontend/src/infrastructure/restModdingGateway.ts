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
import { performApiRequest } from './httpClient';

export class RestModdingGateway implements ModdingForgeGateway {
  private readonly baseUrl: string;

  public constructor(baseUrl = '') {
    this.baseUrl = baseUrl;
  }

  public async checkHealth(): Promise<SystemHealthStatus> {
    return performApiRequest<SystemHealthStatus>(
      { path: '/api/health' },
      this.baseUrl,
    );
  }

  public async listModProfiles(): Promise<readonly ModProfile[]> {
    return performApiRequest<readonly ModProfile[]>(
      { path: '/api/catalog/profiles' },
      this.baseUrl,
    );
  }

  public async fetchCatalogSnapshot(profileId: string): Promise<CatalogSnapshot> {
    return performApiRequest<CatalogSnapshot>(
      { path: `/api/catalog/profiles/${encodeURIComponent(profileId)}` },
      this.baseUrl,
    );
  }

  public async importClausewitzScript(
    profileId: string,
    category: ClausewitzImportCategory,
    scriptFile: File,
  ): Promise<ClausewitzImportOutcome> {
    const formPayload = new FormData();
    formPayload.append('category', category);
    formPayload.append('script_file', scriptFile);
    return performApiRequest<ClausewitzImportOutcome>(
      {
        path: `/api/catalog/profiles/${encodeURIComponent(profileId)}/import`,
        method: 'POST',
        formDataBody: formPayload,
      },
      this.baseUrl,
    );
  }

  public async generateCharacter(
    params: CharacterGenerationParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedCharacterResult> {
    return performApiRequest<GeneratedCharacterResult>(
      {
        path: '/api/characters/generate',
        method: 'POST',
        jsonBody: params,
        geminiApiKey: geminiApiKeyOverride,
      },
      this.baseUrl,
    );
  }

  public async generateDnaFromUpload(
    params: DnaUploadParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedDnaResult> {
    const formPayload = new FormData();
    formPayload.append('portrait_file', params.portrait_file);
    formPayload.append('character_key', params.character_key);
    formPayload.append('sex_override', params.sex_override);
    formPayload.append(
      'enable_symmetry_correction',
      String(params.enable_symmetry_correction),
    );
    formPayload.append('mod_profile_id', params.mod_profile_id);
    return performApiRequest<GeneratedDnaResult>(
      {
        path: '/api/dna/generate',
        method: 'POST',
        formDataBody: formPayload,
        geminiApiKey: geminiApiKeyOverride,
      },
      this.baseUrl,
    );
  }

  public async generateDnaFromWikimedia(
    params: WikimediaDnaParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedDnaResult> {
    const normalizedSex = params.sex_override === 'auto' ? null : params.sex_override;
    return performApiRequest<GeneratedDnaResult>(
      {
        path: '/api/dna/generate-from-wikimedia',
        method: 'POST',
        jsonBody: {
          portrait_url: params.portrait_url,
          character_key: params.character_key,
          sex_override: normalizedSex,
          enable_symmetry_correction: params.enable_symmetry_correction,
          mod_profile_id: params.mod_profile_id,
        },
        geminiApiKey: geminiApiKeyOverride,
      },
      this.baseUrl,
    );
  }
}
