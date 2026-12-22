# Measure what people can use

Start with the person and the place in the flow. Ask who makes the decision, where they make it, and which audience or filter could change what they see. Name the fact that would change the design before measuring it. A job seeker comparing offers needs enough pay data in their search, with periods and currencies they can compare.

Use the product's display rules to define the cohort, the unit you count, and the time window. Record the source, the date of the sample, and its freshness. Count unique records within the cohort. Repeat the check for any launch slice where the decision could change. State how much of the eligible population you observed, what the sample excludes, and whether cohorts overlap. Leave those facts unknown when you lack evidence.

Measure each required field and any explicit comparability condition. Keep complete, partial, missing, unknown, and outlier cases visible. Inspect outliers locally under the same permissions as the sample, or use trustworthy aggregate evidence. For pay, one bound can support a label, while a comparison can require the same currency, pay period, and bounds. A zero remains a value. A count of reported pay alone cannot tell you what people can compare.

Give the prototype the same mix of available, partial, missing, and extreme cases expected in the intended cohort. Use fictional equivalents with the same lengths and units. Compare the proposed interaction with an alternative on those fixtures. A job list might show pay where available and keep location and schedule as stable comparison fields. An inventory view might display measured stock counts while offering an availability status when stock counts are unknown.

Record the cohort, numerator, denominator, and limits of the sample in the permitted project record. Record the proposed treatment, alternative, and decision there too. Say which evidence would change the decision. When coverage or freshness is unknown, exercise the sparse state before making the field central to the flow.

## Count one cohort locally

Use aggregate evidence where it already answers the question. For a row-level check, use an explicitly permitted, sanitized local extract. Prepare a UTF-8 JSON array under 5 MiB with only the required scalar fields and opaque local keys. Use one file per cohort. Leave out names, production identifiers, free text, and credentials. Keep the extract outside Git. Normalize equivalent representations and blank placeholders before counting. Use `null` or omit the field for missing data.

A fictional jobs cohort might contain these observations.

```json
[
  {"row_key":"a","pay":0,"pay_state":"comparable"},
  {"row_key":"b","pay":null},
  {"row_key":"c","pay":4200,"pay_state":"not_comparable"},
  {"row_key":"d","pay":3800}
]
```

```sh
skill=/path/to/design-direction
python3 "$skill/scripts/coverage.py" /tmp/jobs-sample.json \
  --key row_key --field pay --state pay_state
```

Set `--state` only when the sample has an explicit rule for comparison. Use `comparable` for a value that meets the rule. Use `not_comparable` for a record known to fail the rule. Use `unknown`, `null`, or an omitted state when the rule has not been evaluated. The example returns three present records and one comparable record out of four unique records. To count stock values, use `--key row_key --field stock`.

Every record needs a stable nonblank string key. Duplicate observations for the selected field and state count once. If observations for a key disagree, the key stays in `unique_records` as a `conflicting_records` entry and contributes to neither presence nor comparability counts. Resolve conflicts against the source before treating them as present, missing, or comparable. `duplicate_rows` counts extra observations, including observations for conflicting keys. Use `unique_records` as the observed denominator and report unresolved counts alongside any rate. An empty cohort has no rate.

Count several required fields with repeated runs. If you need the number of records with all prerequisites, encode that rule in a single explicit state before running the count. Prepare the cohort and set the state according to the design question. The script reports counts and cannot infer population coverage, freshness, partial values, outliers, or whether units align. Share counts only at the level the project's data rules permit.
