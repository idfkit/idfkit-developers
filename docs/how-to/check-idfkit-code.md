# How to check idfkit code with pyright and `idfkit check`

*This guide is Python only. In TypeScript the compiler does both jobs, through
the per-release type packages; see
[static types generated from the schema](../explanation/generated-types.md).*

This guide shows you how to catch EnergyPlus mistakes in Python code that uses
idfkit before the code runs: a misspelled field, a choice a release rejects, an
object type a release does not have. Two tools do this, and they look at
different things, so the first step is choosing between them.

{{ parity("generated-object-types") }}

{{ parity("schema-compatibility-check") }}

## Choose the check

**pyright checks types.** It reads the types idfkit's stubs give every
document and object, so it checks attribute names, assigned values, `update()`
and `collection.add()` keywords and values, `doc["Type"]` lookups and the
document type a function accepts. It needs nothing from you beyond typed code:
a document from `load_idf` or `new_document` is already typed, and a function
parameter needs an annotation. It checks against the releases the document's
type stands for: every supported release for a document loaded with no release
named, and the latest for one from `new_document()`.

**`idfkit check` checks string literals against releases you name.** It reads
your source without running it or understanding its types, finds object-type
names, field names and choice values written as literals in `add(...)` calls,
`doc["..."]` lookups and `get_collection(...)` calls, and reports any that a
target release lacks. It needs no annotations at all.

On one file they catch different lines. Here, `doc` is annotated
`AnyIDFDocument` and the targets are `--targets 9.4,26.2`:

| Line | pyright | `idfkit check` |
|------|---------|----------------|
| `doc.add("Space", "Open office", zone_name="Office")` | not reported: `doc.add` takes any type name | `C001`: not in 9.4 |
| `doc.add("WaterHeater:Mixed", "Heater", heater_fuel_type="DistrictHeating")` | not reported: `doc.add` takes any keywords | `C002`: not in 26.2 |
| `doc.zones.add("Lobby", zone_inside_convection_algorithm="Adaptive")` | error: not a value the field accepts | `C006`: in no target |
| `heater.heater_fuel_type = "Steam"` | error: not a value every release accepts | not reported: it does not read assignments |
| `doc["Space"]` | error: not an object type of every release | `C001`: not in 9.4 |
| `doc.get_collection("Space")` | not reported: it takes any string | `C001`: not in 9.4 |

Use them like this:

- For any code, run pyright. It is the check that sees attribute access,
  assignment and `update()`, which is most of what typed code does.
- Add `idfkit check` when the code builds objects with `doc.add(...)` or
  reaches collections with `get_collection(...)`, whose arguments pyright does
  not check, or when you want to lint against an explicit list of releases
  without annotating anything.
- For a library or tool meant to work on several releases, run both in CI.

Neither tool checks item access such as `zone["ceiling_height"]`, or names
built at run time. Code that uses them is checked only when it runs.

## Turn on pyright strict mode

Add pyright to the project's development dependencies and set strict mode in
`pyproject.toml`:

```toml
[tool.pyright]
typeCheckingMode = "strict"
```

In VS Code, Pylance reads the same section. To get the same errors in the
editor for a project without one, set `"python.analysis.typeCheckingMode":
"strict"` in the workspace settings.

Object classes such as `Zone` and `Construction` exist only in idfkit's stubs.
Import them from `idfkit.document`, inside an `if TYPE_CHECKING:` block, with
`from __future__ import annotations` at the top of the module:

```python
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from idfkit.document import Zone
```

Importing them from `idfkit` instead is reported by pyright in strict mode
(`"Zone" is not exported from module "idfkit"`), with a hint to import from
`idfkit._generated_types`. Do not follow the hint: that module is private, and
`idfkit.document` re-exports the same classes. Importing them outside a
`TYPE_CHECKING` block raises `ImportError` when the module runs.

## Run pyright

Run it over the code you want checked:

```bash
uv run pyright src/
```

It exits non-zero when it reports an error, so the same command works as a CI
step.

## Run `idfkit check` against the releases you support

