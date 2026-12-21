# Executable scenarios for area POKEDEX.
# Story: product/stories/POKEDEX.md
# Decision: none — back-filled for shipped behaviour under the DEC-003 chain (no product decision governs it).
# Automated in: test_ui.py (Playwright). Each test cites its scenario ID in its docstring.

Feature: Sprites and navigation in the Pokédex

  # POKEDEX-1 · DEC-003
  Scenario: POKEDEX-1a A Pokémon with no animated sprite shows its still sprite
    Given I am viewing Generation IX
    When I select Pecharunt (#1025)
    Then its sprite is the still image for #1025
    And no image request goes to the animated set for #1025

  # POKEDEX-1 · DEC-003
  Scenario: POKEDEX-1b A Pokémon with an animated sprite still animates
    Given I am viewing Generation I
    When I select Charizard (#6)
    Then its sprite is the animated image for #6

  # POKEDEX-1 · DEC-003
  Scenario: POKEDEX-1c A late Generation IX Pokémon that has an animated sprite keeps it
    Given I am viewing Generation IX
    When I select Wo-Chien (#1001)
    Then its sprite is the animated image for #1001

  # POKEDEX-2 · DEC-003
  Scenario: POKEDEX-2a A cross-generation evolution link clears the search
    Given I am viewing Generation II
    And I have searched for "Togepi"
    When I open the Evolution tab and click Togekiss
    Then I am viewing Generation IV with Togekiss (#468) selected
    And the search box is empty
    And I do not see "No Pokémon match that search"

  # POKEDEX-2 · DEC-003
  Scenario: POKEDEX-2b An evolution link within a generation lands on the target
    Given I am viewing Generation I
    And I have searched for "Charmander"
    When I open the Evolution tab and click Charizard
    Then Charizard (#6) is selected
    And the search box is empty

  # POKEDEX-2 · DEC-003
  Scenario: POKEDEX-2c "Surprise me!" clears the search
    Given I am viewing Generation I
    And I have searched for "Pikachu"
    When I click "Surprise me!"
    Then the search box is empty
    And the selected Pokémon is the one "Surprise me!" chose

  # POKEDEX-2 · DEC-003
  Scenario: POKEDEX-2d Typing a search still moves the selection to the first match
    Given I am viewing Generation I with Bulbasaur (#1) selected
    When I search for "Charm"
    Then Charmander (#4) is selected

  # POKEDEX-3 · DEC-003
  Scenario Outline: POKEDEX-3a A symbol in the search never breaks the page
    Given I am viewing Generation I
    When I search for "<text>"
    Then I see "No Pokémon match that search"
    And I do not see an error
    Examples:
      | text |
      | (    |
      | [    |
      | +    |
      | *    |
      | ?    |
      | \\   |

  # POKEDEX-3 · DEC-003
  Scenario: POKEDEX-3b A full stop matches only names that contain one
    Given I am viewing Generation I
    When I search for "."
    Then only Mr. Mime (#122) is shown

  # POKEDEX-3 · DEC-003
  Scenario: POKEDEX-3c Ordinary searches still ignore capital letters
    Given I am viewing Generation I
    When I search for "CHARM"
    Then Charmander (#4) is selected
