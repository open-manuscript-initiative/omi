// Remove this bridge when css-select 4/5 and cheerio-select 2 are gone.
// Their DOM adapters rely on the domhandler guards that domutils 4 stopped exporting.
export * from 'domutils';
export { hasChildren, isCDATA, isComment, isDocument, isTag, isText } from 'domhandler';
