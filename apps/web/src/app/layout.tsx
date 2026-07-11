import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: '現場AI ナレッジプラットフォーム',
  description: '現場の日報・書類をAIで整理するプラットフォーム',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
