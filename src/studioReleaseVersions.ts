import status from './content/studio-status.json';

export const STUDIO_UPDATE_NOTES = '/docs/studio/installation-and-updates#studio-update';
export const windowsStoreVersion = `${status.windowsStore.package.studioVersion} (MSIX ${status.windowsStore.package.version})`;
export const storePublished = status.windowsStore.package.availability === 'published';

const downloadBase = `https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v${status.desktop.version}`;

export function studioDownload(asset: keyof typeof status.desktop.assets) {
  return `${downloadBase}/${status.desktop.assets[asset]}`;
}
