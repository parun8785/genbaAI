'use client';

import { useState } from 'react';

export default function HomePage() {
  const [siteName, setSiteName] = useState('');
  const [date, setDate] = useState('');
  const [rawText, setRawText] = useState('');
  const [result, setResult] = useState<any>(null);

  const [documentFile, setDocumentFile] = useState<File | null>(null);
  const [documentType, setDocumentType] = useState('report');
  const [department, setDepartment] = useState('');
  const [documentSiteName, setDocumentSiteName] = useState('');
  const [tags, setTags] = useState('');
  const [metadataItems, setMetadataItems] = useState('');
  const [uploadResult, setUploadResult] = useState<any>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [departmentFilter, setDepartmentFilter] = useState('');
  const [siteFilter, setSiteFilter] = useState('');
  const [documents, setDocuments] = useState<any[]>([]);
  const [ocrPreview, setOcrPreview] = useState('');

  async function submitReport() {
    const response = await fetch('http://127.0.0.1:8000/api/daily-reports', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ siteName, date, rawText }),
    });
    const data = await response.json();
    setResult(data);
  }

  async function uploadDocument() {
    if (!documentFile) {
      setUploadResult({ error: 'ファイルを選択してください。' });
      return;
    }
    const formData = new FormData();
    formData.append('file', documentFile);
    formData.append('documentType', documentType);
    formData.append('tags', tags);
    formData.append('siteId', '1');
    formData.append('uploadedBy', 'web-user');
    formData.append('department', department);
    formData.append('siteName', documentSiteName);
    formData.append('metadata', metadataItems);

    const response = await fetch('http://127.0.0.1:8000/api/documents/upload', {
      method: 'POST',
      body: formData,
    });
    const data = await response.json();
    setUploadResult(data);
    if (response.ok) {
      await loadDocuments();
    }
  }

  async function searchDocuments() {
    const response = await fetch('http://127.0.0.1:8000/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: searchQuery,
        limit: 5,
        metadata_filters: {
          department: departmentFilter || undefined,
          site_name: siteFilter || undefined,
        },
      }),
    });
    const data = await response.json();
    setSearchResults(data.results || []);
  }

  async function loadDocuments() {
    const response = await fetch('http://127.0.0.1:8000/api/documents');
    const data = await response.json();
    setDocuments(data || []);
  }

  function handleOcrPreview(file: File | null) {
    if (!file) {
      setOcrPreview('');
      return;
    }
    if (file.type.startsWith('image/')) {
      setOcrPreview(`OCR 対象: ${file.name}（Tesseract が有効な環境で画像内文字を抽出します）`);
    } else {
      setOcrPreview(`OCR 対象: ${file.name}（画像ファイルを選択すると OCR の対象になります）`);
    }
  }

  return (
    <main>
      <div className="card">
        <h1>現場AI 日報整理</h1>
        <p>現場の音声・テキスト入力をAIが整形して、作業内容と課題を整理します。</p>
      </div>

      <div className="card">
        <label>現場名</label>
        <input value={siteName} onChange={(e) => setSiteName(e.target.value)} placeholder="例: 東海第3工区" />
        <label>日付</label>
        <input value={date} onChange={(e) => setDate(e.target.value)} placeholder="2026-07-10" />
        <label>日報内容</label>
        <textarea value={rawText} onChange={(e) => setRawText(e.target.value)} rows={8} placeholder="本日、土工とコンクリート打設を実施。作業員8名。進捗は順調。課題は雨で一部停止。" />
        <button onClick={submitReport}>AIで整理する</button>
      </div>

      <div className="card">
        <h2>文書アップロード</h2>
        <label>ファイル</label>
        <input type="file" onChange={(e) => {
          const file = e.target.files?.[0] || null;
          setDocumentFile(file);
          handleOcrPreview(file);
        }} />
        {ocrPreview && <p>{ocrPreview}</p>}
        <label>文書種別</label>
        <input value={documentType} onChange={(e) => setDocumentType(e.target.value)} placeholder="report" />
        <label>部署</label>
        <input value={department} onChange={(e) => setDepartment(e.target.value)} placeholder="工務" />
        <label>現場名</label>
        <input value={documentSiteName} onChange={(e) => setDocumentSiteName(e.target.value)} placeholder="東海第3工区" />
        <label>タグ（カンマ区切り）</label>
        <input value={tags} onChange={(e) => setTags(e.target.value)} placeholder="安全,雨天" />
        <label>追加メタデータ（key=value, key=value）</label>
        <input value={metadataItems} onChange={(e) => setMetadataItems(e.target.value)} placeholder="source=field,year=2026" />
        <button onClick={uploadDocument}>アップロード</button>
      </div>

      <div className="card">
        <h2>文書検索</h2>
        <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="検索キーワード" />
        <input value={departmentFilter} onChange={(e) => setDepartmentFilter(e.target.value)} placeholder="部署フィルター" />
        <input value={siteFilter} onChange={(e) => setSiteFilter(e.target.value)} placeholder="現場フィルター" />
        <button onClick={searchDocuments}>検索する</button>
        {searchResults.map((item, index) => (
          <div key={index} style={{ marginTop: '12px', borderTop: '1px solid #ddd', paddingTop: '8px' }}>
            <strong>{item.title}</strong>
            <p>{item.snippet}</p>
            {item.metadata && (
              <pre>{JSON.stringify(item.metadata, null, 2)}</pre>
            )}
          </div>
        ))}
      </div>

      <div className="card">
        <h2>文書一覧</h2>
        <button onClick={loadDocuments}>一覧を読み込む</button>
        {documents.length === 0 && <p>まだ文書がありません。</p>}
        {documents.map((doc) => (
          <div key={doc.id} style={{ marginTop: '12px', borderTop: '1px solid #ddd', paddingTop: '8px' }}>
            <strong>{doc.file_name}</strong>
            <p>種別: {doc.document_type} / 部署: {doc.department || '-'} / 現場: {doc.site_name || '-'}</p>
            <p>タグ: {(doc.tags || []).join(', ') || '-'}</p>
            {doc.metadata && <pre>{JSON.stringify(doc.metadata, null, 2)}</pre>}
          </div>
        ))}
      </div>

      {result && (
        <div className="card">
          <h2>整理結果</h2>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}

      {uploadResult && (
        <div className="card">
          <h2>アップロード結果</h2>
          <pre>{JSON.stringify(uploadResult, null, 2)}</pre>
        </div>
      )}
    </main>
  );
}
