CREATE DATABASE IF NOT EXISTS library;
USE library;

DROP TABLE IF EXISTS article_review_metadata;
DROP TABLE IF EXISTS article_review;
DROP TABLE IF EXISTS article_approval;
DROP TABLE IF EXISTS article_metadata;
DROP TABLE IF EXISTS user_metadata;
DROP TABLE IF EXISTS article;
DROP TABLE IF EXISTS `collection`;
DROP TABLE IF EXISTS `user`;
DROP TABLE IF EXISTS user_group;
DROP TABLE IF EXISTS metadata;
DROP TABLE IF EXISTS metadata_type;

-- Schema
CREATE TABLE metadata_type (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(200) NOT NULL UNIQUE
);

-- Removing a metadata type removes its values (subject to the
-- article_review_metadata restriction below).
CREATE TABLE metadata (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    metadata_type_id    INT NOT NULL,
    `value`             VARCHAR(200) NOT NULL,
    UNIQUE (metadata_type_id, `value`),
    FOREIGN KEY (metadata_type_id) REFERENCES metadata_type(id) ON DELETE CASCADE
);

CREATE TABLE user_group (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(50) NOT NULL UNIQUE,
    can_review_articles BOOLEAN NOT NULL DEFAULT 0,
    can_manage_articles BOOLEAN NOT NULL DEFAULT 0,
    can_manage_users    BOOLEAN NOT NULL DEFAULT 0
);

CREATE TABLE `user` (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_group_id       INT NOT NULL,
    `name`              VARCHAR(200) NOT NULL,
    email               VARCHAR(200) NOT NULL UNIQUE,
    username            VARCHAR(50) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL, -- werkzeug scrypt hashes are ~160 chars
    FOREIGN KEY (user_group_id) REFERENCES user_group(id)
);

CREATE TABLE user_metadata (
    user_id             INT NOT NULL,
    metadata_id         INT NOT NULL,
    PRIMARY KEY (user_id, metadata_id),
    FOREIGN KEY (user_id) REFERENCES `user`(id) ON DELETE CASCADE,
    FOREIGN KEY (metadata_id) REFERENCES metadata(id) ON DELETE CASCADE
);

CREATE TABLE `collection` (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    `name`              VARCHAR(200) NOT NULL
);

CREATE TABLE article (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    collection_id       INT NOT NULL,
    added_date          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    article_date        DATE,
    title               VARCHAR(200) NOT NULL,
    `description`       TEXT,
    public_notes        TEXT,
    private_notes       TEXT,
    file_attachment     VARCHAR(255) NOT NULL,
    FOREIGN KEY (collection_id) REFERENCES `collection`(id) ON DELETE CASCADE
);

CREATE TABLE article_metadata (
    article_id          INT NOT NULL,
    metadata_id         INT NOT NULL,
    PRIMARY KEY (article_id, metadata_id),
    FOREIGN KEY (article_id) REFERENCES article(id) ON DELETE CASCADE,
    FOREIGN KEY (metadata_id) REFERENCES metadata(id) ON DELETE CASCADE
);

-- One review per article (0..1). Reviews are immutable once submitted.
CREATE TABLE article_review (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    article_id          INT NOT NULL UNIQUE,
    reviewed_by         INT NOT NULL,
    review_date         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    review_notes        TEXT,
    is_public           BOOLEAN NOT NULL,
    FOREIGN KEY (article_id) REFERENCES article(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by) REFERENCES `user`(id)
);

-- Metadata amendments proposed by a reviewer.
-- metadata FK has no cascade: a metadata value (or type) cannot be removed
-- while a review uses it.
CREATE TABLE article_review_metadata (
    article_review_id   INT NOT NULL,
    metadata_id         INT NOT NULL,
    `action`            ENUM('add', 'delete') NOT NULL,
    PRIMARY KEY (article_review_id, metadata_id),
    FOREIGN KEY (article_review_id) REFERENCES article_review(id) ON DELETE CASCADE,
    FOREIGN KEY (metadata_id) REFERENCES metadata(id) ON DELETE RESTRICT
);

