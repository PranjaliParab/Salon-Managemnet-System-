-- =====================================================
-- Luxury Salon & Spa Management System - Database
-- =====================================================
-- Usage:
--   mysql -u root -p < salon.sql
-- =====================================================

DROP DATABASE IF EXISTS salon_db;
CREATE DATABASE salon_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE salon_db;

-- ----------- USERS -----------
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password VARCHAR(255) NOT NULL,
    address TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ----------- ADMINS -----------
CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(150),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ----------- SERVICES -----------
CREATE TABLE services (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(80),
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    duration_min INT DEFAULT 60,
    image VARCHAR(255),
    is_active TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ----------- STAFF -----------
CREATE TABLE staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    specialization VARCHAR(150),
    experience_years INT DEFAULT 0,
    rating DECIMAL(2,1) DEFAULT 5.0,
    bio TEXT,
    image VARCHAR(255),
    working_hours VARCHAR(80) DEFAULT '10:00 - 19:00',
    is_available TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ----------- BOOKINGS -----------
CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150),
    phone VARCHAR(20),
    service_id INT,
    staff_id INT,
    booking_date DATE NOT NULL,
    booking_time VARCHAR(20) NOT NULL,
    notes TEXT,
    status ENUM('Pending','Accepted','Rejected','Completed','Cancelled') DEFAULT 'Pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE SET NULL,
    FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE SET NULL
);

-- ----------- PAYMENTS -----------
CREATE TABLE payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT,
    amount DECIMAL(10,2) NOT NULL,
    method VARCHAR(40) DEFAULT 'Cash',
    status ENUM('Pending','Paid','Refunded') DEFAULT 'Pending',
    paid_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);

-- ----------- REVIEWS / FEEDBACK -----------
CREATE TABLE reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    name VARCHAR(120),
    rating INT DEFAULT 5,
    message TEXT,
    is_visible TINYINT(1) DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ----------- SETTINGS -----------
CREATE TABLE settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    site_name VARCHAR(120) DEFAULT 'Luxury Salon & Spa',
    logo VARCHAR(255) DEFAULT 'logo.png',
    email VARCHAR(150) DEFAULT 'contact@luxurysalon.com',
    phone VARCHAR(40) DEFAULT '+91 98765 43210',
    address TEXT,
    opening_hours VARCHAR(120) DEFAULT 'Mon - Sun : 10:00 AM - 9:00 PM',
    theme VARCHAR(40) DEFAULT 'gold-dark'
);

-- =====================================================
-- SEED DATA
-- =====================================================

INSERT INTO admins (username, password, email) VALUES
('admin', 'admin123', 'admin@luxurysalon.com');
-- NOTE: Default admin login -> username: admin , password: admin123

INSERT INTO services (name, category, description, price, duration_min, image) VALUES
('Signature Haircut', 'Haircut', 'Precision cut by senior stylist with wash & blow-dry.', 800.00, 45, 'https://images.unsplash.com/photo-1503951914875-452162b0f3f1?w=800'),
('Hair Spa Deluxe', 'Hair Spa', 'Deep conditioning hair spa with scalp massage.', 1500.00, 60, 'https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=800'),
('Glow Facial', 'Facial', 'Brightening facial for instant radiant skin.', 1800.00, 75, 'https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?w=800'),
('Bridal Makeup', 'Bridal Makeup', 'Premium bridal makeup with HD finish.', 12000.00, 180, 'https://images.unsplash.com/photo-1457972729786-0411a3b2b626?w=800'),
('Classic Manicure', 'Manicure', 'Nail shaping, cuticle care and polish.', 600.00, 40, 'https://images.unsplash.com/photo-1604654894610-df63bc536371?w=800'),
('Spa Pedicure', 'Pedicure', 'Foot soak, scrub and relaxing massage.', 800.00, 50, 'https://images.unsplash.com/photo-1519014816548-bf5fe059798b?w=800'),
('Skin Brightening Treatment', 'Skin Treatment', 'Advanced treatment for skin tone correction.', 2500.00, 90, 'https://images.unsplash.com/photo-1596755389378-c31d21fd1273?w=800'),
('Aroma Body Massage', 'Massage', 'Full body massage with essential oils.', 2200.00, 75, 'https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=800');

INSERT INTO staff (name, specialization, experience_years, rating, bio, image, working_hours) VALUES
('Aarav Mehta', 'Senior Hair Stylist', 8, 4.9, 'Award-winning stylist trained in Paris.', 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=600', '10:00 - 19:00'),
('Priya Sharma', 'Bridal Makeup Artist', 10, 5.0, 'Specialist in HD & airbrush bridal looks.', 'https://images.unsplash.com/photo-1580489944761-15a19d654956?w=600', '11:00 - 20:00'),
('Rohan Kapoor', 'Spa & Massage Therapist', 6, 4.8, 'Certified in Swedish and aromatherapy.', 'https://images.unsplash.com/photo-1607746882042-944635dfe10e?w=600', '10:00 - 19:00'),
('Neha Verma', 'Skin & Facial Expert', 7, 4.9, 'Dermatology-trained skin specialist.', 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=600', '10:00 - 18:00');

INSERT INTO reviews (name, rating, message) VALUES
('Sneha Iyer', 5, 'Absolutely loved my bridal makeup. Felt like a queen!'),
('Aditya Rao', 5, 'Best haircut and hair spa experience in town.'),
('Kavya Joshi', 4, 'Lovely ambience and very professional staff.');

INSERT INTO settings (site_name, email, phone, address, opening_hours) VALUES
('Luxury Salon & Spa', 'contact@luxurysalon.com', '+91 98765 43210',
'12, Linking Road, Bandra West, Mumbai - 400050',
'Mon - Sun : 10:00 AM - 9:00 PM');
