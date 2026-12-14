# Catalogs — one common set of commands, many providers

Use when the work is about drivers (one kind of hardware, many brands), connectors (outside systems such as ERPs) or step types (the building blocks of a workflow).

## Where a catalog lives
- One catalog per kind (line printer, scale, scanner, tower light, ERP connector, workflow step type …), on ONE owner sheet: the sheet that owns that kind's commands. Other sheets name it in their Uses line ("Devices (scale catalog)"); they never copy it.
- Not sure which sheet owns a kind → add it to README → Open questions and ask the owner.

## Format (on the owner sheet)

```markdown
## Catalog: <kind>
<one line: what this kind does for the flows>

### Commands
| Command | Required? | What it must do | When a provider cannot |
|---|---|---|---|
| Start | required | prepare everything, then print | — |
| Get counter | optional | printed since Start | answers "not supported"; the job counts rows sent |

### Providers
| Provider | Start | Get counter | … | Settings / mapping | Code place |
|---|---|---|---|---|---|
| Zebra (ZPL over TCP) | ✅ | ✅ | … | `printer.address` | `app:drivers/zebra.py::ZebraDriver` ✅ |
```

Command cells: ✅ done · ❌ a required command is missing (name the rule) · — optional and not supported · ❓ in doubt.

## Rules a catalog brings (propose them as P items; the owner decides)
- Every provider answers every required command. An optional command it cannot do answers "not supported" in one common way.
- Provider differences live only in its driver or its mapping settings. No flow, page or job runner checks which provider it is.
- A new brand or system is a new Providers row plus its driver or mapping. No flow changes.

## Scan
- List every provider in the code and fill every command cell from the code.
- Code outside the driver that checks the provider (`if kind == "sato"`) → ❌ with the "differences only in the driver" rule, or ❓ until that rule is agreed.
- Rule test: one test per required command that runs against every registered provider, so a new provider is tested without a new test.
