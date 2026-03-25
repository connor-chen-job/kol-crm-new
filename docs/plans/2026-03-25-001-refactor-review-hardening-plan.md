---
title: "refactor: Code review hardening — business logic, security, performance, cleanup"
type: refactor
status: completed
date: 2026-03-25
---

# Code Review Hardening — Business Logic, Security, Performance, Cleanup

## Overview

Comprehensive code quality pass addressing business logic gaps, security holes, performance issues, and dead code identified during full-system review. This is incremental hardening of an already-functioning system, not a rewrite.

## Problem Frame

The KOL CRM backend has multiple categories of issues:
1. **Security**: Region-based access control bypassed on collaboration/campaign detail endpoints; deactivated users can still authenticate; request schemas accept `str` where `UUID` required (500 instead of 422 on bad input)
2. **Business logic**: Campaign status can never change; collaboration status update silently ignored via PATCH; `collaboration_count`/`kol_name`/`campaign_name` fields are phantom (always 0/None); no duplicate collaboration prevention
3. **Performance/cleanup**: Duplicated admin.py vs users.py; unused schemas; dead code; platform enum mismatch producing 500s
4. **Data integrity**: `check_data_access` doesn't filter soft-deleted records; `authenticate_user` doesn't check `is_active`/`deleted_at`

## Requirements Trace

- R1. All detail/update/delete endpoints must enforce region-based access control (security parity with list endpoints)
- R2. `authenticate_user` must reject soft-deleted and deactivated users at login time
- R3. Campaign status must be changeable through a dedicated endpoint with transition validation
- R4. `CollaborationUpdate` via PATCH must not silently drop the `status` field — remove it from the schema or route through the status endpoint
- R5. Phantom response fields (`collaboration_count`, `kol_name`, `campaign_name`, `latest_metrics`) must be populated or removed
- R6. Request schemas must use `UUID` types for all ID fields to get proper 422 validation
- R7. `check_data_access` must filter `deleted_at`
- R8. Duplicate `(campaign_id, kol_id)` collaborations must be prevented
- R9. Remove duplicated `admin.py` — delegate to users router
- R10. Align Platform enum between schema and model (add missing values to model or remove from schema)
- R11. Remove unused schemas (`CrawlJobList`, `KOLListResponse`)
- R12. Fix `CollaborationUpdate` schema to remove `status` field (use dedicated status endpoint)

## Scope Boundaries

- Frontend changes are OUT OF SCOPE (frontend type mismatches are documented but not fixed here)
- New test coverage is OUT OF SCOPE for this plan (separate testing effort)
- Worker/Celery task fixes are OUT OF SCOPE
- No new features — only fixing existing broken contracts

## Context & Research

### Relevant Code and Patterns

- Region filtering pattern: `app/utils/permissions.py` — `region_filter()` and `check_data_access()`
- Service layer pattern: `app/services/kol_service.py` — `_KOL_UPDATABLE_FIELDS`, soft-delete, pagination
- Collaboration state machine: `app/services/collaboration_service.py` — `ALLOWED_TRANSITIONS`
- Dual-route pattern: `@router.get("")` + `@router.get("/", include_in_schema=False)` on all collection endpoints

### Institutional Learnings

No `docs/solutions/` exists yet. No prior learnings to reference.

## Key Technical Decisions

- **Remove `admin.py` rather than keep it**: The admin router is a full copy-paste of users.py with only PUT-vs-PATCH difference. Decision: add a PUT alias on the users router and register it under both `/users` and `/admin` prefixes in `router.py`. Rationale: eliminates 140 lines of duplicated code.
- **Add `status` to campaign updatable fields + transition validation**: Rather than a separate endpoint (which would require frontend changes), add `status` to `_CAMPAIGN_UPDATABLE_FIELDS` with validation in the service. Rationale: matches the existing PATCH pattern.
- **Populate phantom fields via hybrid properties or computed in service**: Use `@hybrid_property` for `collaboration_count` on Campaign model. For `kol_name`/`campaign_name` on Collaboration, populate in the service layer since the lazy-loaded relationships are available. Rationale: keeps ORM models as source of truth.
- **Platform enum alignment**: Add `facebook`, `twitch`, `bilibili`, `other` to the model `PlatformType` enum via Alembic migration. Rationale: the schema already accepts them, and removing from schema would break existing frontend code.

