import { useState, useCallback } from 'react';
import { QueryClient, QueryClientProvider, useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import type { TranslationDocument, Segment, DocumentSummary } from './api';
import {
  uploadDocument,
  getDocument,
  translateSegments,
  updateSegment,
  exportDocument,
  listDocuments,
} from './api';
import './App.css';

const queryClient = new QueryClient();

function TranslationEditor({ documentId }: { documentId: string }) {
  const qc = useQueryClient();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editText, setEditText] = useState('');

  const { data: doc, isLoading, error } = useQuery({
    queryKey: ['document', documentId],
    queryFn: () => getDocument(documentId),
    refetchInterval: 2000,
  });

  const translateMutation = useMutation({
    mutationFn: (segmentIds: string[]) => translateSegments(documentId, segmentIds),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['document', documentId] });
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ segmentId, target, approved }: { segmentId: string; target: string; approved: boolean }) =>
      updateSegment(documentId, segmentId, target, approved),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['document', documentId] });
      setEditingId(null);
    },
  });

  const handleExport = async (format: 'translated' | 'bilingual') => {
    const blob = await exportDocument(documentId, format);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${doc?.filename.replace('.docx', '')}_${format}.docx`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const startEdit = (segment: Segment) => {
    setEditingId(segment.id);
    setEditText(segment.target);
  };

  const saveEdit = (segmentId: string) => {
    updateMutation.mutate({ segmentId, target: editText, approved: false });
  };

  const approveSegment = (segment: Segment) => {
    updateMutation.mutate({ segmentId: segment.id, target: segment.target, approved: true });
  };

  if (isLoading) return <div className="loading">Loading document...</div>;
  if (error) return <div className="error">Error loading document</div>;
  if (!doc) return null;

  const translatedCount = doc.segments.filter(s => s.target).length;
  const approvedCount = doc.segments.filter(s => s.approved).length;
  const progress = Math.round((translatedCount / doc.segments.length) * 100);

  // Group segments into sections (section starts with Heading style)
  type Section = { heading: Segment | null; segments: Segment[] };
  const sections: Section[] = [];
  let currentSection: Section = { heading: null, segments: [] };

  for (const segment of doc.segments) {
    if (segment.style.toLowerCase().includes('heading')) {
      if (currentSection.heading || currentSection.segments.length > 0) {
        sections.push(currentSection);
      }
      currentSection = { heading: segment, segments: [] };
    } else {
      currentSection.segments.push(segment);
    }
  }
  if (currentSection.heading || currentSection.segments.length > 0) {
    sections.push(currentSection);
  }

  const getUntranslatedIds = (section: Section): string[] => {
    const ids: string[] = [];
    if (section.heading && !section.heading.target) ids.push(section.heading.id);
    for (const seg of section.segments) {
      if (!seg.target) ids.push(seg.id);
    }
    return ids;
  };

  return (
    <div className="editor-container">
      <div className="toolbar">
        <div className="doc-info">
          <h2>{doc.filename}</h2>
          <span className="progress">
            {translatedCount}/{doc.segments.length} translated ({progress}%)
            {approvedCount > 0 && ` | ${approvedCount} approved`}
          </span>
        </div>
        <div className="actions">
          <button onClick={() => handleExport('translated')} className="btn-secondary">
            Export Word
          </button>
          <button onClick={() => handleExport('bilingual')} className="btn-secondary">
            Export Bilingual
          </button>
        </div>
      </div>

      <div className="segments-header">
        <div className="header-cell">English (Source)</div>
        <div className="header-cell">Kinyarwanda (Target)</div>
      </div>

      <div className="segments-list">
        {sections.map((section, sectionIndex) => {
          const untranslatedIds = getUntranslatedIds(section);
          const allSegmentsInSection = section.heading
            ? [section.heading, ...section.segments]
            : section.segments;

          const renderSegment = (segment: Segment) => (
            <div key={segment.id} className={`segment-row ${segment.approved ? 'approved' : ''}`}>
              <div className="segment-source">
                <span className="style-tag">{segment.style}</span>
                <p>{segment.source}</p>
              </div>
              <div className="segment-target">
                {editingId === segment.id ? (
                  <div className="edit-area">
                    <textarea
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                      rows={4}
                      autoFocus
                    />
                    <div className="edit-actions">
                      <button onClick={() => saveEdit(segment.id)} className="btn-small btn-primary">
                        Save
                      </button>
                      <button onClick={() => setEditingId(null)} className="btn-small">
                        Cancel
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="target-content">
                    <p className={segment.target ? '' : 'empty'}>
                      {segment.target || '[Not translated]'}
                    </p>
                    <div className="segment-actions">
                      {!segment.target && (
                        <button
                          onClick={() => translateMutation.mutate([segment.id])}
                          disabled={translateMutation.isPending}
                          className="btn-small btn-primary"
                        >
                          {translateMutation.isPending ? '...' : 'Translate'}
                        </button>
                      )}
                      <button onClick={() => startEdit(segment)} className="btn-small">
                        Edit
                      </button>
                      {segment.target && !segment.approved && (
                        <button onClick={() => approveSegment(segment)} className="btn-small btn-approve">
                          Approve
                        </button>
                      )}
                      {segment.approved && <span className="approved-badge">Approved</span>}
                    </div>
                  </div>
                )}
              </div>
            </div>
          );

          return (
            <div key={sectionIndex} className="section-group">
              {untranslatedIds.length > 0 && (
                <div className="section-header">
                  <button
                    onClick={() => translateMutation.mutate(untranslatedIds)}
                    disabled={translateMutation.isPending}
                    className="btn-section-translate"
                  >
                    {translateMutation.isPending ? 'Translating...' : `Translate Section (${untranslatedIds.length})`}
                  </button>
                </div>
              )}
              {allSegmentsInSection.map(renderSegment)}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function DocumentUploader({ onUpload }: { onUpload: (doc: TranslationDocument) => void }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.docx')) {
      alert('Please upload a Word document (.docx)');
      return;
    }
    setIsUploading(true);
    try {
      const doc = await uploadDocument(file);
      onUpload(doc);
    } catch (error) {
      alert('Error uploading document');
      console.error(error);
    }
    setIsUploading(false);
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, []);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback(() => {
    setIsDragging(false);
  }, []);

  return (
    <div
      className={`upload-area ${isDragging ? 'dragging' : ''}`}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
    >
      {isUploading ? (
        <p>Uploading...</p>
      ) : (
        <>
          <h2>Upload Word Document</h2>
          <p>Drag & drop a .docx file here, or click to select</p>
          <input
            type="file"
            accept=".docx"
            onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
            id="file-input"
          />
          <label htmlFor="file-input" className="btn-primary">
            Select File
          </label>
        </>
      )}
    </div>
  );
}

function DocumentList({ onSelect }: { onSelect: (id: string) => void }) {
  const { data: documents, isLoading } = useQuery({
    queryKey: ['documents'],
    queryFn: listDocuments,
  });

  if (isLoading) return <div className="loading">Loading...</div>;
  if (!documents || documents.length === 0) return null;

  return (
    <div className="document-list">
      <h3>Resume Previous Work</h3>
      <div className="document-cards">
        {documents.map((doc) => {
          const progress = Math.round((doc.translated_count / doc.segment_count) * 100);
          return (
            <div key={doc.id} className="document-card" onClick={() => onSelect(doc.id)}>
              <div className="doc-name">{doc.filename}</div>
              <div className="doc-progress">
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${progress}%` }} />
                </div>
                <span>{doc.translated_count}/{doc.segment_count} ({progress}%)</span>
              </div>
              <div className="doc-meta">
                {doc.approved_count > 0 && <span>{doc.approved_count} approved</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function AppContent() {
  const qc = useQueryClient();
  const [currentDocId, setCurrentDocId] = useState<string | null>(null);

  const handleUpload = (doc: TranslationDocument) => {
    setCurrentDocId(doc.id);
    qc.invalidateQueries({ queryKey: ['documents'] });
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>Translation Tool</h1>
        <span className="subtitle">English to Kinyarwanda</span>
        {currentDocId && (
          <button onClick={() => setCurrentDocId(null)} className="btn-back">
            Back to Documents
          </button>
        )}
      </header>

      <main>
        {currentDocId ? (
          <TranslationEditor documentId={currentDocId} />
        ) : (
          <>
            <DocumentUploader onUpload={handleUpload} />
            <DocumentList onSelect={setCurrentDocId} />
          </>
        )}
      </main>
    </div>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  );
}

export default App;
