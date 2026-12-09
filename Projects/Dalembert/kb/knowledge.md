# Knowledge Base Index

- [Frontend-Driven Tool Filtering & SWE-bench 3-Stage State Machine Architecture](swe_bench_and_tool_masking_architecture.md): Architecture spec for frontend-controlled cloud tool filtering, temporal leakage prevention, and the 3-stage SWE-bench state machine (:locate -> :reproduce -> :patch_and_verify).
- [Modal SWE-bench Canary & 12-Repo Batch Runner SOP](modal_swe_bench_canary_sop.md): SOP and verified architectural constraints for Dalembert x EnginEdge SWE-bench Modal Canary & Multi-Repo Batch Runner (anti-leakage git scrubbing, default psf/requests eval network whitelist with --strict-offline-eval override, test_patch isolation, Astropy pytest compatibility, 120-turn budget, zero-LLM --re-eval, and billing circuit breaker).
- [Duhem Evaluation Lab Spin-Out & Repository Boundary](duhem_evaluation_handoff.md): Documents the spin-out of benchmarks/swe_bench into catclever/Duhem and the clean Ruby-vs-Python architectural boundary between Dalembert and Duhem.