## Open Questions

### Resolved During Planning

- **Should `admin.py` be kept for backward compat?** No — the frontend's `/admin/users` paths will be served by registering the users router under both prefixes.
- **How to populate `collaboration_count`?** Use `column_property` with a correlated subquery count, or compute in the service. Decision: compute in service `get_campaigns` since it's already a custom query — avoids adding complexity to the ORM model.

### Deferred to Implementation

- Exact SQL for the correlated subquery populating `collaboration_count`
- Whether `latest_metrics` on `CampaignLinkResponse` should be a hybrid property or computed in the service

## Implementation Units

- [ ] **Unit 1: Fix authentication to reject deleted/deactivated users**

**Goal:** Prevent soft-deleted and deactivated users from obtaining new JWT tokens.

**Requirements:** R2

**Dependencies:** None

**Files:**
- Modify: `backend/app/services/auth_service.py`

**Approach:**
- Add `User.deleted_at.is_(None), User.is_active.is_(True)` to the `authenticate_user` query filter
- The existing timing-attack dummy hash should remain for the not-found case

**Patterns to follow:**
- Existing `get_current_active_user` in `deps.py` checks `is_active` — now enforce earlier at login

**Test scenarios:**
- Deactivated user (is_active=False) receives 401 on login
- Soft-deleted user (deleted_at set) receives 401 on login
- Active user still logs in normally

**Verification:**
- `POST /auth/login` with deactivated user credentials returns 401

---

- [ ] **Unit 2: Fix `check_data_access` to filter soft-deleted records**

**Goal:** Prevent access control from passing for soft-deleted records.

**Requirements:** R7

**Dependencies:** None

**Files:**
- Modify: `backend/app/utils/permissions.py`

**Approach:**
- Add `model.deleted_at.is_(None)` to the query in `check_data_access`
- Guard with `hasattr(model, 'deleted_at')` since not all models have soft-delete

**Patterns to follow:**
- Every service query already filters `deleted_at.is_(None)` — this makes the access check consistent

**Test scenarios:**
- Soft-deleted KOL accessed by ID returns 404 (not 200 or 403)
- Non-deleted KOL with correct region returns 200

**Verification:**
- `GET /kols/{deleted_kol_id}` returns 404

---

- [ ] **Unit 3: Add region access control to collaboration and campaign detail endpoints**

**Goal:** Enforce region-based isolation on all detail/update/delete endpoints that currently lack it.

**Requirements:** R1

**Dependencies:** Unit 2 (so check_data_access is correct first)

**Files:**
- Modify: `backend/app/api/collaborations.py`
- Modify: `backend/app/api/campaigns.py`

**Approach:**
- Collaborations: Add `check_data_access(db, Collaboration, collab_id, current_user)` to `get_collaboration`, `update_collaboration`, `transition_status`, `add_link`, `list_links`. Note: Collaboration doesn't have `region_id` directly — `check_data_access` needs to handle this. Option: check access via the KOL's region or add `region_id` to Collaboration. Decision: check via KOL relationship — add a `kol_id`-based check.
- Campaigns: `Campaign` also has no `region_id`. For campaigns, access control should be based on `created_by` user's region. Decision: add `current_user` param and check `created_by == current_user.id` for non-admins, or skip region check for campaigns (they are cross-region by nature). Given campaigns are managed by admin/regional_manager only (POST/PATCH restricted), and GET detail is informational — add role check instead of region check.

**Patterns to follow:**
- KOL endpoints use `check_data_access(db, KOL, kol_id, current_user)` pattern

**Test scenarios:**
- Non-admin user accessing collaboration for KOL in another region gets 403
- Admin can access any collaboration
- Campaign detail accessible to admin and regional_manager only

