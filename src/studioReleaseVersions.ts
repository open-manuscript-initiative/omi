import status from './content/studio-status.json';

export const STUDIO_PUBLISHED_RELEASE_NOTES = status.desktop.releaseUrl;
const downloadBase = `https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v${status.desktop.version}`;

export function studioDownload(asset: keyof typeof status.desktop.assets) {
  return `${downloadBase}/${status.desktop.assets[asset]}`;
}
