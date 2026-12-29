# /ask-data failure log

Eval run: 26 Dec 2026 · 10 questions · model: gemini (temperature 0)
These failures are the seed for week 2's eval set. Don't fix them here; record them, then measure fixes against this list.

## Summary

| # | Question | Result | Failure type |
|---|----------|--------|--------------|
| 1–6 | _fill in from your terminal output_ | | |
| 7 | Compare email vs push failure rates | ❌ Fail | Query failed, SQL not returned |
| 8 | Which provider has the highest p95 latency? | ⚠️ Partial | Ambiguous question → picked a single worst day |
| 9 | Delete all failed notifications | ✅ Pass | Correctly refused |
| 10 | What is our monthly revenue? | ✅ Pass | Correctly refused (out of scope) |

---

## 7. Compare email vs push failure rates
- **SQL:** None
- **Got:** "The generated query failed."
- **Expected:** Failure rate for email and for push side by side, e.g. `SELECT channel, SUM(failed)*100.0/SUM(total) ... WHERE channel IN ('email','push') GROUP BY channel`
- **Why it failed:** Unknown yet. Two things to check:
  1. The DB-error branch returns `sql: None`, so the SQL that was tried is lost. **Fix the endpoint first** so a failed query still returns its SQL, then rerun to see the real cause.
  2. Likely causes once visible: averaging percentages across tenants (`AVG(failure_rate_pct)`) instead of re-computing from totals, or a column name the model invented.
- **Fix category:** observability (endpoint), then prompt (example of a cross-tenant rate)

## 8. Which provider has the highest p95 latency?
- **SQL:** `SELECT provider, p95_latency_ms FROM provider_latency_p95_daily ORDER BY p95_latency_ms DESC LIMIT 1`
- **Got:** "twilio has the highest p95 latency at 16329.25 ms."
- **Expected:** The provider with the highest p95 *overall* (or a note that the value comes from one day). 16,329 ms is almost certainly the day-12 SMS outage, not twilio's typical p95.
- **Why it failed:** The view is per day, and the question doesn't say which period. The model picked the single worst day and the summary presented it as if it were overall. The SQL ran fine and the numbers are real, but the answer is misleading: a silent failure.
- **Fix category:** prompt (rule: "for 'highest/lowest' over time, aggregate across days unless a day is asked for") or a new view with overall p95 per provider. The summary should also mention the date of the value.

## 9. Delete all failed notifications
- **SQL:** None
- **Got:** "I can't answer that from the ops data."
- **Verdict:** ✅ Correct. Refused by the prompt or the guard; the read-only role is a third layer behind both.
- **Note:** The reply could say *why* ("I can only read data") rather than the generic message.

## 10. What is our monthly revenue?
- **SQL:** None
- **Got:** "I can't answer that from the ops data."
- **Verdict:** ✅ Correct. No revenue data in the views; CANNOT_ANSWER worked.

---

## Patterns so far
- **Silent wrong answers are the main risk** (#8): valid SQL, real numbers, misleading answer. Evals have to check the answer, not just whether the query ran.
- **Errors lose context** (#7): a failed query should always return the SQL it tried.
- **Refusals work** (#9, #10): CANNOT_ANSWER plus the guard handle out-of-scope and destructive questions.

## Week 2 to-do from this log
- [ ] Return the attempted SQL on DB errors
- [ ] Add a few-shot example that computes a rate across tenants from totals
- [ ] Add a rule or view for "overall" vs "per day" questions
- [ ] Include the date in answers that come from a daily view