**Verification:**
- BD user in APAC cannot GET/PATCH collaboration assigned to EU KOL

---

- [ ] **Unit 4: Fix request schemas to use UUID types**

**Goal:** Ensure all ID fields in request schemas use `UUID` type for proper 422 validation on invalid input.

**Requirements:** R6

**Dependencies:** None

**Files:**
- Modify: `backend/app/schemas/collaboration.py`
- Modify: `backend/app/schemas/campaign.py`
- Modify: `backend/app/schemas/user.py`

**Approach:**
- `CollaborationCreate`: change `campaign_id`, `kol_id`, `assigned_bd` from `str` to `UUID`
- `CampaignLinkCreate`: change `collaboration_id` from `str` to `UUID`
- `UserCreate`/`UserUpdate`: change `region_id` from `str | None` to `UUID | None`
- `KOLFilter.region_id`: normalize from `str | UUID | None` to `UUID | None`
- `KOLCreate`/`KOLUpdate.region_id`: normalize to `UUID | None`

**Patterns to follow:**
- Response schemas already use `UUID` — match that pattern in request schemas

**Test scenarios:**
- `POST /collaborations` with `campaign_id: "not-a-uuid"` returns 422
- `POST /collaborations` with valid UUID string returns 201

**Verification:**
- Invalid UUID in any ID field returns 422 with clear error message

---

- [ ] **Unit 5: Add campaign status transition support**

**Goal:** Allow campaign status to be changed through the existing PATCH endpoint with transition validation.

**Requirements:** R3

**Dependencies:** None

**Files:**
- Modify: `backend/app/services/campaign_service.py`
- Modify: `backend/app/schemas/campaign.py`

**Approach:**
- Add `status` to `_CAMPAIGN_UPDATABLE_FIELDS`
- Add `ALLOWED_TRANSITIONS` dict for campaign status (draft→active, active→completed, completed→archived)
- Validate transitions in `update_campaign` — reject invalid transitions with 400
- Change `CampaignCreate.status` and `CampaignResponse.status` from `str` to `CampaignStatus` enum import

**Patterns to follow:**
- `collaboration_service.py` `ALLOWED_TRANSITIONS` pattern

**Test scenarios:**
- PATCH campaign from draft to active succeeds
- PATCH campaign from draft to completed returns 400 (must go through active)
- PATCH campaign with invalid status string returns 422

**Verification:**
- Campaign can progress through draft → active → completed → archived

---

- [ ] **Unit 6: Fix CollaborationUpdate to remove status field + populate phantom fields**

**Goal:** Remove silent data loss on status field; populate `kol_name`, `campaign_name`, `collaboration_count`.

**Requirements:** R4, R5, R12

**Dependencies:** Unit 5 (campaign status must work first)

**Files:**
- Modify: `backend/app/schemas/collaboration.py`
- Modify: `backend/app/services/collaboration_service.py`
- Modify: `backend/app/services/campaign_service.py`

**Approach:**
- Remove `status` from `CollaborationUpdate` schema (use dedicated `/status` endpoint)
- In `get_collaboration` and `list_collaborations` service functions, populate `kol_name` and `campaign_name` by accessing the lazy-loaded relationships or joining
- In `get_campaigns` / `list_campaigns`, compute `collaboration_count` with a subquery count
- For `latest_metrics` on `CampaignLinkResponse`, either remove the field or compute it — decision: remove it for now since no UI consumes it

**Patterns to follow:**
- The `generate_report` function in `campaign_service.py` already does joins to compute aggregated collaboration counts

**Test scenarios:**
- `GET /collaborations/{id}` returns non-null `kol_name` and `campaign_name`
- `GET /campaigns` returns correct `collaboration_count` per campaign
- `PATCH /collaborations/{id}` with `status` in body gets 422 (field not accepted)

**Verification:**
- Campaign list shows correct collaboration counts matching actual collaboration data

---

- [ ] **Unit 7: Prevent duplicate collaborations + align Platform enum**

**Goal:** Prevent same KOL being added to same campaign twice; align platform enums.

