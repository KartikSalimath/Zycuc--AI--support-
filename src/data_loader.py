"""
Data loading and validation module for Zycus AI Support Agent.
Provides robust loaders for customer accounts, support tickets,
and Markdown knowledge-base documents with comprehensive schema validation.
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ValidationError

from src.config import ACCOUNTS_PATH, TICKETS_PATH, KB_DIR


class DataLoaderError(Exception):
    """Base exception for data loading failures."""
    pass


class PrimaryContact(BaseModel):
    name: str = Field(..., description="Contact full name")
    email: str = Field(..., description="Contact email address")
    role: str = Field(default="Contact", description="Contact title or role")


class Account(BaseModel):
    account_id: str = Field(..., description="Account identifier (ACC-XXX)")
    company_name: str = Field(..., description="Company name")
    tier: str = Field(..., description="Subscription tier (Enterprise, Strategic, Growth, Standard)")
    industry: str = Field(..., description="Industry sector")
    contract_start_date: str = Field(..., description="Contract start date (YYYY-MM-DD)")
    renewal_date: str = Field(..., description="Contract renewal date (YYYY-MM-DD)")
    arr_usd: float = Field(..., description="Annual Recurring Revenue in USD")
    assigned_tam: str = Field(..., description="Technical Account Manager name")
    assigned_csm: str = Field(..., description="Customer Success Manager name")
    products_licensed: List[str] = Field(default_factory=list, description="List of licensed product modules")
    health_score: int = Field(..., description="Baseline health score 0-100")
    primary_contact: Optional[PrimaryContact] = Field(None, description="Primary customer contact")


class Ticket(BaseModel):
    ticket_id: str = Field(..., description="Ticket identifier (TCK-XXXX)")
    account_id: str = Field(..., description="Associated account identifier")
    created_at: str = Field(..., description="Creation ISO timestamp")
    updated_at: Optional[str] = Field(None, description="Last update ISO timestamp")
    subject: str = Field(..., description="Ticket subject line")
    body: str = Field(..., description="Ticket body / issue details")
    priority: str = Field(..., description="Urgency priority (P1, P2, P3, P4)")
    status: str = Field(..., description="Current status (Open, In Progress, Resolved, Closed, Escalated)")
    product_area: str = Field(..., description="Zycus product suite module")
    issue_category: str = Field(..., description="Taxonomy classification")
    assigned_team: str = Field(..., description="Assigned remediation team")
    tags: List[str] = Field(default_factory=list, description="Categorical tags")
    resolution_notes: Optional[str] = Field(None, description="Resolution notes if resolved")


class KnowledgeBaseDoc(BaseModel):
    doc_path: str = Field(..., description="Relative path of the document (e.g. products/cloudsync.md)")
    category: str = Field(..., description="Category / folder name (e.g. products, billing, troubleshooting)")
    title: str = Field(..., description="Extracted document title from first H1 header")
    content: str = Field(..., description="Full raw markdown content")
    sections: List[Dict[str, str]] = Field(default_factory=list, description="Parsed sub-sections with header and text")


def load_accounts(path: Optional[Path | str] = None) -> List[Dict[str, Any]]:
    """
    Load and validate enterprise customer accounts from accounts.json.
    Returns a list of dictionary records.
    """
    file_path = Path(path) if path else ACCOUNTS_PATH
    
    if not file_path.exists():
        raise DataLoaderError(f"Accounts file not found at: {file_path}")
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise DataLoaderError(f"Malformed JSON in accounts file ({file_path}): {e}") from e
    except Exception as e:
        raise DataLoaderError(f"Failed to read accounts file ({file_path}): {e}") from e
        
    if not isinstance(data, list):
        raise DataLoaderError(f"Accounts data must be a JSON list, got {type(data).__name__}")
        
    if len(data) == 0:
        raise DataLoaderError("Accounts dataset is empty.")
        
    # Validate each account schema
    validated_accounts = []
    for idx, item in enumerate(data):
        try:
            account_obj = Account(**item)
            validated_accounts.append(account_obj.model_dump())
        except ValidationError as e:
            raise DataLoaderError(f"Schema validation error in account at index {idx} ({item.get('account_id', 'unknown')}): {e}") from e
            
    return validated_accounts


def load_tickets(path: Optional[Path | str] = None) -> List[Dict[str, Any]]:
    """
    Load and validate support tickets from tickets.json.
    Returns a list of dictionary records.
    """
    file_path = Path(path) if path else TICKETS_PATH
    
    if not file_path.exists():
        raise DataLoaderError(f"Tickets file not found at: {file_path}")
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise DataLoaderError(f"Malformed JSON in tickets file ({file_path}): {e}") from e
    except Exception as e:
        raise DataLoaderError(f"Failed to read tickets file ({file_path}): {e}") from e
        
    if not isinstance(data, list):
        raise DataLoaderError(f"Tickets data must be a JSON list, got {type(data).__name__}")
        
    if len(data) == 0:
        raise DataLoaderError("Tickets dataset is empty.")
        
    # Validate each ticket schema
    validated_tickets = []
    for idx, item in enumerate(data):
        try:
            ticket_obj = Ticket(**item)
            validated_tickets.append(ticket_obj.model_dump())
        except ValidationError as e:
            raise DataLoaderError(f"Schema validation error in ticket at index {idx} ({item.get('ticket_id', 'unknown')}): {e}") from e
            
    return validated_tickets


def parse_markdown_sections(content: str) -> List[Dict[str, str]]:
    """
    Parse a Markdown file into logical sections demarcated by H2 (##) or H3 (###) headers.
    """
    lines = content.splitlines()
    sections: List[Dict[str, str]] = []
    current_header = "Introduction"
    current_lines: List[str] = []
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## ") or stripped.startswith("### "):
            if current_lines:
                sections.append({
                    "header": current_header,
                    "text": "\n".join(current_lines).strip()
                })
                current_lines = []
            current_header = stripped.lstrip("#").strip()
        else:
            current_lines.append(line)
            
    if current_lines:
        sections.append({
            "header": current_header,
            "text": "\n".join(current_lines).strip()
        })
        
    return sections


def load_knowledge_base(kb_dir: Optional[Path | str] = None) -> List[KnowledgeBaseDoc]:
    """
    Recursively scan and load all Markdown technical documents from knowledge-base/.
    Returns a list of structured KnowledgeBaseDoc objects.
    """
    root_dir = Path(kb_dir) if kb_dir else KB_DIR
    
    if not root_dir.exists() or not root_dir.is_dir():
        raise DataLoaderError(f"Knowledge base directory not found at: {root_dir}")
        
    kb_docs: List[KnowledgeBaseDoc] = []
    
    for root, _, files in os.walk(root_dir):
        for file in sorted(files):
            if file.endswith(".md"):
                full_path = Path(root) / file
                rel_path = full_path.relative_to(root_dir).as_posix()
                
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        raw_content = f.read()
                except Exception as e:
                    raise DataLoaderError(f"Failed to read KB document ({rel_path}): {e}") from e
                    
                # Extract Title from first H1 if present
                title = file.replace(".md", "").replace("-", " ").title()
                for line in raw_content.splitlines():
                    if line.strip().startswith("# "):
                        title = line.strip().lstrip("#").strip()
                        break
                        
                category = Path(rel_path).parent.as_posix()
                if category == ".":
                    category = "general"
                    
                sections = parse_markdown_sections(raw_content)
                
                doc = KnowledgeBaseDoc(
                    doc_path=rel_path,
                    category=category,
                    title=title,
                    content=raw_content,
                    sections=sections
                )
                kb_docs.append(doc)
                
    if not kb_docs:
        raise DataLoaderError(f"No Markdown (.md) documents found in knowledge base: {root_dir}")
        
    return kb_docs


def get_account_by_id(account_id: str, accounts: Optional[List[Dict[str, Any]]] = None) -> Optional[Dict[str, Any]]:
    """Lookup account details by account_id."""
    if accounts is None:
        accounts = load_accounts()
    clean_id = account_id.strip().upper()
    for acc in accounts:
        if acc.get("account_id", "").upper() == clean_id:
            return acc
    return None


def get_tickets_by_account_id(account_id: str, tickets: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Get all tickets associated with a given account_id."""
    if tickets is None:
        tickets = load_tickets()
    clean_id = account_id.strip().upper()
    return [t for t in tickets if t.get("account_id", "").upper() == clean_id]
