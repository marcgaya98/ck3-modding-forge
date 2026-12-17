import { useCallback, useEffect, useState } from 'react';
import type {
  CharacterSexOption,
  DnaScriptFormat,
  GeneratedDnaResult,
} from '../domain/models';
import type { DnaGatewayPort } from '../domain/ports';

export interface DnaGeneratorConfig {
  readonly gateway: DnaGatewayPort;
  readonly activeModProfileId: string;
  readonly geminiApiKey: string;
}

export function useDnaGenerator(config: DnaGeneratorConfig) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewImageUrl, setPreviewImageUrl] = useState<string | null>(null);
  const [characterKey, setCharacterKey] = useState<string>('jaume_i');
  const [sexOption, setSexOption] = useState<CharacterSexOption>('auto');
  const [enableSymmetryCorrection, setEnableSymmetryCorrection] =
    useState<boolean>(true);
  const [scriptFormat, setScriptFormat] =
    useState<DnaScriptFormat>('ruler_designer');
  const [generatedDna, setGeneratedDna] = useState<GeneratedDnaResult | null>(
    null,
  );
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!selectedFile) {
      return undefined;
    }
    const localUrl = URL.createObjectURL(selectedFile);
    setPreviewImageUrl(localUrl);
    return () => {
      URL.revokeObjectURL(localUrl);
    };
  }, [selectedFile]);

  const choosePortraitFile = useCallback((file: File | null) => {
    setSelectedFile(file);
    setErrorMessage(null);
  }, []);

  const analyzeUploadedPortrait = useCallback(async () => {
    if (!selectedFile) {
      setErrorMessage('Selecciona una imatge JPG, PNG o WebP abans de generar el DNA.');
      return;
    }
    setIsAnalyzing(true);
    setErrorMessage(null);
    try {
      const outcome = await config.gateway.generateDnaFromUpload(
        {
          portrait_file: selectedFile,
          character_key: characterKey,
          sex_override: sexOption,
          enable_symmetry_correction: enableSymmetryCorrection,
          mod_profile_id: config.activeModProfileId,
        },
        config.geminiApiKey,
      );
      setGeneratedDna(outcome);
    } catch (caughtError: unknown) {
      const detail =
        caughtError instanceof Error
          ? caughtError.message
          : "No s'ha pogut extreure el DNA facial de la imatge.";
      setErrorMessage(detail);
    } finally {
      setIsAnalyzing(false);
    }
  }, [
    characterKey,
    config.activeModProfileId,
    config.gateway,
    config.geminiApiKey,
    enableSymmetryCorrection,
    selectedFile,
    sexOption,
  ]);

  const analyzeWikimediaPortrait = useCallback(
    async (
      wikimediaUrl: string,
      suggestedKey: string,
      suggestedSex: CharacterSexOption,
    ) => {
      setSelectedFile(null);
      setPreviewImageUrl(wikimediaUrl);
      setCharacterKey(suggestedKey);
      setSexOption(suggestedSex);
      setIsAnalyzing(true);
      setErrorMessage(null);
      try {
        const outcome = await config.gateway.generateDnaFromWikimedia(
          {
            portrait_url: wikimediaUrl,
            character_key: suggestedKey,
            sex_override: suggestedSex,
            enable_symmetry_correction: enableSymmetryCorrection,
            mod_profile_id: config.activeModProfileId,
          },
          config.geminiApiKey,
        );
        setGeneratedDna(outcome);
      } catch (caughtError: unknown) {
        const detail =
          caughtError instanceof Error
            ? caughtError.message
            : 'No ha estat possible analitzar el retrat de Wikimedia.';
        setErrorMessage(detail);
      } finally {
        setIsAnalyzing(false);
      }
    },
    [
      config.activeModProfileId,
      config.gateway,
      config.geminiApiKey,
      enableSymmetryCorrection,
    ],
  );

  return {
    selectedFile,
    previewImageUrl,
    characterKey,
    setCharacterKey,
    sexOption,
    setSexOption,
    enableSymmetryCorrection,
    setEnableSymmetryCorrection,
    scriptFormat,
    setScriptFormat,
    generatedDna,
    isAnalyzing,
    errorMessage,
    choosePortraitFile,
    analyzeUploadedPortrait,
    analyzeWikimediaPortrait,
  };
}
