-- Hermes Startup OS Lightweight CRM Schema
-- Source of truth for leads, interactions, approval-gated outreach drafts, and proposals.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    contact_name TEXT DEFAULT '',
    role TEXT DEFAULT '',
    email TEXT DEFAULT '',
    website TEXT DEFAULT '',
    lead_source TEXT DEFAULT '',
    icp_score INTEGER DEFAULT 0 CHECK (icp_score BETWEEN 0 AND 100),
    qualification_status TEXT DEFAULT 'UNQUALIFIED'
        CHECK (qualification_status IN ('UNQUALIFIED', 'QUALIFIED', 'DISQUALIFIED', 'NURTURE')),
    stage TEXT DEFAULT 'NEW'
        CHECK (stage IN ('NEW', 'RESEARCHED', 'DRAFTED', 'AWAITING_APPROVAL', 'CONTACTED', 'REPLIED', 'QUALIFIED_OPPORTUNITY', 'PROPOSAL_SENT', 'WON', 'LOST')),
    deal_value_php REAL DEFAULT 0,
    deal_value_usd REAL DEFAULT 0,
    probability REAL DEFAULT 0 CHECK (probability BETWEEN 0 AND 1),
    closed_revenue_php REAL DEFAULT 0,
    next_followup_date TEXT DEFAULT '',
    evidence_url TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS interactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER NOT NULL,
    channel TEXT NOT NULL,
    direction TEXT NOT NULL CHECK (direction IN ('INBOUND', 'OUTBOUND', 'INTERNAL')),
    summary TEXT NOT NULL,
    occurred_at TEXT NOT NULL,
    FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS outreach_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER NOT NULL,
    sequence_step INTEGER NOT NULL DEFAULT 1,
    channel TEXT NOT NULL DEFAULT 'email',
    subject TEXT DEFAULT '',
    body TEXT NOT NULL,
    approval_status TEXT NOT NULL DEFAULT 'PENDING_HUMAN_APPROVAL'
        CHECK (approval_status IN ('PENDING_HUMAN_APPROVAL', 'APPROVED_MANUAL_SEND', 'SENT_BY_FOUNDER', 'REJECTED')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS proposals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    pricing_summary TEXT NOT NULL,
    file_path TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'DRAFT'
        CHECK (status IN ('DRAFT', 'READY_FOR_REVIEW', 'SENT', 'ACCEPTED', 'DECLINED')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
);
