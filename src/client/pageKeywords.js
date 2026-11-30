// Static SEO metadata is emitted per HTML response. Avoid leaving the
// previous page's build-time metadata in the head after SPA navigation.
export function onRouteUpdate({location, previousLocation}) {
  if (typeof document === 'undefined' || !previousLocation ||
      location.pathname === previousLocation.pathname) return;
  document.head.querySelectorAll('meta[data-omi-generated="1"]').forEach(tag => tag.remove());
}
