import './globals.css';
import './navigation.css';
import type { Metadata, Viewport } from 'next';

export const metadata: Metadata = {
  title: 'جارفيس | مساعدك الذكي',
  description: 'مساعدك الشخصي للمحادثات والمهام والذاكرة',
  applicationName: 'جارفيس',
  manifest: '/manifest.webmanifest',
  appleWebApp: { capable: true, title: 'جارفيس', statusBarStyle: 'black-translucent' },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: '#07111d',
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="ar" dir="rtl">
      <body>
        <nav className="app-navigation" aria-label="التنقل الرئيسي">
          <a className="app-navigation-brand" href="/">جارفيس</a>
          <a className="app-navigation-memory" href="/memory">ذاكرتي</a>
        </nav>
        {children}
      </body>
    </html>
  );
}
