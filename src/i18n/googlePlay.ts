import status from '../content/studio-status.json';

const copy = {
  bg: {
    button: 'Изтегляне от Google Play',
    detail: `Приложението за Android е достъпно в ${status.googlePlay.marketCount} държави и региони. Google преглежда изпратените промени.`,
  },
  cs: {
    button: 'Stáhnout z Google Play',
    detail: `Aplikace pro Android je dostupná ve ${status.googlePlay.marketCount} zemích a regionech. Google kontroluje odeslané změny.`,
  },
  da: {
    button: 'Hent i Google Play',
    detail: `Android-appen er tilgængelig i ${status.googlePlay.marketCount} lande og regioner. Google gennemgår de indsendte ændringer.`,
  },
  de: {
    button: 'Bei Google Play herunterladen',
    detail: `Die Android-App ist in ${status.googlePlay.marketCount} Ländern und Regionen verfügbar. Google prüft die eingereichten Änderungen.`,
  },
  el: {
    button: 'Λήψη από το Google Play',
    detail: `Η εφαρμογή Android είναι διαθέσιμη σε ${status.googlePlay.marketCount} χώρες και περιοχές. Η Google εξετάζει τις αλλαγές που υποβλήθηκαν.`,
  },
  en: {
    button: 'Get it on Google Play',
    detail: `The Android app is available in ${status.googlePlay.marketCount} countries and regions. Google is reviewing the submitted changes.`,
  },
  es: {
    button: 'Descargar en Google Play',
    detail: `La aplicación para Android está disponible en ${status.googlePlay.marketCount} países y regiones. Google está revisando los cambios enviados.`,
  },
  et: {
    button: 'Laadi alla Google Playst',
    detail: `Androidi rakendus on saadaval ${status.googlePlay.marketCount} riigis ja piirkonnas. Google vaatab esitatud muudatusi üle.`,
  },
  fi: {
    button: 'Lataa Google Playsta',
    detail: `Android-sovellus on saatavilla ${status.googlePlay.marketCount} maassa ja alueella. Google tarkistaa lähetettyjä muutoksia.`,
  },
  fr: {
    button: 'Télécharger sur Google Play',
    detail: `L’application Android est disponible dans ${status.googlePlay.marketCount} pays et régions. Google examine les modifications soumises.`,
  },
  ga: {
    button: 'Íoslódáil ar Google Play',
    detail: `Tá an aip Android ar fáil i ${status.googlePlay.marketCount} tír agus réigiún. Tá na hathruithe a cuireadh isteach á n-athbhreithniú ag Google.`,
  },
  hr: {
    button: 'Preuzmite na Google Playu',
    detail: `Aplikacija za Android dostupna je u ${status.googlePlay.marketCount} država i regija. Google pregledava poslane izmjene.`,
  },
  hu: {
    button: 'Telepítés a Google Playről',
    detail: `Az Android-alkalmazás ${status.googlePlay.marketCount} országban és régióban érhető el. A beküldött módosításokat a Google ellenőrzi.`,
  },
  it: {
    button: 'Scarica da Google Play',
    detail: `L’app per Android è disponibile in ${status.googlePlay.marketCount} paesi e regioni. Google sta esaminando le modifiche inviate.`,
  },
  lt: {
    button: 'Atsisiųsti iš „Google Play“',
    detail: `„Android“ programa pasiekiama ${status.googlePlay.marketCount} šalyse ir regionuose. „Google“ peržiūri pateiktus pakeitimus.`,
  },
  lv: {
    button: 'Lejupielādēt no Google Play',
    detail: `Android lietotne ir pieejama ${status.googlePlay.marketCount} valstīs un reģionos. Google pārskata iesniegtās izmaiņas.`,
  },
  mt: {
    button: 'Niżżel minn Google Play',
    detail: `L-app għal Android hija disponibbli f’${status.googlePlay.marketCount} pajjiż u reġjun. Google qed tirrevedi l-bidliet sottomessi.`,
  },
  nl: {
    button: 'Downloaden via Google Play',
    detail: `De Android-app is beschikbaar in ${status.googlePlay.marketCount} landen en regio’s. Google beoordeelt de ingediende wijzigingen.`,
  },
  pl: {
    button: 'Pobierz z Google Play',
    detail: `Aplikacja na Androida jest dostępna w ${status.googlePlay.marketCount} krajach i regionach. Google sprawdza przesłane zmiany.`,
  },
  pt: {
    button: 'Transferir no Google Play',
    detail: `A aplicação para Android está disponível em ${status.googlePlay.marketCount} países e regiões. A Google está a analisar as alterações enviadas.`,
  },
  ro: {
    button: 'Descarcă de pe Google Play',
    detail: `Aplicația pentru Android este disponibilă în ${status.googlePlay.marketCount} țări și regiuni. Google verifică modificările trimise.`,
  },
  sk: {
    button: 'Stiahnuť zo služby Google Play',
    detail: `Aplikácia pre Android je dostupná v ${status.googlePlay.marketCount} krajinách a regiónoch. Google kontroluje odoslané zmeny.`,
  },
  sl: {
    button: 'Prenesite iz trgovine Google Play',
    detail: `Aplikacija za Android je na voljo v ${status.googlePlay.marketCount} državah in regijah. Google pregleduje poslane spremembe.`,
  },
  sv: {
    button: 'Hämta på Google Play',
    detail: `Android-appen är tillgänglig i ${status.googlePlay.marketCount} länder och regioner. Google granskar de inskickade ändringarna.`,
  },
} as const;

export function getGooglePlayCopy(locale: string) {
  return copy[locale as keyof typeof copy] ?? copy.en;
}
