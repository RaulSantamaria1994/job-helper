"""Catálogo y fábrica de errores de dominio."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class Kind(StrEnum):
    VALIDATION = "VALIDATION"
    NOT_FOUND = "NOT_FOUND"
    CONFLICT = "CONFLICT"


class ReasonSpec(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Kind
    message: str


REASONS: dict[str, ReasonSpec] = {
    "weights_sum": ReasonSpec(
        kind=Kind.VALIDATION,
        message="Los pesos de la rúbrica no suman 100.",
    ),
    "not_digits": ReasonSpec(
        kind=Kind.VALIDATION,
        message="El identificador de LinkedIn solo admite dígitos.",
    ),
}


class DomainError(Exception):
    def __init__(
        self,
        *,
        kind: Kind,
        code: str,
        message: str,
        entity: str,
        field: str,
        cause: BaseException | None = None,
    ) -> None:
        super().__init__(message)
        self.kind = kind
        self.code = code
        self.message = message
        self.entity = entity
        self.field = field
        self.cause = cause
        if cause is not None:
            self.__cause__ = cause


def domain_error(
    label: str,
    reason: str,
    *,
    cause: BaseException | None = None,
) -> DomainError:
    spec = REASONS[reason]
    entity, _, field = label.partition(".")
    return DomainError(
        kind=spec.kind,
        code=f"{label}.{reason}",
        message=spec.message,
        entity=entity,
        field=field,
        cause=cause,
    )


def fail(label: str, reason: str, *, cause: BaseException | None = None) -> None:
    raise domain_error(label, reason, cause=cause)
