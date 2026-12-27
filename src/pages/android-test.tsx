import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import studioStatus from '../content/studio-status.json';
import styles from './android-test.module.css';

const SIGNUP_URL = 'https://studio.openmanuscript.org/api/public/android-test/signups';
const PLAY_OPT_IN = 'https://play.google.com/apps/testing/org.openmanuscript.studio';
const PLAY_STORE = studioStatus.googlePlay.url;

const copy = {
  en: {
    title: 'Join the Android closed test',
    lead: 'Test Open Manuscript Studio on Android through the Google Play closed-testing channel.',
    note: 'This form requests access to the closed test. The internal Play track requires a separate invitation. The signed GitHub APK has its own version code.',
    graphml: 'Test GraphML import with the Android file picker',
    formTitle: 'Request an invitation',
    emailLabel: 'Google Play account e-mail address',
    consentLabel: 'I agree that this e-mail address will be used to contact me about the OMI Android closed test and to prepare the tester list.',
    submitLabel: 'Send confirmation e-mail',
    sendingLabel: 'Sending…',
    sentLabel: 'If a confirmation is required for this address, check your inbox, open the link and confirm on the next page. Google Play access is not granted yet.',
    errorLabel: 'Registration is temporarily unavailable. Please try again later.',
    disabledLabel: 'Applications are not yet enabled on the Studio server. If you are already authorised, you can still use the Google Play test link below.',
    mailErrorLabel: 'The confirmation e-mail could not be sent. Please try again later.',
    rateErrorLabel: 'Too many requests. Please retry later.',
    stepTitle: 'How to participate',
    steps: [
      'Enter the e-mail address of the Google Account used by Google Play, then confirm your request through the e-mail link.',
      'Your account must first be included in the test’s Play Console e-mail list or the authorised Google Group. The opt-in link does not itself grant access.',
      'After your account is authorised, open the Google Play link and select Become a tester. Then follow the installation link.',
      'Use the private Google Play feedback channel or the project issue tracker to report bugs. Never publish documents or account details in public reports.',
    ],
    action: 'Accept Google Play test invitation',
    publicRelease: 'Get the public version without joining the test',
    storeAction: 'Open app in Google Play (after acceptance)',
    storeHint: 'If the store reports that the application is unavailable, check that Google Play uses the same authorised account and that you accepted the test invitation.' ,
    accessTitle: 'No access yet?',
    access: 'If Google Play reports that the account is ineligible, the test organiser must first add that Google Account to the closed test (or arrange membership in the linked Google Group). The public registration link alone cannot do this.',
    scopeTitle: 'What to test',
    scope: 'Document import/open/save, offline and device-local files, cloud connections, editing, footnotes, export, layout, and Android navigation. Do not submit confidential manuscripts to a public bug report.',
    privacy: 'We collect only the Google Account e-mail address submitted with consent for the Android test and the Google Play tester list. An e-mail confirmation is required. Unconfirmed requests expire after seven days; verified applications are kept for up to 180 days or until the test ends. Each confirmation message includes a withdrawal link. The operator must separately remove any already granted access in Google Play.',
    back: 'Return to Studio downloads',
  },
  hu: {
    title: 'Feliratkozás az Android zárt tesztelésére',
    lead: 'Csatlakozz az Open Manuscript Studio Android-alkalmazásának Google Play-felületen zajló zárt teszteléséhez.',
    note: 'Itt a zárt tesztre jelentkezhetsz. A Play belső tesztjéhez külön meghívás szükséges. A GitHubról letölthető aláírt APK önálló verziókódot kap.',
    graphml: 'GraphML-import kipróbálása az Android fájlválasztójával',
    formTitle: 'Jelentkezés tesztelőnek',
    emailLabel: 'A Google Play-fiókod e-mail-címe',
    consentLabel: 'Hozzájárulok, hogy ezt az e-mail-címet az OMI Android zárt tesztelésével kapcsolatos értesítésre és a tesztelői lista előkészítésére használják.',
    submitLabel: 'Megerősítő e-mail küldése',
    sendingLabel: 'Küldés…',
    sentLabel: 'Ha ehhez a címhez megerősítés szükséges, ellenőrizd az e-mailjeidet, és hagyd jóvá a jelentkezést a kapott hivatkozáson. A Google Play-hozzáférés még nem aktív.',
    errorLabel: 'A jelentkezés jelenleg nem elérhető. Kérjük, próbáld meg később.',
    disabledLabel: 'A jelentkezések fogadása még nincs engedélyezve a Studio szerverén. Ha már jogosult vagy, az alábbi Google Play teszthivatkozást továbbra is használhatod.',
    mailErrorLabel: 'A megerősítő e-mailt nem sikerült elküldeni. Kérjük, próbáld meg később.',
    rateErrorLabel: 'Túl sok jelentkezési kísérlet történt. Kérjük, próbáld meg később.',
    stepTitle: 'A csatlakozás menete',
    steps: [
      'A fenti űrlapon add meg az Android-eszközödön használt Google Play-fiók e-mail-címét, majd erősítsd meg a levélben kapott hivatkozással.',
      'A fióknak előbb szerepelnie kell a Play Console tesztelői listáján vagy az engedélyezett Google-csoportban. A tesztelési hivatkozás önmagában nem ad jogosultságot.',
      'Ha már jogosult vagy, nyisd meg az alábbi Google Play hivatkozást, válaszd a „Tesztelővé válás” lehetőséget, majd telepítsd az alkalmazást.',
      'Visszajelzést a Google Play privát tesztelői felületén vagy a projekt hibakövetőjében küldhetsz. Nyilvános hibajegybe ne tölts fel személyes adatot vagy bizalmas kéziratot.',
    ],
    action: 'Google Play tesztmeghívó elfogadása',
    publicRelease: 'Nyilvános kiadás tesztelői jelentkezés nélkül',
    storeAction: 'Alkalmazás megnyitása a Play Áruházban (elfogadás után)',
    storeHint: 'Ha az alkalmazás nem érhető el, ellenőrizd, hogy a Play Áruházban a jogosult Google-fiók van-e kiválasztva, és hogy elfogadtad-e a tesztmeghívást.',
    accessTitle: 'Még nem vagy jogosult?',
    access: 'Ha a Google Play szerint nem vehetsz részt a tesztben, az üzemeltetőnek előbb fel kell vennie a Google-fiókodat a zárt tesztelői listára, vagy biztosítania kell a teszteléshez rendelt Google-csoport tagságát. A nyilvános hivatkozás ezt önmagában nem intézi el.',
    scopeTitle: 'Javasolt tesztelési területek',
    scope: 'Dokumentumimport és -megnyitás, helyi és offline fájlműveletek, felhőkapcsolatok, szerkesztés, lábjegyzetek, export, tördelés és Android-navigáció. Bizalmas kéziratot ne csatolj nyilvános hibajegyhez.',
    privacy: 'A hozzájárulással megadott Google-fiókos e-mail-címet a zárt teszt és a Google Play tesztelői listájának összeállítása céljából gyűjtjük, más személyes adatot nem kérünk. Az e-mailes megerősítés kötelező. A meg nem erősített jelentkezéseket 7 nap, a megerősítetteket legfeljebb 180 nap után vagy a teszt végén töröljük. A megerősítő levél visszavonási hivatkozást is tartalmaz. A már megadott Google Play-jogosultságot az üzemeltető külön vonja vissza.',
    back: 'Vissza a Studio letöltéseihez',
  },
  de: {
    title: 'Für den geschlossenen Android-Test anmelden',
    lead: 'Nimm am geschlossenen Google-Play-Test von Open Manuscript Studio für Android teil.',
    note: 'Hier meldest du dich für den geschlossenen Test an. Der interne Play-Test erfordert eine eigene Einladung. Die signierte GitHub-APK hat einen eigenen Versionscode.',
    graphml: 'GraphML-Import mit der Android-Dateiauswahl testen',
    formTitle: 'Einladung beantragen',
    emailLabel: 'E-Mail-Adresse deines Google-Play-Kontos',
    consentLabel: 'Ich stimme zu, dass diese E-Mail-Adresse zur Kontaktaufnahme bezüglich des geschlossenen OMI-Android-Tests und zur Vorbereitung der Testerliste verwendet wird.',
    submitLabel: 'Bestätigungs-E-Mail senden',
    sendingLabel: 'Wird gesendet…',
    sentLabel: 'Falls für diese Adresse eine Bestätigung erforderlich ist, öffne bitte die Bestätigungs-E-Mail. Der Google-Play-Zugang ist noch nicht freigeschaltet.',
    errorLabel: 'Die Anmeldung ist derzeit nicht verfügbar. Bitte versuche es später erneut.',
    disabledLabel: 'Anmeldungen sind auf dem Studio-Server noch nicht freigeschaltet. Falls dein Konto bereits berechtigt ist, kannst du weiterhin den Google-Play-Testlink unten verwenden.',
    mailErrorLabel: 'Die Bestätigungs-E-Mail konnte nicht gesendet werden. Bitte versuche es später erneut.',
    rateErrorLabel: 'Zu viele Anfragen. Bitte versuche es später erneut.',
    stepTitle: 'So nimmst du teil',
    steps: [
      'Trage oben die E-Mail-Adresse deines Google-Play-Kontos ein und bestätige die Anfrage über den E-Mail-Link.',
      'Dein Konto muss zuvor in der Play-Console-Testerliste oder der zugelassenen Google-Gruppe stehen. Der Link allein gewährt keinen Zugang.',
      'Wenn du berechtigt bist, öffne den Google-Play-Link, wähle die Teilnahme am Test und installiere anschließend die App.',
      'Melde Fehler über das private Feedback bei Google Play oder den Projekt-Issue-Tracker. Keine vertraulichen Manuskripte oder Kontodaten öffentlich teilen.',
    ],
    action: 'Google-Play-Testeinladung annehmen',
    publicRelease: 'Öffentliche Version ohne Testanmeldung',
    storeAction: 'App bei Google Play öffnen (nach Annahme)',
    storeHint: 'Falls die App nicht verfügbar ist, überprüfe das freigeschaltete Google-Konto und die angenommene Testeinladung.',
    accessTitle: 'Noch kein Zugang?',
    access: 'Wenn Google Play dein Konto ablehnt, muss die Testleitung es zunächst für den geschlossenen Test freischalten oder der zugeordneten Google-Gruppe hinzufügen. Der öffentliche Testlink allein reicht nicht aus.',
    scopeTitle: 'Was getestet werden soll',
    scope: 'Dokumentimport, Öffnen und Speichern, lokale und Offline-Dateien, Cloud-Verbindungen, Bearbeitung, Fußnoten, Export, Layout und Android-Navigation. Keine vertraulichen Manuskripte in öffentliche Fehlermeldungen aufnehmen.',
    privacy: 'Wir erfassen nur die mit Einwilligung angegebene Google-Konto-E-Mail-Adresse zur Vorbereitung der Google-Play-Testerliste. Eine E-Mail-Bestätigung ist erforderlich. Unbestätigte Anfragen werden nach sieben Tagen, bestätigte nach spätestens 180 Tagen oder zum Testende gelöscht. Die Bestätigungs-E-Mail enthält einen Widerrufslink. Bereits erteilte Google-Play-Berechtigungen muss die Testleitung separat entziehen.',
    back: 'Zurück zu den Studio-Downloads',
  },
} as const;

