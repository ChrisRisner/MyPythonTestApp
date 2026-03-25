import json
import uuid


def _read_data(data_file):
    try:
        with open(data_file, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write_data(data_file, users):
    with open(data_file, "w") as f:
        json.dump(users, f, indent=2)


def get_all_users(data_file):
    return _read_data(data_file)


def get_user(data_file, user_id):
    users = _read_data(data_file)
    for user in users:
        if user["id"] == user_id:
            return user
    return None


def add_user(data_file, user_data):
    users = _read_data(data_file)
    new_user = {**user_data, "id": str(uuid.uuid4())}
    users.append(new_user)
    _write_data(data_file, users)
    return new_user


def update_user(data_file, user_id, user_data):
    users = _read_data(data_file)
    for i, user in enumerate(users):
        if user["id"] == user_id:
            user_data["id"] = user_id
            users[i] = user_data
            _write_data(data_file, users)
            return user_data
    return None


def delete_user(data_file, user_id):
    users = _read_data(data_file)
    original_len = len(users)
    users = [u for u in users if u["id"] != user_id]
    if len(users) < original_len:
        _write_data(data_file, users)
        return True
    return False
