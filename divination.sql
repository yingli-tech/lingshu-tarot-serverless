CREATE TABLE user_tarot (
    user_id VARCHAR(64) PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE readings (
    reading_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(64) REFERENCES user_tarot(user_id),
    question TEXT NOT NULL,
    interpretation TEXT,
    interpretation_mode VARCHAR(20),
    spread_type VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cards (
    card_id INT AUTO_INCREMENT PRIMARY KEY,
    card_name VARCHAR(50) UNIQUE NOT NULL  
);


INSERT INTO cards (card_name) VALUES
('fool'),
('magician'),
('high_priestess'),
('empress'),
('emperor'),
('hierophant'),
('lovers'),
('chariot'),
('strength'),
('hermit'),
('wheel_of_fortune'),
('justice'),
('hanged_man'),
('death'),
('temperance'),
('devil'),
('tower'),
('star'),
('moon'),
('sun'),
('judgement'),
('world');

-- wands
INSERT INTO cards (card_name) VALUES
('wands1'),
('wands2'),
('wands3'),
('wands4'),
('wands5'),
('wands6'),
('wands7'),
('wands8'),
('wands9'),
('wands10'),
('page_of_wands'),
('knight_of_wands'),
('queen_of_wands'),
('king_of_wands');

-- cups
INSERT INTO cards (card_name) VALUES
('cups1'),
('cups2'),
('cups3'),
('cups4'),
('cups5'),
('cups6'),
('cups7'),
('cups8'),
('cups9'),
('cups10'),
('page_of_cups'),
('knight_of_cups'),
('queen_of_cups'),
('king_of_cups');

-- swords
INSERT INTO cards (card_name) VALUES
('swords1'),
('swords2'),
('swords3'),
('swords4'),
('swords5'),
('swords6'),
('swords7'),
('swords8'),
('swords9'),
('swords10'),
('page_of_swords'),
('knight_of_swords'),
('queen_of_swords'),
('king_of_swords');

-- pentacles
INSERT INTO cards (card_name) VALUES
('pents1'),
('pents2'),
('pents3'),
('pents4'),
('pents5'),
('pents6'),
('pents7'),
('pents8'),
('pents9'),
('pents10'),
('page_of_pents'),
('knight_of_pents'),
('queen_of_pents'),
('king_of_pents');




CREATE TABLE reading_cards (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reading_id INTEGER REFERENCES readings(reading_id),
    card_id INTEGER REFERENCES cards(card_id),
    position INTEGER,
    orientation VARCHAR(10)
);

CREATE TABLE tags (
    tag_id INT AUTO_INCREMENT PRIMARY KEY,
    tag_name VARCHAR(50) UNIQUE
);


CREATE TABLE reading_tags (
    reading_id INTEGER REFERENCES readings(reading_id),
    tag_id INTEGER REFERENCES tags(tag_id),
    PRIMARY KEY (reading_id, tag_id)
);


