"""Integration test verifying full Book I DAG + geometry + validation pipeline."""

from src.services.explorer_service import EuclidExplorerService
from src.services.validator import ConstructionValidator


def test_end_to_end_gui_input_to_proof_playback_pipeline():
    a, b = ConstructionValidator.parse_base_points("-2.0", "-1.0", "1.5", "0.5")
    delay = ConstructionValidator.validate_delay_ms(900)
    assert delay == 900

    svc = EuclidExplorerService(point_a=a, point_b=b, initial_proof_id="I.46")
    visited_steps = [svc.current_step().step_number]
    while not svc.is_at_last_step():
        visited_steps.append(svc.next_step().step_number)

    assert visited_steps == [1, 2, 3, 4]
    assert "I.1" in svc.active_detail.ancestors
    assert "Prop I.46: Construct a Square" in svc.export_proof_report()
