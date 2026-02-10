import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

export type Segment = {
  id: string;
  index: number;
  source: string;
  target: string;
  style: string;
  approved: boolean;
};

export type TranslationDocument = {
  id: string;
  filename: string;
  segments: Segment[];
};

export type DocumentSummary = {
  id: string;
  filename: string;
  segment_count: number;
  translated_count: number;
  approved_count: number;
  updated_at: string;
};

const api = axios.create({
  baseURL: API_BASE,
});

export const uploadDocument = async (file: File): Promise<TranslationDocument> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/documents/upload', formData);
  return response.data;
};

export const getDocument = async (documentId: string): Promise<TranslationDocument> => {
  const response = await api.get(`/documents/${documentId}`);
  return response.data;
};

export const listDocuments = async (): Promise<DocumentSummary[]> => {
  const response = await api.get('/documents/');
  return response.data;
};

export const translateSegments = async (documentId: string, segmentIds: string[]): Promise<void> => {
  await api.post(`/documents/${documentId}/translate`, {
    document_id: documentId,
    segment_ids: segmentIds.length > 0 ? segmentIds : undefined
  });
};

export const updateSegment = async (
  documentId: string,
  segmentId: string,
  target: string,
  approved: boolean
): Promise<void> => {
  await api.patch(`/documents/${documentId}/segments/${segmentId}`, {
    target,
    approved,
  });
};

export const exportDocument = async (
  documentId: string,
  format: 'translated' | 'bilingual'
): Promise<Blob> => {
  const response = await api.post(
    `/documents/${documentId}/export`,
    { document_id: documentId, format },
    { responseType: 'blob' }
  );
  return response.data;
};
