from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class Expert(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    title: str
    initials: str
    org_type: str = Field(default="Internal")
    location: str = Field(default="")
    availability: str = Field(default="Available")
    expertise: str = Field(default="")
    featured: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def expertise_list(self) -> list[str]:
        return [t.strip() for t in self.expertise.split(",") if t.strip()]


class AgendaItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    company: str = Field(default="")
    status: str = Field(default="Backlog")
    owner_initials: str = Field(default="")
    votes: int = Field(default=0)
    comments: int = Field(default=0)
    position: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)


BOARD_COLUMNS = ["Backlog", "Working", "Ready", "Scheduled"]
COLUMN_DOT = {
    "Backlog": "#9ca3af",
    "Working": "#2563eb",
    "Ready": "#f59e0b",
    "Scheduled": "#22c55e",
}
