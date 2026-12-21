import { collectStatus, readStatusSnapshot } from '../../scripts/build-spec-status.mjs';

export default function specStatusPlugin() {
  return {
    name: 'omi-spec-status',
    async loadContent() {
      const file = process.env.OMI_SPEC_STATUS_REPORT;
      return file ? readStatusSnapshot(file) : collectStatus();
    },
    async contentLoaded({ content, actions }) {
      actions.setGlobalData(content);
    },
  };
}
