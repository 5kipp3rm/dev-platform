"""Normalized schema representation models."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Column:
    name: str
    type: str
    length: int | None = None
    nullable: bool = True
    default: str | None = None
    default_expression: str | None = None
    identity: bool = False


@dataclass(frozen=True)
class PrimaryKey:
    name: str
    columns: list[str]


@dataclass(frozen=True)
class UniqueConstraint:
    name: str
    columns: list[str]


@dataclass(frozen=True)
class Index:
    name: str
    columns: list[str]


@dataclass(frozen=True)
class Table:
    name: str
    schema: str = "public"
    columns: dict[str, Column] = field(default_factory=dict)
    primary_key: PrimaryKey | None = None
    unique_constraints: list[UniqueConstraint] = field(default_factory=list)
    indexes: list[Index] = field(default_factory=list)
