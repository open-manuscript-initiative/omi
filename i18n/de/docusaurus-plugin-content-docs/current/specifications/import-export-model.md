---
id: import-export-model
title: OMI-SPEC-340 — Import- und Exportmodell
sidebar_label: Import- und Exportmodell
description: Nichtnormativer deutschsprachiger Überblick über den Entwurf OMI-SPEC-340 0.8.0.
---

# OMI-SPEC-340 — Import- und Exportmodell

**Stand:** Draft 0.8.0 — 1. Dezember 2026.

**Diese Seite ist eine informative Zusammenfassung, keine vollständige normative Übersetzung.** Der verbindliche Text ist der [englische OMI-SPEC-340-Entwurf](https://openmanuscript.org/docs/specifications/import-export-model/) mit den Anforderungen `REQ-IO-001` bis `REQ-IO-034`. Ein Entwurf ist keine stabile Spezifikation und bestätigt keine Studio-Konformität.

## Zweck und Abgrenzung

Das Modell beschreibt die überprüfbare Konvertierung von Fremdformaten in ein kanonisches OMI-Manuskript und den Export in Zielformate. Es behandelt semantische Abbildungen, Verlustmeldungen, Herkunftsinformationen und Round-Trip-Prüfungen. Die logische Dateidarstellung (`OMI-SPEC-320`), Verpackung (`OMI-SPEC-330`), Veröffentlichung (`OMI-SPEC-230`) und Darstellung (`OMI-SPEC-240`) bleiben eigenständige Bereiche.

## Kernelemente

1. **Nachvollziehbare Operation:** Quell- und Zielformat, Versionen, Mapping-Profil, Prozessorversion und entscheidende Optionen werden angegeben.
2. **Semantische Zuordnung:** Überschriften, Abschnitte, Fußnoten, Zitate, bibliographische Datensätze, Querverweise, Sprachen, Medien und Identitäten werden anhand expliziter Regeln zugeordnet.
3. **Verlustbericht:** Ausgelassene, degradierte, unbekannte oder nicht überprüfbare Inhalte dürfen nicht stillschweigend als erhalten gelten.
4. **Nichtdestruktive Verarbeitung:** Die Quelldatei bleibt erhalten; unsichere Archive und unerlaubtes Abrufen externer Inhalte werden abgewehrt.
5. **Bearbeitbarkeit:** Importierte Manuskriptteile bleiben nach den normalen Berechtigungsregeln bearbeitbar. Quellenangaben erzeugen keine versteckten unveränderlichen Textbereiche.
6. **Round-Trip-Prüfung:** Gleichwertigkeit gilt nur für den angegebenen Umfang an Invarianten und nicht automatisch für Bytes, Seitenlayout oder Versionshistorie.
7. **Schutz vertraulicher Daten:** Der Export von Peer-Review- und personenbezogenen Informationen erfordert eine ausdrückliche Berechtigungs- und Profilentscheidung.

## Verarbeitung und Nachweise

Quelldatei sichern → Format und Sicherheitsbedingungen prüfen → Abbildungsprofil wählen → Kandidat erzeugen → validieren → Verlust- und Herkunftsbericht erstellen → übernehmen oder zurückrollen.

Mögliche Resultate sind abgeschlossen, mit Verlust abgeschlossen, fehlgeschlagen oder abgebrochen. Fehlt erforderliche Evidenz, darf die Verarbeitung nicht als verlustfrei ausgewiesen werden.

## Offene Arbeit

Draft 0.4.0 konsolidiert die in PRs #227–#232 integrierten nativen DOCX-/ODT-/JATS-Beobachtungen. Normative Anforderungen und vorhandene Schema-IDs bleiben unverändert; vollständige Konformität ist weiterhin nicht belegt.

Der Entwurf ergänzt ein [begrenztes Prüfschema](https://openmanuscript.org/schemas/omi-exchange-review-0.1.schema.json) und einen [lokalen Berichtsvalidator](https://openmanuscript.org/tools/exchange-review-0.1.mjs) für Status, Verluste, Pflichtinvarianten, Nachweislücken, Datenschutzentscheidungen und Round-Trip-Digests. Die Prüfung führt keine Konvertierung oder Hash-Verifikation durch und bestätigt keine Studio-Konformität.

Draft 0.3.0 ergänzt einen [Mapping-Katalog für sechs Formate](https://openmanuscript.org/examples/omi-exchange/0.1.0/mapping-catalog.json), ein [Snapshot-Schema](https://openmanuscript.org/schemas/omi-exchange-semantic-snapshot-0.1.schema.json) und einen [semantischen Vergleich](https://openmanuscript.org/tools/exchange-semantic-comparison-0.1.mjs). Der Vergleich benötigt separat extrahierte Snapshots und ist kein Dateikonverter oder vollständiger Konformitätsnachweis.

Ein begrenzter DOCX-/ODT-/JATS-Extraktor erzeugt aus tatsächlichen ZIP-/XML-Bytes Textkörper-Snapshots mit SHA-256-Digests. Noten und Verweise bleiben ungeprüft; vollständige semantische Gleichwertigkeit kann damit nicht bestätigt werden. Die synthetischen Testdateien ersetzen keinen Konvertierungsnachweis.

Ein separater Referenzextraktor untersucht DOCX-/ODT-Fuß- und Endnoten sowie JATS-Noten und bibliografische Verweise. Die Beobachtung bleibt unvollständig; auch gleiche Beobachtungen bestätigen keine vollständige semantische Gleichwertigkeit.

Eine begrenzte Tabellen- und Medienbeobachtung erfasst DOCX-/ODT-/JATS-Zellspannen und Zusammenführungsmarkierungen, Bildverweise und SHA-256-Digests paketinterner Bilddateien. JATS-Beschriftungen behalten ihre Zuordnung; DOCX-Caption-Absätze sind nur Kandidaten. Vollständige Zelltopologie und visuelle Gleichwertigkeit bleiben ungeprüft.

Eine separate begrenzte Rasterrekonstruktion löst vertikale DOCX-Zusammenführungen, ODT-Wiederholungen und abgedeckte Zellen sowie JATS-Zellspannen für unterstützte rechteckige Tabellen auf. Überschneidungen und ungültige Fortsetzungen werden diagnostiziert. Positionsgleiche Raster belegen keine vollständige semantische Konformität; verschachtelte Tabellen bleiben ungeprüft.

Eine separate Hierarchiebeobachtung erfasst verschachtelte Tabellen mit ihrer Elternzelle und geordnete Zellinhalte. Explizite DOCX-Zeichen-, Sprach- und RTL-Angaben, ODT-Stilverweise und ausgewählte JATS-Semantikelemente werden teilweise beobachtet. Effektive Stilvererbung, visuelle Schreibrichtung und vollständige verschachtelte Rastertopologie bleiben ungeprüft.

Eine begrenzte Stilkettenbeobachtung erfasst ausgewählte DOCX-/ODT-Vererbungsketten, direkte Eigenschaften und ihre Herkunft sowie geerbte JATS-Sprach- und Richtungsangaben. Word-Toggle-Eigenschaften, vollständige Stilkaskade, Schriftwahl und visuelle RTL-Darstellung bleiben ungeprüft.

Eine begrenzte HTML-Beobachtung erfasst lexikalische Textblöcke, Inline-Auszeichnungen, Sprach- und Richtungsangaben, explizite Noten- und Bibliografierollen, lokale Fragmentverweise und Bildalternativtexte aus explizit ausgeglichenen UTF-8-Dokumenten. Externe Ressourcen werden nicht abgerufen. HTML5-Fehlerkorrektur, CSS-Darstellung und vollständige semantische Konformität bleiben ungeprüft.

Eine begrenzte EPUB-Beobachtung erfasst OPF-Metadaten, Manifest, Lesereihenfolge, hierarchische Navigation, ausgewählte XHTML-Textblöcke und SHA-256-Digests paketinterner Mediendateien. Externe Ressourcen werden nicht abgerufen; geschützte Pakete, alternative Darstellungen, vollständige EPUB-Validierung und visuelle Gleichwertigkeit bleiben außerhalb des Prüfumfangs.

Eine begrenzte IDML-Beobachtung erfasst Designmap-Verweise, Druckbögen, Seiten, gruppierte Rahmen, verkettete Textrahmen, Textabschnitte sowie ausgewählte Absatz-, Zeichen- und Objektstildeklarationen. Fehlende Verweise, inkonsistente Rahmenverkettungen und Zyklen werden diagnostiziert. Externe Bild-URIs werden weder kopiert noch abgerufen. Effektive Stilkaskaden, komplexe Textstrukturen, Mediendateien, Seitenzuordnung und visuelle Gleichwertigkeit bleiben ungeprüft.

Eine gemeinsame lexikalische Projektion überführt Beobachtungen aller sechs Formate in das bestehende Snapshot-Schema und erhält Quelldigest und Beobachtungsprovenienz. Lokale IDs begründen keine formatübergreifende Identität. Explizit zugeordnete Paare erlauben Text-, Typ- und Sprachvergleiche; nicht zugeordnete Beobachtungen belegen keinen Verlust. EPUB verwendet lineare Spine-Vorkommen, IDML deklarierte Story-Reihenfolge. Vollständige Dokumentabdeckung und Konverterkonformität bleiben ungeprüft.

Eine gemeinsame Element- und Verweisprojektion erfasst beobachtete DOCX-/ODT-/JATS-/HTML-Noten, JATS-/HTML-Bibliografieeinträge und eindeutig aufgelöste Noten-, Zitations- und HTML-Querverweise. SHA-256-belegte DOCX-/ODT-/EPUB-Mediendateien werden als Assets erfasst, ohne externe Ziel-URIs auszugeben. Mehrdeutige und fehlende Endpunkte werden diagnostiziert; vollständige Abdeckung, Medienzuordnung, EPUB-Notenverweise und IDML-Medien bleiben ungeprüft.

Eine begrenzte native Abweichungsbewertung vergleicht zwei unabhängig gelesene Dateien anhand expliziter Elementzuordnungen. Beobachtete Übereinstimmungen, ausdrücklich zugelassene NFC-Normalisierung, Unterschiede, unbekannte und nicht überprüfbare Merkmale werden getrennt erfasst. Ereigniszahlen belegen keine vollständige Verlustmenge. Das separate [Berichtsschema](https://openmanuscript.org/schemas/omi-native-observed-loss-assessment-0.1.schema.json) erlaubt weder eine vollständige Abdeckung noch einen Konformitätserfolg; eine tatsächliche Konvertierung wird nicht ausgeführt.

Eine [informative Formatmatrix](https://openmanuscript.org/examples/omi-exchange/0.1.0/representability-matrix.json) unterscheidet für sechs Formate und 16 Merkmale gemeinsame Projektion, native Beobachtung, vorgeschlagene Zuordnung und ungeprüften Umfang. Ein Prüfplaner trennt erforderliche und optionale Merkmale. Import- und Exportadapter bleiben ungeprüft; weder fehlende Repräsentierbarkeit noch tatsächlicher Verlust werden daraus abgeleitet.

Ein [Verlustnachweismanifest](https://openmanuscript.org/schemas/omi-exchange-loss-evidence-0.1.schema.json) und ein Offline-Prüfer binden die bereitgestellten Berichts-, Quell- und Zielbytes an SHA-256-Digests. Auslassung und Ausschluss vertraulicher Begutachtungsdaten erfordern deklarierte vollständige Inventare und eine passende Entscheidung; für opake Erhaltung werden separat bereitgestellte Nutzdaten geprüft. Inventarvollständigkeit, Ausstelleridentität, Entscheidungsbefugnis und Einbettung in das Ziel bleiben unauthentifiziert. Das Ergebnis bestätigt ausschließlich Konsistenz mit den vorgelegten Nachweisen, nicht Konverterkonformität.

Eine begrenzte SPEC-180/SPEC-340-Brücke überprüft Zielbytes, Berichtsdigests, ein unabhängig vorgegebenes Prüfmanifest sowie Aktualität und gemeldetes Validierungsergebnis. Abgeschlossene Vorgänge erfordern einen vollständigen gemeldeten Prüferfolg. Externe Prüferausführung und semantische Konformität werden dadurch nicht nachgewiesen.

Ein ausführbarer Referenzrunner konvertiert eingeschränkte JATS- und HTML-Dateien in beide Richtungen über ein neutrales Absatz-Testmodell. Unabhängige native Beobachter vergleichen Identitätsreihenfolge, Blocktyp, Text und Sprache auf allen drei Artefakten. Das Zwischenmodell ist kein kanonisches OMI-Manuskript; native Standardvalidierung, komplexe Inhalte und Studio-Adapter bleiben ungeprüft.

Ein begrenzter DOCX-/ODT-Referenzrunner erzeugt tatsächliche Paket-Rundläufe mit umkehrbarer Absatz-ID-Zuordnung und unabhängiger Beobachtung von Reihenfolge, Typ, Text und deklarierter Sprache. Zusätzliche Paketteile und komplexe Inhalte werden abgelehnt. Effektive Sprache, Formatvalidierung, Office-Kompatibilität und Studio-Adapter bleiben ungeprüft.

Ein begrenzter EPUB-/IDML-Textfixture-Runner führt beide tatsächlichen Paket-Rundläufe aus und prüft explizite Story-/Absatzidentität, Reihenfolge und exakten Unicode-Text mit unabhängigen nativen Beobachtern. Sprache, Layout, native Standardvalidierung, InDesign-Kompatibilität und Studio-Adapter bleiben ungeprüft. Sechs Formate verfügen damit über sechs experimentelle gerichtete Referenzrouten, nicht über sämtliche Formatpaarungen.

Ein einheitlicher Referenztest-Runner führt alle sechs gerichteten Routen anhand eines eigenständigen synthetischen Testkorpus aus, prüft erwartete Beobachtungen und Artefaktdigests und zählt bestandene, fehlgeschlagene und nicht ausführbare Fälle getrennt. Native Standardvalidierung und Studio-Konformität bleiben ungeprüft.

Ein begrenzter DOCX-/ODT-Notizrunner prüft Fuß- und Endnotenidentität, Typ, Text, Absatzzuordnung und Unicode-Codepunktposition in beiden tatsächlichen Paket-Rundläufen. Verwaiste Notizen, doppelte Verweise und nicht unterstützte Inhalte werden abgelehnt. Nummerierung, Layout, effektive Sprache, formatierte Notizen, native Standardvalidierung und Studio-Adapter bleiben ungeprüft.

Ein begrenzter JATS-/HTML-Notizrunner prüft beide tatsächlichen Rundläufe mit expliziter profilbezogener JATS-Klassifikation (`specific-use`) und HTML-DPUB-ARIA-Rollen. Notizidentität, Typ, Text, Absatzzuordnung und Unicode-Codepunktposition werden verglichen. Die Marker sind keine normative JATS-Klassifikation. Native Validierung, Barrierefreiheit, Darstellung und Studio-Adapter bleiben ungeprüft.

Ein begrenzter EPUB-/IDML-Fußnotenrunner prüft beide synthetischen Paket-Rundläufe anhand von Text, Reihenfolge, Notizinhalt und Unicode-Codepunktposition. Notizidentitäten sind positionsbezogen. Endnoten werden ausdrücklich abgelehnt; native Nummerierung, Layout, Sprache, Anwendungsinteroperabilität und Studio-Adapter bleiben ungeprüft.

Ein begrenzter IDML-Endnotenbeobachter prüft reziproke Endnote-/EndnoteRange-Beziehungen, Endnotentextabschnitte und Rahmenverkettung. Ausgewählte Textbereiche werden durch SHA-256 und Codepunktlänge beschrieben; ACE-Marker werden separat beobachtet. Native Erzeugung, InDesign-Interoperabilität und EPUB-/IDML-Endnotenkonvertierung bleiben ungeprüft; letztere wird weiterhin ausdrücklich abgelehnt.

Ein separater eingeschränkter EPUB-/IDML-Endnotenrunner führt beide synthetischen Rundläufe mit expliziten EPUB-Verweisen, reziproken IDML-Beziehungen und Textdigests aus. Native Nummerierung, Layout, gemischte Notizen, anwendungsgenerierte Testpakete und Studio-Konformität bleiben ungeprüft. Die Dateiformat-CI reagiert nun auch auf native Exchange-Skripte und Tests.

Ein separater eingeschränkter DOCX-/ODT-Notizrunner prüft beide synthetischen Rundläufe mit geordneten Notizabsätzen einschließlich leerer Absätze und expliziter Absatzgrenzen. Das frühere Einzelabsatzprofil bleibt unverändert. Formatierung, Nummerierung, Layout, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter JATS-/HTML-Notizrunner prüft beide synthetischen Rundläufe mit geordneten Notizabsätzen einschließlich leerer Absätze. Explizite Absatzgrenzen werden unabhängig von den unterschiedlichen lexikalischen Projektionen geprüft; Absatzverlust kann auch bei unverändertem HTML-Text erkannt werden. Das Einzelabsatzprofil bleibt unverändert. Formatierung, Nummerierung, Barrierefreiheit, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter EPUB-/IDML-Notizrunner prüft beide Richtungen für reine Fußnoten- und Endnotenfixtures mit geordneten Absätzen einschließlich leerer Absätze. Explizite Absatzgrenzen, Textprojektionen und reziproke Endnotenbeziehungen werden verglichen. Gemischte Notizen, Formatierung, native Nummerierung, Layout, Anwendungsinteroperabilität und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter DOCX-/ODT-Notizrunner prüft direkte Zeichenformatierung (fett, kursiv, einfach unterstrichen, hoch- und tiefgestellt) in beiden Richtungen mit 24 zulässigen Kombinationen einschließlich unformatierter Textbereiche. Explizite ODF-Textstile und Unicode-Codepunktbereiche werden geprüft. Effektive vererbte Stile, Darstellung, Absatzstile, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter JATS-/HTML-Notizrunner prüft beide Richtungen mit direkten verschachtelten Zeichenmarkierungen, 24 zulässigen Kombinationen, geordneten Absätzen und Unicode-Codepunktbereichen. Alternative Verschachtelung, CSS und nicht unterstützte Attribute liegen außerhalb des Profils. Effektive Darstellung, Barrierefreiheit, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter EPUB-/IDML-Notizrunner prüft direkte Zeichenmarkierungen in beiden Richtungen für reine Fußnoten- und Endnotenfixtures. Explizite XHTML-Elemente und synthetische FontStyle-, Underline- und Position-Deklarationen werden mit Absatzgrenzen, Unicode-Codepunktbereichen und Endnotenbeziehungen verglichen. 96 Kombinationsfälle sind vorgesehen. Effektive Schriftauflösung, Darstellung, gemischte Notizen, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter DOCX-/ODT-Notizrunner prüft Absatzdeklarationen für Ausrichtung, linke/rechte und vorzeichenbehaftete Erstzeileneinzüge, Abstände vor/nach Absätzen und feste Zeilenhöhe. Ganzzahlige Twips werden exakt in ODF-Punktwerte umgesetzt; Text, Zeichenmarkierungen und Absatzdeklarationen werden getrennt verglichen. Automatische/minimale Zeilenabstände, effektive Stile, Layout, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter JATS-/HTML-Notizrunner prüft sieben Absatzdeklarationen, exakte Twip-/Punktwerte, Zeichenmarkierungen und Notizanker in beiden Richtungen. HTML verwendet Inline-CSS; JATS trägt experimentelle specific-use-Profilmetadaten, keine nativen Layoutanweisungen. Effektive CSS-Kaskade, Darstellung, automatische/minimale Zeilenabstände, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter EPUB-/IDML-Notizrunner prüft sieben Absatzdeklarationen in vier gerichteten Routen für reine Fuß- und Endnotenfixtures. Exakte Twip-/Punktwerte, numerisches Leading und konsistente Deklarationen in den synthetischen Endnotenbereichen werden geprüft. 48 Kombinationsfälle sind vorgesehen. Effektive Darstellung, automatische/minimale Zeilenabstände, gemischte Notizen, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter gemischter EPUB-/IDML-Notizrunner prüft beide Richtungen mit Fuß- und Endnoten im selben Dokument, typbezogenen positionalen IDs, gemeinsamer Aufrufreihenfolge auch bei identischen Offsets sowie Absatz- und Zeichenformatierungsdeklarationen. Verwaiste, wiederholte oder falsch verknüpfte Aufrufe werden abgelehnt. Native Nummerierung, effektive Darstellung, native Validierung und Studio-Konformität bleiben ungeprüft.

Eine einheitliche Notiz-Referenztestsuite prüft zehn festgelegte Fälle auf sechs gerichteten DOCX-/ODT-, JATS-/HTML- und EPUB-/IDML-Routen. Handgefertigte native Testeingaben und getrennt festgelegte semantische Sollwerte werden verglichen; Zwischenmodell, Artefaktdigests und ausgewählte Invarianten werden geprüft. Alle möglichen Formatpaare, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter JATS-/HTML-Bibliografierunner prüft beide Richtungen mit geordneten textuellen Literaturangaben, expliziten IDs und Sprachen, nicht zitierten Einträgen, wiederholten lokalen Verweisen, Unicode-Codepunktoffsets und sichtbaren Zitationsbezeichnungen. Strukturierte Metadaten, DOI-Semantik, gruppierte Zitationen, Zitationsstilverarbeitung, gemeinsame Notizkonvertierung, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein separater eingeschränkter strukturierter JATS-/HTML-Bibliografierunner prüft Zeitschriftenartikel und Bücher, geordnete Personennamen und elf ausgewählte Felder einschließlich DOI, ISBN und ISSN. Explizite experimentelle HTML-Feldmarkierungen und JATS-Zitationselemente werden verglichen; fehlende optionale Felder werden nicht ergänzt. Kennungsvalidität, Auflösung, publikationsfertige Darstellung, weitere Publikationstypen, gruppierte Zitationen, native Validierung und Studio-Konformität bleiben ungeprüft.

Ein normatives JSON-Schema für Mapping-Profile und Berichte, geprüfte formatbezogene Zuordnungen (z. B. DOCX, ODT, JATS, HTML, EPUB und IDML), Test-Fixtures und unabhängige Interoperabilitätsnachweise stehen noch aus. Der tatsächliche Implementierungsstand ist in der [OMI-Statusmatrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) getrennt dokumentiert.

Draft 0.5.0 fasst die integrierten Referenzprüfungen und Konvertierungen der Abschnitte 13.9–13.39 (#233–#271) zusammen: sechs Formate, formatierte und gemischte Notizen, einheitlicher Notizkorpus sowie textuelle und strukturierte JATS-/HTML-Bibliografie. 291 native Tests auf dem letzten Entwicklungsstand bestanden. Alle 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen und der Draft-Status bleiben unverändert. Vollständige native Validierung und Studio-Konformität sind nicht nachgewiesen.

Draft 0.6.0 fasst die integrierten informativen Bibliografie- und Zitationsnachweise der Abschnitte 13.40–13.61 (#273–#295) zusammen: strukturierte Mitwirkende und gruppierte Zitationen in JATS/HTML, DOCX/ODT und EPUB/IDML, CSL-Brücke, Text- und Notenstile sowie zitationsbezogene Optionen, eingeschränkte Zotero- und Mendeley-Inventarisierung und Normalisierung, BibTeX-, BibLaTeX- und RIS-Datenaustausch, wissenschaftliche Kennungen und Beziehungen sowie mehrsprachige Varianten und Übersetzungsbeziehungen. Auf dem konsolidierten Entwicklungsstand #295 bestanden 406 native Austauschtests und 17 CSL-Referenztests. Diese begrenzten Referenznachweise belegen weder kanonische Modellintegration noch vollständige Formatvalidierung, native Anwendungsinteroperabilität oder Studio-Konformität. Alle 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen und der Draft-Status bleiben unverändert.

Draft 0.8.0 konsolidiert die experimentellen Verträge und Referenzprüfer der kanonischen Austauscharchitektur (PRs #331–#343; Abschnitte 13.65–13.73). Neben Mapping-, Aushandlungs-, Transformations- und Verlustberichtmodellen umfasst der Entwurf 135 Diagnosecodes mit englischen, ungarischen und deutschen Meldungen, 24 Invarianten, drei Konformitätsklassen, zwölf kanonische Import-/Exportpfade, 36 zusammengesetzte Routen und 72 Testpläne. Hinzu kommen zweistufige Nachweisbindung, lokale und externe Validatoren, Sicherheits-, Datenschutz- und Barrierefreiheitsbeobachtungen, Studio-Adapterverträge und die Konformitätsprüfung mit zwölf Prüfschritten. Alle PR-bezogenen CI-Workflows der konsolidierten Stände #338 und #343 waren erfolgreich. Dies belegt weder produktive Konvertierung noch vollständige native Interoperabilität oder tatsächliche Studio-Integration. Die 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen, festgelegte Vertragsrevisionen und der Draft-Status bleiben unverändert.

Draft 0.7.0 konsolidiert die integrierten Dokument- und visuellen Austauschreferenzprofile der Abschnitte 13.62–13.64.8.10 (PRs #297–#329): Text, Noten und gruppierte Bibliografie, Zitationen in Noten, verbundene und verschachtelte Tabellen, formatierte Zellen und Bildunterschriften, eingebettete Rasterbilder, visuelle Verweise, exakte Bildausschnitte und Rahmengeometrie, theoretische effektive PPI sowie eingeschränkte schwebende Bilder in JATS/HTML, DOCX/ODT und EPUB/IDML. Alle vier CI-Workflows auf dem konsolidierten Stand #329 waren erfolgreich. Diese begrenzten Referenznachweise belegen weder vollständige native Anwendungsinteroperabilität noch Layoutgleichheit, kanonische Modellintegration oder Studio-Konformität. Alle 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen und der Draft-Status bleiben unverändert.
