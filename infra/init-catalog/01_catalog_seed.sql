-- ======================================
-- PRODUCT TABLE (matches JPA entity)
-- ======================================

CREATE TABLE IF NOT EXISTS product (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    price NUMERIC(10,2) NOT NULL,
    stock INTEGER NOT NULL,
    reserved INTEGER NOT NULL DEFAULT 0
);

-- ======================================
-- SEED DATA (K-pop & overseas exclusives)
-- ======================================
INSERT INTO product (description, name, price, reserved, stock) VALUES
('High-performance suction with advanced filtration', 'Dyson V12 Detect Slim', 699.00, 4, 25),
('Latest OLED version of Nintendo Switch', 'Nintendo Switch OLED', 469.00, 5, 40),
('10.9-inch display, M2 chip', 'iPad Air (2024)', 899.00, 0, 15),
('3-pack breathable AIRism tees', 'Uniqlo AIRism T-Shirt Pack', 39.90, 0, 200),
('Ultrasonic aroma diffuser with light', 'MUJI Aroma Diffuser', 89.00, 0, 50),
('Precision productivity mouse', 'Logitech MX Master 3S', 169.00, 0, 35),
('12 sachets instant micro-ground coffee', 'Starbucks VIA Coffee Pack', 18.90, 0, 120),
('USB-C rechargeable mini vacuum', 'Xiaomi Portable Vacuum', 49.90, 0, 80),
('Waterproof reading device 300ppi', 'Kindle Paperwhite 11th Gen', 239.00, 0, 25),
('Wireless noise-cancelling headphones', 'Sony WH-1000XM5', 549.00, 0, 20);
