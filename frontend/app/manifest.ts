import type { MetadataRoute } from 'next';

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: 'جارفيس | مساعدك الشخصي',
    short_name: 'جارفيس',
    description: 'مساعدك الشخصي للمحادثات والمهام والذاكرة',
    lang: 'ar',
    dir: 'rtl',
    start_url: '/',
    display: 'standalone',
    background_color: '#07111d',
    theme_color: '#07111d',
    icons: [
      {
        src: '/icon.svg',
        sizes: 'any',
        type: 'image/svg+xml',
        purpose: 'any maskable',
      },
    ],
  };
}
