-- One saint, one row. Everything that can repeat has its own table.
CREATE TABLE saint (
  id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, name TEXT NOT NULL, also_known_as TEXT,
  title TEXT NOT NULL,            -- short description under the name
  calling TEXT NOT NULL,          -- Apostle, Martyr, Bishop, Monastic, Missionary, Lay
  born TEXT, died TEXT,           -- as displayed ("around 270")
  death_year INTEGER,             -- approximate, for sorting and the era filter
  place TEXT, country TEXT,       -- country: today's name, one value, feeds the menu
  recognized TEXT, emblem TEXT, emblem_label TEXT,
  hook TEXT NOT NULL, story TEXT NOT NULL, legend TEXT, legacy TEXT,
  quote TEXT, quote_source TEXT,
  popularity INTEGER,             -- 1 = best known; default order of the site
  image TEXT,                     -- empty until portraits are made
  fact_status TEXT NOT NULL CHECK (fact_status IN ('draft','from Wikipedia','partly checked','checked'))
);
CREATE TABLE tradition (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE feast (
  saint_id INTEGER NOT NULL REFERENCES saint(id), tradition_id INTEGER NOT NULL REFERENCES tradition(id),
  month INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12), day INTEGER NOT NULL CHECK (day BETWEEN 1 AND 31),
  note TEXT, PRIMARY KEY (saint_id, tradition_id, month, day)
);
CREATE TABLE honored_by (          -- churches that honor the saint, even when we have no feast date
  saint_id INTEGER NOT NULL REFERENCES saint(id), tradition_id INTEGER NOT NULL REFERENCES tradition(id),
  PRIMARY KEY (saint_id, tradition_id));
CREATE TABLE other_faith (saint_id INTEGER NOT NULL REFERENCES saint(id), faith TEXT NOT NULL, note TEXT, PRIMARY KEY (saint_id, faith));
CREATE TABLE patron_topic (saint_id INTEGER NOT NULL REFERENCES saint(id), topic TEXT NOT NULL, PRIMARY KEY (saint_id, topic)); -- fixed list, feeds the menu
CREATE TABLE patronage (saint_id INTEGER NOT NULL REFERENCES saint(id), of TEXT NOT NULL, PRIMARY KEY (saint_id, of));
CREATE TABLE key_date (saint_id INTEGER NOT NULL REFERENCES saint(id), position INTEGER, year TEXT, event TEXT);
CREATE TABLE source (saint_id INTEGER NOT NULL REFERENCES saint(id), label TEXT, url TEXT);
CREATE INDEX feast_by_date ON feast(month, day);
