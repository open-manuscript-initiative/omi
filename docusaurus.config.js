// @ts-check

import {themes as prismThemes} from 'prism-react-renderer';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Open Manuscript Initiative',
  tagline: 'Write naturally. Structure once. Publish everywhere.',
  favicon: 'img/favicon.svg',
  headTags: [
    {tagName: 'link', attributes: {rel: 'apple-touch-icon', sizes: '180x180', href: '/apple-touch-icon.png'}},
    {tagName: 'link', attributes: {rel: 'manifest', href: '/site.webmanifest'}},
    {tagName: 'meta', attributes: {name: 'theme-color', content: '#ffffff'}},
  ],

  future: {v4: true, faster: {swcHtmlMinimizer: true}},
  url: 'https://openmanuscript.org',
  baseUrl: '/',
  trailingSlash: true,
  organizationName: 'open-manuscript-initiative',
  projectName: 'omi',
  onBrokenLinks: 'throw',
  clientModules: [
    './src/client/localeRedirect.js',
    './src/client/socialShare.js',
    './src/client/pageKeywords.js',
  ],

  i18n: {
    defaultLocale: 'en',
    locales: [
      'bg', 'cs', 'da', 'de', 'el', 'en', 'es', 'et', 'fi', 'fr', 'ga', 'hr',
      'hu', 'it', 'lt', 'lv', 'mt', 'nl', 'pl', 'pt', 'ro', 'sk', 'sl', 'sv',
    ],
    // Keep production language URLs when each locale builds in its own process.
    localeConfigs: {
      bg: {label: 'Български', htmlLang: 'bg', baseUrl: '/bg/'}, cs: {label: 'Čeština', htmlLang: 'cs', baseUrl: '/cs/'},
      da: {label: 'Dansk', htmlLang: 'da', baseUrl: '/da/'}, de: {label: 'Deutsch', htmlLang: 'de', baseUrl: '/de/'},
      el: {label: 'Ελληνικά', htmlLang: 'el', baseUrl: '/el/'}, en: {label: 'English', htmlLang: 'en', baseUrl: '/'},
      es: {label: 'Español', htmlLang: 'es', baseUrl: '/es/'}, et: {label: 'Eesti', htmlLang: 'et', baseUrl: '/et/'},
      fi: {label: 'Suomi', htmlLang: 'fi', baseUrl: '/fi/'}, fr: {label: 'Français', htmlLang: 'fr', baseUrl: '/fr/'},
      ga: {label: 'Gaeilge', htmlLang: 'ga', baseUrl: '/ga/'}, hr: {label: 'Hrvatski', htmlLang: 'hr', baseUrl: '/hr/'},
      hu: {label: 'Magyar', htmlLang: 'hu', baseUrl: '/hu/'}, it: {label: 'Italiano', htmlLang: 'it', baseUrl: '/it/'},
      lt: {label: 'Lietuvių', htmlLang: 'lt', baseUrl: '/lt/'}, lv: {label: 'Latviešu', htmlLang: 'lv', baseUrl: '/lv/'},
      mt: {label: 'Malti', htmlLang: 'mt', baseUrl: '/mt/'}, nl: {label: 'Nederlands', htmlLang: 'nl', baseUrl: '/nl/'},
      pl: {label: 'Polski', htmlLang: 'pl', baseUrl: '/pl/'}, pt: {label: 'Português', htmlLang: 'pt', baseUrl: '/pt/'},
      ro: {label: 'Română', htmlLang: 'ro', baseUrl: '/ro/'}, sk: {label: 'Slovenčina', htmlLang: 'sk', baseUrl: '/sk/'},
      sl: {label: 'Slovenščina', htmlLang: 'sl', baseUrl: '/sl/'}, sv: {label: 'Svenska', htmlLang: 'sv', baseUrl: '/sv/'},
    },
  },

  plugins: ['./plugins/documentation-menu/index.js', './plugins/page-keywords/index.js', './plugins/spec-status/index.js'],

  presets: [[
    'classic',
    /** @type {import('@docusaurus/preset-classic').Options} */
    ({
      docs: {sidebarPath: './sidebars.js'},
      blog: false,
      // Candidate maps are combined and checked against rendered pages after all locales build.
      sitemap: {filename: 'sitemap-pages.xml', changefreq: null, priority: null, lastmod: 'date'},
      theme: {customCss: './src/css/custom.css'},
    }),
  ]],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      image: 'img/social-card.svg',
      colorMode: {respectPrefersColorScheme: true},
      navbar: {
        title: 'Open Manuscript Initiative',
        logo: {alt: 'Open Manuscript Initiative', src: 'img/omi-navbar.svg', srcDark: 'img/omi-navbar-dark.svg'},
        items: [
          {type: 'docSidebar', sidebarId: 'tutorialSidebar', position: 'left', label: 'Project'},
          {to: '/studio', label: 'Studio', position: 'left'},
          {to: '/status', label: 'Current status', position: 'left'},
          {to: '/archive', label: 'Archive', position: 'left'},
          {to: '/servers', label: 'Servers', position: 'left'},
          {to: '/support', label: 'Support', position: 'left'},
          {href: 'https://github.com/open-manuscript-initiative/omi', label: 'GitHub', position: 'right'},
          {type: 'localeDropdown', position: 'right', className: 'omi-navbar-locale'},
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {title: 'Open Manuscript Initiative', items: [
            {label: 'Vision', to: '/docs/vision'},
            {label: 'Documentation', to: '/docs/vision'},
            {label: 'Roadmap', to: '/docs/governance/roadmap-to-omi-1.0'},
            {label: 'Studio', to: '/studio'},
            {label: 'Current status', to: '/status'},
            {label: 'Archive', to: '/archive'},
            {label: 'Android Test', to: '/android-test'},
          ]},
          {title: 'Community', items: [
            {label: 'Contribute', to: '/docs/contribute'},
            {label: 'Support', to: '/support'},
            {label: 'GitHub Sponsors', href: 'https://github.com/sponsors/open-manuscript-initiative'},
            {label: 'GitHub', href: 'https://github.com/open-manuscript-initiative/omi'},
            {label: 'Wiki', href: 'https://github.com/open-manuscript-initiative/open-manuscript-studio/wiki'},
            {label: 'Facebook', href: 'https://www.facebook.com/share/19AmDMBVoe/'},
            {
              label: 'LinkedIn',
              href: 'https://www.linkedin.com/company/open-manuscript-studio',
              className: 'omi-studio-linkedin',
              'aria-label': 'LinkedIn – Open Manuscript Studio',
              title: 'Open Manuscript Studio',
            },
            {
              html: `
                <a class="omi-footer-badge" href="https://www.saashub.com/open-manuscript-studio?utm_source=badge&amp;utm_campaign=badge&amp;utm_content=open-manuscript-studio&amp;badge_variant=color&amp;badge_kind=approved" target="_blank" rel="noopener noreferrer">
                  <img src="/img/saashub-approved.png" alt="Open Manuscript Studio – Approved on SaaSHub" lang="en" width="150" height="50" loading="lazy" decoding="async" />
                </a>
              `,
            },
          ]},
          {title: 'Project', items: [
            {label: 'Funding & Partnerships', to: '/docs/governance/funding-and-partnerships'},
            {label: 'Grant Readiness Pack', to: '/docs/governance/grant-readiness-pack'},
            {label: 'External References', to: '/docs/governance/external-references'},
            {label: 'Code signing policy', to: '/docs/governance/code-signing-policy'},
            {label: 'Privacy policy', to: '/docs/governance/privacy-policy'},
            {label: 'Official contact', href: 'mailto:contact@openmanuscript.org'},
            {label: 'MIT License', href: 'https://github.com/open-manuscript-initiative/omi/blob/main/LICENSE'},
          ]},
        ],
        copyright: `
          <div class="omi-footer-message">
            <span>Open Manuscript Initiative</span>
            <span>Write naturally. Structure once. Publish everywhere.</span>
            <span>Open standards for scholarly publishing.</span>
            <a href="mailto:contact@openmanuscript.org">contact@openmanuscript.org</a>
            <span>© ${new Date().getFullYear()} Open Manuscript Initiative Contributors.</span>
            <span>Built with Docusaurus.</span>
            <a class="omi-footer-badge omi-xerj-badge" href="https://hub.xerj.org/contributors/vargaijanos" target="_blank" rel="noopener noreferrer" aria-label="OMI Studio source code selected for the XERJ Corpus Hub — contributor profile">
              <img src="https://hub.xerj.org/contributors/vargaijanos/badge.svg" alt="XERJ Corpus Hub contributor" loading="lazy" decoding="async" />
            </a>
          </div>
        `,
      },
      prism: {theme: prismThemes.github, darkTheme: prismThemes.dracula},
    }),
};

export default config;
