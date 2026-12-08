from conftest import AUTH, TOKEN

from msg_gw import widget


def test_widget_key_requires_app_token_and_unlocks_only_the_widget(client):
    assert client.get("/widget/key").status_code == 401
    key = client.get("/widget/key", headers=AUTH).json()["key"]
    assert key == widget.widget_key(TOKEN) and key != TOKEN
    assert client.get("/chats", headers={"Authorization": f"Bearer {key}"}).status_code == 401


def test_widget_rejects_missing_or_wrong_key(client):
    assert client.get("/widget").status_code == 401
    assert client.get("/widget?k=wrong").status_code == 401


def test_widget_summary_newest_first_with_unread_marks(client):
    body = client.get(f"/widget?k={widget.widget_key(TOKEN)}").json()
    lines = body["card"].split("\n")
    assert lines[0].startswith("TEXTS · ")
    assert lines[1].lstrip("* ").startswith("Jordan Lee")       # newest chat first
    assert "*Mom: hi" in body["card"]                             # unread marked
    assert body["recent"].split("\n")[0] == lines[0]


def test_text_limits_and_emoji_stripped():
    chats = [{"name": f"Person {i} 😀", "lastText": "🎉 party " + "x" * 300, "unread": i % 2 == 0,
              "fromMe": False} for i in range(25)]
    out = widget.build_text(chats, 0)
    for field, max_lines in (("card", 10), ("recent", 6), ("status", 4)):
        assert len(out[field].encode()) <= 512
        assert len(out[field].split("\n")) <= max_lines
    assert "😀" not in out["card"] and "🎉" not in out["recent"]
    assert "*Person 0: party" in out["card"]
    assert widget.build_text([], 0)["card"].startswith("TEXTS · all read\nNo conversations")


def test_key_changes_with_app_token():
    assert widget.widget_key("a" * 32) != widget.widget_key("b" * 32)
    assert widget.valid_key(widget.widget_key("a" * 32), "a" * 32)
    assert not widget.valid_key("", "a" * 32)


def test_long_chat_list_auto_scrolls_each_request():
    from msg_gw import widget
    chats = [{"name": f"Person {i}", "lastText": "hi", "unread": False} for i in range(20)]
    first = widget.build_text(chats, 0, tick=0)["card"].split("\n")
    second = widget.build_text(chats, 0, tick=1)["card"].split("\n")
    assert first[0].endswith(" 1/21") and second[0].endswith(" 5/21")
    assert " Person 0:" in first[1] and " Person 4:" in second[1]
    cursor = widget.ScrollCursor()
    assert [cursor.advance() for _ in range(3)] == [0, 1, 2]