List the releases with `--targets`, or give a range with `--since` and
`--before`, which read as the `since=` and `before=` arguments of the loaders
do:

```bash
uv run idfkit check src/ --targets 9.4,24.2,26.2
```

It exits `1` when it reports anything. For the rules, the other flags and the
`[tool.idfkit.check]` section of `pyproject.toml`, see
[how to work across EnergyPlus versions](../concepts/version-compatibility.md#lint-your-source-before-you-migrate).

## Run both in CI

```yaml
# .github/workflows/check.yml
jobs:
  idfkit-checks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync
      - run: uv run pyright src/
      - run: uv run idfkit check src/ --targets 9.4,24.2,26.2
```

Choose the targets from the releases your users' models are in. For code typed
with `AnyIDFDocument`, pyright already checks against every supported release,
and `idfkit check` adds the `add(...)` and `get_collection(...)` calls.

## Fix what pyright reports

idfkit's stubs name the reason in the type a message ends with. These are the
parts of pyright's messages to look for; Pylance shows the same text:

`parameter "obj_type" of type "_NotAnObjectTypeOfEveryRelease"`
:   `doc["Space"]` on an `AnyIDFDocument`: some supported release lacks the
    object type. Narrow the document to the releases that have it, or reach
    the type untyped with `get_collection`; see
    [reach what some releases lack](write-code-for-any-energyplus-version.md#reach-what-some-releases-lack).

`parameter "obj_type" of type "_NotAnObjectTypeOfEnergyPlus9_4"`
:   The same lookup on a document typed for one release, here 9.4: that release
    has no such object type. If the code is meant for that release, the type
    name is wrong.

`parameter "key" of type "_NotAFieldInEveryRelease_TypoOrNarrowWithAsVersion"`
:   An attribute of an object reached through `AnyIDFDocument`: the name is
    misspelled, or some release lacks or renamed the field. The quoted literal
    earlier in the message is the name at fault.

`parameter "key" of type "_NotAFieldOfThisObjectType"`
:   An attribute of an object typed for one release: the object type has no
    field by that name.

`No parameter named "x_orign"`
:   The same, for a keyword of `update()` or `collection.add()`.

`Cannot assign to attribute "heater_fuel_type" for class "AnyWaterHeaterMixed"`
:   The value is not one the field accepts. The `Literal[...]` on the next line
    lists every value you may write. On an `Any<Class>` it is the values every
    release accepts, which can be shorter than any one release's list.

`Cannot access attribute "spaces" for class "AnyIDFDocument[bool]"`
:   The accessor is for an object type some release lacks. Use the same fixes
    as for the lookup.

`"AnyIDFDocument[Literal[True]]" cannot be assigned to parameter "doc" of type "IDFDocument[bool]"`
:   A document loaded with no release named was passed to a function that takes
    one release or a range. Name the release where the file is loaded, or
    narrow with `as_version`; see
    [how to type a model for its EnergyPlus version](type-a-model-for-its-version.md).

## If the project uses mypy

pyright is the checker the examples on this site are checked with. mypy reads
the same stubs, with these differences:

- It reports a misspelled field that is assigned or passed to `update()`, an
  invalid value, and a lookup of an object type the document lacks. It does not
  report a misspelled field that is only read, such as
  `print(zone.celing_height)`.
- Through a union of release types, which a range type is, it does not report
  an invalid value assigned to a field. It reports the same value passed to
  `update()`, so write changed fields that way in range code.
- It types `as_version(doc, since=...)` and the loaders' `as_type=`, `since=`
  and `before=` as pyright does. For `as_version` with a tuple of release types
  it gives `AnyIDFDocument`, and it rejects an inline union there.

## Related

- [Build a type-checked script](../tutorials/typed-script.md) to see both kinds
  of error on a first script
- [How to write code for any EnergyPlus version](write-code-for-any-energyplus-version.md)
  for annotating functions so pyright checks them against every release
- [How to work across EnergyPlus versions](../concepts/version-compatibility.md)
  for every `idfkit check` rule and flag, SARIF output and the pre-commit hook
- [Why code for any release sees less](../explanation/typing-across-releases.md)
  for why the two tools see different things
