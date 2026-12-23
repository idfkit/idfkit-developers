# Why code for any release sees less

*This page is about the Python stubs. TypeScript makes the same trade-offs
differently, by leaving a document untyped until the caller names a release;
see [static types generated from the schema](generated-types.md).*

A function annotated to take a model of any EnergyPlus release cannot reach
`Space`, cannot read `People.zone_or_zonelist_or_space_or_spacelist_name`, and
reads one type from `WaterHeater:Mixed.heater_fuel_type` while accepting a
narrower one on assignment. A model loaded from a file starts out the same
way. This page explains why each of those is the correct answer rather than a
limitation to work around.

{{ parity("generated-object-types") }}

## A release is a fact about a file

The release a model is in is written in the file, in its `Version` object, and
a type checker never reads the file. Whatever a document's type says about its
release, the code said it, and the code can say three things.

It can say nothing. `load_idf()` and `load_epjson()` then return
`AnyIDFDocument`, which admits that the release is unknown. This is also the
honest annotation for a reusable function, and everything below follows from
taking it seriously: if the document may be of any supported release, the
checker may only allow what is true of all of them.

It can name one release, or a range of them, with `as_type=`, `since=` or
`before=` on the loader, or with `as_version` on a document it already holds.
That claim is checked, once, at run time, and from then on the checker holds
every line to those releases.

Or it can create the model. `new_document()` knows the release because it
chooses it: the latest, unless the call passes a release's type.

The alternative for loading would be to type every loaded document as the
latest release. For a file someone else wrote that is an optimistic guess, and
nothing would check it. Returning `AnyIDFDocument` puts the cost on the one
line that loads the file, where the release can be stated and checked.

## Why only the shared names

Through `AnyIDFDocument` a lookup accepts the object types every supported
release defines. `Space` is not one of them, because a 9.4 model has none, and
a function that reads `doc["Space"]` and then a field of a space is wrong for a
9.4 model. Rejecting the lookup is the checker refusing to certify code that is
wrong for some of its callers. The rejection is a hard error rather than a
warning, and the way past it is explicit: narrow the document, or use the
untyped `get_collection`.

Every release's document type, `IDFDocument` included, derives from
`AnyIDFDocument`. That is why any document passes to a function annotated with
it, and why the reverse needs a check: a document of unknown release is not
known to be the latest.

The object classes follow the same rule. `AnyZone` is a zone as every
supported release declares it, the class the latest `Zone` and each older
release's zone class derive from, so a parameter annotated `AnyZone` accepts a
zone of any release. Its fields are the shared ones. Because "every supported
release" grows when idfkit adopts a new EnergyPlus release, `Any<Class>` can
lose a field on an idfkit upgrade, which is the type checker reporting a real
change rather than an instability in the stubs.

In general, `Any<Class>` is the class as every supported release *that has it*
declares it. For most types that is every release, but not for all: `AnySpace`
is a `Space` as 9.6 and later declare it, because no earlier release has one.
"Any" describes the object, as it describes the document in `AnyIDFDocument`;
it does not make the type reachable from every document. A `Space` comes only
from a document of a release that has the type, so `doc["Space"]` through
`AnyIDFDocument` stays an error, and code that writes to spaces narrows the
model first and then hands the objects to helpers typed `AnySpace`.

Fields follow the same rule as object types. A field one release renamed or
dropped is not offered, and since idfkit types unknown attribute names as
errors on every typed object, a misspelling and a field another release lacks
are reported the same way.

## Why a changed field reads wide and writes narrow

When a field's accepted values differ between releases, there are two
questions, and they have different answers.

*What can a value read from this field be?* Anything a file of any supported
release may contain. For `heater_fuel_type` that is any string, because the
oldest supported releases accept any string there. So reading gives the union
of every release's values.

*What may be written to it?* Only what every release accepts, because the
document may be any of them. For the heater fuel that excludes every
district-heating spelling: 23.2 replaced `"DistrictHeating"` and `"Steam"`
with `"DistrictHeatingWater"` and `"DistrictHeatingSteam"`, so no release
accepts all four. So writing accepts the intersection.