-- One approval per article (0..1). is_public is the final outcome.
CREATE TABLE article_approval (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    article_id          INT NOT NULL UNIQUE,
    approved_by         INT NOT NULL,
    approved_date       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    approval_notes      TEXT,
    is_public           BOOLEAN NOT NULL,
    FOREIGN KEY (article_id) REFERENCES article(id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES `user`(id)
);

-- Test data
INSERT INTO metadata_type (id, `name`) VALUES
    (1, 'Country'),
    (2, 'Gender');

INSERT INTO metadata (id, metadata_type_id, `value`) VALUES
    (1, 1, 'Kaurna'),
    (2, 1, 'Ngarrindjeri'),
    (3, 1, 'Adnyamathanha'),
    (4, 2, 'Male'),
    (5, 2, 'Female');

INSERT INTO user_group (id, `name`, can_review_articles, can_manage_articles, can_manage_users) VALUES
    (1, 'Library Admin', 0, 1, 1),
    (2, 'Reviewers',     1, 0, 0),
    (3, 'Digitizers',    0, 1, 0);

INSERT INTO `user` (id, user_group_id, `name`, email, username, password_hash) VALUES
    (1, 1, 'Bob Blobson',     'bob@example.com',   'bob', 'scrypt:32768:8:1$AR6tFD6bFJDZH1xb$7110a433e2f8fb417d5f6699d179d31f5d7fd99ca1cd634656e281ecb469e138d7066c624d1946bc7c160ccbd2931b93ee29417b985af48fac5777a7f4791f46'), -- password: bob1
    (2, 2, 'Sue Suez',        'sue@example.com',   'sue', 'scrypt:32768:8:1$H8ksIQI4dO6ODMju$230fa7a8b3151c1b95da66d5b1cd4633dc080d468f04dab3dbaab9b78e98fd7f843d97a19bc2692ef5ce456007e3a2cfdae916714e88ef1520f1f82c601992b5'), -- password: sue1
    (3, 3, 'Barry Barriwicz', 'barry@example.com', 'bimmy', 'scrypt:32768:8:1$SGMghiUiRgN5BvgX$a953b3476e9fa02882ded298d2b4b0befee1a383327844eb5b03590018b92bd7f5c568de49ae191fbc19f738e8f343f86977dfc82b7095065f31d203b0d47018'), -- password: barry1
    (4, 3, 'Jimmy Jimpson',   'jimmy@example.com', 'jimmy', 'scrypt:32768:8:1$jzqTr5sRmsqoxaaI$32d06b1d164d43b2bb0ed9c4b8491b005050a8f275ab809a6b80a9176641aaf6f0bd1ca3e8345c06fbc0d23dd8852b6a8f9f08df53ea01e107fde460d49b3c0e'); -- password: jimmy1

INSERT INTO user_metadata (user_id, metadata_id) VALUES
    (2, 1),
    (2, 5);

INSERT INTO `collection` (id, `name`) VALUES
    (1, 'Collection A'),
    (2, 'Collection B'),
    (3, 'Collection C');

INSERT INTO article (id, collection_id, added_date, article_date, title, `description`, public_notes, private_notes, file_attachment) VALUES
    (1, 1, '2026-06-15', '1965-03-12', 'Canoe',           'This is a picture of a canoe', 'Made from a tree', NULL,                    'img1.jpg'),
    (2, 2, '2026-06-20', '1972-09-04', 'Secret ceremony', 'Something',                    NULL,               'Should remain private', 'img2.jpg'),
    (3, 3, '2026-06-10', '1988-11-21', 'Artwork',         'This is some art',             'Drawn with paint', NULL,                    'img3.jpg');

INSERT INTO article_metadata (article_id, metadata_id) VALUES
    (1, 1), (1, 4), (1, 5),
    (2, 4), (2, 1),
    (3, 4), (3, 5), (3, 3), (3, 2), (3, 1);

INSERT INTO article_review (id, article_id, reviewed_by, review_date, review_notes, is_public) VALUES
    (1, 1, 2, '2026-11-01', 'No notes',                         1),
    (2, 3, 2, '2026-07-01', 'Nice',                             1),
    (3, 2, 2, '2026-07-01', 'Shouldn''t be available to public', 0);

INSERT INTO article_review_metadata (article_review_id, metadata_id, `action`) VALUES
    (1, 2, 'add'),
    (1, 3, 'add'),
    (1, 1, 'delete');

INSERT INTO article_approval (id, article_id, approved_by, approved_date, approval_notes, is_public) VALUES
    (1, 3, 1, '2026-08-02', NULL,     1),
    (2, 2, 1, '2026-08-03', 'Agreed', 0);
