CREATE DATABASE IF NOT EXISTS `library`;
USE `library`;

DROP TABLE IF EXISTS article_review_request;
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
    can_manage_users    BOOLEAN NOT NULL DEFAULT 0,
    can_view_restricted BOOLEAN NOT NULL DEFAULT 0,
    can_request_review  BOOLEAN NOT NULL DEFAULT 0
);

CREATE TABLE `user` (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    user_group_id       INT NOT NULL,
    `name`              VARCHAR(200) NOT NULL,
    email               VARCHAR(200) NOT NULL UNIQUE,
    username            VARCHAR(50) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL,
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
    `status`            ENUM('review_requested', 'pending_approval', 'public', 'private', 'restricted') NOT NULL,
    FOREIGN KEY (collection_id) REFERENCES `collection`(id) ON DELETE CASCADE
);

CREATE TABLE article_metadata (
    article_id          INT NOT NULL,
    metadata_id         INT NOT NULL,
    PRIMARY KEY (article_id, metadata_id),
    FOREIGN KEY (article_id) REFERENCES article(id) ON DELETE CASCADE,
    FOREIGN KEY (metadata_id) REFERENCES metadata(id) ON DELETE CASCADE
);

CREATE TABLE article_review_request (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    article_id          INT NOT NULL UNIQUE,
    request_date        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    requested_by        INT NOT NULL,
    reason              TEXT,
    FOREIGN KEY (article_id) REFERENCES article(id) ON DELETE CASCADE,
    FOREIGN KEY (requested_by) REFERENCES `user`(id)
);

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

CREATE TABLE article_review_metadata (
    article_review_id   INT NOT NULL,
    metadata_id         INT NOT NULL,
    `action`            ENUM('add', 'delete') NOT NULL,
    PRIMARY KEY (article_review_id, metadata_id),
    FOREIGN KEY (article_review_id) REFERENCES article_review(id) ON DELETE CASCADE,
    FOREIGN KEY (metadata_id) REFERENCES metadata(id) ON DELETE RESTRICT
);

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

INSERT INTO user_group (id, `name`, can_review_articles, can_manage_articles, can_manage_users, can_view_restricted, can_request_review) VALUES
    (1, 'Library Admin', 1, 1, 1, 1, 1),
    (2, 'Reviewers',     1, 0, 0, 0, 1),
    (3, 'Digitizers',    0, 1, 0, 0, 0),
    (4, 'Public',        0, 0, 0, 0, 1);

