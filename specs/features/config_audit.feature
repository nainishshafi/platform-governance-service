Feature: Configuration audit
  Background:
    Given the service is running with API key "test-key"

  @REQ-003
  Scenario: Unsafe prod configuration is flagged
    When I send POST /config/audit with a valid key and JSON:
      """
      {"environments": {
        "dev": {"DB_PASSWORD": "vault://kv/db", "ONLY_DEV": "1"},
        "prod": {"DB_PASSWORD": "plain-secret-1", "DEBUG": "true", "URL": "http://svc.internal"}}}
      """
    Then the JSON field "compliant" equals false
    And the JSON field "findings[*].code" includes "CONFIG_DRIFT"
    And the JSON field "findings[*].code" includes "PLAINTEXT_SECRET"
    And the JSON field "findings[*].code" includes "PROD_DEBUG_ENABLED"
    And the JSON field "findings[*].code" includes "PROD_INSECURE_URL"

  @REQ-003
  Scenario: Secret references are compliant
    When I send POST /config/audit with a valid key and JSON:
      """
      {"environments": {"prod": {"DB_PASSWORD": "aws-sm://db"}}}
      """
    Then the JSON field "compliant" equals true
    And the JSON field "findings" equals []
  @REQ-003
  Scenario: Numeric tuning settings are not treated as secrets
    When I send POST /config/audit with a valid key and JSON:
      """
      {"environments": {"prod": {"TOKEN_TTL_SECONDS": "3600", "FEATURE_SECRET_SCAN_ENABLED": "true"}}}
      """
    Then the JSON field "compliant" equals true
    And the JSON field "findings" equals []
  @REQ-003
  Scenario: DEBUG key is matched case-insensitively
    When I send POST /config/audit with a valid key and JSON:
      """
      {"environments": {"prod": {"debug": "true"}}}
      """
    Then the JSON field "findings[*].code" includes "PROD_DEBUG_ENABLED"