import { useCallback, useState } from 'react';
import type { GeneratedCharacterResult } from '../domain/models';
import type { CharacterGatewayPort } from '../domain/ports';

export interface HistoricalPreset {
  readonly label: string;
  readonly wikipediaUrl: string;
  readonly defaultCharacterId: number;
  readonly defaultDynastyId: number;
}

export const HISTORICAL_WIKIPEDIA_PRESETS: readonly HistoricalPreset[] = [
  {
    label: 'Jaume I el Conqueridor',
    wikipediaUrl: 'https://ca.wikipedia.org/wiki/Jaume_I_el_Conqueridor',
    defaultCharacterId: 1000001,
    defaultDynastyId: 10050,
  },
  {
    label: "Elionor d'Aquitània",
    wikipediaUrl: 'https://ca.wikipedia.org/wiki/Elionor_d%27Aquit%C3%A0nia',
    defaultCharacterId: 1000002,
    defaultDynastyId: 10051,
  },
  {
    label: 'Ramon Muntaner',
    wikipediaUrl: 'https://ca.wikipedia.org/wiki/Ramon_Muntaner',
    defaultCharacterId: 1000003,
    defaultDynastyId: 10052,
  },
  {
    label: 'Saladí',
    wikipediaUrl: 'https://ca.wikipedia.org/wiki/Salad%C3%AD',
    defaultCharacterId: 1000004,
    defaultDynastyId: 10053,
  },
];

export interface CharacterBuilderConfig {
  readonly gateway: CharacterGatewayPort;
  readonly activeModProfileId: string;
  readonly geminiApiKey: string;
}

export function useCharacterBuilder(config: CharacterBuilderConfig) {
  const [wikipediaUrl, setWikipediaUrl] = useState<string>(
    HISTORICAL_WIKIPEDIA_PRESETS[0].wikipediaUrl,
  );
  const [characterId, setCharacterId] = useState<number>(1000001);
  const [dynastyIdText, setDynastyIdText] = useState<string>('10050');
  const [includeBaseSkills, setIncludeBaseSkills] = useState<boolean>(true);
  const [generatedCharacter, setGeneratedCharacter] =
    useState<GeneratedCharacterResult | null>(null);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const applyPreset = useCallback((preset: HistoricalPreset) => {
    setWikipediaUrl(preset.wikipediaUrl);
    setCharacterId(preset.defaultCharacterId);
    setDynastyIdText(String(preset.defaultDynastyId));
    setErrorMessage(null);
  }, []);

  const submitGeneration = useCallback(async () => {
    setIsGenerating(true);
    setErrorMessage(null);
    const parsedDynasty =
      dynastyIdText.trim().length > 0 ? Number(dynastyIdText.trim()) : null;
    try {
      const generated = await config.gateway.generateCharacter(
        {
          wikipedia_url: wikipediaUrl.trim(),
          character_id: characterId,
          dynasty_id:
            parsedDynasty !== null && !Number.isNaN(parsedDynasty)
              ? parsedDynasty
              : null,
          mod_profile_id: config.activeModProfileId,
          include_base_skills: includeBaseSkills,
        },
        config.geminiApiKey,
      );
      setGeneratedCharacter(generated);
    } catch (caughtError: unknown) {
      const detail =
        caughtError instanceof Error
          ? caughtError.message
          : 'No ha estat possible generar el personatge des de la Viquipèdia.';
      setErrorMessage(detail);
    } finally {
      setIsGenerating(false);
    }
  }, [
    characterId,
    config.activeModProfileId,
    config.gateway,
    config.geminiApiKey,
    dynastyIdText,
    includeBaseSkills,
    wikipediaUrl,
  ]);

  return {
    wikipediaUrl,
    setWikipediaUrl,
    characterId,
    setCharacterId,
    dynastyIdText,
    setDynastyIdText,
    includeBaseSkills,
    setIncludeBaseSkills,
    generatedCharacter,
    isGenerating,
    errorMessage,
    applyPreset,
    submitGeneration,
  };
}
