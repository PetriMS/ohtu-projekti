import pytest

from modules.database import OhtuDatabase, init_database


@pytest.fixture
def database():
    db = OhtuDatabase(":memory:")
    db.create_table()
    yield db
    db.conn.close()


def add_reference(db, **overrides):
    values = {
        "reftype": "book",
        "tag": "test-key",
        "author": "Test Author",
        "title": "Test Title",
        "journal": "Test Journal",
        "year": 2024,
        "doi": "10.1234/test",
    }
    values.update(overrides)
    db.add_reference(**values)


def test_create_table_is_idempotent(database):
    database.create_table()
    database.create_table()

    assert database.get_references() == []


def test_add_and_get_reference(database):
    add_reference(database)

    [reference] = database.get_references()
    assert reference["reftype"] == "book"
    assert reference["tag"] == "test-key"
    assert reference["author"] == "Test Author"
    assert reference["title"] == "Test Title"
    assert reference["journal"] == "Test Journal"
    assert reference["year"] == 2024
    assert reference["doi"] == "10.1234/test"


def test_add_reference_accepts_optional_fields_as_none(database):
    add_reference(database, journal=None, year=None, doi=None)

    [reference] = database.get_references()
    assert reference["journal"] is None
    assert reference["year"] is None
    assert reference["doi"] is None


def test_add_reference_ignores_duplicate_doi(database):
    add_reference(database)
    add_reference(database, tag="second", title="Second Title")

    references = database.get_references()
    assert len(references) == 1
    assert references[0]["title"] == "Test Title"


def test_add_reference_treats_sql_like_text_as_data(database):
    unsafe_title = "Title'); DROP TABLE reference;--"
    add_reference(database, title=unsafe_title)

    [reference] = database.get_references()
    assert reference["title"] == unsafe_title


def test_update_reference_changes_all_editable_fields(database):
    add_reference(database)
    reference_id = database.get_references()[0]["id"]

    database.update_reference(
        reference_id,
        reftype="article",
        tag="updated-key",
        author="Updated Author",
        title="Updated Title",
        journal=None,
        year=2025,
        doi="10.1234/updated",
        details="publisher=self",
    )

    [reference] = database.get_references()
    assert reference == {
        "id": reference_id,
        "reftype": "article",
        "tag": "updated-key",
        "author": "Updated Author",
        "title": "Updated Title",
        "journal": None,
        "year": 2025,
        "doi": "10.1234/updated",
        "details": "publisher=self",
    }


def test_update_nonexistent_reference_changes_nothing(database):
    add_reference(database)
    before = database.get_references()

    database.update_reference(999, "book", "key", "Author", "Title", None, None, None)

    assert database.get_references() == before


def test_update_with_duplicate_doi_is_ignored(database):
    add_reference(database)
    add_reference(database, tag="second", title="Second Title", doi="10.1234/second")
    second_id = database.get_references()[1]["id"]

    database.update_reference(
        second_id, "book", "second", "Author", "Updated", None, None, "10.1234/test"
    )

    second = next(row for row in database.get_references() if row["id"] == second_id)
    assert second["title"] == "Second Title"
    assert second["doi"] == "10.1234/second"


def test_delete_reference_removes_only_matching_record(database):
    add_reference(database)
    add_reference(database, tag="second", doi="10.1234/second")
    references = database.get_references()
    deleted_id = references[0]["id"]
    remaining_id = references[1]["id"]

    database.delete_reference(deleted_id)

    assert [row["id"] for row in database.get_references()] == [remaining_id]


def test_delete_nonexistent_reference_changes_nothing(database):
    add_reference(database)
    before = database.get_references()

    database.delete_reference(999)

    assert database.get_references() == before


def test_init_database_creates_example_references(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    init_database()
    seeded_database = OhtuDatabase()
    try:
        references = seeded_database.get_references()
    finally:
        seeded_database.conn.close()

    assert {reference["tag"] for reference in references} == {"bell", "shannon"}


def test_delete_reference_cleans_links_and_updates_filter(database):
    add_reference(database, categories=["shared"])
    add_reference(database, tag="second", doi=None, categories=["shared", "unique"])
    deleted_id = database.get_references()[1]["id"]

    database.delete_reference(deleted_id)
    add_reference(database, tag="replacement", doi=None)

    assert database.get_categories_for_reference(deleted_id) == []
    assert database.get_used_category_names() == ["shared"]
    assert {row["category"] for row in database.get_categories()} == {"shared", "unique"}


def test_schema_setup_cleans_legacy_dangling_links(database):
    add_reference(database, categories=["legacy"])
    database.conn.execute("PRAGMA foreign_keys = OFF")
    database.delete_reference(database.get_references()[0]["id"])
    database.conn.execute("PRAGMA foreign_keys = ON")

    database.create_table()
    add_reference(database, tag="replacement")

    assert database.get_used_category_names() == []
    assert database.get_categories_for_reference(database.get_references()[0]["id"]) == []


def test_category_linking_and_queries_by_id_name_and_reference(database):
    add_reference(database, categories=["science", "science", "books"])
    add_reference(database, tag="second", doi=None)
    [reference, second] = database.get_references()
    categories = database.get_categories()
    science = next(row for row in categories if row["category"] == "science")

    database.add_category("science")
    database.add_category_to_reference(reference["id"], science["id"])
    database.add_category_to_reference_by_name("second", "science")
    database.add_category_to_reference_by_name("missing", "science")

    assert {row["tag"] for row in database.get_references_by_category(science["id"])} == {"test-key", "second"}
    assert {row["tag"] for row in database.get_references_by_category_name("science")} == {"test-key", "second"}
    assert {row["category"] for row in database.get_categories_for_reference(reference["id"])} == {"science", "books"}
    assert database.get_categories_for_reference(second["id"])[0]["category"] == "science"
    assert database.get_used_category_names() == ["science", "books"]
    assert database.get_references_by_category(999) == []
    assert database.get_references_by_category_name("absent") == []


def test_update_categories_only_when_requested_and_only_for_existing_reference(database):
    add_reference(database, categories=["old"])
    reference_id = database.get_references()[0]["id"]
    database.update_reference(reference_id, "book", "test-key", "Author", "Title", None, None, None)
    assert [row["category"] for row in database.get_categories_for_reference(reference_id)] == ["old"]

    database.update_reference(reference_id, "book", "test-key", "Author", "Title", None, None, None, categories=[])
    assert database.get_categories_for_reference(reference_id) == []
    assert database.get_used_category_names() == []
    database.update_reference(999, "book", "missing", "Author", "Title", None, None, None, categories=["unused"])
    assert database.get_categories_for_reference(999) == []


def test_category_foreign_keys_and_duplicate_tag_errors(database):
    add_reference(database)
    with pytest.raises(Exception):
        database.add_category_to_reference(999, 999)
    error = database.add_reference("book", "test-key", "Author", "Title", None, None, None)
    assert error is not None and "UNIQUE constraint failed" in error
