-- THIS IS WITH GROUP BUY Without PARTICIPANTS
-- -- ================================
-- -- GROUPS TABLE (MATCHES SQLALCHEMY)
-- -- ================================
-- CREATE TABLE IF NOT EXISTS groups (
--     id SERIAL PRIMARY KEY,

--     product_id TEXT NOT NULL,
--     product_name TEXT NOT NULL,
--     product_description TEXT,
--     product_price FLOAT NOT NULL,
--     product_remaining INTEGER NOT NULL,

--     seller_email TEXT NOT NULL,
--     shipping_fee FLOAT DEFAULT 20.0 NOT NULL,

--     max_participants INTEGER NOT NULL DEFAULT 10,
--     current_participants INTEGER DEFAULT 1,

--     pending_group_id INTEGER UNIQUE,

--     start_time TIMESTAMPTZ DEFAULT NOW() NOT NULL,
--     expiry_time TIMESTAMPTZ NOT NULL,

--     status TEXT NOT NULL DEFAULT 'OPEN'
-- );

-- -- ================================
-- -- PARTICIPANTS TABLE (MATCHES SQLALCHEMY)
-- -- ===============f=================
-- CREATE TABLE IF NOT EXISTS participants (
--     id SERIAL PRIMARY KEY,

--     group_id INTEGER NOT NULL REFERENCES groups(id),
--     user_id INTEGER NOT NULL,

--     quantity_held INTEGER NOT NULL,

--     deposit_paid BOOLEAN NOT NULL DEFAULT FALSE,
--     balance_paid BOOLEAN NOT NULL DEFAULT FALSE,

--     deposit_amount FLOAT,
--     balance_amount FLOAT,

--     deposit_time TIMESTAMPTZ,
--     balance_time TIMESTAMPTZ,

--     payment_link_deposit TEXT,
--     payment_link_full TEXT,

--     pending_refund BOOLEAN NOT NULL DEFAULT FALSE,

--     joined_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
-- );

-- -- ================================
-- -- PENDING GROUPS TABLE
-- -- ================================
-- CREATE TABLE IF NOT EXISTS pending_groups (
--     id SERIAL PRIMARY KEY,

--     temp_id INTEGER UNIQUE,
--     user_id INTEGER NOT NULL,

--     product_id TEXT NOT NULL,
--     product_quantity INTEGER NOT NULL,
--     max_participants INTEGER NOT NULL,
--     deposit_amount FLOAT NOT NULL,

--     created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
--     payment_link_deposit TEXT
-- );

-- -- ================================
-- -- SEED GROUPBUY DATA
-- -- ================================

