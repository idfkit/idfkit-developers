# How to type a model for its EnergyPlus version

*This guide is Python only. TypeScript reaches the same result by parameterizing
a document with the type map of the version you installed; see
[static types generated from the schema](../explanation/generated-types.md).*

A model loaded from a file is typed as `AnyIDFDocument`, because its release is
read from the file and a type checker cannot see it. Through that type the
checker allows only what every supported release has, so the object types,
fields and choices of the model's own release are partly out of reach.

This guide types a model for the one release it is in, so the checker holds
the code to that release and the editor completes that release's names. For
code that must accept models of other releases too, see
[how to write code for any EnergyPlus version](write-code-for-any-energyplus-version.md)
or [for a range of them](write-code-for-a-range-of-releases.md).
The types are seen by pyright, Pylance or mypy. At run time they add one check,
of the model's release.

{{ parity("generated-object-types") }}

## Type a loaded model for its release

Pass the release's type to the loader as `as_type=`. `load_idf` and
`load_epjson` both take it:

```python
--8<-- "docs/snippets/how-to/type-a-model-for-its-version/type_a_loaded_model.py:example"
```

The loader checks the release once the file is read. If the file is another
release, it raises `TypeError` rather than typing the model as something it is
not:

```text
TypeError: legacy.idf: The document is EnergyPlus 9.4.0, not 9.0.1, so it cannot be typed as IDFDocumentV9_0
```

The release types are in `idfkit.versioned`, one per supported release, from
`IDFDocumentV8_9` to `IDFDocumentV26_2`; see
[versioned documents](../api/versioned.md). Patch releases share a type:
`IDFDocumentV9_0` covers EnergyPlus 9.0.1, the release idfkit carries for 9.0.

Through a release's type, everything is that release's: the object types, the
field names, the value types and choices, the `update()` keywords, and the
accessors such as `model.zones`.

## Type a document you already hold

When the document was loaded elsewhere, for example by a caller, pass it and
the release's type to `as_version`. It makes the same check and returns the
same document, typed for that release:

```python
--8<-- "docs/snippets/how-to/type-a-model-for-its-version/type_a_document_you_hold.py:example"
```

The `TypeError` is the loader's without the file name.

## Type a new document of an older release

Pass the release's type to `new_document`. It creates a model of that release,
typed for it, which suits a test fixture that should be checked against the
older release:

```python
--8<-- "docs/snippets/how-to/type-a-model-for-its-version/new_document_for_a_release.py:example"
```

`new_document(version=...)` creates the same model, but the checker does not
read the argument, so the result is typed as `IDFDocument`, the latest release.

## Read the release's errors

Through a release's type, a name the release lacks is reported with the
release in the message, so the error says which release the line does not hold
for. For `model["Space"]` on the 9.4 model above, pyright reports:

```text
error: Argument of type "Literal['Space']" cannot be assigned to parameter "obj_type" of type "_NotAnObjectTypeOfEnergyPlus9_4" in function "__getitem__"
```

`model.add("Space", ...)` is not reported by pyright, because `add` accepts any
type name. At run time it raises `UnknownObjectTypeError`, and `idfkit check`
reports it without running the code. For what each message means and how to fix
it, see
[how to check idfkit code](check-idfkit-code.md#fix-what-pyright-reports).

## See also

- [Type-safe development](../concepts/type-safety.md) for what the stubs give
  an editor on any document
- [How to compare two EnergyPlus versions](compare-versions.md) for what changed
  between two releases, in data rather than in types
- [How to migrate models between EnergyPlus versions](../simulation/migrating-versions.md)
  for moving a model to the latest release, so it can be typed as
  `IDFDocument`
- [Versioned documents](../api/versioned.md) for the reference of the release
  types, `as_version` and the loader arguments
