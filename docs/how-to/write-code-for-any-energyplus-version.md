# How to write code for any EnergyPlus version

*This guide is Python only. TypeScript reaches the same result by leaving a
document unparameterised; see
[static types generated from the schema](../explanation/generated-types.md).*

This guide shows you how to write functions that accept a model of whatever
EnergyPlus release the caller hands over, so that pyright checks them against
every supported release at once. That is the right choice for a reusable
function, a library, or a tool that opens users' files. If the code handles one
release, see
[how to type a model for its EnergyPlus version](type-a-model-for-its-version.md);
if it handles some releases and not others, see
[how to write code for a range of EnergyPlus versions](write-code-for-a-range-of-releases.md).

It assumes the project already runs pyright in strict mode; if not, start with
[how to check idfkit code](check-idfkit-code.md).

{{ parity("generated-object-types") }}

## Accept a model of any release

Annotate the document `AnyIDFDocument` and let everything you reach through it
be inferred:

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/accept_any_release.py:example"
```

`AnyIDFDocument` is what `load_idf()` and `load_epjson()` return when the call
names no release, and every other document passes for one: a document from
`new_document()`, and one typed for a release or a range. Through it:

- `doc["Type"]` and accessors such as `doc.zones` accept the object types every
  supported release defines. `Space`, new in 9.6, is not among them, and
  reaching it is an error.
- Each object offers only the fields every release has. A field one release
  renamed, such as `People.zone_or_zonelist_or_space_or_spacelist_name`
  (`zone_or_zonelist_name` before 9.6), is an error to read or assign.
- `update()` keywords and values are checked the same way.

idfkit's own functions, such as `save_idf` and `simulate`, take
`AnyIDFDocument`, so any document passes to them. The ones that return the
document they were given, such as `expand_objects` and `doc.copy()`, return the
type they received.

## Pass objects to helper functions

Annotate a helper's object parameter with the object type's `Any<Class>`:
`AnyZone`, `AnyConstruction`, `AnyWaterHeaterMixed`, and so on. It is the class
of the objects reached through `AnyIDFDocument`, it accepts that object from a
document typed for any release, and it offers what every release has:

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/object_parameters.py:example"
```

Import the classes from `idfkit.document` inside `if TYPE_CHECKING:`; they do
not exist at run time. The plain class, such as `Zone`, is the latest release's
and rejects both a zone of another release and an `AnyZone`.

Code that needs nothing beyond `IDFObject` can still take an `IDFObject`, which
accepts any object of any release, untyped.

## Read and write a field whose values changed

When a field accepts different values in different releases, the value you
read and the value you may write have different types through
`AnyIDFDocument`:

- Reading gives what a file of any release can contain.
  `WaterHeater:Mixed.heater_fuel_type` reads as `str`, because the oldest
  releases accept any string there.
- Writing, by assignment or `update()`, accepts only what every release accepts.
  `"Electricity"` is such a value; `"DistrictHeating"`, which later releases
  replaced, is an error to write.

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/changed_field.py:example"
```

Do not treat the type you read as a closed list: compare it with the values you
handle and leave a branch for anything else. To check a `match` as exhaustive,
restrict the function to releases whose choices are fixed, as in
[handle every value of a field](write-code-for-a-range-of-releases.md#handle-every-value-of-a-field).
For the reasoning, see
[why a changed field reads wide and writes narrow](../explanation/typing-across-releases.md#why-a-changed-field-reads-wide-and-writes-narrow).

## Reach what some releases lack

A function that takes any release sometimes needs an object type or a field
that only some releases have. There are two ways, and the choice is whether the
objects need to be typed.

**Untyped, for every release.** Take the collection by name with
`get_collection`. It accepts any type name and returns
`IDFCollection[IDFObject]`, and for a release without the type it is empty:

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/reach_a_type_some_release_lacks.py:example"
```

**Typed, for the releases that have it.** Check the version, then narrow the
document with `as_version` and `since=` or `before=`. Keep the public signature
`AnyIDFDocument`, so the decision about other releases lives in one place:

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/space_for_any_release.py:example"
```

`_label` holds no version logic: `AnySpace` accepts a `Space` of any release
that has one. Return early, as here, or raise if an older model is a caller's
mistake. `as_version` checks the release again at run time and raises
`TypeError` for a document outside the range.

The same narrowing handles a field that releases spell differently. `People`'s
zone field was renamed in 9.6, so each side of the rename is typed for its own
releases:

```python
--8<-- "docs/snippets/how-to/write-code-for-any-energyplus-version/renamed_field.py:example"
```

Each `update()` is checked against every release in its range, so swapping the
two names is an error in both branches. `since=` includes the release it names
and `before=` excludes it; the bounds are described under
[`as_version`](../api/versioned.md).

## Verify the result

Run pyright over the module. Then pass the code a model of the oldest and of
the newest release you claim to support: the type checker cannot see what
`get_collection` and item access such as `zone["ceiling_height"]` return. To
lint the `doc.add(...)` and `get_collection(...)` calls pyright does not check,
run `idfkit check` with the same releases as targets; see
[how to check idfkit code](check-idfkit-code.md).

## Related

- [How to write code for a range of EnergyPlus versions](write-code-for-a-range-of-releases.md)
  for functions that serve some releases and not others
- [Why code for any release sees less](../explanation/typing-across-releases.md)
  for why `AnyIDFDocument` offers only shared names, and why reads and writes
  differ
- [Versioned documents](../api/versioned.md) for `AnyIDFDocument`, `as_version`
  and the release types
