# --- Index route tests ---


def test_given_root_url_when_get_index_then_redirects_to_users(client):
    response = client.get("/")

    assert response.status_code == 302
    assert "/users" in response.headers["Location"]


# --- List users route tests ---


def test_given_no_users_when_get_users_then_shows_no_users_message(client):
    response = client.get("/users")

    assert response.status_code == 200
    assert b"No users found" in response.data


def test_given_sample_users_when_get_users_then_shows_user_data(client, sample_users):
    response = client.get("/users")

    assert response.status_code == 200
    assert b"jdoe" in response.data
    assert b"Jane" in response.data
    assert b"bsmith" in response.data
    assert b"Bob" in response.data


# --- Add user route tests ---


def test_given_add_page_when_get_add_then_renders_form(client):
    response = client.get("/users/add")

    assert response.status_code == 200
    assert b"Add User" in response.data
    assert b"username" in response.data


def test_given_valid_user_data_when_post_add_then_redirects_to_users(client):
    response = client.post("/users/add", data={
        "username": "newuser",
        "first_name": "New",
        "last_name": "User",
        "email": "new@example.com",
        "location": "NYC",
        "department": "Sales",
    })

    assert response.status_code == 302
    assert "/users" in response.headers["Location"]


def test_given_valid_user_data_when_post_add_then_user_appears_in_list(client):
    client.post("/users/add", data={
        "username": "newuser",
        "first_name": "New",
        "last_name": "User",
        "email": "new@example.com",
    })

    response = client.get("/users")

    assert b"newuser" in response.data
    assert b"New" in response.data


def test_given_valid_user_data_when_post_add_then_flash_message_shown(client):
    response = client.post("/users/add", data={
        "username": "newuser",
        "first_name": "New",
        "last_name": "User",
        "email": "new@example.com",
    }, follow_redirects=True)

    assert b"User added successfully" in response.data


# --- Edit user route tests ---


def test_given_existing_user_when_get_edit_then_renders_prepopulated_form(
    client, sample_users,
):
    response = client.get("/users/test-id-1/edit")

    assert response.status_code == 200
    assert b"jdoe" in response.data
    assert b"Jane" in response.data
    assert b"Doe" in response.data


def test_given_nonexistent_user_when_get_edit_then_redirects_to_users(client):
    response = client.get("/users/nonexistent-id/edit")

    assert response.status_code == 302
    assert "/users" in response.headers["Location"]


def test_given_nonexistent_user_when_get_edit_then_flash_not_found(client):
    response = client.get("/users/nonexistent-id/edit", follow_redirects=True)

    assert b"User not found" in response.data


def test_given_existing_user_when_post_edit_then_redirects_to_users(
    client, sample_users,
):
    response = client.post("/users/test-id-1/edit", data={
        "username": "jdoe_updated",
        "first_name": "Janet",
        "last_name": "Doe",
        "email": "janet@example.com",
        "location": "Seattle, WA",
        "department": "Engineering",
    })

    assert response.status_code == 302
    assert "/users" in response.headers["Location"]


def test_given_existing_user_when_post_edit_then_updates_user_data(
    client, sample_users,
):
    client.post("/users/test-id-1/edit", data={
        "username": "jdoe_updated",
        "first_name": "Janet",
        "last_name": "Doe",
        "email": "janet@example.com",
        "location": "Seattle, WA",
        "department": "Engineering",
    })

    response = client.get("/users")

    assert b"jdoe_updated" in response.data
    assert b"Janet" in response.data


def test_given_existing_user_when_post_edit_then_flash_message_shown(
    client, sample_users,
):
    response = client.post("/users/test-id-1/edit", data={
        "username": "jdoe_updated",
        "first_name": "Janet",
        "last_name": "Doe",
        "email": "janet@example.com",
        "location": "Seattle, WA",
        "department": "Engineering",
    }, follow_redirects=True)

    assert b"User updated successfully" in response.data


def test_given_nonexistent_user_when_post_edit_then_redirects_with_flash(client):
    response = client.post("/users/nonexistent-id/edit", data={
        "username": "ghost",
        "first_name": "Ghost",
        "last_name": "User",
        "email": "ghost@example.com",
    }, follow_redirects=True)

    assert b"User not found" in response.data


# --- Delete user route tests ---


def test_given_existing_user_when_post_delete_then_redirects_to_users(
    client, sample_users,
):
    response = client.post("/users/test-id-1/delete")

    assert response.status_code == 302
    assert "/users" in response.headers["Location"]


def test_given_existing_user_when_post_delete_then_user_removed_from_list(
    client, sample_users,
):
    client.post("/users/test-id-1/delete")

    response = client.get("/users")

    assert b"jdoe" not in response.data
    assert b"bsmith" in response.data


def test_given_existing_user_when_post_delete_then_flash_success(
    client, sample_users,
):
    response = client.post("/users/test-id-1/delete", follow_redirects=True)

    assert b"User deleted successfully" in response.data


def test_given_nonexistent_user_when_post_delete_then_flash_not_found(client):
    response = client.post("/users/nonexistent-id/delete", follow_redirects=True)

    assert b"User not found" in response.data
