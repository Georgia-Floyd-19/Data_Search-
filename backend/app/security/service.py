from typing import Any, Dict, List

from fastapi import Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.core.database import engine as internal_engine
from app.security.executor import QueryExecutor
from app.security.schemas import (
    ExecutionRequest,
    ExecutionResponse,
    ValidationRequest,
    ValidationResponse,
)
from app.security.validator import SQLValidator

validator = SQLValidator()
executor = QueryExecutor(engine=internal_engine, validator=validator)


def validate_sql(request: ValidationRequest) -> ValidationResponse:
    result = validator.validate(
        request.sql, request.allowed_tables, request.allowed_columns
    )
    return ValidationResponse(**result)


def execute_sql(request: ExecutionRequest, db: Session = Depends(get_db)) -> ExecutionResponse:
    result = executor.execute(
        sql=request.sql,
        allowed_tables=request.allowed_tables,
        allowed_columns=request.allowed_columns,
        max_rows=request.max_rows,
    )
    return ExecutionResponse(**result)