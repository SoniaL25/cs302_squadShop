CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR UNIQUE,
    name VARCHAR,
    picture VARCHAR,
    google_id VARCHAR UNIQUE
);


CREATE TABLE IF NOT EXISTS user_addresses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id),
    street VARCHAR,
    city VARCHAR,
    state VARCHAR,
    postal_code VARCHAR,
    country VARCHAR
);

-- ================================
-- USER SEED DATA
-- ================================
INSERT INTO users (id, email, name, picture, google_id)
VALUES
(11, 'user11@example.com', 'Alice Tan', 'https://example.com/pics/user11.png', 'google-id-11'),
(21, 'user21@example.com', 'Josh Lim', 'https://example.com/pics/user21.png', 'google-id-21'),
(31, 'user31@example.com', 'Cheryl Ong', 'https://example.com/pics/user31.png', 'google-id-31'),
(41, 'user41@example.com', 'David Lee', 'https://example.com/pics/user41.png', 'google-id-41')
ON CONFLICT (id) DO NOTHING;


-- ================================
-- USER ADDRESS SEED DATA
-- ================================
INSERT INTO user_addresses (user_id, street, city, state, postal_code, country)
VALUES
(11, '10 Orchard Road', 'Singapore', 'Singapore', '238800', 'SG'),
(21, '22 Marina Boulevard', 'Singapore', 'Singapore', '018989', 'SG'),
(31, '55 Clementi Avenue', 'Singapore', 'Singapore', '129802', 'SG'),
(41, '100 Upper Bukit Timah Road', 'Singapore', 'Singapore', '588179', 'SG')
ON CONFLICT (user_id) DO NOTHING;



