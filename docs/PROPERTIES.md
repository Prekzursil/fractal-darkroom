# Property suite — the laws of the orbit/sampler math

`test_properties.py` states named invariants of the logic core
(`buddhabrot.py`, `brot_samplers.py`, `brot_farm.py`) and checks them on
arbitrary Hypothesis-generated inputs. The example-based suites pin known
points; the property suite pins the laws.

## Invariant catalogue

### I1 — escape classification

| Invariant | What it locks down |
|---|---|
| `escape_of_far_seeds_is_immediate` | check placement: a seed far past the escape radius is caught at the first check |
| `escape_mask_matches_scalar_reference` | the vectorised kernel at `chunk=1` equals a naive Python-float per-step loop, exactly, for any seeds/cap |
| `escape_mask_monotone_in_cap` | escaping at cap k implies escaping at every larger cap |
| `escape_mask_and_escape_times_share_schedule` | `escape_times` and `escape_mask` classify identically when run with the same chunk (up to the sentinel below) |
| `escape_times_bounds_and_chunk_granularity` | `1 <= t <= cap`; when chunk divides cap every recorded time is a multiple of chunk |
| `escape_mask_chunk1_equals_trace_classification` | a sub-cap `trace_orbits` time certifies a per-step escape; plotted cells belong to escapers |
| `culled_interior_never_escapes` | the analytic cardioid/bulb cull only ever drops true prisoners |
| `inside_main_sets_is_mirror_symmetric` | both interior sets are conj-symmetric |

### I2 — orbit tracing == estimand

| Invariant | What it locks down |
|---|---|
| `trace_orbits_bins_exactly_like_plot_orbits` | S2's per-seed cells bin to exactly the `plot_orbits` histogram, for any seeds/cap/grid (float-for-float parity of the two loops) |
| `plot_orbits_counts_and_bounds` | histograms are non-negative, integral, bounded by escapers x cap |

### I3 — brot_farm kernels

| Invariant | What it locks down |
|---|---|
| `power_steps_match_complex_arithmetic` | componentwise z^2..z^5 steps == complex arithmetic |
| `entire_steps_match_complex` | sin/cos steps == complex entire functions |
| `tricorn_step_is_conjugate_square` | tricorn step == conj(z)^2 + c |
| `farm_power_maps_chunk_invariant` | z^3/z^4/z^5 chunked classification == per-step, for ANY seed (one-way crossings) |
| `farm_quadratic_maps_chunk_invariant_filtered` | same for z^2-family restricted to \|c\| <= 2 (provable one-way band) |

### I4 — distribution helpers

| Invariant | What it locks down |
|---|---|
| `normalized_is_distribution_or_zero` | `_normalized` yields a distribution or exact zero |
| `ess_kish_bounds` | Kish ESS in `[0, n]`, `== n` for positive equal weights |
| `total_variation_metric_axioms` | identity, symmetry, range, triangle inequality |
| `tone_channel_bounded_and_order_preserving` | output in `[0,1]`, never inverts brightness order |

### I5 — sampler honesty

| Invariant | What it locks down |
|---|---|
| `s0_spends_exactly_its_budget` | S0: evals == budget, ESS == budget, distribution-or-zero, cull+escape partition |
| `s1_never_exceeds_postprepass_budget` | S1: draws == post-prepass remainder, acceptance a fraction, ESS <= accepted |
| `s2_respects_hard_budget_cap` | S2: evals <= budget (inits included), ESS <= states, total mass honestly `None` |
| `samplers_deterministic_per_seed` | bitwise reproducibility of all three samplers |

## Why some claims are deliberately scoped

* **Cross-chunk equality needs one-way crossings.** For z^n + c with n >= 3,
  an excursion above |z|^2 > 4 can never return for ANY seed (|z'| >=
  |z|^n - |c| > 2^n - 2 >= 2, and |c| > 2 seeds are flung irreversibly out
  after one step). For the quadratics this is proven only for |c| <= 2; the
  frame corners (|c| up to ~2.83) keep a razor-thin re-entry band, so the
  quadratic properties filter to |c| <= 2 rather than overclaim.
* **The `max_iter` sentinel collision.** Both `escape_times` and
  `trace_orbits` use `max_iter` as the "never escaped" sentinel, so an
  escape observed exactly at the LAST check is recorded as `max_iter`
  itself. Found by the property run with c = 1.125i, cap = 3 (and by
  `trace_orbits` at other last-step escapers). The affected value is a
  diagnostic (S1 pre-pass weights, S2's bump); no plotted point or
  histogram depends on it, and the properties assert only the implications
  that are actually guaranteed: sub-cap time => escaped, true prisoner =>
  sentinel value.
* **Kish ESS underflow.** For weights below ~1e-150 the sum of squares
  underflows and the ESS formula loses exactness (found with w =
  [1.81e-221]); the equality branch of the ESS property therefore requires
  representable weights. Real sampler weights (1/r with r <= max_iter)
  are nowhere near the boundary.

## Running

CI runs the suite at the `default` profile (200 examples per property) as
part of the ordinary `python -m pytest --cov -v` gate.

The deep-exploration receipt (10,000 examples per property) is a local
command and is NOT wired into CI (wall-time budget):

    HYPOTHESIS_PROFILE=deep python -m pytest test_properties.py -q

Receipt for the initial landing (2026-12-16, Python 3.14.6 / numpy 2.5.5 /
hypothesis 6.176.1): `23 passed in 1083.79s (0:18:03)`, exit 0.

The `mutation` profile (25 examples) is selected automatically by
`tools/mutrun.py` during mutation screening — see docs/MUTATION.md.
