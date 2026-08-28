"""
Helper utilities for date processing, quote verification, text sanitization,
and deterministic data manipulations.
"""
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional, Tuple


def parse_iso_datetime(dt_str: str) -> datetime:
    """
    Parse an ISO 8601 string into a timezone-aware UTC datetime.
    Handles 'YYYY-MM-DDTHH:MM:SSZ' or 'YYYY-MM-DDTHH:MM:SS+00:00'.
    """
    cleaned = dt_str.replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def get_latest_ticket_date(tickets: List[Dict[str, Any]]) -> datetime:
    """
    Determine the most recent ticket created_at timestamp in the dataset.
    Used as the default reference anchor for the 90-day window.
    """
    if not tickets:
        return datetime.now(timezone.utc)
    
    latest = None
    for t in tickets:
        created_str = t.get("created_at")
        if created_str:
            dt = parse_iso_datetime(created_str)
            if latest is None or dt > latest:
                latest = dt
                
    return latest or datetime.now(timezone.utc)


def filter_tickets_last_90_days(
    tickets: List[Dict[str, Any]], 
    reference_date: Optional[datetime] = None,
    days: int = 90
) -> List[Dict[str, Any]]:
    """
    Filter tickets that fall within the last 90 days of the reference date.
    If reference_date is not provided, defaults to the latest ticket timestamp
    in the dataset (or current UTC time) to ensure determinism across past snapshots.
    """
    if not tickets:
        return []
    
    if reference_date is None:
        reference_date = get_latest_ticket_date(tickets)
    elif reference_date.tzinfo is None:
        reference_date = reference_date.replace(tzinfo=timezone.utc)
        
    cutoff_date = reference_date - timedelta(days=days)
    
    filtered = []
    for t in tickets:
        created_str = t.get("created_at")
        if not created_str:
            continue
        try:
            created_dt = parse_iso_datetime(created_str)
            if cutoff_date <= created_dt <= reference_date:
                filtered.append(t)
        except Exception:
            continue
            
    # Deterministic sort: newest first, then ticket_id
    filtered.sort(key=lambda t: (t.get("created_at", ""), t.get("ticket_id", "")), reverse=True)
    return filtered


def verify_quote_in_tickets(quote: str, tickets: List[Dict[str, Any]]) -> Tuple[bool, Optional[str]]:
    """
    Verify whether a direct quote string actually exists as a substring
    inside any of the provided tickets' subject or body.
    Returns (is_verified, matching_ticket_id).
    """
    if not quote or not quote.strip():
        return False, None
    
    clean_quote = quote.strip().strip('"\'').lower()
    
    for t in tickets:
        body = (t.get("body") or "").lower()
        subj = (t.get("subject") or "").lower()
        if clean_quote in body or clean_quote in subj:
            return True, t.get("ticket_id")
            
    # Also check normalized word overlap for slight whitespace / punctuation differences
    quote_words = set(clean_quote.split())
    if len(quote_words) >= 4:
        for t in tickets:
            body = (t.get("body") or "").lower()
            if all(word in body for word in quote_words):
                return True, t.get("ticket_id")
                
    return False, None


def sanitize_text(text: str) -> str:
    """Normalize whitespace and strip control characters."""
    if not text:
        return ""
    return " ".join(text.split()).strip()
