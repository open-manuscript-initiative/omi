// Docusaurus 3 imports html-minifier-terser even when SWC is selected.
// html-webpack-plugin also expects an async minify(html, options) returning
// a string. Support the options used by these two consumers until they migrate.
exports.minify = async function minify(html, options = {}) {
  const swc = require('@swc/html');
  const result = await swc.minify(Buffer.from(html), {
    tagOmission: false,
    collapseWhitespaces: options.collapseWhitespace ? 'conservative' : 'none',
    removeComments: options.removeComments === true,
    removeEmptyAttributes: options.removeEmptyAttributes === true,
    removeRedundantAttributes: options.removeRedundantAttributes ? 'smart' : 'none',
    selfClosingVoidElements: options.keepClosingSlash === true,
    normalizeAttributes: false,
    sortAttributes: false,
    sortSpaceSeparatedAttributeValues: false,
    minifyJs: options.minifyJS === true,
    minifyCss: options.minifyCSS === true,
    minifyJson: false,
  });
  if (result.errors?.length) throw new Error('SWC reported invalid HTML during minification');
  return result.code;
};
