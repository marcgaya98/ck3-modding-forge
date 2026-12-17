import { useCallback, useEffect, useState } from 'react';
import type {
  CatalogSnapshot,
  ClausewitzImportCategory,
  ModProfile,
  SystemHealthStatus,
} from '../domain/models';
import type {
  CatalogGatewayPort,
  SystemHealthGatewayPort,
} from '../domain/ports';

export interface CatalogControllerState {
  readonly profiles: readonly ModProfile[];
  readonly selectedProfileId: string;
  readonly snapshot: CatalogSnapshot | null;
  readonly health: SystemHealthStatus | null;
  readonly isImporting: boolean;
  readonly importFeedback: string | null;
  readonly importError: string | null;
  selectProfile(profileId: string): void;
  importClausewitzFile(category: ClausewitzImportCategory, file: File): Promise<void>;
}

export function useCatalogController(
  gateway: CatalogGatewayPort & SystemHealthGatewayPort,
): CatalogControllerState {
  const [profiles, setProfiles] = useState<readonly ModProfile[]>([]);
  const [selectedProfileId, setSelectedProfileId] = useState<string>('vanilla');
  const [snapshot, setSnapshot] = useState<CatalogSnapshot | null>(null);
  const [health, setHealth] = useState<SystemHealthStatus | null>(null);
  const [isImporting, setIsImporting] = useState<boolean>(false);
  const [importFeedback, setImportFeedback] = useState<string | null>(null);
  const [importError, setImportError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function loadInitialCatalog(): Promise<void> {
      try {
        const [loadedHealth, loadedProfiles] = await Promise.all([
          gateway.checkHealth(),
          gateway.listModProfiles(),
        ]);
        if (!active) return;
        setHealth(loadedHealth);
        setProfiles(loadedProfiles);
      } catch {
        if (active) {
          setHealth(null);
        }
      }
    }
    void loadInitialCatalog();
    return () => {
      active = false;
    };
  }, [gateway]);

  useEffect(() => {
    let active = true;
    async function refreshSnapshot(): Promise<void> {
      try {
        const loadedSnapshot = await gateway.fetchCatalogSnapshot(selectedProfileId);
        if (active) {
          setSnapshot(loadedSnapshot);
        }
      } catch {
        if (active) {
          setSnapshot(null);
        }
      }
    }
    void refreshSnapshot();
    return () => {
      active = false;
    };
  }, [gateway, selectedProfileId]);

  const selectProfile = useCallback((profileId: string) => {
    setSelectedProfileId(profileId);
    setImportFeedback(null);
    setImportError(null);
  }, []);

  const importClausewitzFile = useCallback(
    async (category: ClausewitzImportCategory, file: File) => {
      setIsImporting(true);
      setImportError(null);
      setImportFeedback(null);
      try {
        const outcome = await gateway.importClausewitzScript(
          selectedProfileId,
          category,
          file,
        );
        setSnapshot(outcome.snapshot);
        setImportFeedback(
          `S'han importat ${outcome.imported_count} definicions (${outcome.category}) al perfil ${outcome.snapshot.profile.display_name}.`,
        );
      } catch (caughtError: unknown) {
        const message =
          caughtError instanceof Error
            ? caughtError.message
            : "No s'ha pogut importar l'arxiu Clausewitz.";
        setImportError(message);
      } finally {
        setIsImporting(false);
      }
    },
    [gateway, selectedProfileId],
  );

  return {
    profiles,
    selectedProfileId,
    snapshot,
    health,
    isImporting,
    importFeedback,
    importError,
    selectProfile,
    importClausewitzFile,
  };
}
