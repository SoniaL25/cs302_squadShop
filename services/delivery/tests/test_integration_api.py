def test_create_and_get_delivery_flow(client):
    # 1. create new delivery
    payload = {
        "groupbuy_id": 12345,
        "product_id": "P-999",  # string ✅
        "product_name": "Korean Fried Chicken Bucket",
        "recipients": [
            {
                "user_id": 101,  # integer ✅
                "address_line1": "123 Orchard Rd",
                "city": "Singapore",
                "state": "SG",
                "country": "Singapore",
                "postal_code": "238888",
                "quantity": 2,
            },
            {
                "user_id": 102,  # integer ✅
                "address_line1": "9 Battery Road",
                "city": "Singapore",
                "state": "SG",
                "country": "Singapore",
                "postal_code": "049910",
                "quantity": 1,
            },
        ],
    }

    # call POST /deliveries
    res = client.post("/deliveries", json=payload)
    assert res.status_code == 201
    body = res.json()

    # basic shape checks
    assert body["groupbuy_id"] == 12345
    assert body["status"] == "created"
    assert body["total_recipients"] == 2
    assert len(body["recipients"]) == 2
    assert body["recipients"][0]["user_id"] in (101, 102)

    # call GET /deliveries/{groupbuy_id}
    res2 = client.get("/deliveries/12345")
    assert res2.status_code == 200
    body2 = res2.json()

    assert body2["groupbuy_id"] == 12345
    assert len(body2["recipients"]) == 2

    # default per-recipient states right after creation
    for r in body2["recipients"]:
        assert r["delivery_status"] == "assigned"
        assert r["confirm_status"] is None
