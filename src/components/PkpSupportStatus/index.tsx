import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import support from '../../pkpSupport.json';
import status from '../../content/studio-status.json';

const copy = {
  en: {
    title: 'OJS and OMP compatibility',
    system: 'Publishing system', versions: 'Supported versions', tier: 'Support tier',
    note: 'Studio 1.0 provides stable support for the listed OJS versions. OMP remains in Preview. Available functions depend on the installed OMI plugin, server capabilities and your permissions.',
    details: 'Compatibility and acceptance details',
  },
  hu: {
    title: 'OJS- és OMP-kompatibilitás',
    system: 'Publikációs rendszer', versions: 'Támogatott verziók', tier: 'Támogatási szint',
    note: 'A felsorolt OJS-verziók támogatása a Stúdió 1.0-ban stabil. Az OMP támogatása továbbra is előzetes. Az elérhető funkciókat a telepített OMI-bővítmény, a szerver képességei és a jogosultságaid határozzák meg.',
    details: 'Kompatibilitási és elfogadási részletek',
  },
  de: {
    title: 'OJS- und OMP-Kompatibilität',
    system: 'Publikationssystem', versions: 'Unterstützte Versionen', tier: 'Supportstufe',
    note: 'Studio 1.0 unterstützt die aufgeführten OJS-Versionen stabil. OMP bleibt in der Vorschau. Verfügbare Funktionen hängen vom installierten OMI-Plugin, den Serverfähigkeiten und Ihren Berechtigungen ab.',
    details: 'Kompatibilität und Abnahme im Detail',
  },
};

export default function PkpSupportStatus(): React.JSX.Element {
  const {i18n: {currentLocale}} = useDocusaurusContext();
  const locale = currentLocale === 'hu' || currentLocale === 'de' ? currentLocale : 'en';
  const text = copy[locale];
  return (
    <section aria-labelledby="pkp-support-heading" className="margin-vert--lg">
      <h2 id="pkp-support-heading">{text.title}</h2>
      <table>
        <thead><tr><th scope="col">{text.system}</th><th scope="col">{text.versions}</th><th scope="col">{text.tier}</th></tr></thead>
        <tbody>{support.targets.map(target => (
          <tr key={target.platform}><th scope="row">{target.platform}</th><td>{target.versions.join(', ')}</td><td>{target.tier}</td></tr>
        ))}</tbody>
      </table>
      <p>
        <Link to="/docs/integrations/ojs-plugin">OJS · Studio Integration {status.plugins.ojs.version}</Link>
        {' · '}
        <Link to="/docs/integrations/omp-plugin">OMP · Studio Integration {status.plugins.omp.version}</Link>
      </p>
      <p>{text.note}</p>
      <Link to="/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/">{text.details}</Link>
    </section>
  );
}
