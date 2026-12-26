export type ConsistencyStatus =
  "CONSISTENT" | "NEEDS_REVIEW" | "INCONSISTENT" | "INSUFFICIENT_EVIDENCE";

export type SeverityLevel = "HIGH" | "MEDIUM" | "LOW";
export type RevisionStatus = "pending" | "in_progress" | "completed";

export interface DocumentSummary {
  id: string;
  filename: string;
  file_type: string;
  version: number;
  page_count: number | null;
  is_scanned: boolean;
  uploaded_at: string;
  latest_analysis_id: string | null;
  latest_analysis_status: string | null;
}

export interface ProjectItem {
  id: string;
  title: string;
  description: string;
  created_at: string;
  documents: DocumentSummary[];
}

export interface DashboardSummary {
  project_count: number;
  document_count: number;
  open_revisions: number;
  total_revisions: number;
  latest_run: {
    analysis_id: string;
    document_id: string;
    filename: string;
    project_id: string;
    project_title: string;
    model_name: string;
    status: string;
    created_at: string;
    completed_at: string | null;
    finding_counts: Record<ConsistencyStatus, number>;
    total_findings: number;
  } | null;
}

export interface SectionItem {
  id: string;
  section_name: string;
  heading: string;
  chapter: string;
  content: string;
  page_number: number | null;
  section_order: number;
}

export interface ResearchProfile {
  research_title: string | null;
  research_topic: string | null;
  research_object: string | null;
  research_scope: string | null;
  background: string | null;
  research_gap: string | null;
  problem_identification: string[];
  research_questions: string[];
  research_objectives: string[];
  research_boundaries: string[];
  theoretical_concepts: string[];
  research_approach: string | null;
  research_method: string | null;
  data_sources: string[];
  population: string | null;
  sample: string | null;
  sampling_technique: string | null;
  data_collection_techniques: string[];
  research_instruments: string[];
  data_analysis_techniques: string[];
  research_variables: string[];
  expected_results: string[];
  research_results: string[];
  conclusions: string[];
}

export interface DocumentDetail {
  id: string;
  project_id: string;
  project_title: string;
  filename: string;
  file_type: string;
  version: number;
  page_count: number | null;
  is_scanned: boolean;
  parse_warning: string | null;
  uploaded_at: string;
  research_profile: ResearchProfile | null;
  sections: SectionItem[];
  canonical_sections: string[];
}

export interface FindingItem {
  id?: string;
  analysis_id?: string;
  finding_id: string;
  finding_code?: string;
  category: string;
  status: ConsistencyStatus;
  severity: SeverityLevel;
  title: string;
  section_a: { name: string; location: string; evidence: string };
  section_b: { name: string; location: string; evidence: string };
  explanation: string;
  recommendation: string;
  needs_user_confirmation: boolean;
  created_at?: string;
}

export interface ConsistencyReportPayload {
  report_title: string;
  project: { title: string };
  document: { filename: string; version: number };
  analysis: { analysis_id: string; model_name: string; analyzed_at: string };
  summary: { total_findings: number; status_counts: Record<ConsistencyStatus, number> };
  findings: FindingItem[];
}

export interface RevisionTaskItem {
  id: string;
  finding_id: string;
  finding_code: string;
  finding_title: string;
  finding_severity: SeverityLevel;
  task_title: string;
  task_description: string;
  status: RevisionStatus;
  created_at: string;
  updated_at: string;
}

export interface DemoOption {
  key: string;
  label: string;
  filename: string;
  description: string;
  available: boolean;
}

export interface AssistantCitation {
  chapter: string;
  section: string;
  page_number: number | null;
  quote: string;
}

export interface AssistantResponse {
  answer: string;
  citations: AssistantCitation[];
  used_tools: string[];
  insufficient_info: boolean;
}

const ACTIVE_DOC_KEY = "thesis-consistency-active-doc";

export function getStoredSelection(): { projectId: string; documentId: string } {
  if (typeof window === "undefined") return { projectId: "", documentId: "" };
  try {
    const raw = localStorage.getItem(ACTIVE_DOC_KEY);
    if (!raw) return { projectId: "", documentId: "" };
    const parsed = JSON.parse(raw) as { projectId?: string; documentId?: string };
    return {
      projectId: parsed.projectId ?? "",
      documentId: parsed.documentId ?? "",
    };
  } catch {
    return { projectId: "", documentId: "" };
  }
}

