#!/usr/bin/env python3
"""Pre-send copy guardrail for FigureQuick outreach (permanent lock, Nov 30, 2026).

Every automated sender (Job 2 Paced Sender, Job 3 Reply Monitor, Job 4 Paid
Fulfillment) MUST render outbound email through this module — never inline
template strings, never kit-markdown parsing, never LLM-drafted copy.

Rules enforced before ANY send:
  1. outreach/templates.json SHA-256 matches LOCKED_SHA256 (the file is chmod 444).
  2. The rendered subject/body contain 0 unresolved {{...}} tokens.
  3. Every substituted variable is present and non-empty.
  4. For preview-bearing templates (A-H): the prospect row must have
     Brand_Hex_Verified == TRUE and Preview_Visual_Verified == PASS.
Any failure raises CopyGuardError -> the caller MUST hard-block the send and
log an alert. Nothing in this module sends email.
"""
import hashlib, json, os, re, stat

TEMPLATES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates.json")
# Locked hash of outreach/templates.json (chmod 444), built Nov 30, 2026 from
# outreach/embed-outreach-kit.md Templates A-L verbatim. Change ONLY on Jacob's
# explicit order to change copy — rebuild via build_templates_json.py and update
# this constant in the same change.
LOCKED_SHA256 = "5dbfd4d4bc27f54420a267922c8c742de1ad9bf84bf48e10ff6ee8e7e3fa41a1"

PREVIEW_TEMPLATES = set("ABCDEFGH")
TOKEN_RE = re.compile(r"\{\{([A-Z_]+)\}\}")

class CopyGuardError(Exception):
    """Raised when any pre-send copy check fails. Callers must HARD BLOCK."""

def _sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def load_templates(path=None):
    """Load templates.json, verifying its SHA-256 against the locked hash and
    (for the canonical file) that it is locked read-only (mode 444)."""
    p = path or TEMPLATES_PATH
    if not os.path.exists(p):
        raise CopyGuardError(f"templates file missing: {p}")
    digest = _sha256(p)
    if digest != LOCKED_SHA256:
        raise CopyGuardError(
            f"templates.json SHA-256 mismatch: got {digest}, locked {LOCKED_SHA256}. "
            "Copy has drifted or been tampered with — REFUSING to render."
        )
    if p == TEMPLATES_PATH:
        mode = stat.S_IMODE(os.stat(p).st_mode)
        if mode != 0o444:
            raise CopyGuardError(
                f"templates.json is not locked read-only (mode {oct(mode)}, expected 0o444). REFUSING to render."
            )
    data = json.load(open(p, encoding="utf-8"))
    missing = [t for t in "ABCDEFGHIJKL" if t not in data]
    if missing:
        raise CopyGuardError(f"templates.json missing templates: {missing}")
    return data

def render(template_id, variables, prospect=None):
    """Render one template by ID. Returns (subject, body). Raises CopyGuardError
    on any failure: unknown template, hash mismatch, missing/empty variable,
    unresolved token left after substitution, or preview-gate failure."""
    if template_id not in "ABCDEFGHIJKL" or len(template_id) != 1:
        raise CopyGuardError(f"unknown template_id: {template_id!r} (must be A-L)")
    templates = load_templates()
    tpl = templates[template_id]
    needed = set(TOKEN_RE.findall(tpl["subject"] + "\n" + tpl["body"]))
    missing = [v for v in needed if not (variables or {}).get(v)]
    if missing:
        raise CopyGuardError(
            f"Template {template_id} missing/empty variables: {missing} — REFUSING to render."
        )
    def sub(text):
        return TOKEN_RE.sub(lambda m: str(variables[m.group(1)]), text)
    subject, body = sub(tpl["subject"]), sub(tpl["body"])
    leftovers = set(TOKEN_RE.findall(subject + "\n" + body))
    if leftovers:
        raise CopyGuardError(
            f"Template {template_id} has unresolved tokens after substitution: {sorted(leftovers)} — REFUSING to send."
        )
    return subject, body

def _truthy(value):
    return str(value).strip().upper() in ("TRUE", "1", "YES")

def validate_send(template_id, variables, prospect=None):
    """Full pre-send check: render + preview gate. Returns (subject, body).
    Raises CopyGuardError on ANY failure — callers must hard-block the send."""
    subject, body = render(template_id, variables, prospect)
    if template_id in PREVIEW_TEMPLATES:
        if prospect is None:
            raise CopyGuardError(
                f"Template {template_id} carries a live preview but no prospect row was supplied — REFUSING to send."
            )
        if not _truthy(prospect.get("Brand_Hex_Verified")):
            raise CopyGuardError(
                f"Template {template_id} blocked: Brand_Hex_Verified != TRUE for {prospect.get('Email', '?')} — REFUSING to send."
            )
        if str(prospect.get("Preview_Visual_Verified", "")).strip().upper() != "PASS":
            raise CopyGuardError(
                f"Template {template_id} blocked: Preview_Visual_Verified != PASS for {prospect.get('Email', '?')} — REFUSING to send."
            )
    return subject, body

if __name__ == "__main__":
    templates = load_templates()
    print(f"copy_guard OK: templates.json verified (SHA-256 {LOCKED_SHA256[:16]}..., mode 444, {len(templates)} templates A-L)")
