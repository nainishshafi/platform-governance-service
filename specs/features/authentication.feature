Feature: API key authentication
  Background:
    Given the service is running with API key "test-key"

  @REQ-001
  Scenario Outline: Governed routes reject missing or bad keys
    When I send <method> <path> without a key
    Then the status is 401
    When I send <method> <path> with key "bad"
    Then the status is 401

    Examples:
      | method | path             |
      | POST   | /scan/secrets    |
      | POST   | /config/audit    |
      | POST   | /pipeline/render |
      | POST   | /spec/trace      |
      | GET    | /audit           |

  @REQ-001
  Scenario: Health is public
    When I send GET /health without a key
    Then the status is 200
    And the JSON field "status" equals "ok"
  @REQ-001
  Scenario: Rejections advertise the auth scheme
    When I send GET /audit without a key
    Then the status is 401
    And the response header "WWW-Authenticate" equals "ApiKey"

  @REQ-001
  Scenario: Interactive docs are disabled by default
    When I send GET /docs without a key
    Then the status is 404

  @REQ-001
  Scenario: Interactive docs can be enabled explicitly
    Given the service is running with API key "test-key" and settings {"docs_enabled": true}
    When I send GET /docs without a key
    Then the status is 200

  @REQ-009
  Scenario: Clients over the rate limit are throttled
    Given the service is running with API key "test-key" and settings {"rate_limit_per_minute": 3}
    When I send GET /audit with a valid key
    And I send GET /audit with a valid key
    And I send GET /audit with a valid key
    Then the status is 200
    When I send GET /audit with a valid key
    Then the status is 429
    And the response header "Retry-After" equals "60"