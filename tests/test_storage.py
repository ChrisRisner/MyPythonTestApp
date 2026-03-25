import json

from app.storage import add_user, delete_user, get_all_users, get_user, update_user


# --- get_all_users tests ---


def test_given_missing_file_when_get_all_users_then_returns_empty_list(tmp_path):
    data_file = tmp_path / "test_users.json"

    result = get_all_users(str(data_file))

    assert result == []


def test_given_empty_array_file_when_get_all_users_then_returns_empty_list(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text("[]")

    result = get_all_users(str(data_file))

    assert result == []


def test_given_file_with_data_when_get_all_users_then_returns_user_list(tmp_path):
    data_file = tmp_path / "test_users.json"
    users = [{"id": "1", "name": "Alice"}, {"id": "2", "name": "Bob"}]
    data_file.write_text(json.dumps(users))

    result = get_all_users(str(data_file))

    assert result == users


# --- get_user tests ---


def test_given_existing_user_when_get_user_then_returns_user_dict(tmp_path):
    data_file = tmp_path / "test_users.json"
    users = [{"id": "abc", "name": "Alice"}]
    data_file.write_text(json.dumps(users))

    result = get_user(str(data_file), "abc")

    assert result == {"id": "abc", "name": "Alice"}


def test_given_nonexistent_user_when_get_user_then_returns_none(tmp_path):
    data_file = tmp_path / "test_users.json"
    users = [{"id": "abc", "name": "Alice"}]
    data_file.write_text(json.dumps(users))

    result = get_user(str(data_file), "xyz")

    assert result is None


def test_given_missing_file_when_get_user_then_returns_none(tmp_path):
    data_file = tmp_path / "test_users.json"

    result = get_user(str(data_file), "abc")

    assert result is None


# --- add_user tests ---


def test_given_new_user_when_add_user_then_generates_uuid_id(tmp_path):
    data_file = tmp_path / "test_users.json"

    result = add_user(str(data_file), {"name": "Alice"})

    assert "id" in result
    assert len(result["id"]) == 36  # UUID4 format


def test_given_new_user_when_add_user_then_persists_to_file(tmp_path):
    data_file = tmp_path / "test_users.json"

    added = add_user(str(data_file), {"name": "Alice"})

    stored = json.loads(data_file.read_text())
    assert len(stored) == 1
    assert stored[0]["id"] == added["id"]
    assert stored[0]["name"] == "Alice"


def test_given_existing_users_when_add_user_then_appends(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "existing", "name": "Bob"}]))

    add_user(str(data_file), {"name": "Alice"})

    stored = json.loads(data_file.read_text())
    assert len(stored) == 2


def test_given_missing_file_when_add_user_then_creates_file(tmp_path):
    data_file = tmp_path / "test_users.json"

    add_user(str(data_file), {"name": "Alice"})

    assert data_file.exists()
    stored = json.loads(data_file.read_text())
    assert len(stored) == 1


# --- update_user tests ---


def test_given_existing_user_when_update_user_then_updates_fields(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice", "email": "old"}]))

    result = update_user(str(data_file), "abc", {"name": "Alice", "email": "new"})

    assert result["email"] == "new"


def test_given_existing_user_when_update_user_then_preserves_id(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    result = update_user(str(data_file), "abc", {"name": "Updated"})

    assert result["id"] == "abc"


def test_given_nonexistent_user_when_update_user_then_returns_none(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    result = update_user(str(data_file), "xyz", {"name": "Ghost"})

    assert result is None


def test_given_existing_user_when_update_user_then_persists_changes(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    update_user(str(data_file), "abc", {"name": "Updated"})

    stored = json.loads(data_file.read_text())
    assert stored[0]["name"] == "Updated"
    assert stored[0]["id"] == "abc"


# --- delete_user tests ---


def test_given_existing_user_when_delete_user_then_removes_from_file(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    delete_user(str(data_file), "abc")

    stored = json.loads(data_file.read_text())
    assert len(stored) == 0


def test_given_existing_user_when_delete_user_then_returns_true(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    result = delete_user(str(data_file), "abc")

    assert result is True


def test_given_nonexistent_user_when_delete_user_then_returns_false(tmp_path):
    data_file = tmp_path / "test_users.json"
    data_file.write_text(json.dumps([{"id": "abc", "name": "Alice"}]))

    result = delete_user(str(data_file), "xyz")

    assert result is False


def test_given_multiple_users_when_delete_user_then_preserves_others(tmp_path):
    data_file = tmp_path / "test_users.json"
    users = [{"id": "a", "name": "Alice"}, {"id": "b", "name": "Bob"}]
    data_file.write_text(json.dumps(users))

    delete_user(str(data_file), "a")

    stored = json.loads(data_file.read_text())
    assert len(stored) == 1
    assert stored[0]["id"] == "b"