This is the ordinary rule for any mutable container, written out for
EnergyPlus fields: what comes out may be anything that was ever put in, and
what goes in must suit every reader.

Typing reads as the intersection instead would look tidier, and it is
dangerous. A `match` over the shared fuels, ending in `assert_never`, would
pass the checker, and the first real 9.4 file with a district-heated water
heater would reach the branch the checker called unreachable. The wide read
type is what makes the checker ask for the branch that file needs.

## Why the checker still matters for writes

Run time checks a write too, but later and against less. A strict document,
which is the default, validates an assigned value against the schema of the
model's own release and raises `ValidationFailedError`: a 9.4 document refuses
`"DistrictHeatingWater"`. That happens when the line runs, for the one model in
hand. The type error comes before any model is loaded and covers every release
the annotation admits, so it reports the write that would fail only for the
files nobody tested with. A document loaded with `strict=False` stores the
value as given, and then the type error is the only warning before EnergyPlus
reads the file.

## Why some doors stay open

Two ways in are untyped on purpose. `doc.get_collection(name)` takes any string
and returns `IDFCollection[IDFObject]`, and item access, `obj["field"]`, takes
any key and returns `Any`. Typed lookups are keyed by string literals, so code
that computes a type or field name at run time cannot be typed by them at all;
these two methods are how such code, and code that deliberately reaches past
the shared names, says so. The type checker checks neither, which is the
price; `idfkit check` reads a literal name passed to `get_collection`.

## Why `as_version` and not `isinstance`

At run time each older release's document type is a class that
`isinstance(doc, IDFDocumentV9_4)` answers correctly for, and pyright narrows
on it, as it does on a `case IDFDocumentV9_4():` pattern. The
latest release's type is the exception: `IDFDocumentV26_2` is `IDFDocument`,
the class every document is an instance of at run time. So
`isinstance(doc, IDFDocument)` is `True` for a 9.4 model, and the checker then
types that model as the latest release, which is the unchecked guess the
loaders stopped making. `as_version` compares the version instead, so it gives
the same answer for every release, and it raises where `isinstance` would
return `False` and leave the code to decide what that means.

A range is given to it as `since=` and `before=` rather than as a list of
release types for a similar reason. The range is computed from the releases the
installed idfkit supports, so "9.6 and later" still means that after idfkit
adopts a new EnergyPlus release. A tuple of types is accepted, as `isinstance`
accepts one, but it is a list written on the day the code was, and
`IDFDocument` inside it stands for whichever release is latest when the code
runs.

## Two checkers, two kinds of knowledge

`idfkit check` and pyright both report object types and choices that a release
lacks, and still catch different lines, because they know different things.

Pyright knows types. It follows a document through variables, function calls
and attribute access, so it sees an assignment to `heater.heater_fuel_type`
three calls away from the `load_idf` that produced the heater. It knows nothing
the types do not say: `doc.add("Space", ...)` takes a string and keywords, so
the string is just a string.

`idfkit check` knows schemas, and nothing about types. It reads string literals
where idfkit takes object-type names, field names and choice values, and
compares them with the schemas of the releases you list. It needs no
annotations, which suits a script that has none, and it is the only one of the
two that reads the arguments of `doc.add` and `get_collection`. It cannot
follow a value through a variable or into an assignment.

So they overlap on typed lookups such as `doc["Space"]` and otherwise complement
each other, and code meant to span releases is best checked by both.

## Where the design is unfinished

pyright is the checker these stubs are tested against. mypy reads them too, with
gaps that are listed in
[how to check idfkit code](../how-to/check-idfkit-code.md#if-the-project-uses-mypy).

## See also

- [How to write code for any EnergyPlus version](../how-to/write-code-for-any-energyplus-version.md)
  and [for a range of them](../how-to/write-code-for-a-range-of-releases.md) to
  apply this
- [How to check idfkit code with pyright and `idfkit check`](../how-to/check-idfkit-code.md)
  to run both checks
- [Type-safe development](../concepts/type-safety.md) for what the stubs give
  an editor on any document
