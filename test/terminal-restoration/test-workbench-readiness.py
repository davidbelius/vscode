#!/usr/bin/env python3
"""Readiness boundaries: observed GUI state, never restored terminal counts."""
import unittest
from workbench_readiness import readiness, wait_ready, ReadinessFailure


def sample(**changes):
    return dict(generation=42, workbench=True, visibility="visible",
                remote="SSH: archsurface-test", remoteBusy=False, **changes)


class ReadinessTests(unittest.TestCase):
    def test_title_and_readme_do_not_prove_connection(self):
        state = sample()
        state.update(remote="Opening Remote...", title="workspace [SSH: archsurface-test]", body="README.md")
        self.assertEqual(readiness(state, "archsurface-test", None), "remote_connecting")

    def test_hidden_explorer_and_missing_terminals_do_not_block_readiness(self):
        self.assertEqual(readiness(sample(), "archsurface-test", None), "ready")

    def test_wrong_host_and_old_generation_are_rejected(self):
        self.assertEqual(readiness(sample(), "other", None), "wrong_remote")
        self.assertEqual(readiness(sample(), "archsurface-test", 42), "old_renderer")

    def test_busy_indicator_cannot_pass_with_connected_text(self):
        state = sample(); state["remoteBusy"] = True
        self.assertEqual(readiness(state, "archsurface-test", None), "remote_connecting")

    def test_local_workbench_does_not_need_remote_indicator(self):
        state = sample(); state["remote"] = ""
        self.assertEqual(readiness(state, "", None), "ready")

    def test_disconnected_is_separate_from_missing_terminals(self):
        state = sample(); state["remote"] = "Disconnected from SSH: archsurface-test"
        self.assertEqual(readiness(state, "archsurface-test", None), "remote_disconnected")

    def run_sequence(self, states, timeout=5, panel_tab=False):
        now = [0.0]; observations = iter(states); recorded = []
        def observe(_):
            result = next(observations)
            if isinstance(result, Exception): raise result
            return result
        def sleep(seconds): now[0] += seconds
        result = wait_ready(observe, "archsurface-test", None, timeout, recorded.append,
                            clock=lambda: now[0], sleep=sleep, panel_tab=panel_tab)
        return result, recorded

    def test_observes_delayed_connection_without_relaunch(self):
        opening = sample(); opening["remote"] = "Opening Remote..."
        result, recorded = self.run_sequence([opening, sample(), sample()])
        self.assertEqual([x["state"] for x in recorded], ["remote_connecting", "ready", "ready"])
        self.assertEqual(result["generation"], 42)

    def test_reconnect_resets_consecutive_ready_samples(self):
        opening = sample(); opening["remote"] = "Reconnecting to SSH: archsurface-test..."
        _, recorded = self.run_sequence([sample(), opening, sample(), sample()])
        self.assertEqual(len(recorded), 4)

    def test_generation_change_resets_consecutive_ready_samples(self):
        newer = sample(); newer["generation"] = 43
        _, recorded = self.run_sequence([sample(), newer, newer])
        self.assertEqual(len(recorded), 3)

    def test_timeout_preserves_connection_state_without_claiming_product_cause(self):
        opening = sample(); opening["remote"] = "Opening Remote..."
        with self.assertRaises(ReadinessFailure) as error:
            self.run_sequence([opening] * 4, timeout=2)
        self.assertEqual(error.exception.state, "remote_connecting")

    def test_transport_failure_is_never_zero_terminals(self):
        with self.assertRaises(ReadinessFailure) as error:
            self.run_sequence([TimeoutError("lost DevTools")] * 4, timeout=2)
        self.assertEqual(error.exception.state, "observation_unavailable")

    def test_connected_workbench_can_still_be_waiting_for_a_tab_to_click(self):
        restored = sample(); restored["panelTab"] = [150, 200]
        result, recorded = self.run_sequence([sample(), restored, restored], panel_tab=True)
        self.assertEqual([row["state"] for row in recorded], ["panel_tab_pending", "ready", "ready"])
        self.assertEqual(result["panelTab"], [150, 200])

    def test_missing_tab_is_not_automatically_created_or_skipped(self):
        with self.assertRaises(ReadinessFailure) as error:
            self.run_sequence([sample()] * 4, timeout=2, panel_tab=True)
        self.assertEqual(error.exception.state, "panel_tab_pending")


if __name__ == "__main__": unittest.main()
