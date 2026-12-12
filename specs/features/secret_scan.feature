Feature: Secret scanning
  Background:
    Given the service is running with API key "test-key"

  @REQ-002
  Scenario: Real secrets are found and redacted
    When I send POST /scan/secrets with a valid key and JSON:
      """
      {"files": {"a.py": "AWS = '<SYNTHETIC_AWS_KEY>'\nAPI_TOKEN = 'k3Jd9xQ2vLm8Zp0W'"}}
      """
    Then the status is 200
    And the JSON field "clean" equals false
    And the JSON field "findings[*].rule" includes "aws-access-key-id"
    And the JSON field "findings[*].rule" includes "generic-credential"
    And the response text does not contain "<SYNTHETIC_AWS_KEY>"

  @REQ-002
  Scenario: Placeholders and secret references are ignored
    When I send POST /scan/secrets with a valid key and JSON:
      """
      {"files": {"a.env": "password = changeme123\ntoken = ${CI_TOKEN}\nDB_SECRET = vault://kv/db"}}
      """
    Then the JSON field "clean" equals true

  @REQ-007
  Scenario: Oversized file is rejected
    When I send POST /scan/secrets with a valid key and a file of 2000 bytes
    Then the status is 413
  @REQ-008
  Scenario: Pathological input is scanned in linear time
    Given the service is running with API key "test-key" and settings {"max_blob_bytes": 300000, "max_request_bytes": 400000}
    When I send POST /scan/secrets with a valid key and a hyphenated line of 200000 bytes
    Then the status is 200
    And the request completes within 2 seconds

  @REQ-008
  Scenario: Oversized request body is rejected before parsing
    When I send POST /scan/secrets with a valid key and a raw body of 6000 bytes
    Then the status is 413