/** Verified channel identities. A source version never implies Store or binary publication. */
import status from './content/studio-status.json';
export const STUDIO_PUBLISHED_VERSION = status.desktop.version;
export const STUDIO_SOURCE_VERSION = status.source.version;
export const STUDIO_WEB_VERSION = status.web.version;
export const STUDIO_ANDROID_VERSION = status.android.version;
export const STUDIO_WINDOWS_STORE_SEARCH_URL = status.windowsStore.url;
export const STUDIO_PUBLISHED_RELEASE_NOTES = `/docs/studio/releases/${STUDIO_PUBLISHED_VERSION}`;
export const STUDIO_SOURCE_RELEASE_NOTES = `https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/${status.source.sha}/docs/release/${STUDIO_SOURCE_VERSION}.md`;
export const STUDIO_PUBLISHED_DOWNLOAD_BASE = `https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v${STUDIO_PUBLISHED_VERSION}`;
export const STUDIO_ANDROID_RC_DOWNLOAD_URL = status.android.artifactUrl;
export const STUDIO_SNAPSHOT_DATE = status.checkedAt;
