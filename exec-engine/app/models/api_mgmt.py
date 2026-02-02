from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict
from sqlalchemy import String, Integer, ForeignKey, JSON, Enum as SQLEnum, Text, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class HttpMethod(str, Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"
    PATCH = "PATCH"

class ApiStatus(str, Enum):
    DEVELOPING = "developing"
    TESTING = "testing"
    RELEASED = "released"
    DEPRECATED = "deprecated"

class Folder(Base):
    """目录树模型：支持父子级嵌套"""
    __tablename__ = "api_folders"

    id: Mapped[int] = mapped_column(primary_key=True)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("api_folders.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(100))
    sort: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 树形关系
    children: Mapped[List["Folder"]] = relationship("Folder", backref="parent", remote_side=[id])
    interfaces: Mapped[List["Interface"]] = relationship("Interface", back_populates="folder")

class Interface(Base):
    """接口核心模型"""
    __tablename__ = "api_interfaces"

    id: Mapped[int] = mapped_column(primary_key=True)
    folder_id: Mapped[Optional[int]] = mapped_column(ForeignKey("api_folders.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255))
    method: Mapped[HttpMethod] = mapped_column(SQLEnum(HttpMethod))
    path: Mapped[str] = mapped_column(String(512))
    status: Mapped[ApiStatus] = mapped_column(SQLEnum(ApiStatus), default=ApiStatus.DEVELOPING)
    owner: Mapped[str] = mapped_column(String(100))
    
    query_params: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    header_params: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    body_definition: Mapped[Optional[Dict]] = mapped_column(JSON)
    post_operations: Mapped[Optional[List[Dict]]] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    folder: Mapped["Folder"] = relationship("Folder", back_populates="interfaces")
    test_cases: Mapped[List["TestCase"]] = relationship("TestCase", back_populates="interface")

class TestCase(Base):
    """接口用例模型"""
    __tablename__ = "api_test_cases"

    id: Mapped[int] = mapped_column(primary_key=True)
    interface_id: Mapped[int] = mapped_column(ForeignKey("api_interfaces.id"))
    name: Mapped[str] = mapped_column(String(255))
    
    # 用例特定的参数覆盖
    query_params: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    header_params: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    body_definition: Mapped[Optional[Dict]] = mapped_column(JSON)
    
    # 断言规则
    assertions: Mapped[Optional[List[Dict]]] = mapped_column(JSON) # e.g. [{"type": "status_code", "value": 200}]
    post_operations: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    case_type: Mapped[str] = mapped_column(String(20), default="test") # "test" or "debug"
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    interface: Mapped["Interface"] = relationship("Interface", back_populates="test_cases")

class Environment(Base):
    """环境管理模型"""
    __tablename__ = "api_environments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    base_url: Mapped[str] = mapped_column(String(255))
    
    # 新增字段以匹配图片需求
    # 前置 URL 列表，格式: [{"module": "默认模块", "service": "默认服务", "url": "..."}]
    urls: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    # 环境变量列表，格式: [{"name": "iccid", "remote_value": "...", "local_value": "...", "is_synced": true}]
    variables: Mapped[Optional[List[Dict]]] = mapped_column(JSON)
    
    global_config: Mapped[Dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(default=True)
