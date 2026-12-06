CREATE TABLE IF NOT EXISTS leads (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    osm_id        TEXT    DEFAULT '',
    name          TEXT    NOT NULL,
    category      TEXT    DEFAULT '',
    address       TEXT    DEFAULT '',
    city          TEXT    DEFAULT '',
    neighborhood  TEXT    DEFAULT '',
    latitude      REAL    DEFAULT 0.0,
    longitude     REAL    DEFAULT 0.0,
    phone         TEXT    DEFAULT '',
    website       TEXT    DEFAULT '',
    email         TEXT    DEFAULT '',
    status        TEXT    DEFAULT 'Não Contatado',
    observations  TEXT    DEFAULT '',
    source        TEXT    DEFAULT 'OpenStreetMap',
    created_at    TEXT,
    updated_at    TEXT
);

CREATE INDEX IF NOT EXISTS idx_status   ON leads(status);
CREATE INDEX IF NOT EXISTS idx_category ON leads(category);
CREATE INDEX IF NOT EXISTS idx_city     ON leads(city);
