Feature: Requirement traceability
  Background:
    Given the service is running with API key "test-key"

  @REQ-005
  Scenario: Untested requirement lowers coverage
    When I send POST /spec/trace with a valid key and JSON:
      """
      {"spec": "REQ-001 a\nREQ-002 b", "tests": {"t.py": "REQ-001"}, "code": {"s.py": "REQ-001 REQ-002"}}
      """
    Then the JSON field "untested" equals ["REQ-002"]
    And the JSON field "unimplemented" equals []
    And the JSON field "coverage_pct" equals 50.0