-- INSERT INTO groups (
--     product_id, product_name, product_description,
--     product_price, product_remaining, seller_email,
--     shipping_fee, max_participants, current_participants,
--     start_time, expiry_time, status
-- )
-- VALUES
-- ('1','Dyson Supersonic Hair Dryer','High-speed, high-performance dryer',599.00,25,'bunnyje03@gmail.com',20,10,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('2','Nintendo Switch OLED','Latest OLED model of Nintendo Switch',469.00,40,'bunnyje03@gmail.com',20,12,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('3','iPad Air (2024)','10.9-inch display, M2 chip',899.00,15,'bunnyje03@gmail.com',20,8,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('4','Uniqlo AIRism T-Shirt Pack','3-pack breathable AIRism tees',39.90,200,'bunnyje03@gmail.com',20,20,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('5','MUJI Aroma Diffuser','Ultrasonic aroma diffuser with light',89.00,50,'bunnyje03@gmail.com',20,15,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('6','Logitech MX Master 3S','Precision productivity mouse',169.00,35,'bunnyje03@gmail.com',20,10,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('7','Starbucks VIA Coffee Pack','12 sachets instant micro-ground coffee',18.90,120,'bunnyje03@gmail.com',20,30,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('8','Xiaomi Portable Vacuum','USB-C rechargeable mini vacuum',49.90,80,'bunnyje03@gmail.com',20,12,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('9','Kindle Paperwhite 11th Gen','300ppi waterproof reader',239.00,25,'bunnyje03@gmail.com',20,10,0,NOW(),NOW()+INTERVAL '7 days','OPEN'),
-- ('10','Sony WH-1000XM5','Noise-cancelling wireless headphones',549.00,20,'bunnyje03@gmail.com',20,8,0,NOW(),NOW()+INTERVAL '7 days','OPEN');

-- ================================
-- SEED PARTICIPANTS
-- ================================
-- INSERT INTO participants (group_id, user_id, quantity_held)
-- VALUES
-- (1, 101, 2),
-- (1, 102, 1),
-- (1, 103, 1),

-- (2, 201, 1),
-- (2, 202, 2),

-- (3, 301, 1),

-- (4, 401, 2),
-- (4, 402, 1),
-- (4, 403, 1),

-- (5, 501, 1);


-- THIS IS WITH GROUP BUY W PARTICIPANTS
-- ================================
-- GROUPS TABLE (MATCHES SQLALCHEMY)
-- ================================
CREATE TABLE IF NOT EXISTS groups (
    id SERIAL PRIMARY KEY,

    product_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    product_description TEXT,
    product_price FLOAT NOT NULL,
    product_remaining INTEGER NOT NULL,

    seller_email TEXT NOT NULL,
    shipping_fee FLOAT DEFAULT 20.0 NOT NULL,

    max_participants INTEGER NOT NULL DEFAULT 10,
    current_participants INTEGER DEFAULT 1,

    pending_group_id INTEGER UNIQUE,

    start_time TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    expiry_time TIMESTAMPTZ NOT NULL,

    status TEXT NOT NULL DEFAULT 'OPEN'
);

-- ================================
-- PARTICIPANTS TABLE (MATCHES SQLALCHEMY)
-- ================================
CREATE TABLE IF NOT EXISTS participants (
    id SERIAL PRIMARY KEY,

    group_id INTEGER NOT NULL REFERENCES groups(id),
    user_id INTEGER NOT NULL,

    quantity_held INTEGER NOT NULL,

    deposit_paid BOOLEAN NOT NULL DEFAULT FALSE,
    balance_paid BOOLEAN NOT NULL DEFAULT FALSE,

    deposit_amount FLOAT,
    balance_amount FLOAT,

    deposit_time TIMESTAMPTZ,
    balance_time TIMESTAMPTZ,

    payment_link_deposit TEXT,
    payment_link_full TEXT,

    pending_refund BOOLEAN NOT NULL DEFAULT FALSE,

    joined_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,

    pending_temp_id INTEGER
);

-- ================================
-- PENDING GROUPS TABLE
-- ================================
CREATE TABLE IF NOT EXISTS pending_groups (
    id SERIAL PRIMARY KEY,

    temp_id INTEGER UNIQUE,
    user_id INTEGER NOT NULL,

    product_id TEXT NOT NULL,
    product_quantity INTEGER NOT NULL,
    max_participants INTEGER NOT NULL,
    deposit_amount FLOAT NOT NULL,

    created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    payment_link_deposit TEXT
);

-- ================================
-- SEED GROUPBUY DATA
-- (2 groups, each 1 participant short)
-- ================================
INSERT INTO groups (
    product_id, product_name, product_description,
    product_price, product_remaining, seller_email,
    shipping_fee, max_participants, current_participants,
    pending_group_id,start_time, expiry_time, status
)
VALUES
-- GROUP 1: Dyson V12 Detect Slim → max 5, current 3
('1','Dyson V12 Detect Slim','High-performance suction with advanced filtration',
 699.00,25,'seller@example.com',20,5,3,11122,NOW(),NOW()+INTERVAL '7 days','OPEN'),

-- GROUP 2: Nintendo Switch OLED → max 5, current 4
('2','Nintendo Switch OLED','Latest OLED version of Nintendo Switch',
 469.00,40,'seller@example.com',20,5,4,22233,NOW(),NOW()+INTERVAL '7 days','OPEN');

-- ================================
-- SEED PARTICIPANTS
-- (Each group has 4/5 filled)
-- ================================

-- GROUP 1 participants
INSERT INTO participants (group_id, user_id, quantity_held, deposit_paid, balance_paid, deposit_amount, balance_amount)
VALUES
(1, 11, 1, TRUE, FALSE, 4, 699.00),
(1, 21, 1, TRUE, FALSE, 4, 699.00),
(1, 21, 2, TRUE, FALSE, 4, 699.00);  -- user 21 buys 2 units

-- GROUP 2 participants
INSERT INTO participants (group_id, user_id, quantity_held, deposit_paid, balance_paid, deposit_amount, balance_amount)
VALUES
(2, 11, 1, TRUE, FALSE, 4, 469.00),
(2, 21, 1, TRUE, FALSE, 4, 469.00),
(2, 31, 1, TRUE, FALSE, 4, 469.00),
(2, 41, 2, TRUE, FALSE, 4, 469.00);  -- user 41 buys 2 units