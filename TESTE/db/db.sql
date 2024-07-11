DROP TABLE IF EXISTS Grp_ppl_access cascade;
DROP TABLE IF EXISTS Grp_room_association cascade;
DROP TABLE IF EXISTS Members cascade;
DROP TABLE IF EXISTS Access cascade;
DROP TABLE IF EXISTS Grp cascade;
DROP TABLE IF EXISTS People cascade;
DROP TABLE IF EXISTS Rooms cascade;
DROP TABLE IF EXISTS Users cascade;


-- People table
CREATE TABLE People (
  ist_number VARCHAR(15) PRIMARY KEY,
  ppl_name VARCHAR(255) NOT NULL,
  cellphone_number VARCHAR(15),
  email VARCHAR(255)
);

-- Create the Rooms table with an auto-incrementing room_id as the primary key
CREATE TABLE Rooms (
  room_id INT AUTO_INCREMENT PRIMARY KEY,
  room_name VARCHAR(255) UNIQUE,
  floor INT,
  is_deleted BOOLEAN DEFAULT FALSE 
);


-- modified at parameter to be added
-- Access Table
CREATE TABLE Access (
  access_id INT AUTO_INCREMENT PRIMARY KEY,
  created_at TIMESTAMP,
  ist_number VARCHAR(15),
  room_id INT,
  revoked_at DATE DEFAULT NULL,
  modified_at TIMESTAMP DEFAULT NULL,
  observations VARCHAR(1024),
  FOREIGN KEY (ist_number) REFERENCES People(ist_number),
  FOREIGN KEY (room_id) REFERENCES Rooms(room_id)
);


-- Groups of people Table
CREATE TABLE Grp (
  group_id INT AUTO_INCREMENT PRIMARY KEY,
  group_name VARCHAR(255),
  is_deleted_group BOOLEAN DEFAULT FALSE 
);

CREATE TABLE Members(
  member_id INT AUTO_INCREMENT PRIMARY KEY,
  ist_number VARCHAR(15),
  group_id INT,
  is_removed_member DATE DEFAULT NULL,
  FOREIGN KEY (ist_number) REFERENCES People(ist_number),
  FOREIGN KEY (group_id) REFERENCES Grp(group_id)
);



-- Group room association table
CREATE TABLE Grp_room_association(
  grp_room_id INT AUTO_INCREMENT PRIMARY KEY,
  room_id INT,
  group_id INT,
  FOREIGN KEY (room_id) REFERENCES Rooms(room_id),
  FOREIGN KEY (group_id) REFERENCES Grp(group_id)
);

-- Access table for Groups 
CREATE TABLE Grp_ppl_access(
  grp_access_id INT AUTO_INCREMENT PRIMARY KEY,
  room_id INT,
  group_id INT,
  observations VARCHAR(1024),
  create_at TIMESTAMP,
  revoked_at DATE DEFAULT NULL ,
  modified_at TIMESTAMP DEFAULT NULL,
  FOREIGN KEY (room_id) REFERENCES Rooms(room_id),
  FOREIGN KEY (group_id) REFERENCES Grp(group_id)
);

-- Application user table
CREATE TABLE Users(
  user_id VARCHAR(15) PRIMARY KEY,
  is_admin BOOLEAN NOT NULL,
  passphrase VARCHAR(255) NOT NULL,
  is_local BOOLEAN NOT NULL,
  salt VARCHAR(255) DEFAULT NULL 
);

-- Insert values into People table
INSERT INTO People (ist_number, ppl_name, cellphone_number, email)
VALUES 
  ('1001', 'Alice Johnson', '123-456-7890', 'alice@example.com'),
  ('1002', 'Bob Smith', '987-654-3210', 'bob@example.com'),
  ('1003', 'Charlie Brown', '555-123-4567', 'charlie@example.com'),
  ('1004', 'David Williams', '777-888-9999', 'david@example.com'),
  ('1005', 'Eva Davis', '444-555-6666', 'eva@example.com'),
  ('1006', 'Frank Miller', '111-222-3333', 'frank@example.com'),
  ('1007', 'Grace Lee', '666-777-8888', 'grace@example.com'),
  ('1008', 'Henry Wilson', '333-444-5555', 'henry@example.com'),
  ('1009', 'Isabel Hernandez', '999-000-1111', 'isabel@example.com'),
  ('1010', 'Jack Turner', '222-333-4444', 'jack@example.com'),
  ('1011', 'Karen Scott', '888-999-0000', 'karen@example.com'),
  ('1012', 'Leo Nguyen', '555-666-7777', 'leo@example.com'),
  ('1013', 'Mia Patel', '222-111-4444', 'mia@example.com'),
  ('1014', 'Nathan Reed', '111-222-3333', 'nathan@example.com'),
  ('1015', 'Olivia Taylor', '444-555-6666', 'olivia@example.com'),
  ('1016', 'Peter Kim', '777-888-9999', 'peter@example.com'),
  ('1017', 'Quinn Roberts', '333-444-5555', 'quinn@example.com'),
  ('1018', 'Rachel White', '666-777-8888', 'rachel@example.com'),
  ('1019', 'Samuel Davis', '999-000-1111', 'samuel@example.com'),
  ('1020', 'Tina Garcia', '888-999-0000', 'tina@example.com');

-- Insert values into Rooms table
INSERT INTO Rooms (room_name, floor, is_deleted)
VALUES 
  ('A-1', 1, FALSE),
  ('B-1', 2, FALSE),
  ('C-2', 1, TRUE),
  ('D-3', 3, FALSE),
  ('E', 2, FALSE),
  ('F', 1, FALSE),
  ('DG', 4, TRUE),
  ('H', 3, FALSE),
  ('I', 2, FALSE),
  ('J', 1, FALSE);

