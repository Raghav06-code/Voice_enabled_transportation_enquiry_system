USE DBMS;

ALTER TABLE tickets ADD COLUMN gender ENUM('M', 'F') NULL;
ALTER TABLE tickets ADD COLUMN age INT NULL;
ALTER TABLE tickets ADD COLUMN amount DECIMAL(10,2) NULL;
ALTER TABLE tickets ADD COLUMN locked_at TIMESTAMP NULL;

-- Since ENUM cannot be altered easily without describing all properties, we handle status dynamically or alter safely:
ALTER TABLE tickets MODIFY COLUMN status ENUM('Locked', 'Booked', 'Cancelled', 'Completed') DEFAULT 'Locked';
