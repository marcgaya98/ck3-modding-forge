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
} from './models';

export interface SystemHealthGatewayPort {
  checkHealth(): Promise<SystemHealthStatus>;
}

export interface CatalogGatewayPort {
  listModProfiles(): Promise<readonly ModProfile[]>;
  fetchCatalogSnapshot(profileId: string): Promise<CatalogSnapshot>;
  importClausewitzScript(
    profileId: string,
    category: ClausewitzImportCategory,
    scriptFile: File,
  ): Promise<ClausewitzImportOutcome>;
}

export interface CharacterGatewayPort {
  generateCharacter(
    params: CharacterGenerationParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedCharacterResult>;
}

export interface DnaGatewayPort {
  generateDnaFromUpload(
    params: DnaUploadParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedDnaResult>;
  generateDnaFromWikimedia(
    params: WikimediaDnaParams,
    geminiApiKeyOverride?: string,
  ): Promise<GeneratedDnaResult>;
}

export interface ModdingForgeGateway
  extends SystemHealthGatewayPort,
    CatalogGatewayPort,
    CharacterGatewayPort,
    DnaGatewayPort {}