export default function AndroidTest(): React.ReactElement {
  const {i18n} = useDocusaurusContext();
  const t = copy[i18n.currentLocale as keyof typeof copy] ?? copy.en;
  const [email, setEmail] = React.useState('');
  const [consent, setConsent] = React.useState(false);
  const [website, setWebsite] = React.useState('');
  const [submitting, setSubmitting] = React.useState(false);
  const [status, setStatus] = React.useState<'idle' | 'success' | 'error' | 'disabled' | 'mail' | 'rate'>('idle');

  async function submitSignup(event: React.FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (!consent || !email.trim() || submitting) return;
    setSubmitting(true);
    setStatus('idle');
    try {
      const language = i18n.currentLocale === 'hu' || i18n.currentLocale === 'de' ? i18n.currentLocale : 'en';
      const result = await fetch(SIGNUP_URL, {
        method: 'POST',
        credentials: 'omit',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email: email.trim(), consent, language, website}),
      });
      if (!result.ok) {
        // Keep the central sign-up feature disabled until the operator has
        // applied the migration, reviewed privacy and enabled mail delivery.
        // Do not misrepresent a disabled feature as a temporary mail failure.
        let code = '';
        try {
          const payload: unknown = await result.json();
          if (payload && typeof payload === 'object' && 'error' in payload) {
            const error = (payload as {error?: {code?: unknown}}).error;
            if (typeof error?.code === 'string') code = error.code;
          }
        } catch {
          // A non-JSON reverse-proxy error is treated as a connection failure.
        }
        if (result.status === 503 && code === 'SIGNUP_NOT_AVAILABLE') {
          setStatus('disabled');
        } else if (result.status === 503 && code === 'MAIL_UNAVAILABLE') {
          setStatus('mail');
        } else if (result.status === 429) {
          setStatus('rate');
        } else {
          setStatus('error');
        }
        return;
      }
      setStatus('success');
      setEmail('');
      setConsent(false);
    } catch {
      setStatus('error');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Layout title={t.title} description={t.lead}>
      <main className={styles.container}>
        <header className={styles.header}>
          <p className={styles.kicker}>Open Manuscript Studio · Android</p>
          <h1>{t.title}</h1>
          <p className={styles.lead}>{t.lead}</p>
          <p><Link to={PLAY_STORE}>{t.publicRelease} · {studioStatus.googlePlay.production.version}</Link></p>
        </header>
        <aside className={styles.notice}>{t.note}</aside>
        <section aria-labelledby="join-form">
          <h2 id="join-form">{t.formTitle}</h2>
          <form className={styles.form} onSubmit={submitSignup}>
            <label htmlFor="android-test-email">{t.emailLabel}</label>
            <input id="android-test-email" type="email" name="email" autoComplete="email" required maxLength={320}
              value={email} onChange={(event) => setEmail(event.target.value)} />
            <div className={styles.honeypot} aria-hidden="true">
              <label htmlFor="android-test-website">Website</label>
              <input id="android-test-website" type="text" name="website" autoComplete="off" tabIndex={-1}
                value={website} onChange={(event) => setWebsite(event.target.value)} />
            </div>
            <label className={styles.consent}>
              <input type="checkbox" required checked={consent} onChange={(event) => setConsent(event.target.checked)} />
              <span>{t.consentLabel}</span>
            </label>
            <button className="button button--primary" type="submit" disabled={submitting || !consent}>
              {submitting ? t.sendingLabel : t.submitLabel}
            </button>
            <p role="status" aria-live="polite">
              {status === 'success' ? t.sentLabel : status === 'disabled' ? t.disabledLabel : status === 'mail' ? t.mailErrorLabel : status === 'rate' ? t.rateErrorLabel : status === 'error' ? t.errorLabel : ''}
            </p>
          </form>
        </section>
        <section className={styles.section} aria-labelledby="join-steps">
          <h2 id="join-steps">{t.stepTitle}</h2>
          <ol className={styles.steps}>{t.steps.map((step, i) => <li key={i}>{step}</li>)}</ol>
          <p>
            <Link className="button button--primary button--lg" to={PLAY_OPT_IN}>
              {t.action}
            </Link>
          </p>
          <p><Link to={PLAY_STORE}>{t.storeAction}</Link></p>
          <p>{t.storeHint}</p>
        </section>
        <section className={styles.section} aria-labelledby="join-access">
          <h2 id="join-access">{t.accessTitle}</h2>
          <p>{t.access}</p>
        </section>
        <section className={styles.section} aria-labelledby="join-scope">
          <h2 id="join-scope">{t.scopeTitle}</h2>
          <p>{t.scope}</p>
          <Link to="/docs/studio/research-projects#android-graphml">{t.graphml}</Link>
        </section>
        <p className={styles.privacy}>{t.privacy} {' '}<Link to="https://studio.openmanuscript.org/?privacy=1">Privacy / Adatvédelem / Datenschutz</Link></p>
        <p><Link to="/studio/">{t.back}</Link></p>
      </main>
    </Layout>
  );
}