-- Insert values into Grp table
INSERT INTO Grp (group_name, is_deleted_group)
VALUES 
  ('Developers', 0),
  ('Managers', 0),
  ('Sales Team', 0),
  ('Designers', 1),
  ('Support Team', 0);

-- Insert values into Members table
INSERT INTO Members (ist_number, group_id)
VALUES
  ('1001', 1), ('1002', 1), ('1003', 1),
  ('1004', 2), ('1005', 2), ('1006', 2),
  ('1007', 3), ('1008', 3), ('1009', 3),
  ('1010', 4), ('1011', 4), ('1012', 4),
  ('1013', 5), ('1014', 5), ('1015', 5),
  ('1016', 1), ('1017', 1), ('1018', 1),
  ('1019', 2), ('1020', 2), ('1001', 2),
  ('1002', 3), ('1003', 3), ('1004', 3),
  ('1005', 4), ('1006', 4), ('1007', 4),
  ('1008', 5), ('1009', 5), ('1010', 5);


-- Insert values into Access table
INSERT INTO Access (created_at, ist_number, room_id, revoked_at, observations)
VALUES
  ('2023-01-01 08:00:00', '1001', 1, NULL, 'Access granted for 1001 to Room A'),
  ('2023-01-02 09:30:00', '1002', 2, NULL, 'Access granted for 1002 to Room B'),
  ('2023-01-03 10:45:00', '1003', 3, '2023-01-15', 'Access revoked for 1003 from Room C'),
  ('2023-02-05 12:00:00', '1004', 4, NULL, 'Access granted for 1004 to Room D'),
  ('2023-02-10 14:30:00', '1005', 5, NULL, 'Access granted for 1005 to Room E'),
  ('2023-03-01 16:45:00', '1006', 6, NULL, 'Access granted for 1006 to Room F'),
  ('2023-03-15 18:00:00', '1007', 7, '2023-03-25', 'Access revoked for 1007 from Room G'),
  ('2023-04-02 10:30:00', '1008', 8, NULL, 'Access granted for 1008 to Room H'),
  ('2023-04-10 12:45:00', '1009', 9, NULL, 'Access granted for 1009 to Room I'),
  ('2023-05-05 14:00:00', '1010', 10, NULL, 'Access granted for 1010 to Room J'),
  ('2023-05-20 16:15:00', '1011', 1, NULL, 'Access granted for 1011 to Room A'),
  ('2023-06-01 18:30:00', '1012', 2, '2023-06-10', 'Access revoked for 1012 from Room B'),
  ('2023-06-15 20:45:00', '1013', 3, NULL, 'Access granted for 1013 to Room C'),
  ('2023-07-02 22:00:00', '1014', 4, NULL, 'Access granted for 1014 to Room D'),
  ('2023-07-10 08:30:00', '1015', 5, NULL, 'Access granted for 1015 to Room E'),
  ('2023-08-05 10:45:00', '1016', 6, NULL, 'Access granted for 1016 to Room F'),
  ('2023-08-20 12:00:00', '1017', 7, '2023-08-25', 'Access revoked for 1017 from Room G'),
  ('2023-09-02 14:30:00', '1018', 8, NULL, 'Access granted for 1018 to Room H'),
  ('2023-09-10 16:45:00', '1019', 9, NULL, 'Access granted for 1019 to Room I'),
  ('2023-10-05 18:00:00', '1020', 10, '2025-03-02', 'Access granted for 1020 to Room J');

-- Insert values into Grp_room_association table
INSERT INTO Grp_room_association (room_id, group_id)
VALUES
  (1, 1), (2, 2), (3, 3), (4, 4), (5, 5),
  (6, 1), (7, 2), (8, 3), (9, 4), (10, 5),
  (1, 2), (2, 3), (3, 4), (4, 5), (5, 1),
  (6, 2), (7, 3), (8, 4), (9, 5), (10, 1);




-- Insert values into Grp_ppl_access table
INSERT INTO Grp_ppl_access (room_id, group_id, observations, create_at, revoked_at)
VALUES
  (1, 1, 'Access granted for Developers to Room A', '2023-01-01 08:00:00', NULL),
  (2, 2, 'Access granted for Managers to Room B', '2023-01-02 09:30:00', NULL),
  (3, 3, 'Access granted for Sales Team to Room C', '2023-01-03 10:45:00', '2023-01-15'),
  (4, 4, 'Access granted for Designers to Room D', '2023-02-05 12:00:00', NULL),
  (5, 5, 'Access granted for Support Team to Room E', '2023-02-10 14:30:00', NULL),
  (6, 1, 'Access granted for Developers to Room F', '2023-03-01 16:45:00', NULL),
  (7, 2, 'Access granted for Managers to Room G', '2023-03-15 18:00:00', '2023-03-25'),
  (8, 3, 'Access granted for Sales Team to Room H', '2023-04-02 10:30:00', NULL),
  (9, 4, 'Access granted for Designers to Room I', '2023-04-10 12:45:00', NULL),
  (10, 5, 'Access granted for Support Team to Room J', '2023-05-05 14:00:00', NULL);


-- Insert values into User table
INSERT INTO Users (user_id, is_admin, passphrase, is_local)
VALUES
  ('admin_user', true, 'admin_password', true),
  ('regular_user', false, 'user_password', true);

