CREATE DATABASE IF NOT EXISTS library;
USE library;

CREATE TABLE metadata_type (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(200)
);

CREATE TABLE metadata (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    metadata_type_id    INT,
    `value`             VARCHAR(200),
    FOREIGN KEY (metadata_type_id) REFERENCES metadata_type(id)
);

CREATE TABLE user_group (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(20),
    can_manage_users    BIT DEFAULT 0,
    can_review_articles BIT DEFAULT 0,
    can_manage_articles BIT DEFAULT 0
);

CREATE TABLE user (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(200) NOT NULL,
    `email`             VARCHAR(200) NOT NULL,
    user_group_id       INT,
    `password`          VARCHAR(80) NOT NULL,
    FOREIGN KEY (user_group_id) REFERENCES user_group(id)
);

CREATE TABLE collection (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(200) NOT NULL,
    `created_by`        INT NOT NULL,
    `created_date`      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE article (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    collection_id       INT NOT NULL,
    title               VARCHAR(200) NOT NULL,
    `description`       VARCHAR(200),
    added_date          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    added_by            INT,
    article_date        DATETIME, -- can data go further back than 1000CE?
    public_notes        TEXT,
    private_notes       TEXT,
    file_attachment     VARCHAR(200) NOT NULL,
    FOREIGN KEY (collection_id) REFERENCES `collection`(id) ON DELETE CASCADE,
    FOREIGN KEY (added_by) REFERENCES user(id)
);

CREATE TABLE article_metadata (
    article_id          INT NOT NULL,
    metadata_id         INT NOT NULL,
    PRIMARY KEY (article_id, metadata_id),
    FOREIGN KEY (article_id) REFERENCES article(id),
    FOREIGN KEY (metadata_id) REFERENCES metadata(id)
);

CREATE TABLE user_metadata (
    user_id             INT NOT NULL,
    metadata_id         INT NOT NULL,
    PRIMARY KEY (user_id, metadata_id),
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (metadata_id) REFERENCES metadata(id)
);

CREATE TABLE article_review_metadata (
    article_id          INT NOT NULL,
    metadata_id         INT NOT NULL,
    `action`            VARCHAR(6) NOT NULL,
    PRIMARY KEY (article_id, metadata_id, `action`),
    FOREIGN KEY (article_id) REFERENCES article(id),
    FOREIGN KEY (metadata_id) REFERENCES metadata(id)
);

CREATE TABLE article_approval (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    article_id          INT NOT NULL,
    approved_by         INT NOT NULL,
    approved_date       TIMESTAMP NOT NULL,
    approval_notes      TEXT,
    is_public           BIT
);

CREATE TABLE article_review (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    article_id          INT NOT NULL,
    reviewed_by         INT NOT NULL
);