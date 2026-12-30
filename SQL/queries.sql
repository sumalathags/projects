USE db_sql

CREATE TABLE users (
  user_id INT PRIMARY KEY,
  name VARCHAR(30),
  email VARCHAR(50)
);
 
CREATE TABLE orders (
  order_id INT PRIMARY KEY,
  user_id INT,
  amount DECIMAL(10,2),
  order_date DATE,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE enrollments (
  email VARCHAR(50),
  batch_id INT,
  enrolled_at DATETIME,
  PRIMARY KEY (email, batch_id)
);

DROP TABLE orders;
DROP TABLE users;
CREATE TABLE users (
  user_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(30),
  email VARCHAR(50)
);

INSERT INTO users (name, email)
VALUES 
('suma','gs.sumalatha@gmail.com'),
('dikshith', 'dikshithv@gmail.com');

DROP TABLE users;

CREATE TABLE users (
  user_id INT AUTO_INCREMENT,
  name VARCHAR(30),
  email VARCHAR(50) NOT NULL,
  age INT,
  PRIMARY KEY (user_id),
  UNIQUE KEY (email),
  CONSTRAINT age_check CHECK (age >= 15 AND age <= 30)
);
