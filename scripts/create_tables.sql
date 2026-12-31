CREATE DATABASE IF NOT EXISTS recalls_history;
USE recalls_history;

CREATE TABLE IF NOT EXISTS type(
    code VARCHAR(5) PRIMARY KEY,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS make(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(64) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS model(
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    make_id INT NOT NULL,
    FOREIGN KEY (make_id) REFERENCES make(id),
    UNIQUE (make_id, name)
);

CREATE TABLE IF NOT EXISTS recall(
    recall_number VARCHAR(15) PRIMARY KEY,
    launch_date DATE NOT NULL,
    concern TEXT NOT NULL,
    defect TEXT,
    remedy TEXT,
    manufacturer_ref TEXT,
    make_id INT NOT NULL,
    type VARCHAR(5) NOT NULL,
    FOREIGN KEY (make_id) REFERENCES make(id),
    FOREIGN KEY (type) REFERENCES type(code)
);

CREATE TABLE IF NOT EXISTS recall_batch(
    recall_number VARCHAR(15),
    batch_sequence INT,
    vehicle_number INT UNSIGNED,
    build_start DATE,
    build_end DATE,
    model_id INT,
    PRIMARY KEY (recall_number, batch_sequence),
    FOREIGN KEY (recall_number) REFERENCES recall(recall_number) ON DELETE CASCADE,
    FOREIGN KEY (model_id) REFERENCES model(id),
    CHECK (
        build_start IS NULL OR
        build_end IS NULL OR
        build_start <= build_end
    )
);