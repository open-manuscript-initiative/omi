// Isolated parser: observe URI link actions, never dereference them.
import { readFileSync } from 'node:fs';
import { PDFArray, PDFDict, PDFDocument, PDFHexString, PDFName, PDFString } from 'pdf-lib';

const key = PDFName.of;
try {
  const document = await PDFDocument.load(readFileSync(0), { updateMetadata: false, throwOnInvalidObject: true });
  const pages = document.getPages();
  if (!pages.length || pages.length > 512) throw new Error('page limit');
  const results = pages.map(({ node }) => {
    try {
      const result = [];
      const annots = node.lookupMaybe(key('Annots'), PDFArray);
      if ((annots?.size() ?? 0) > 1024) throw new Error('annotation limit');
      for (let i = 0; i < (annots?.size() ?? 0); i++) {
        const annotation = annots.lookup(i, PDFDict);
        if (annotation.lookupMaybe(key('Subtype'), PDFName)?.asString() !== '/Link') continue;
        const action = annotation.lookupMaybe(key('A'), PDFDict);
        if (action?.lookupMaybe(key('S'), PDFName)?.asString() !== '/URI') continue;
        const raw = action.lookup(key('URI'), PDFString, PDFHexString).decodeText();
        if (raw.length > 2048) throw new Error('URI limit');
        if (/^https?:\/\/(?:dx\.)?doi\.org(?:[\/:?#]|$)/i.test(raw)) result.push(raw);
      }
      return result;
    } catch { return null; }
  });
  process.stdout.write(JSON.stringify({ pages: results }));
} catch {
  process.stdout.write(JSON.stringify({ code: 'PDF_UNREADABLE_OR_OUT_OF_SCOPE' }));
}