-- All passwords are "password"
INSERT INTO `user` (id, user_group_id, `name`, email, username, password_hash) VALUES
    (1, 1, 'Admin User (Admin)',         'admin@example.com',   'John', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf'),
    (2, 2, 'Reviewer User (Reviewer)',         'reviewer@example.com',   'Bob', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf'),
    (3, 3, 'Digitizer (Digitizer)', 'digitizer@example.com', 'Sue', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf'),
    (4, 4, 'Public User 1 (Public)',      'public1@example.com', 'Jane', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf'),
    (5, 4, 'Public User 2 (Public)',      'public2@example.com', 'Simon', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf'),
    (6, 4, 'Public User 3 (Public)',      'public3@example.com', 'Alex', 'scrypt:32768:8:1$DyWeFzJFFgnuuqkC$2345068001ddfea006cd58ea2e7e097dcbcc1a5ac762801ff906c4bb2683d871858e0842fe8978d1171a5855746a1f0827e6935835bcb7eb2857f2422415bebf');

INSERT INTO `collection` (id, `name`) VALUES
    (1, 'Collection A'),
    (2, 'Collection B'),
    (3, 'Collection C');

INSERT INTO article (id, collection_id, added_date, article_date, title, `description`, public_notes, private_notes, file_attachment, `status`) VALUES
    (1, 1, '2026-06-15', '1965-03-12', 'Canoe',           'This is a picture of a canoe', 'Made from a tree', NULL,                    'img1.jpg', 'pending_approval'),
    (2, 2, '2026-06-20', '1972-09-04', 'Secret ceremony', 'Something',                    NULL,               'Should remain private', 'img2.jpg', 'private'),
    (3, 3, '2026-06-10', '1988-11-21', 'Artwork',         'This is some art',             'Drawn with paint', NULL,                    'img3.jpg', 'public'),
    (4,  1, '2026-07-05 10:15:00', '1978-06-19', 'Basket weaving',            'Traditional woven reed basket',             'Woven from river reeds',              NULL,                               'img4.jpg',   'public'),
    (5,  2, '2026-07-12 14:30:00', '1981-02-08', 'Restricted ledger',         'Archival register with sensitive notes',       NULL,                                  'Restricted access only',           'img5.jpg',   'restricted'),
    (6,  3, '2026-07-20 09:00:00', '1990-09-14', 'Story map',                 'Annotated regional map',                    'Includes landmark annotations',       NULL,                               'img6.jpg',   'review_requested'),
    (7,  1, '2026-08-01 16:45:00', '1975-11-03', 'Stone tools',               'Flaked stone implements',                   'Catalogued from field survey',        NULL,                               'img7.jpg',   'pending_approval'),
    (8,  2, '2026-08-10 11:20:00', '1985-04-27', 'Field diary',               'Handwritten notes from fieldwork',          NULL,                                  'Awaiting final privacy check',     'img8.jpg',   'private'),
    (9,  1, '2026-08-15 08:30:00', '1968-05-12', 'Elder oral history audio',  'Recorded interview sharing local history',    'Audio transcript available',          NULL,                               'audio9.mp3', 'public'),
    (10, 2, '2026-08-18 13:10:00', '1979-10-22', 'Ceremonial song recording', 'Archival audio recording of song lines',      NULL,                                  'Elder permission required',        'audio10.mp3','restricted'),
    (11, 3, '2026-08-22 15:00:00', '1954-07-09', 'Mission correspondence',    'Historical letters and archival pages',       'Digitised archival manuscript',       NULL,                               'doc11.pdf',  'public'),
    (12, 1, '2026-08-25 10:05:00', '1995-03-30', 'Bark painting',             'Acrylic and ochre work on board',           'Exhibited in regional gallery',       NULL,                               'img12.jpg',  'public'),
    (13, 2, '2026-08-28 11:45:00', '1983-12-01', 'Carved coolamon',           'Wooden carrying vessel from river country', 'Carved hardwood vessel',              NULL,                               'img13.jpg',  'pending_approval'),
    (14, 3, '2026-09-02 14:20:00', '2001-08-17', 'Wordlist and grammar notes','Language preservation vocabulary sheet',     'Includes phonetic pronunciations',     NULL,                               'doc14.pdf',  'public'),
    (15, 1, '2026-09-05 16:00:00', '1971-01-19', 'River camp photograph',     'Black-and-white photograph of river camp',  'Archival silver gelatin print',       NULL,                               'img15.jpg',  'review_requested');

INSERT INTO article_metadata (article_id, metadata_id) VALUES
    (1, 1), (1, 4), (1, 5),
    (2, 4), (2, 1),
    (3, 4), (3, 5), (3, 3), (3, 2), (3, 1),
    (4,  2), (4,  5),
    (5,  1), (5,  3), (5,  4),
    (6,  3), (6,  4), (6,  5),
    (7,  1), (7,  2), (7,  4),
    (8,  2), (8,  5),
    (9,  1), (9,  4),
    (10, 2), (10, 5),
    (11, 1), (11, 3),
    (12, 2), (12, 4), (12, 5),
    (13, 3), (13, 4),
    (14, 1), (14, 2), (14, 5),
    (15, 3), (15, 4);

INSERT INTO article_review (id, article_id, reviewed_by, review_date, review_notes, is_public) VALUES
    (1, 1, 2, '2026-11-01', 'No notes',                         1),
    (2, 3, 2, '2026-07-01', 'Nice',                             1),
    (3, 2, 2, '2026-07-01', 'Shouldn''t be available to public', 0),
    (4,  4,  2, '2026-07-10 12:00:00', 'Approved for public display',  1),
    (5,  5,  2, '2026-07-18 15:10:00', 'Keep restricted',              0),
    (6,  7,  2, '2026-08-05 09:40:00', 'Ready for admin approval',     1),
    (7,  8,  2, '2026-08-14 13:25:00', 'Private pending review',       0),
    (8,  9,  2, '2026-08-16 09:00:00', 'Clear for public access',      1),
    (9,  10, 2, '2026-08-19 14:00:00', 'Restricted cultural protocol', 0),
    (10, 11, 2, '2026-08-23 11:30:00', 'Verified historical record',   1),
    (11, 12, 2, '2026-08-26 10:15:00', 'Approved for public display',  1),
    (12, 13, 2, '2026-08-29 15:45:00', 'Awaiting final approval',      1),
    (13, 14, 2, '2026-09-03 09:20:00', 'Approved language resource',   1);

INSERT INTO article_review_metadata (article_review_id, metadata_id, `action`) VALUES
    (1, 2, 'add'),
    (1, 3, 'add'),
    (1, 1, 'delete'),
    (4,  1, 'add'),
    (5,  2, 'add'),
    (6,  5, 'add'),
    (6,  2, 'delete'),
    (8,  5, 'add'),
    (10, 4, 'add'),
    (12, 1, 'add');

INSERT INTO article_approval (id, article_id, approved_by, approved_date, approval_notes, is_public) VALUES
    (1, 3, 1, '2026-08-02', NULL,     1),
    (2, 2, 1, '2026-08-03', 'Agreed', 0),
    (3, 4,  1, '2026-07-11 10:00:00', 'Published to public view',     1),
    (4, 5,  1, '2026-07-19 16:00:00', 'Restricted access confirmed',  0),
    (5, 9,  1, '2026-08-17 10:30:00', 'Public audio enabled',         1),
    (6, 10, 1, '2026-08-20 15:00:00', 'Restricted status enforced',   0),
    (7, 11, 1, '2026-08-24 12:00:00', 'Public archival item approved',1),
    (8, 12, 1, '2026-08-27 14:10:00', 'Public display approved',      1),
    (9, 14, 1, '2026-09-04 11:00:00', 'Public language item approved',1);

-- Items to verify later:
-- Add at least 2 more users so total users >= 6 and check role names against route decorators/permissions.
-- Add an access_request table and at least 3 sample access requests if required by the app/rubric.
