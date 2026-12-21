# Executable scenarios for area POKEDEX.
# Story: product/stories/POKEDEX.md
# Decision: none — back-filled for shipped behaviour under the DEC-003 chain (no product decision governs it).
# Automated in: test_ui.py (Playwright), except POKEDEX-9a, which is checked by hand in a new environment.
# Each test cites its scenario ID in its docstring.

Feature: The visual Pokédex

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

  # POKEDEX-4 · DEC-003
  Scenario: POKEDEX-4a An all-male Pokémon
    When I open Physical Traits for Tauros (#128)
    Then I see "♂ 100%" and not "Genderless"

  # POKEDEX-4 · DEC-003
  Scenario: POKEDEX-4b A genderless Pokémon
    When I open Physical Traits for Magnemite (#81)
    Then I see "Genderless"

  # POKEDEX-5 · DEC-003
  Scenario: POKEDEX-5a A dual-type Pokémon
    When I open Physical Traits for Charizard (#6)
    Then it is weak to Rock (4×), Water (2×) and Electric (2×)
    And it resists Bug and Grass (¼×), and Fighting, Steel, Fire and Fairy (½×)
    And it is immune to Ground
    And its attacks are strong against Bug, Steel, Grass, Ice and Fighting

  # POKEDEX-5 · DEC-003
  Scenario: POKEDEX-5b A single-type Pokémon
    When I open Physical Traits for Pikachu (#25)
    Then it is weak to Ground (2×) only

  # POKEDEX-6 · DEC-003
  Scenario: POKEDEX-6a No location data
    When I open Physical Traits for Sprigatito (#906)
    Then I see "We don't have location data for this Pokémon"
    And nothing says it can't be found in the wild

  # POKEDEX-6 · DEC-003
  Scenario: POKEDEX-6b More than three regions
    When I open Physical Traits for Caterpie (#10)
    Then I see Alola, Johto, Kalos, Kanto and Sinnoh

  # POKEDEX-7 · DEC-003
  Scenario: POKEDEX-7a Height
    When I open Physical Traits for Venusaur (#3, 2.0 m)
    Then I see "taller than most grown-ups"

  # POKEDEX-7 · DEC-003
  Scenario: POKEDEX-7b Weight
    When I view a Pokémon that weighs 15 to 40 kg
    Then it is not compared to a panda bear

  # POKEDEX-8 · DEC-003
  Scenario: POKEDEX-8a Local only
    When I start the app with its normal settings
    Then it listens on localhost only

  # POKEDEX-9 · DEC-003
  Scenario: POKEDEX-9a Fresh install
    Given a new environment built from the documented install steps
    Then the full test suite runs

  # POKEDEX-10 · DEC-003
  Scenario: POKEDEX-10a Catch score
    When I open Physical Traits for Rattata (#19)
    Then I see "Very Easy" and "Score: 255 out of 255"
    And I do not see "% catch chance"

  # POKEDEX-11 · DEC-003
  Scenario: POKEDEX-11a A Pokémon with other forms
    When I open Physical Traits for Charizard (#6)
    Then I see only Blaze and Solar Power (Hidden)

  # POKEDEX-12 · DEC-003
  Scenario: POKEDEX-12a Areas without a percentage
    When I open a region for Caterpie (#10)
    Then I see its areas and no "Encounter %"

  # POKEDEX-13 · DEC-003
  Scenario: POKEDEX-13a Meltan evolves
    When I open the Evolution tab for Meltan (#808)
    Then I see that it evolves into Melmetal

  # POKEDEX-13 · DEC-003
  Scenario: POKEDEX-13b Dipplin's weight
    When I open Physical Traits for Dipplin (#1011)
    Then its weight is 4.4 kg

  # POKEDEX-14 · DEC-003
  Scenario: POKEDEX-14a Evolution steps
    When I open the Evolution tab for Tyrogue (#236)
    Then I see "Some evolutions need extra steps that aren't shown here"

  # POKEDEX-14 · DEC-003
  Scenario: POKEDEX-14b Regions
    When I view the regions for Caterpie (#10)
    Then I see "This list may not be complete"

  # POKEDEX-15 · DEC-003
  Scenario: POKEDEX-15a Egg group names
    When I open Physical Traits for Bulbasaur (#1)
    Then its egg groups are "Monster / Grass"
