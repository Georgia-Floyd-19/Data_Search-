from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class ValidationRequest(BaseModel):
    sql: str
    allowed_tables: List[str] = []
    allowed_columns: Dict[str, List[str]] = {}


class ValidationResponse(BaseModel):
    valid: bool
    errors: List[str] = []
    max_rows: int = 1000
    max_result_size_mb: int = 10


class ExecutionRequest(BaseModel):
    sql: str
    allowed_tables: List[str] = []
    allowed_columns: Dict[str, List[str]] = {}
    max_rows: Optional[int] = None


class ExecutionResponse(BaseModel):
    success: bool
    errors: List[str] = []
    data: List[Dict[str, Any]] = []
    row_count: int = 0
    execution_time_ms: int = 0
    sql_executed: Optional[str] = None


class AuditLogEntry(BaseModel):
    operation: str
    sql: str
    errors: List[str] = []
    error: Optional[str] = None
    row_count: int = 0
    execution_time_ms: int = 0
    timestamp: float