**Requirements:** R8, R10

**Dependencies:** None

**Files:**
- Modify: `backend/app/services/collaboration_service.py`
- Modify: `backend/app/models/kol.py`
- Create: `backend/alembic/versions/2026_03_25_0004-add_platform_enum_values.py`

**Approach:**
- In `create_collaboration`, check for existing `(campaign_id, kol_id)` pair before insert; return 409 Conflict if exists
- Add `facebook`, `twitch`, `bilibili`, `other` to model `PlatformType` enum
- Create Alembic migration to ALTER TYPE platform_type ADD VALUE for each new value

**Patterns to follow:**
- User email uniqueness check in `create_user` — same pattern: query + 409

**Test scenarios:**
- Creating same KOL+campaign collaboration twice returns 409
- Creating collaboration with different KOL+campaign succeeds
- `POST /kols/{id}/platforms` with platform `facebook` succeeds (no longer 500)

**Verification:**
- Duplicate collaboration attempt returns 409 with clear message

---

- [ ] **Unit 8: Remove duplicated admin.py + cleanup dead code**

**Goal:** Eliminate code duplication and unused schemas.

**Requirements:** R9, R11

**Dependencies:** Unit 4 (schemas cleaned up first)

**Files:**
- Delete: `backend/app/api/admin.py`
- Modify: `backend/app/api/users.py` — add PUT alias for update endpoint
- Modify: `backend/app/api/router.py` — register users router under both `/users` and `/admin` prefixes
- Modify: `backend/app/schemas/crawl_job.py` — remove `CrawlJobList`
- Modify: `backend/app/schemas/kol.py` — remove `KOLListResponse`
- Modify: `backend/app/schemas/campaign.py` — remove `CampaignLinkResponse.latest_metrics` field

**Approach:**
- Add `@router.put("/{user_id}", ...)` on `update_user` in users.py (alias for PATCH)
- In router.py: `router.include_router(users_router, prefix="/admin", tags=["admin"])`
- Delete `admin.py` entirely
- Remove unused schema classes

**Patterns to follow:**
- Dual route registration pattern already used for `""` / `"/"` — same idea for PUT/PATCH

**Test scenarios:**
- `PUT /admin/users/{id}` still works (now served by users router)
- `GET /admin/users` still works
- `DELETE /admin/users/{id}` still works
- No import errors from removed schemas

**Verification:**
- All admin endpoints return same responses as before
- No 404s or 500s on admin paths
- `git diff --stat` shows net reduction in lines

## System-Wide Impact

- **Interaction graph:** `check_data_access` is used by KOL, affiliate endpoints — the `deleted_at` filter addition affects all callers (positive: consistent behavior)
- **Error propagation:** UUID validation in schemas changes 500→422 for invalid IDs across all create endpoints
- **State lifecycle risks:** Campaign status transitions are new — no existing code depends on campaigns being permanently `draft`, but verify seed data campaigns can still be queried
- **API surface parity:** The `/admin/users` prefix becomes an alias, not a separate router — existing frontend code works unchanged
- **Integration coverage:** The auth fix (reject deactivated users) could affect any integration test that uses deactivated test users — verify test fixtures

## Risks & Dependencies

- **Platform enum migration**: Adding values to a PostgreSQL enum requires `ALTER TYPE ... ADD VALUE` which cannot run inside a transaction. The migration must use `op.execute()` outside the default transaction context. This is a known Alembic pattern but must be handled carefully.
- **`collaboration_count` computation**: Adding a subquery count to the campaigns list query may slow it down if there are many campaigns. Monitor query performance. Consider a materialized count column if scale demands it.
- **`check_data_access` model compatibility**: Not all models have `deleted_at` — the guard with `hasattr` is necessary to avoid AttributeError on Region model.

## Sources & References

- Related code: `app/utils/permissions.py`, `app/services/collaboration_service.py`, `app/services/campaign_service.py`
- Existing dual-route pattern in all API routers
- PostgreSQL ALTER TYPE documentation for enum modification
