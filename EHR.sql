CREATE DATABASE IF NOT EXISTS `EHR` DEFAULT CHARACTER SET utf8 COLLATE utf8_general_ci;
use EHR;
CREATE TABLE IF NOT EXISTS `patientsdata` (
	`id` int(11) NOT NULL AUTO_INCREMENT,
  	`username` varchar(255) NOT NULL,
  	`password` varchar(255) NOT NULL,
  	`email` varchar(100) NOT NULL,
    `phoneno` varchar(255) NOT NULL,   
    PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `record` (
	`id` int(11) NOT NULL AUTO_INCREMENT,
  	`recordid` varchar(255) NOT NULL,
  	`pname` varchar(255) NOT NULL,
  	`address` varchar(100) NOT NULL,
    `insurenceid` varchar(255) NOT NULL, 
    `phone` varchar(255) NOT NULL,
    PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS `bookdata` (
    `id` int(11) NOT NULL AUTO_INCREMENT,
    `username` varchar(255) NOT NULL,
    `age` int(11) NOT NULL,
    `temperature` varchar(255) NOT NULL,
    `time` varchar(255) NOT NULL,
    `pat_id` varchar(255),
    `report_file` varchar(255),  -- stores uploaded file path or filename
    PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8;


CREATE TABLE IF NOT EXISTS `doctor` (
	`id` int(11) NOT NULL AUTO_INCREMENT,
  	`username` varchar(255) NOT NULL,
  	`password` varchar(255) NOT NULL,
  	`email` varchar(100) NOT NULL,
    `phoneno` varchar(255) NOT NULL,   
    PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8;

CREATE TABLE IF NOT EXISTS hospital (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(20)
);

CREATE TABLE prescription (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id VARCHAR(100) NOT NULL,
    doctor_name VARCHAR(100),
    diagnosis VARCHAR(255),
    medicines TEXT,
    dosage TEXT,
    advice TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

select * from bookdata;
