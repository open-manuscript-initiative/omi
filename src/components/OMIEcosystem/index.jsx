import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import styles from './styles.module.css';

const copy = {
  en: {
    title: 'The OMI ecosystem',
    intro: 'Open standards, practical implementation and transparent evidence form one continuous development cycle.',
    spec: 'OMI-SPEC', specDetail: 'Open semantic models, versioned specifications and exchange contracts',
    studio: 'Open Manuscript Studio', studioDetail: 'Reference implementation for research, writing, review and publishing',
    web: 'Documentation and evidence', webDetail: 'Implementation status, test results and accepted reviews',
    publishing: 'OJS and OMP', publishingDetail: 'Editorial workflows and publication-system integration',
    exchange: 'Open interfaces', exchangeDetail: 'Interoperability, portable formats and external implementations',
    cycle: 'Specifications guide implementation; implementation and tests inform the next review.',
    ojs: 'OJS plugin', omp: 'OMP plugin', registry: 'Specification registry', matrix: 'Implementation matrix',
  },
  hu: {
    title: 'Az OMI ökoszisztémája',
    intro: 'A nyílt szabványok, a gyakorlati megvalósítás és az átlátható bizonyítékok egyetlen folyamatos fejlesztési ciklust alkotnak.',
    spec: 'OMI-SPEC', specDetail: 'Nyílt szemantikus modellek, verziózott specifikációk és adatcsere-szerződések',
    studio: 'Open Manuscript Studio', studioDetail: 'Referenciaimplementáció a kutatáshoz, íráshoz, lektoráláshoz és publikáláshoz',
    web: 'Dokumentáció és bizonyítékok', webDetail: 'Megvalósítási állapot, teszteredmények és elfogadott vizsgálatok',
    publishing: 'OJS és OMP', publishingDetail: 'Szerkesztőségi munkafolyamatok és publikációs rendszerek kapcsolata',
    exchange: 'Nyílt kapcsolódási felületek', exchangeDetail: 'Interoperabilitás, hordozható formátumok és külső implementációk',
    cycle: 'A specifikáció irányítja a megvalósítást; a megvalósítás és a tesztek segítik a következő szakmai felülvizsgálatot.',
    ojs: 'OJS-bővítmény', omp: 'OMP-bővítmény', registry: 'Specifikációs regiszter', matrix: 'Megvalósítási állapotmátrix',
  },
  de: {
    title: 'Das OMI-Ökosystem',
    intro: 'Offene Standards, praktische Implementierung und transparente Nachweise bilden einen kontinuierlichen Entwicklungszyklus.',
    spec: 'OMI-SPEC', specDetail: 'Offene semantische Modelle, versionierte Spezifikationen und Austauschverträge',
    studio: 'Open Manuscript Studio', studioDetail: 'Referenzimplementierung für Forschung, Schreiben, Begutachtung und Publikation',
    web: 'Dokumentation und Nachweise', webDetail: 'Implementierungsstand, Testergebnisse und akzeptierte Prüfungen',
    publishing: 'OJS und OMP', publishingDetail: 'Redaktionelle Arbeitsabläufe und Publikationsintegration',
    exchange: 'Offene Schnittstellen', exchangeDetail: 'Interoperabilität, portable Formate und externe Implementierungen',
    cycle: 'Spezifikationen leiten die Implementierung; Implementierung und Tests informieren die nächste Prüfung.',
    ojs: 'OJS-Plugin', omp: 'OMP-Plugin', registry: 'Spezifikationsregister', matrix: 'Implementierungsmatrix',
  },
};

export default function OMIEcosystem() {
  const {i18n} = useDocusaurusContext();
  const t = copy[i18n.currentLocale] || copy.en;
  return <section id="ecosystem" className={styles.section} aria-labelledby="ecosystem-title" data-omi-ecosystem="true">
    <h2 id="ecosystem-title">{t.title}</h2>
    <p className={styles.intro}>{t.intro}</p>
    <div className={styles.diagram}>
      <Link to="/docs/governance/specification-registry/" className={styles.spec}>
        <strong>{t.spec}</strong><span>{t.specDetail}</span><small>{t.registry}</small>
      </Link>
      <div className={styles.connectTop} aria-hidden="true"><span>↙↗</span><span>↖↘</span></div>
      <div className={styles.middle}>
        <Link to="/studio" className={styles.node}><strong>{t.studio}</strong><span>{t.studioDetail}</span></Link>
        <span className={styles.exchangeArrow} aria-hidden="true">↔</span>
        <Link to="/docs/governance/implementation-status-matrix/" className={styles.node}>
          <strong>{t.web}</strong><span>{t.webDetail}</span><small>{t.matrix}</small>
        </Link>
      </div>
      <p className={styles.cycle}>{t.cycle}</p>
      <div className={styles.bottom}>
        <article className={styles.node}>
          <strong>{t.publishing}</strong><span>{t.publishingDetail}</span>
          <div className={styles.links}><Link to="/docs/integrations/ojs-plugin/">{t.ojs}</Link><Link to="/docs/integrations/omp-plugin/">{t.omp}</Link></div>
        </article>
        <Link to="/docs/integrations/architecture/" className={styles.node}><strong>{t.exchange}</strong><span>{t.exchangeDetail}</span></Link>
      </div>
    </div>
  </section>;
}
