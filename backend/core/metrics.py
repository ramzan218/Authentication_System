from prometheus_client import Counter

story_gen_success = Counter("story_gen_success_total", "Story generation successes")
story_gen_failure = Counter("story_gen_failure_total", "Story generation failures")