export function saveStoredSelection(projectId: string, documentId: string) {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(ACTIVE_DOC_KEY, JSON.stringify({ projectId, documentId }));
  } catch {
    /* ignore */
  }
}

async function apiFetch<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  const data = (await res.json().catch(() => null)) as { detail?: string } | T | null;
  if (!res.ok) {
    const msg =
      data && typeof data === "object" && "detail" in data && typeof data.detail === "string"
        ? data.detail
        : `Permintaan gagal (${res.status})`;
    throw new Error(msg);
  }
  return data as T;
}

export function fetchDashboard(): Promise<DashboardSummary> {
  return apiFetch<DashboardSummary>("/api/dashboard");
}

export function fetchProjects(): Promise<{ projects: ProjectItem[] }> {
  return apiFetch<{ projects: ProjectItem[] }>("/api/projects");
}

export function createProject(
  title: string,
  description: string,
): Promise<{ project: ProjectItem }> {
  return apiFetch<{ project: ProjectItem }>("/api/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, description }),
  });
}

export function deleteProject(projectId: string): Promise<{ deleted: boolean }> {
  return apiFetch<{ deleted: boolean }>(`/api/projects/${encodeURIComponent(projectId)}`, {
    method: "DELETE",
  });
}

export function fetchDemos(): Promise<{ demos: DemoOption[] }> {
  return apiFetch<{ demos: DemoOption[] }>("/api/demos");
}

export async function uploadThesisFile(projectId: string, file: File) {
  const form = new FormData();
  form.append("project_id", projectId);
  form.append("extract_profile", "true");
  form.append("file", file);
  return apiFetch<{
    document_id: string;
    project_id: string;
    filename: string;
    is_scanned: boolean;
    parse_warning: string | null;
    sections: SectionItem[];
    research_profile: ResearchProfile | null;
    profile_error: string | null;
  }>("/api/documents/upload", {
    method: "POST",
    body: form,
  });
}

export function loadDemoThesis(projectId: string, demoKey: string) {
  return apiFetch<{
    document_id: string;
    project_id: string;
    filename: string;
    is_scanned: boolean;
    parse_warning: string | null;
    sections: SectionItem[];
    research_profile: ResearchProfile | null;
    profile_error: string | null;
  }>("/api/documents/demo", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ project_id: projectId, demo_key: demoKey }),
  });
}

export function fetchDocumentDetail(documentId: string): Promise<DocumentDetail> {
  return apiFetch<DocumentDetail>(`/api/documents/${encodeURIComponent(documentId)}`);
}

export function updateSectionMapping(sectionId: string, sectionName: string) {
  return apiFetch<{ id: string; section_name: string; heading: string }>(
    `/api/sections/${encodeURIComponent(sectionId)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ section_name: sectionName }),
    },
  );
}

export function runDocumentAnalysis(documentId: string) {
  return apiFetch<{
    analysis_id: string;
    document_id: string;
    execution_status: string;
    findings: FindingItem[];
    step_logs: string[];
  }>(`/api/documents/${encodeURIComponent(documentId)}/analyze`, {
    method: "POST",
  });
}

export function fetchLatestReport(
  documentId?: string,
): Promise<{ report: ConsistencyReportPayload | null }> {
  const qs = documentId ? `?document_id=${encodeURIComponent(documentId)}` : "";
  return apiFetch<{ report: ConsistencyReportPayload | null }>(`/api/reports/latest${qs}`);
}

export function fetchReportById(analysisId: string): Promise<{ report: ConsistencyReportPayload }> {
  return apiFetch<{ report: ConsistencyReportPayload }>(
    `/api/reports/${encodeURIComponent(analysisId)}`,
  );
}

export function fetchRevisions(projectId?: string): Promise<{ tasks: RevisionTaskItem[] }> {
  const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
  return apiFetch<{ tasks: RevisionTaskItem[] }>(`/api/revisions${qs}`);
}

export function updateRevisionStatus(taskId: string, status: RevisionStatus) {
  return apiFetch<{ id: string; status: RevisionStatus }>(
    `/api/revisions/${encodeURIComponent(taskId)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    },
  );
}

export function deleteRevisionTask(taskId: string) {
  return apiFetch<{ deleted: boolean }>(`/api/revisions/${encodeURIComponent(taskId)}`, {
    method: "DELETE",
  });
}

export function sendAssistantChat(payload: {
  project_id: string;
  document_id: string;
  question: string;
  history: Array<{ role: string; content: string }>;
}): Promise<AssistantResponse> {
  return apiFetch<AssistantResponse>("/api/assistant/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
