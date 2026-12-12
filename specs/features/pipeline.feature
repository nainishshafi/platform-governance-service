Feature: GitLab CI template rendering
  Background:
    Given the service is running with API key "test-key"

  @REQ-004
  Scenario: Java template contains security gates and manual prod deploy
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {"language": "java", "deploy_environments": ["prod"]}
      """
    Then the JSON field "gitlab_ci_yaml" contains "gitleaks detect"
    And the JSON field "gitlab_ci_yaml" contains "mvn -B verify"
    And the JSON field "gitlab_ci_yaml" contains "when: manual"

  @REQ-004
  Scenario: Unknown language is rejected
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {"language": "cobol"}
      """
    Then the status is 422
  @REQ-004
  Scenario: Duplicate deploy environments are rejected
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {"deploy_environments": ["dev", "dev"]}
      """
    Then the status is 422
  @REQ-004
  Scenario: Security jobs invoke real scanners, not placeholders
    When I send POST /pipeline/render with a valid key and JSON:
      """
      {"language": "python"}
      """
    Then the JSON field "gitlab_ci_yaml" contains "sonar-scanner"
    And the JSON field "gitlab_ci_yaml" contains "IQ_CLI_JAR"
    And the JSON field "gitlab_ci_yaml" contains "gitleaks detect"
    And the JSON field "gitlab_ci_yaml" does not contain "echo \"run"