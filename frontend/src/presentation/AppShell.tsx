import { useState } from 'react';
import { Dna, ScrollText } from 'lucide-react';
import { useCatalogController } from '../application/useCatalogController';
import { useCharacterBuilder } from '../application/useCharacterBuilder';
import { useDnaGenerator } from '../application/useDnaGenerator';
import type { ActiveWorkspaceTab, CharacterSexOption } from '../domain/models';
import type { ModdingForgeGateway } from '../domain/ports';
import { CatalogImportModal } from './components/CatalogImportModal';
import { CharacterBuilderPanel } from './components/CharacterBuilderPanel';
import { DnaGeneratorPanel } from './components/DnaGeneratorPanel';
import { TopLauncherHeader } from './components/TopLauncherHeader';

export interface AppShellProps {
  readonly gateway: ModdingForgeGateway;
}

export function AppShell({ gateway }: AppShellProps) {
  const [activeTab, setActiveTab] =
    useState<ActiveWorkspaceTab>('character_builder');
  const [geminiApiKey, setGeminiApiKey] = useState<string>('');
  const [isCatalogModalOpen, setIsCatalogModalOpen] = useState<boolean>(false);

  const catalog = useCatalogController(gateway);
  const characterBuilder = useCharacterBuilder({
    gateway,
    activeModProfileId: catalog.selectedProfileId,
    geminiApiKey,
  });
  const dnaGenerator = useDnaGenerator({
    gateway,
    activeModProfileId: catalog.selectedProfileId,
    geminiApiKey,
  });

  function handleBridgePortraitToDna(
    portraitUrl: string,
    suggestedKey: string,
    sex: CharacterSexOption,
  ): void {
    setActiveTab('dna_generator');
    void dnaGenerator.analyzeWikimediaPortrait(portraitUrl, suggestedKey, sex);
  }

  return (
    <div className="min-h-screen flex flex-col">
      <TopLauncherHeader
        profiles={catalog.profiles}
        selectedProfileId={catalog.selectedProfileId}
        snapshot={catalog.snapshot}
        health={catalog.health}
        geminiApiKey={geminiApiKey}
        onSelectProfile={catalog.selectProfile}
        onChangeGeminiApiKey={setGeminiApiKey}
        onOpenCatalogModal={() => setIsCatalogModalOpen(true)}
      />

      <main className="mx-auto w-full max-w-7xl flex-1 px-6 py-6">
        <nav
          aria-label="Mòduls de modding CK3"
          className="mb-6 flex border-b border-paradox-border"
        >
          <TabButton
            isActive={activeTab === 'character_builder'}
            onClick={() => setActiveTab('character_builder')}
            icon={<ScrollText className="h-4 w-4" />}
            title="Character Builder"
            subtitle="Viquipèdia → history/characters/"
          />
          <TabButton
            isActive={activeTab === 'dna_generator'}
            onClick={() => setActiveTab('dna_generator')}
            icon={<Dna className="h-4 w-4" />}
            title="DNA Generator"
            subtitle="Retrat 3D → Ruler Designer & dna_data"
          />
        </nav>

        {activeTab === 'character_builder' ? (
          <CharacterBuilderPanel
            wikipediaUrl={characterBuilder.wikipediaUrl}
            characterId={characterBuilder.characterId}
            dynastyIdText={characterBuilder.dynastyIdText}
            includeBaseSkills={characterBuilder.includeBaseSkills}
            generatedCharacter={characterBuilder.generatedCharacter}
            isGenerating={characterBuilder.isGenerating}
            errorMessage={characterBuilder.errorMessage}
            onChangeUrl={characterBuilder.setWikipediaUrl}
            onChangeCharacterId={characterBuilder.setCharacterId}
            onChangeDynastyIdText={characterBuilder.setDynastyIdText}
            onToggleBaseSkills={characterBuilder.setIncludeBaseSkills}
            onSelectPreset={characterBuilder.applyPreset}
            onSubmit={characterBuilder.submitGeneration}
            onSendPortraitToDna={handleBridgePortraitToDna}
          />
        ) : (
          <DnaGeneratorPanel
            previewImageUrl={dnaGenerator.previewImageUrl}
            characterKey={dnaGenerator.characterKey}
            sexOption={dnaGenerator.sexOption}
            enableSymmetryCorrection={dnaGenerator.enableSymmetryCorrection}
            scriptFormat={dnaGenerator.scriptFormat}
            generatedDna={dnaGenerator.generatedDna}
            isAnalyzing={dnaGenerator.isAnalyzing}
            errorMessage={dnaGenerator.errorMessage}
            onSelectFile={dnaGenerator.choosePortraitFile}
            onChangeCharacterKey={dnaGenerator.setCharacterKey}
            onChangeSexOption={dnaGenerator.setSexOption}
            onToggleSymmetryCorrection={dnaGenerator.setEnableSymmetryCorrection}
            onChangeScriptFormat={dnaGenerator.setScriptFormat}
            onSubmit={dnaGenerator.analyzeUploadedPortrait}
          />
        )}
      </main>

      <CatalogImportModal
        isOpen={isCatalogModalOpen}
        snapshot={catalog.snapshot}
        isImporting={catalog.isImporting}
        feedbackMessage={catalog.importFeedback}
        errorMessage={catalog.importError}
        onClose={() => setIsCatalogModalOpen(false)}
        onImportFile={catalog.importClausewitzFile}
      />
    </div>
  );
}

function TabButton({
  isActive,
  onClick,
  icon,
  title,
  subtitle,
}: {
  readonly isActive: boolean;
  onClick(): void;
  readonly icon: React.ReactNode;
  readonly title: string;
  readonly subtitle: string;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`group flex items-center gap-3 border-b-2 px-5 py-3 text-left transition ${
        isActive
          ? 'border-paradox-gold bg-paradox-panel/60 text-paradox-goldBright'
          : 'border-transparent text-paradox-muted hover:text-paradox-parchment'
      }`}
    >
      <span
        className={
          isActive
            ? 'text-paradox-gold'
            : 'text-paradox-muted group-hover:text-paradox-goldMuted'
        }
      >
        {icon}
      </span>
      <div>
        <div className="font-display text-sm font-bold tracking-wide">{title}</div>
        <div className="text-[11px] text-paradox-muted">{subtitle}</div>
      </div>
    </button>
  );
}
