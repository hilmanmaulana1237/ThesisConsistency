from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ConsistencyStatus = Literal[
    "CONSISTENT",
    "NEEDS_REVIEW",
    "INCONSISTENT",
    "INSUFFICIENT_EVIDENCE",
]

SeverityLevel = Literal["HIGH", "MEDIUM", "LOW"]

RevisionTaskStatus = Literal["pending", "in_progress", "completed"]

CANONICAL_SECTIONS: tuple[str, ...] = (
    "judul",
    "abstrak",
    "latar_belakang",
    "identifikasi_masalah",
    "rumusan_masalah",
    "tujuan_penelitian",
    "batasan_masalah",
    "landasan_teori",
    "metodologi",
    "variabel_penelitian",
    "instrumen_penelitian",
    "pengumpulan_data",
    "analisis_data",
    "hasil_penelitian",
    "kesimpulan",
    "lainnya",
)


class ParsedSection(BaseModel):
    section_name: str
    heading: str
    chapter: str = ""
    content: str
    page_number: int | None = None
    section_order: int = 0


class ParsedDocument(BaseModel):
    filename: str
    file_type: Literal["pdf", "docx"]
    full_text: str
    page_count: int | None = None
    is_scanned: bool = False
    parse_warning: str | None = None
    sections: list[ParsedSection] = Field(default_factory=list)


class ResearchProfile(BaseModel):
    research_title: str | None = None
    research_topic: str | None = None
    research_object: str | None = None
    research_scope: str | None = None
    background: str | None = None
    research_gap: str | None = None
    problem_identification: list[str] = Field(default_factory=list)
    research_questions: list[str] = Field(default_factory=list)
    research_objectives: list[str] = Field(default_factory=list)
    research_boundaries: list[str] = Field(default_factory=list)
    theoretical_concepts: list[str] = Field(default_factory=list)
    research_approach: str | None = None
    research_method: str | None = None
    data_sources: list[str] = Field(default_factory=list)
    population: str | None = None
    sample: str | None = None
    sampling_technique: str | None = None
    data_collection_techniques: list[str] = Field(default_factory=list)
    research_instruments: list[str] = Field(default_factory=list)
    data_analysis_techniques: list[str] = Field(default_factory=list)
    research_variables: list[str] = Field(default_factory=list)
    expected_results: list[str] = Field(default_factory=list)
    research_results: list[str] = Field(default_factory=list)
    conclusions: list[str] = Field(default_factory=list)


class SectionEvidence(BaseModel):
    name: str
    location: str = ""
    evidence: str = ""


class ConsistencyFinding(BaseModel):
    finding_id: str
    category: str
    status: ConsistencyStatus
    severity: SeverityLevel
    title: str
    section_a: SectionEvidence
    section_b: SectionEvidence
    explanation: str
    recommendation: str
    needs_user_confirmation: bool = False


class EvidenceValidationResult(BaseModel):
    is_valid: bool
    has_section_a_evidence: bool
    has_section_b_evidence: bool
    adjusted_status: ConsistencyStatus
    validation_note: str


class RevisionTaskDraft(BaseModel):
    task_title: str
    task_description: str


class RevisionTaskPlan(BaseModel):
    tasks: list[RevisionTaskDraft] = Field(default_factory=list)


class ConsistencyFindingList(BaseModel):
    findings: list[ConsistencyFinding] = Field(default_factory=list)


class FindingRevisionGroup(BaseModel):
    finding_id: str
    tasks: list[RevisionTaskDraft] = Field(default_factory=list)


class BatchRevisionPlan(BaseModel):
    groups: list[FindingRevisionGroup] = Field(default_factory=list)


class ConsistencyCheckSpec(BaseModel):
    check_id: str
    category: str
    section_a_key: str
    section_a_label: str
    section_b_key: str
    section_b_label: str
    question: str
    requires_results_chapter: bool = False


class AssistantCitation(BaseModel):
    chapter: str = ""
    section: str = ""
    page_number: int | None = None
    quote: str = ""


class AssistantChatResponse(BaseModel):
    answer: str
    citations: list[AssistantCitation] = Field(default_factory=list)
    used_tools: list[str] = Field(default_factory=list)
    insufficient_info: bool = False
