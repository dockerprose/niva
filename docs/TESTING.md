# Testing (Phase 4)
28 tests pass: Phase2 (3), Phase3 (8), TC-01..TC-18 (17 checks, TC-05/06 combined).
Run: python -m pytest tests -q
Pending live: Supabase signup, second-user RLS, browser screens — need Abhi Supabase keys.
Bug fixed: Hinglish expiry question picked wrong sentence; synonym+digit scoring fixed, TC-14 passes.
