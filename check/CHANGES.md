# The format of the label files, and what a change of its version means for your program

This is format 1.4. Every `labels.json` says so under `version`: two numbers with a point.

| What changes | Version | Your program |
|---|---|---|
| More pages, another design that prints names already on the list | stays | runs as it is |
| A new name or unit, a new key that may be missing | second number + 1 | runs as it is, if it passes over what it does not know |
| A name is replaced by a clearer one | second number + 1 | finds nothing under the old name; this file then gives old and new |
| A name, key or unit disappears or means something else; a box, a value or a sign is written another way | first number + 1 | has to be changed |

While the first number stays, a name on the list keeps its meaning and its unit.

What a file holds is described in `labels.schema.json`; `names.json` has the names used on these pages. `specimeta_check.py` checks the files of this dataset. It ends with 0 when every file holds, 1 when a file is refused and 2 when there was nothing to check. The values of money in the label files are in agorot, 100 to the shekel, and so are the sums it reports.
