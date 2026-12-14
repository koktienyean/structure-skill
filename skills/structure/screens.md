# Screen variants — the ways a user can do a step

Use when the work is about how a step is done on a screen: one PO or several, partial complete, shortage stop or continue, a check against an outside system, and so on.

## Format (on the flow sheet)

```markdown
## Screen variants
| Step | Screen (what the user sees) | Variant | Choices (default) | Scope | Setting |
|---|---|---|---|---|---|
| Receiving | Handheld › tile "Receive PO" | Several POs at once | on · off (off) | company | `receive_multi_po` |
| Receiving | Web › Orders › Receiving (/receiving/) | Partial complete | allowed · not allowed (allowed) | company | `receive_allow_partial` |
```

- **Scope:** who the choice is for: company, warehouse, device, user role, or one step of a workflow.
- **Setting:** a row of the sheet's Settings table.

## Scan
- A variant with no setting (fixed in the code) → ❓ "fixed in code". A variant that depends on a company or customer name → ❌ customer-only code (the purpose).
- The same variant on two screens (web and handheld) reads the same setting. A screen that ignores it → ❌, or ❓ until a rule says so.
- The fix to propose is always a setting with its scope, never a screen copy for one customer.
