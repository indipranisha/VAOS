"""Typed responses for the recent compact and storage API contracts."""
from typing import Any, Literal
from pydantic import BaseModel

class SampleMetadata(BaseModel):
    id: int
    created_at: str
    suggested_label: str
    confirmed_label: str | None
    review_label: str
    review_state: str
    bbox: str
    confidence: float
    source_time_seconds: float | None

class SampleListResponse(BaseModel):
    samples: list[SampleMetadata]
    total: int
    limit: int
    offset: int
    has_more: bool
    review_state: str
    label: str
    after: str | None
    before: str | None

class ReadinessScore(BaseModel):
    score: int
    level: str
    reviewed_samples: int
    class_count: int
    class_balance: float | None
    scope: Literal['confirmed_camera_samples']
    formula_version: int

class ClassCount(BaseModel):
    label: str
    count: int

class ModelValidation(BaseModel):
    installed: bool
    map50_95: float | None
    dataset_source: str | None
    dataset_id: str | None
    run_id: str | None
    trained_at: str | None
    scope: Literal['installed_model_training_run']

class ReadinessResponse(BaseModel):
    sample_readiness: ReadinessScore
    confirmed_class_counts: list[ClassCount]
    installed_model_validation: ModelValidation
    training_metrics_endpoint: str

class TrainingStatusResponse(BaseModel):
    training: dict[str,Any]
    updated_at: str

class HostTelemetryResponse(BaseModel):
    system_metrics: dict[str,Any]
    updated_at: str
    scope: str
    limitations: str

class OperationPolicy(BaseModel):
    method: str
    path: str
    group: str
    policy_allows: bool
    requires_human_approval: bool
    sensitive_read: bool
    sensitive_action: bool
    deletion: bool

class CapabilitiesResponse(BaseModel):
    running_version: str
    features: dict[str,list[OperationPolicy]]
    effective_groups: list[str]
    identity_kind: str
    read_only: bool
    note: str

class StorageSnapshot(BaseModel):
    used_bytes: int
    roots: list[str]
    sample_limit: int
    sample_count: int
    budget_bytes: int
    budget_configured: bool
    free_bytes: int
    maximum_budget_bytes: int
    estimated_bytes_per_sample: int
    estimated_total_bytes: int
    budget_reached: bool
    volume: str

class StorageSavedResponse(BaseModel):
    settings: StorageSnapshot
    message: str

class SampleRangePreviewResponse(BaseModel):
    sample_count: int
    image_bytes: int
    review_states: dict[str,int]
    selection_hash: str
    estimated_database_bytes: int
    after: str
    before: str
    preview_token: str
    expires_at: int
    disk_space_note: str
    training_active: bool
    operation_active: bool

class ExternalVolume(BaseModel):
    id: str
    name: str
    mountpoint: str
    device_id: int
    free_bytes: int

class ExternalVolumesResponse(BaseModel):
    volumes: list[ExternalVolume]

class SampleStorageStartedResponse(BaseModel):
    job_id: str
    status: Literal['queued']
    message: str

class SampleStorageJobResponse(BaseModel):
    id: str
    status: Literal['queued','running','complete','copy_only','failed']
    action: Literal['delete','transfer']
    sample_count: int
    created_at: str
    message: str | None = None
    removed_samples: int | None = None
    archive_path: str | None = None
    archive_verified: bool | None = None
    phase: str | None = None
    processed_samples: int | None = None
    total_samples: int | None = None
    finished_at: str | None = None
