// Isolated parser for the PDF page-box review. Only page dictionaries are inspected.
import { readFileSync } from 'node:fs';
import { PDFArray, PDFDocument, PDFName, PDFNumber } from 'pdf-lib';

function rectangle(array) {
  if (!array) return null;
  if (array.size() !== 4) throw new Error('rectangle');
  const box = Array.from({ length: 4 }, (_, i) => array.lookup(i, PDFNumber).asNumber());
  if (!box.every(Number.isFinite) || box[0] >= box[2] || box[1] >= box[3]) throw new Error('rectangle');
  return box;
}

async function inspect(bytes) {
  const document = await PDFDocument.load(bytes, { updateMetadata: false, throwOnInvalidObject: true });
  const pages = document.getPages();
  if (!pages.length || pages.length > 512) return { code: 'PAGE_COUNT_OUT_OF_SCOPE' };
  return { pages: pages.map(({ node }) => {
    try {
      const rotation = node.Rotate()?.asNumber() ?? 0;
      const unit = node.lookupMaybe(PDFName.of('UserUnit'), PDFNumber)?.asNumber() ?? 1;
      if (!Number.isSafeInteger(rotation) || rotation % 90 || !(unit > 0 && unit <= 75000))
        return { code: 'UNSUPPORTED_PAGE_COORDINATES' };
      return {
        rotation: (rotation % 360 + 360) % 360, unit,
        media: rectangle(node.MediaBox()),
        trim: rectangle(node.lookupMaybe(PDFName.of('TrimBox'), PDFArray)),
        bleed: rectangle(node.lookupMaybe(PDFName.of('BleedBox'), PDFArray)),
      };
    } catch { return { code: 'UNREADABLE_PAGE_DICTIONARY' }; }
  }) };
}

try {
  const bytes = readFileSync(0);
  process.stdout.write(JSON.stringify(await inspect(bytes)));
} catch {
  process.stdout.write(JSON.stringify({ code: 'PDF_UNREADABLE_OR_ENCRYPTED' }));
}
