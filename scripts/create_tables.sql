CREATE DATABASE IF NOT EXISTS opspulse;

CREATE TABLE IF NOT EXISTS opspulse.tickets
(
    ticket_id String,
    created_at DateTime,
    resolved_at Nullable(DateTime),
    customer_tier String,
    issue_type String,
    status String,
    priority String,
    owner_team String,
    assigned_engineer String,
    sla_deadline DateTime,
    escalated UInt8,
    reopened UInt8,
    source String,
    customer_name String,
    arr_at_risk Float64,
    region String,
    approval_blocked UInt8
)
ENGINE = MergeTree
ORDER BY (owner_team, created_at, ticket_id);

CREATE TABLE IF NOT EXISTS opspulse.incidents
(
    incident_id String,
    started_at DateTime,
    resolved_at Nullable(DateTime),
    severity String,
    service String,
    owner_team String,
    root_cause String,
    related_deployment_id Nullable(String),
    customer_impact UInt8
)
ENGINE = MergeTree
ORDER BY (owner_team, started_at, incident_id);

CREATE TABLE IF NOT EXISTS opspulse.deployments
(
    deployment_id String,
    deployed_at DateTime,
    service String,
    owner_team String,
    version String,
    day_of_week String,
    status String
)
ENGINE = MergeTree
ORDER BY (owner_team, deployed_at, deployment_id);

CREATE TABLE IF NOT EXISTS opspulse.approvals
(
    approval_id String,
    requested_at DateTime,
    approved_at Nullable(DateTime),
    request_type String,
    requester_team String,
    approver_team String,
    status String,
    linked_ticket_id Nullable(String),
    customer_name String,
    arr_blocked Float64
)
ENGINE = MergeTree
ORDER BY (approver_team, requested_at, approval_id);

CREATE TABLE IF NOT EXISTS opspulse.customers
(
    customer_name String,
    customer_tier String,
    region String,
    arr Float64,
    industry String,
    health_score UInt8,
    account_owner String
)
ENGINE = MergeTree
ORDER BY (customer_tier, customer_name);

CREATE TABLE IF NOT EXISTS opspulse.team_capacity
(
    owner_team String,
    engineers_available UInt16,
    weekly_capacity_hours UInt16,
    current_oncall String,
    region String
)
ENGINE = MergeTree
ORDER BY owner_team;
