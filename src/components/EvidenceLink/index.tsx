import React, {type ReactNode} from 'react';

// These are immutable, language-independent static evidence files, not
// Docusaurus document routes. Use a native anchor rather than the router's
// Link so neither locale prefixes nor trailingSlash affect the file URL.
export default function EvidenceLink({file, children}: {file: string; children: ReactNode}): React.JSX.Element {
  if (!/^[A-Za-z0-9][A-Za-z0-9._-]*\.json$/.test(file)) {
    throw new Error('Invalid evidence filename');
  }
  return <a href={'https://openmanuscript.org/evidence/' + file}>{children}</a>;
}
