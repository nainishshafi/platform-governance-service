Feature: Audit trail
  Background:
    Given the service is running with API key "test-key"

  @REQ-006
  Scenario: Actions are recorded with a hashed actor
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {}
      """
    And I send GET /audit with a valid key
    Then the JSON field "entries[0].action" equals "pipeline.render"
    And the JSON field "entries[0].actor" starts with "key-"
    And the response text does not contain "test-key"
  @REQ-006
  Scenario: Audit entries can be persisted as JSON lines
    Given the service is running with API key "test-key" and settings {"audit_file": "<tmp>/audit.jsonl"}
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {}
      """
    Then the file "audit.jsonl" contains "pipeline.render"
    And the file "audit.jsonl" does not contain "test-key"