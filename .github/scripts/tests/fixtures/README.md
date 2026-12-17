# Fixtures

`deprecations-page-reduced.md` is a hand-reduced copy of Google's Gemini
deprecations page, <https://aistudio.google.com/docs/deprecations.md>, as it
looked on 2026-12-17. It keeps the page's structure and only a few rows, so the
tests do not depend on the live page. It is not a verbatim copy.

## How the real page is built

The page is Markdown, but its data is in raw HTML `<table>` elements (31 of
them on 2026-12-17), one or more under each `##` or `###` heading:

```text
## Gemini 3 models              <- a section heading (Markdown)
<table>
  <thead> <tr> <th> Model | Release date | Shutdown date | Recommended replacement </th> ... </tr> </thead>
  <tbody>
    <tr> <td>`model-name`</td> <td>release</td> <td>shutdown</td> <td>replacement</td> </tr>
    ...
  </tbody>
</table>
### Deprecated models           <- already shut down; same table layout
```

What the watcher depends on, and what the fixture therefore shows:

- **Header.** 29 tables are headed `Model | Release date | Shutdown date |
  Recommended replacement`. Two (managed agents) start with `Agent` instead
  and are ignored. The fixture has both kinds.
- **Cells.** The model name is backticked in the first cell. Some rows use `<th>`
  cells where most use `<td>`; the fixture has one such row.
- **Shutdown cell.** Either a date such as `May 7, 2027`, or exactly
  `No shutdown date announced` or `N/A`.
- **Replacement cell.** Empty, a model name, or a model name followed by a
  sentence.
- **A model can appear in another row's replacement cell.** `gemini-3.6-flash`
  appears there twice in the fixture, and only once as a row of its own.

## The rows in the fixture

| Row | Shows |
| --- | --- |
| `gemini-3.8-flash-tts` | a `<th>` row, no notice |
| `gemini-3.6-flash` | the current proofreading default: no shutdown date, no replacement |
| `gemini-3.5-flash` | shutdown `N/A` but a replacement sentence (a notice) |
| `gemini-3.1-flash-lite` | a shutdown date and a replacement (a notice) |
| `gemini-2.5-flash-preview-05-20` | a row under "Deprecated models" |
| `some-managed-agent` | an `Agent` table, which must be ignored |

To test a new layout, add a new dated, reduced file here and tests for it. Do
not edit this one. Smaller single-case pages are built in the test file by
`make_page`.
