import status from '../content/studio-status.json';

const copy = {
  bg: {
    button: 'Изтегляне от Google Play',
    detail: `Приложението за Android е достъпно в ${status.googlePlay.marketCount} държави и региони.`,
  },
  cs: {
    button: 'Stáhnout z Google Play',
    detail: `Aplikace pro Android je dostupná ve ${status.googlePlay.marketCount} zemích a regionech.`,
  },
  da: {
    button: 'Hent i Google Play',
    detail: `Android-appen er tilgængelig i ${status.googlePlay.marketCount} lande og regioner.`,
  },
  de: {
    button: 'Bei Google Play herunterladen',
    detail: `Die Android-App ist in ${status.googlePlay.marketCount} Ländern und Regionen verfügbar.`,
  },
  el: {
    button: 'Λήψη από το Google Play',
    detail: `Η εφαρμογή Android είναι διαθέσιμη σε ${status.googlePlay.marketCount} χώρες και περιοχές.`,
  },
  en: {
    button: 'Get it on Google Play',
    detail: `The Android app is available in ${status.googlePlay.marketCount} countries and regions.`,
  },
  es: {
    button: 'Descargar en Google Play',
    detail: `La aplicación para Android está disponible en ${status.googlePlay.marketCount} países y regiones.`,
  },
  et: {
    button: 'Laadi alla Google Playst',
    detail: `Androidi rakendus on saadaval ${status.googlePlay.marketCount} riigis ja piirkonnas.`,
  },
  fi: {
    button: 'Lataa Google Playsta',
    detail: `Android-sovellus on saatavilla ${status.googlePlay.marketCount} maassa ja alueella.`,
  },
  fr: {
    button: 'Télécharger sur Google Play',
    detail: `L’application Android est disponible dans ${status.googlePlay.marketCount} pays et régions.`,
  },
  ga: {
    button: 'Íoslódáil ar Google Play',
    detail: `Tá an aip Android ar fáil i ${status.googlePlay.marketCount} tír agus réigiún.`,
  },
  hr: {
    button: 'Preuzmite na Google Playu',
    detail: `Aplikacija za Android dostupna je u ${status.googlePlay.marketCount} država i regija.`,
  },
  hu: {
    button: 'Telepítés a Google Playről',
    detail: `Az Android-alkalmazás ${status.googlePlay.marketCount} országban és régióban érhető el.`,
  },
  it: {
    button: 'Scarica da Google Play',
    detail: `L’app per Android è disponibile in ${status.googlePlay.marketCount} paesi e regioni.`,
  },
  lt: {
    button: 'Atsisiųsti iš „Google Play“',
    detail: `„Android“ programa pasiekiama ${status.googlePlay.marketCount} šalyse ir regionuose.`,
  },
  lv: {
    button: 'Lejupielādēt no Google Play',
    detail: `Android lietotne ir pieejama ${status.googlePlay.marketCount} valstīs un reģionos.`,
  },
  mt: {
    button: 'Niżżel minn Google Play',
    detail: `L-app għal Android hija disponibbli f’${status.googlePlay.marketCount} pajjiż u reġjun.`,
  },
  nl: {
    button: 'Downloaden via Google Play',
    detail: `De Android-app is beschikbaar in ${status.googlePlay.marketCount} landen en regio’s.`,
  },
  pl: {
    button: 'Pobierz z Google Play',
    detail: `Aplikacja na Androida jest dostępna w ${status.googlePlay.marketCount} krajach i regionach.`,
  },
  pt: {
    button: 'Transferir no Google Play',
    detail: `A aplicação para Android está disponível em ${status.googlePlay.marketCount} países e regiões.`,
  },
  ro: {
    button: 'Descarcă de pe Google Play',
    detail: `Aplicația pentru Android este disponibilă în ${status.googlePlay.marketCount} țări și regiuni.`,
  },
  sk: {
    button: 'Stiahnuť zo služby Google Play',
    detail: `Aplikácia pre Android je dostupná v ${status.googlePlay.marketCount} krajinách a regiónoch.`,
  },
  sl: {
    button: 'Prenesite iz trgovine Google Play',
    detail: `Aplikacija za Android je na voljo v ${status.googlePlay.marketCount} državah in regijah.`,
  },
  sv: {
    button: 'Hämta på Google Play',
    detail: `Android-appen är tillgänglig i ${status.googlePlay.marketCount} länder och regioner.`,
  },
} as const;

export function getGooglePlayCopy(locale: string) {
  return copy[locale as keyof typeof copy] ?? copy.en;
}
