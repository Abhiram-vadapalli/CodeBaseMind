
from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)

from sqlalchemy.dialects.postgresql import JSONB

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from backend.database.connection import Base

from uuid import uuid4


# ==========================================
# 1. Repository Model
# ==========================================

class Repository(Base):

    __tablename__ = "repositories"

    repository_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True
    )

    repository_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(20),
        default="zip"
    )

    github_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    branch: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    snapshot_commit: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True
    )

    git_history_available: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    snapshot_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    commits: Mapped[list["GitCommit"]] = relationship(
        back_populates="repository",
        cascade="all, delete-orphan"
    )

    decisions: Mapped[list["DevelopmentDecision"]] = relationship(
        back_populates="repository",
        cascade="all, delete-orphan"
    )


# ==========================================
# 2. Git Commit Model
# ==========================================

class GitCommit(Base):

    __tablename__ = "git_commits"

    __table_args__ = (
        UniqueConstraint(
            "repository_id",
            "commit_hash",
            name="uq_repository_commit"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    repository_id: Mapped[str] = mapped_column(
        ForeignKey(
            "repositories.repository_id",
            ondelete="CASCADE"
        ),
        index=True
    )

    commit_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    short_hash: Mapped[str] = mapped_column(
        String(12),
        nullable=False
    )

    author_name: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    message: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    commit_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        index=True
    )

    parent_commits: Mapped[list] = mapped_column(
        JSONB,
        default=list
    )

    total_changed_files: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    total_insertions: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    total_deletions: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    repository: Mapped["Repository"] = relationship(
        back_populates="commits"
    )

    file_changes: Mapped[list["CommitFileChange"]] = relationship(
        back_populates="commit",
        cascade="all, delete-orphan"
    )


# ==========================================
# 3. Commit File Change Model
# ==========================================

class CommitFileChange(Base):

    __tablename__ = "commit_file_changes"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    commit_id: Mapped[int] = mapped_column(
        ForeignKey(
            "git_commits.id",
            ondelete="CASCADE"
        ),
        index=True
    )

    file_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    old_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    new_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    change_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    insertions: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    deletions: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    commit: Mapped["GitCommit"] = relationship(
        back_populates="file_changes"
    )


# ==========================================
# 4. Development Decision Model
# ==========================================

class DevelopmentDecision(Base):

    __tablename__ = "development_decisions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    repository_id: Mapped[str] = mapped_column(
        ForeignKey(
            "repositories.repository_id",
            ondelete="CASCADE"
        ),
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    rationale: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    source_type: Mapped[str] = mapped_column(
        String(30),
        default="manual"
    )

    source_reference: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="proposed"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    repository: Mapped["Repository"] = relationship(
        back_populates="decisions"
    )
# ==========================================
# 5. User Model
# ==========================================

class User(Base):

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(320),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    avatar_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    email_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    last_login_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    oauth_accounts: Mapped[list["OAuthAccount"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    auth_tokens: Mapped[list["AuthToken"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )


# ==========================================
# 6. OAuth Account Model
# ==========================================

class OAuthAccount(Base):

    __tablename__ = "oauth_accounts"

    __table_args__ = (
        UniqueConstraint(
            "provider",
            "provider_user_id",
            name="uq_oauth_provider_identity"
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )

    provider: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    provider_user_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    provider_username: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="oauth_accounts"
    )


# ==========================================
# 7. Authentication Token Model
# ==========================================

class AuthToken(Base):

    __tablename__ = "auth_tokens"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        index=True,
        nullable=False
    )

    purpose: Mapped[str] = mapped_column(
        String(30),
        index=True,
        nullable=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    user: Mapped["User"] = relationship(
        back_populates="auth_tokens"
    )


# ==========================================
# 8. User Session Model
# ==========================================

class UserSession(Base):

    __tablename__ = "user_sessions"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False
    )

    refresh_token_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        index=True,
        nullable=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    last_used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    user: Mapped["User"] = relationship(
        back_populates="sessions"
    )