Feature: Student supply reservations
  Students sign in, find supplies and reserve a product for pickup.

  @login
  Scenario Outline: Sign in with the <account> account
    Given the shop is open
    When I sign in with Excel account "<account>"
    Then the status reads "<message>"
    And the catalog is "<catalog>"

    Examples:
      | account          | message          | catalog |
      | valid            | Welcome, student | open    |
      | invalid          | Sign-in failed   | closed  |
      | unknown username | Sign-in failed   | closed  |

  @login
  Scenario Outline: Sign-in requires the <field> field
    Given the shop is open
    When I sign in with Excel account "<account>"
    Then the sign-in "<field>" is marked as required and empty
    And the catalog is "closed"

    Examples:
      | field    | account          |
      | Username | missing username |
      | Password | missing password |

  @search
  Scenario Outline: Search the catalog using <case>
    Given I am a signed-in student
    When I search using database case "<case>"
    Then the catalog matches the stored result

    Examples:
      | case    |
      | partial |
      | absent  |
      | exact   |

  @search
  Scenario: Browse the complete catalog before searching
    Given I am a signed-in student
    Then all three supplies are visible

  @search
  Scenario: Clearing a search restores the full catalog
    Given I am a signed-in student
    When I search using database case "partial"
    Then the catalog matches the stored result
    When I clear the product search
    Then all three supplies are visible

  @search
  Scenario: Replacing a no-match query shows matching supplies
    Given I am a signed-in student
    When I search using database case "absent"
    Then the catalog matches the stored result
    When I search using database case "exact"
    Then the catalog matches the stored result

  @redis
  Scenario Outline: Reserve <order> for pickup
    Given I am a signed-in student
    When I reserve the Redis order "<order>"
    Then the reservation identifies the product and student

    Examples:
      | order      |
      | stationery |
      | notebook   |

  @reservation
  Scenario: Reservation requires a pickup name
    Given I am a signed-in student
    When I try to reserve a supply without a pickup name
    Then the pickup name is marked as required and empty
    And the status reads "Welcome, student"

  @reservation
  Scenario: Reserve a second product in the same session
    Given I am a signed-in student
    When I reserve "Graph paper" for "Ali"
    Then the status reads "Reserved Graph paper for Ali"
    When I reserve "Drawing pencil" for "Sara"
    Then the status reads "Reserved Drawing pencil for Sara"
