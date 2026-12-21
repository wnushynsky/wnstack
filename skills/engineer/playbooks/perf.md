# Performance

1. Get a number before you change anything: a benchmark or a profile on realistic input. Explain the number (principle-explain-the-number).
2. Find the limit: CPU, IO, allocation, a lock, the network, or N+1 queries.
3. Change one thing. Measure again under the same conditions.
4. Keep the change only if the gain beats the noise across repeated runs. Report before, after, the number of runs and the spread.
