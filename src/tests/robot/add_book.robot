*** Settings ***
Library           robot_library.py
Suite Teardown    Stop Application
Test Setup        Clear References

*** Test Cases ***
Add Book Through The Form
    Add Book    robot-story-book    Test Author    Test Book
    Book Should Be Stored And Visible    robot-story-book    Test Book

Delete Selected Book
    Add Book    robot-delete-book    Test Author    Book To Delete
    Select Book    robot-delete-book
    Delete Selected Book
    Book Should Be Deleted    robot-delete-book

Optional Year Can Be Omitted
    [Tags]    Sprint 3    OHTU-60
    [Documentation]    Acceptance: a reference can be saved without a year, and the saved value remains empty.
    Add Book Without Year    robot-no-year    Test Author    Book Without Year
    Reference Should Have No Year    robot-no-year

Category Dropdown Loads Stored Categories
    [Tags]    Sprint 3    OHTU-16    OHTU-58    OHTU-72
    [Documentation]    Acceptance: a stored category appears as an option in the category dropdown.
    Add Book With Category    robot-category-book    Test Author    Category Book    Science
    Category Should Be Available    Science
    Reference Should Have Category    robot-category-book    Science

References Can Be Filtered By Category
    [Tags]    Sprint 3    OHTU-15    OHTU-73
    [Documentation]    Acceptance: choosing a category shows only references assigned to that category.
    Add Book With Category    robot-science-book    Test Author    Science Book    Science
    Add Book With Category    robot-history-book    Test Author    History Book    History
    Show Category    Science
    Visible Titles Should Be    Science Book

References Can Be Filtered By Search
    [Tags]    OHTU-14
    [Documentation]    Acceptance: entering a search term shows matching references and hides non-matching references.
    Add Book    robot-search-match    Test Author    Searchable Book
    Add Book    robot-search-other    Test Author    Different Book
    Search For    Searchable
    Visible Titles Should Be    Searchable Book
