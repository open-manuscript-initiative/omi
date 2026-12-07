/** Pure filtering shared by the archive UI and regression tests. */
export function selectArchiveEntries(
  entries,
  {query = '', kind = 'all', locale = 'en'} = {},
) {
  const needle = query.trim().toLocaleLowerCase(locale);
  return entries
    .filter(
      (entry) =>
        (kind === 'all' || entry.kind === kind) &&
        (!needle ||
          `${entry.title[locale] ?? entry.title.en} ${entry.date} ${entry.id}`
            .toLocaleLowerCase(locale)
            .includes(needle)),
    )
    .slice()
    .sort((a, b) => b.date.localeCompare(a.date) || b.id.localeCompare(a.id));
}
