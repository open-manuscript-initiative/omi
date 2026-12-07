import React from 'react';
import clsx from 'clsx';
import {ThemeClassNames} from '@docusaurus/theme-common';
import LocaleDropdownNavbarItem from '@theme/NavbarItem/LocaleDropdownNavbarItem';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {useNavbarMobileSidebar} from '@docusaurus/theme-common/internal';
import {getSiteOrganization} from '../../../../i18n/siteOrganization';

import DocumentationSidebarMenu from '@site/src/components/DocumentationSidebarMenu';

/**
 * Keep current pages and documentation in the mobile panel and expose the
 * language switcher there as well as in the desktop navbar.
 *
 * The documentation sidebar is rendered independently from the current route,
 * so the first menu click opens it directly on the homepage as well as on docs
 * and other public pages.
 */
export default function NavbarMobileSidebarLayout({header}) {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const mobileSidebar = useNavbarMobileSidebar();
  return (
    <div
      className={clsx(
        ThemeClassNames.layout.navbar.mobileSidebar.container,
        'navbar-sidebar',
      )}
    >
      {header}
      <div className="omi-navbar-sidebar__content menu">
        <ul className="omi-navbar-sidebar__languages menu__list">
          <LocaleDropdownNavbarItem
            mobile
            dropdownItemsBefore={[]}
            dropdownItemsAfter={[]}
          />
        </ul>
        <ul className="menu__list margin-bottom--md">
          {[
            [c.downloads, '/studio'],
            [c.status, '/status'],
            [c.archive, '/archive'],
            [c.support, '/support'],
          ].map(([label, to]) => (
            <li className="menu__list-item" key={to}>
              <Link
                className="menu__link"
                to={to}
                onClick={() => mobileSidebar.toggle()}
              >
                {label}
              </Link>
            </li>
          ))}
        </ul>
        <DocumentationSidebarMenu />
      </div>
    </div>
  );
}
