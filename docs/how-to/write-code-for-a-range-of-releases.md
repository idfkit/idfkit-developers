# How to write code for a range of EnergyPlus versions

*This guide is Python only. TypeScript has no range of releases: a document is
parameterised with one release's type map or left untyped; see
[static types generated from the schema](../explanation/generated-types.md).*

This guide shows you how to write functions that serve some EnergyPlus releases
and not others, such as "9.6 and later", so that pyright offers what those
releases share and rejects a model outside them. Use it when the code needs an
object type, a field or a set of choices that only part of the supported
releases have. For code that must take every release, see
[how to write code for any EnergyPlus version](write-code-for-any-energyplus-version.md).

It assumes the project already runs pyright in strict mode; if not, start with
[how to check idfkit code](check-idfkit-code.md).

{{ parity("generated-object-types") }}

## Annotate with a range type

Annotate the document with a range type from `idfkit.versioned`. Every
supported release has two: `IDFDocumentSince<major>_<minor>` for that release
and every later one, and `IDFDocumentBefore<major>_<minor>` for every earlier
one. `Space` arrived in 9.6, so a function that reads spaces takes
`IDFDocumentSince9_6`:

```python
--8<-- "docs/snippets/how-to/write-code-for-a-range-of-releases/range_type.py:example"
```

Through a range, a lookup is typed for each release in it, and only what every
one of them has is offered. A write is accepted only if every release in the
range accepts the value.

No shipped type names a range closed at both ends. Annotate one with a union of
its release types:

```python
--8<-- "docs/snippets/how-to/write-code-for-a-range-of-releases/between_two_releases.py:example"
```

## Give a document the range's type

A function annotated with a range accepts a document typed for a release in the
range or for a range inside it. It rejects a document typed for a release
outside the range, and it rejects an `AnyIDFDocument`, which is what a loader
returns when the call names no release:

```text
error: Argument of type "AnyIDFDocument[Literal[True]]" cannot be assigned to parameter "doc" of type "IDFDocumentSince9_6" in function "space_areas"
```

State the range where the document is loaded, or narrow a document you already
hold with `as_version`. Both take `since=`, `before=` or the two together:

```python
--8<-- "docs/snippets/how-to/write-code-for-a-range-of-releases/narrow_into_range.py:example"
```

The release is checked at run time. Without the early return in
`report_spaces`, a 9.4 model would raise:

```text
TypeError: The document is EnergyPlus 9.4.0, not 9.6.0 or later (9.6.0, 22.1.0, ...)
```

Write a bound as a release's number, `"9.6"`, or as its type,
`IDFDocumentV9_6`. A version tuple or a bound held in a variable is checked at
run time in the same way, but the type checker cannot read it, and the document
stays typed `AnyIDFDocument`.

Pass `since=` and `before=` to `as_version`, not a range type: pyright rejects
`as_version(doc, IDFDocumentSince9_6)`. Do not narrow with `isinstance` either;
[why `as_version` and not `isinstance`](../explanation/typing-across-releases.md#why-as_version-and-not-isinstance)
gives the reason.

## Hand the caller's type back

A function that returns the document it was given loses the caller's type if
its parameter is annotated with the range, because the return type is then the
whole range. Bind a `TypeVar` to the range instead:

```python
--8<-- "docs/snippets/how-to/write-code-for-a-range-of-releases/range_typevar.py:example"
```

`idfkit.versioned` exports a type variable of its own, `ReleaseDocumentT`. It
stands for exactly one release, whichever it is, and refuses a range and
`AnyIDFDocument`, so it does not replace the bound `TypeVar` here; see
[its reference](../api/versioned.md).

## Handle every value of a field

Through a range in which every release lists the same choices for a field, the
value reads as those choices, and a `match` over them can be checked as
exhaustive. From 23.2 on, `WaterHeater:Mixed.heater_fuel_type` is such a field:

```python
--8<-- "docs/snippets/how-to/write-code-for-a-range-of-releases/exhaustive_range.py:example"
```

Leave a choice out and pyright names it at the `assert_never` call. Widen the
range to a release with other choices and the read type gains them, so the
`match` has to handle them too.

## Related

- [How to write code for any EnergyPlus version](write-code-for-any-energyplus-version.md)
  for functions that take every release
- [How to type a model for its EnergyPlus version](type-a-model-for-its-version.md)
  for code written for one release
- [Versioned documents](../api/versioned.md) for the range types, `as_version`
  and the types of the `since=` and `before=` bounds
- [Supported EnergyPlus versions](../reference/versions.md) for the releases a
  range covers
