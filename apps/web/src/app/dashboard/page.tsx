'use client';

export default function DashboardPage() {
  return (
    <main>
      <div className="card">
        <h1>ナレッジダッシュボード</h1>
        <p>検索数の多いテーマ、未整備の知識領域、週次サマリーを確認できます。</p>
      </div>
      <div className="card">
        <h2>今週の重点テーマ</h2>
        <ul>
          <li>雨天時の仮設材点検</li>
          <li>近隣対応の記録テンプレート</li>
          <li>安全確認の不足事項</li>
        </ul>
      </div>
    </main>
  );
}
