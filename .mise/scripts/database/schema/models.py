"""Normalized schema representation models."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Column:
    name: str
    type: str
    length: Optional[int] = None
    nullable: bool = True
    default: Optional[str] = None
    default_expression: Optional[str] = None
    identity: bool = False


@dataclass(frozen=True)
class PrimaryKey:
    name: str
    columns: List[str]


@dataclass(frozen=True)
class UniqueConstraint:
    name: str
    columns: List[str]


@dataclass(frozen=True)
class Index:
    name: str
    columns: List[str]


@dataclass(frozen=True)
class Table:
    name: str
    schema: str = "public"
    columns: Dict[str, Column] = field(default_factory=dict)
    primary_key: Optional[PrimaryKey] = None
    unique_constraints: List[UniqueConstraint] = field(default_factory=list)
    indexes: List[Index] = field(default_factory=list)
