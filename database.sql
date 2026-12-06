-- Dump struktur database MySQL. Tabel kosong agar bisa memakai kunci demo sendiri.
CREATE DATABASE IF NOT EXISTS crud_stream_xor CHARACTER SET utf8mb4;
USE crud_stream_xor;

CREATE TABLE IF NOT EXISTS mahasiswa (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    payload TEXT CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
